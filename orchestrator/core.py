#!/usr/bin/env python3
"""
极简编排器核心 - 轨迹跟踪 + EMA平滑

时间线逻辑：
- 每个 Point 的 time 字段表示"到达该状态的目标时间"
- 编排器确保在 time 时刻准确到达目标位置
"""
import json
import time
import math
from concurrent.futures import ThreadPoolExecutor, wait
from dataclasses import dataclass, asdict
from typing import Optional, Dict, Any, List

from chassis import chassis, Gear, set_chassis_logger
from damiao import motors, set_damiao_logger
from lift import lift, ControlMode, mm_to_pulse, m_to_pulse, set_lift_logger
from log import Logger, ModuleInterface


class _DummyLog:
    """虚拟日志 - 无日志时使用彩色print"""
    # ANSI 颜色代码
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    MAGENTA = '\033[95m'
    BLUE = '\033[94m'
    DIM = '\033[2m'
    RESET = '\033[0m'
    
    def info(self, msg): 
        print(f'{self.CYAN}[Orchestrator] {self.RESET}{msg}')
    def debug(self, msg): 
        print(f'{self.DIM}[Orchestrator] {msg}{self.RESET}')
    def warning(self, msg): 
        print(f'{self.YELLOW}[Orchestrator WARN] {self.RESET}{msg}')
    def error(self, msg): 
        print(f'{self.RED}[Orchestrator ERR] {self.RESET}{msg}')
    def state(self, **kwargs): 
        status = kwargs.get('status', '')
        if status == 'started':
            print(f'{self.GREEN}[Orchestrator] Sequence started: {kwargs.get("points", 0)} points{self.RESET}')
        elif status == 'completed':
            print(f'{self.GREEN}[Orchestrator] Sequence completed{self.RESET}')
        elif status == 'stopped':
            print(f'{self.YELLOW}[Orchestrator] Sequence stopped{self.RESET}')
        elif status == 'point_start':
            print(f'{self.BLUE}[Orchestrator] Point {kwargs.get("current", 0)}/{kwargs.get("total", 0)}: t={kwargs.get("time", 0)}s{self.RESET}')
        elif status == 'point_done':
            print(f'{self.GREEN}[Orchestrator] Point {kwargs.get("current", 0)} completed{self.RESET}')
    def sensor(self, **kwargs): 
        pass
    def can_tx(self, can_id, data): 
        pass
    def can_rx(self, can_id, data): 
        pass


@dataclass
class Point:
    """时间点数据 - 表示在 time 时刻应该到达的目标状态"""
    time: float
    car_speed: float
    car_direction: str
    car_steering: float
    yaw: float
    pitch: float
    roll: float
    height: float  # 单位: 毫米(mm)


class TrajectoryController:
    """轨迹跟踪控制器 - 确保准时准点到达"""
    
    def __init__(self, alpha=0.3, a_max=15.0):
        self.alpha = alpha
        self.a_max = a_max
        self.dt = 0.05
        self.reset()
    
    def reset(self, start_pos=0.0, target_pos=0.0, duration=1.0):
        """初始化轨迹"""
        self.start_pos = start_pos
        self.target_pos = target_pos
        self.duration = duration
        self.v_last = 0.0
        # 前馈速度 = 总位移 / 总时间
        self.v_ff = (target_pos - start_pos) / duration if duration > 0 else 0
    
    def update(self, elapsed: float, current_pos: float) -> float:
        """计算速度命令
        
        Args:
            elapsed: 已运行时间
            current_pos: 当前位置
            
        Returns:
            速度命令
        """
        remaining = self.duration - elapsed
        
        # 理想位置（按时间比例）
        progress = min(elapsed / self.duration, 1.0) if self.duration > 0 else 1.0
        ideal_pos = self.start_pos + (self.target_pos - self.start_pos) * progress
        
        # 位置误差
        pos_error = ideal_pos - current_pos
        
        # 反馈修正：根据剩余时间调整速度
        if remaining > 0.1:
            v_fb = pos_error / remaining
        else:
            v_fb = pos_error * 10  # 快到达时加大修正力度
        
        # 总速度 = 前馈 + 反馈
        v_target = self.v_ff + v_fb
        
        # 限制最大速度（前馈速度的3倍）
        v_max = abs(self.v_ff) * 3 if self.v_ff != 0 else 10.0
        v_target = max(-v_max, min(v_max, v_target))
        
        # EMA平滑
        v_filt = self.alpha * v_target + (1 - self.alpha) * self.v_last
        
        # 加速度限制
        dv_max = self.a_max * self.dt
        dv = v_filt - self.v_last
        dv = max(-dv_max, min(dv_max, dv))
        v_out = self.v_last + dv
        
        self.v_last = v_out
        return v_out


class Orchestrator:
    """极简编排器
    
    核心逻辑：
    - 每个 Point 的 time 表示"目标到达时间"
    - 编排器计算从上一个点到当前点的运动轨迹
    - 使用 TrajectoryController 确保准时准点到达
    
    使用方法:
        orch = Orchestrator("sequence.json", logger=log)
        orch.start()  # 检查硬件使能状态
        orch.run()    # 执行序列
        orch.stop()   # 停止并关闭
    """
    THRESHOLD_GIMBAL = 0.3      # °，云台到位阈值
    THRESHOLD_LIFT = 5000       # pulses = 5mm，升降到位阈值

    def __init__(self, sequence_file: str = None, logger: ModuleInterface = None):
        self.timeline: List[Point] = []
        self.gimbal_ctrls = {
            'yaw': TrajectoryController(alpha=0.25, a_max=10.0),
            'pitch': TrajectoryController(alpha=0.25, a_max=10.0),
            'roll': TrajectoryController(alpha=0.25, a_max=10.0)
        }
        self.lift_ctrl = TrajectoryController(alpha=0.8, a_max=2000.0)

        # 运行时状态
        self._running = False
        self._stopped = False
        self._sequence_file: Optional[str] = None

        # 日志接口 - 优先使用传入的logger，否则使用模块级logger，最后使用虚拟日志
        if logger:
            self.log = logger
        else:
            # 尝试获取模块级logger
            from . import get_orchestrator_logger
            module_logger = get_orchestrator_logger()
            self.log = module_logger if module_logger else _DummyLog()

        if sequence_file:
            self.load(sequence_file)

    def start(self):
        """检查硬件使能状态（必须在 run() 前调用）
        
        注意：此方法只检查状态，不主动使能或重置电机
        """
        if self.log:
            self.log.info("Checking hardware status...")

        # 检查各子系统使能状态
        gimbal_enabled = motors.is_enabled()
        lift_enabled = lift.is_enabled()

        if self.log:
            self.log.info(f"Gimbal enabled: {gimbal_enabled}, Lift enabled: {lift_enabled}")

        # 如果未使能，发出警告但不主动使能
        if not gimbal_enabled:
            if self.log:
                self.log.warning("Gimbal not enabled! Please enable before running sequence.")
        
        if not lift_enabled:
            if self.log:
                self.log.warning("Lift not enabled! Please enable before running sequence.")

        return gimbal_enabled and lift_enabled

    def stop(self):
        """紧急停止所有运动"""
        self._stopped = True
        self._running = False

        try:
            chassis.stop()
        except Exception:
            pass

        if self.log:
            self.log.info("Orchestrator stopped")

    def close(self):
        """关闭所有系统"""
        self.stop()
        # 不要关闭底层硬件连接，因为 HardwareManager 负责管理它们
        # 只停止运动
        try:
            chassis.stop()
        except Exception:
            pass
        try:
            motors.stop()
        except Exception:
            pass
        try:
            lift.stop()
        except Exception:
            pass
        if self.log:
            self.log.info("Orchestrator stopped (hardware remains active)")

    def is_enabled(self) -> Dict[str, bool]:
        """获取各子系统使能状态"""
        return {
            "gimbal": motors.is_enabled(),
            "lift": lift.is_enabled()
        }

    def _wait(self, wait_time: float):
        """等待指定时间

        Args:
            wait_time: 需要等待的时间
        """
        if wait_time <= 0:
            return

        # 分段等待，检查停止标志
        elapsed = 0.0
        while elapsed < wait_time and not self._stopped:
            sleep_interval = min(0.5, wait_time - elapsed)
            time.sleep(sleep_interval)
            elapsed += sleep_interval

    def load(self, path: str) -> 'Orchestrator':
        """加载序列文件

        Args:
            path: JSON 文件路径（相对或绝对路径）

        Returns:
            self, 支持链式调用

        Raises:
            FileNotFoundError: 文件不存在
            ValueError: 数据格式错误
        """
        import os
        from pathlib import Path

        # 尝试多种路径解析方式
        search_paths = []

        # 1. 原始路径（绝对路径）
        if os.path.isabs(path):
            search_paths.append(path)
        else:
            # 2. 相对于当前工作目录
            search_paths.append(os.path.abspath(path))

            # 3. 相对于 orchestrator 目录（项目根目录）
            # orchestrator/core.py -> orchestrator/ -> SimpleCar/
            orchestrator_dir = Path(__file__).resolve().parent.parent
            search_paths.append(str(orchestrator_dir / path))

            # 4. 相对于 web_backend 目录
            web_backend_dir = orchestrator_dir.parent / "web_backend"
            search_paths.append(str(web_backend_dir / path))

        # 尝试找到文件
        found_path = None
        for search_path in search_paths:
            if os.path.exists(search_path):
                found_path = search_path
                break

        if not found_path:
            raise FileNotFoundError(f"Sequence file not found: {path} (searched: {search_paths})")

        self._sequence_file = found_path

        with open(found_path, encoding='utf-8') as f:
            data = json.load(f)

        if 'timeline' not in data:
            raise ValueError("Missing 'timeline' key in sequence file")

        self.timeline = []

        for i, p in enumerate(data['timeline']):
            # 验证必要字段
            if 'time' not in p:
                raise ValueError(f"Missing 'time' at index {i}")
            if 'car' not in p or 'gimbal' not in p:
                raise ValueError(f"Missing 'car' or 'gimbal' at index {i}")

            self.timeline.append(Point(
                time=float(p['time']),
                car_speed=float(p['car'].get('speed', 0)),
                car_direction=p['car'].get('direction', 'forward'),
                car_steering=float(p['car'].get('steering', 0)),
                yaw=float(p['gimbal'].get('yaw', 0)),
                pitch=float(p['gimbal'].get('pitch', 0)),
                roll=float(p['gimbal'].get('roll', 0)),
                # height 单位从分米改为毫米
                height=float(p['gimbal'].get('height', 0))
            ))

        if self.log:
            self.log.info(f"Loaded {len(self.timeline)} points from {path}")

        return self

    def run(self) -> Dict[str, Any]:
        """执行序列
        
        核心逻辑：
        1. 首先运动到第一个点 (time=0) 的状态作为初始位置
        2. 到达后，正式开始按照时间线执行
        3. 对于每个后续 Point，在 duration = (point.time - prev_time) 时间内完成运动
        4. 确保在 point.time 时刻准确到达目标位置

        Returns:
            dict: 执行结果 {"status": "completed"/"stopped"/"error", "message": str}
        """
        if not self.timeline:
            msg = "No sequence loaded"
            if self.log:
                self.log.warning(msg)
            return {"status": "error", "message": msg}

        if self._running:
            msg = "Sequence already running"
            if self.log:
                self.log.warning(msg)
            return {"status": "error", "message": msg}

        self._running = True
        self._stopped = False

        if self.log:
            self.log.info(f"Starting sequence: {len(self.timeline)} points")

        try:
            # ========== 阶段1：运动到初始位置 (time=0) ==========
            first_point = self.timeline[0]
            if self.log:
                self.log.info("Moving to initial position (t=0)...")

            # 获取当前实际位置
            current_gimbal = motors.get_all_pos()
            current_lift = lift.get_position()

            # 并行运动到初始位置
            with ThreadPoolExecutor(3) as executor:
                futures = {
                    executor.submit(self._move_car, first_point, 2.0): "car",  # 车辆2秒到位
                    executor.submit(self._move_gimbal_to_target, first_point, current_gimbal, 10.0): "gimbal",
                    executor.submit(self._move_lift_to_target, first_point, current_lift, 10.0): "lift",
                }
                
                # 等待所有任务完成，并检查是否真的到位
                for future in futures:
                    name = futures[future]
                    try:
                        result = future.result()  # 获取返回值
                        if result is False:  # 超时未到位
                            if self.log:
                                self.log.error(f"{name} failed to reach initial position within timeout")
                            self._running = False
                            return {"status": "error", "message": f"{name} initial positioning timeout"}
                    except Exception as e:
                        if self.log:
                            self.log.error(f"{name} error during initial positioning: {e}")
                        self._running = False
                        return {"status": "error", "message": str(e)}

            if self._stopped:
                if self.log:
                    self.log.info("Sequence stopped during initial positioning")
                self._running = False
                return {"status": "stopped", "message": "Sequence stopped"}

            # 再次确认所有系统都到位了
            final_gimbal = motors.get_all_pos()
            final_lift = lift.get_position()
            target_gimbal = {'yaw': first_point.yaw, 'pitch': first_point.pitch, 'roll': first_point.roll}
            target_lift = mm_to_pulse(first_point.height)
            
            gimbal_error = {axis: abs(final_gimbal[axis] - target_gimbal[axis]) for axis in target_gimbal}
            lift_error = abs(final_lift - target_lift)
            
            if self.log:
                self.log.info(f"Initial position check - Gimbal: {final_gimbal}, error: {gimbal_error}")
                self.log.info(f"Initial position check - Lift: {final_lift/1e4:.2f}mm, error: {lift_error/1e4:.2f}mm")
            
            # 如果误差太大，等待一段时间
            max_wait = 10.0
            wait_start = time.time()
            while (any(e > self.THRESHOLD_GIMBAL * 5 for e in gimbal_error.values()) or 
                   lift_error > self.THRESHOLD_LIFT * 5):
                if time.time() - wait_start > max_wait:
                    if self.log:
                        self.log.warning("Initial position not fully reached, proceeding anyway")
                    break
                time.sleep(0.1)
                final_gimbal = motors.get_all_pos()
                final_lift = lift.get_position()
                gimbal_error = {axis: abs(final_gimbal[axis] - target_gimbal[axis]) for axis in target_gimbal}
                lift_error = abs(final_lift - target_lift)

            if self.log:
                self.log.info("Initial position reached. Starting timeline execution...")

            # ========== 阶段2：按时间线执行 ==========
            start_time = time.time()
            
            # 使用目标位置作为下一段的起点（避免传感器噪声/模拟误差）
            prev_gimbal_pos = {'yaw': first_point.yaw, 'pitch': first_point.pitch, 'roll': first_point.roll}
            prev_lift_pos = mm_to_pulse(first_point.height)
            
            for i, point in enumerate(self.timeline):
                # 检查停止标志
                if self._stopped:
                    if self.log:
                        self.log.info("Sequence stopped by user")
                    break

                # 计算本段运动的时间参数
                if i == 0:
                    # 第一个点已经在初始位置，跳过运动
                    if self.log:
                        self.log.info(f"Point 1/{len(self.timeline)}: t=0s (initial position)")
                    continue
                
                prev_point = self.timeline[i - 1]
                prev_time = prev_point.time
                target_time = point.time
                duration = target_time - prev_time
                
                # 计算已经流逝的时间和剩余等待时间
                # 需要在 target_time 时刻完成运动，所以提前 duration 秒开始
                elapsed = time.time() - start_time
                wait_time = target_time - elapsed - duration
                
                if wait_time > 0:
                    if self.log:
                        self.log.info(f"Wait {wait_time:.1f}s before moving to t={point.time}s")
                    self._wait(wait_time)

                # 检查停止标志（等待后）
                if self._stopped:
                    break

                if self.log:
                    self.log.info(f"Point {i+1}/{len(self.timeline)}: t={point.time}s, duration={duration:.1f}s")

                # 使用上一段的目标位置作为本段起点（而不是查询当前位置）
                # 这样可以避免传感器噪声和模拟模式的误差累积

                # 并行执行三个子系统的运动
                with ThreadPoolExecutor(3) as executor:
                    futures = [
                        executor.submit(self._move_car, point, duration),
                        executor.submit(self._move_gimbal, point, duration, prev_gimbal_pos),
                        executor.submit(self._move_lift, point, duration, prev_lift_pos),
                    ]
                    wait(futures)

                # 更新上一位置为当前目标位置（用于下一段运动）
                prev_gimbal_pos = {'yaw': point.yaw, 'pitch': point.pitch, 'roll': point.roll}
                prev_lift_pos = mm_to_pulse(point.height)

                if self.log:
                    self.log.info(f"Completed point {i+1} at t={point.time}s")

        except Exception as e:
            if self.log:
                self.log.error(f"Sequence error: {e}")
            self._running = False
            return {"status": "error", "message": str(e)}

        finally:
            # 确保车辆停止
            try:
                chassis.stop()
            except Exception:
                pass

            self._running = False

        status = "stopped" if self._stopped else "completed"
        if self.log:
            self.log.info(f"Sequence {status}")

        return {"status": status, "message": f"Sequence {status}"}

    def _move_car(self, point: Point, duration: float):
        """车辆控制 - 在 duration 时间内保持指定速度"""
        speed = point.car_speed if point.car_direction == 'forward' else -point.car_speed
        start = time.time()
        
        if self.log:
            self.log.info(f"[Car] Start: speed={speed:.2f}m/s, steering={point.car_steering}°, duration={duration:.1f}s")
        
        while time.time() - start < duration:
            if self._stopped:
                break
            chassis.move(Gear.D, speed, point.car_steering)
            time.sleep(0.05)
        
        chassis.stop()
        if self.log:
            self.log.info("[Car] Done")

    def _move_gimbal(self, point: Point, duration: float, start_pos: Dict[str, float]):
        """云台控制 - 在 duration 时间内从 start_pos 运动到目标位置
        
        Args:
            point: 目标点
            duration: 运动持续时间
            start_pos: 起始位置 {'yaw': x, 'pitch': y, 'roll': z}
        """
        targets = {'yaw': point.yaw, 'pitch': point.pitch, 'roll': point.roll}
        start = time.time()
        
        if self.log:
            self.log.info(f"[Gimbal] Start: {start_pos} -> {targets}, duration={duration:.1f}s")
        
        # 初始化轨迹控制器
        for axis in targets:
            self.gimbal_ctrls[axis].reset(
                start_pos=start_pos[axis],
                target_pos=targets[axis],
                duration=duration
            )
        
        # 轨迹跟踪循环
        while True:
            if self._stopped:
                break
                
            elapsed = time.time() - start
            currents = motors.get_all_pos()
            
            # 检查是否到位或超时
            errors = {axis: targets[axis] - currents[axis] for axis in targets}
            done = all(abs(errors[axis]) < self.THRESHOLD_GIMBAL for axis in targets)
            if done or elapsed >= duration:
                break
            
            # 计算并发送速度命令
            for axis in targets:
                v_cmd = self.gimbal_ctrls[axis].update(elapsed, currents[axis])
                motors.set_pos(axis, targets[axis], velocity=abs(v_cmd))
            
            time.sleep(0.05)
        
        finals = motors.get_all_pos()
        if self.log:
            self.log.info(f"[Gimbal] Done: {finals}")

    def _move_lift(self, point: Point, duration: float, start_pos: float):
        """升降控制 - 在 duration 时间内从 start_pos 运动到目标位置
        
        使用基于时间的速度规划，不依赖位置反馈（避免模拟模式下的位置误差）
        
        Args:
            point: 目标点
            duration: 运动持续时间
            start_pos: 起始位置（脉冲）
        """
        # height 单位: 毫米(mm) -> 脉冲
        target = mm_to_pulse(point.height)
        start = time.time()
        
        # 计算总位移和平均速度
        total_distance = target - start_pos
        
        if self.log:
            self.log.info(f"[Lift] Start: {start_pos/1e4:.1f}mm -> {point.height:.1f}mm, duration={duration:.1f}s, dist={total_distance/1e4:.1f}mm")

        # 如果已经在目标位置，直接返回
        if abs(total_distance) < self.THRESHOLD_LIFT:
            if self.log:
                self.log.info(f"[Lift] Already at target")
            return

        # 计算需要的平均速度 (脉冲/秒)
        avg_speed = abs(total_distance) / duration if duration > 0 else 100
        # 转换为速度参数 (1-1200)
        # 实际速度 = speed_param * 100 pps
        # 所以 speed_param = avg_speed / 100
        speed_param = min(1200, max(1, int(avg_speed / 100)))
        
        if self.log:
            self.log.info(f"[Lift] Using speed_param={speed_param} (avg_speed={avg_speed:.0f} pps)")

        # 发送运动命令
        lift.move_to(target, speed=speed_param)
        
        # 等待运动完成或超时
        while True:
            if self._stopped:
                break

            elapsed = time.time() - start
            
            # 检查是否超时
            if elapsed >= duration:
                break
            
            # 可选：检查是否到位（用于提前结束）
            current = lift.get_position()
            error = target - current
            if abs(error) < self.THRESHOLD_LIFT:
                break
            
            time.sleep(0.05)

        final = lift.get_position()
        error = target - final
        if self.log:
            self.log.info(f"[Lift] Done: pos={final/1e6:.3f}m, error={error/1e4:.2f}mm")

    def _move_gimbal_to_target(self, point: Point, start_pos: Dict[str, float], timeout: float = 5.0) -> bool:
        """云台运动到目标位置（用于初始定位）
        
        Args:
            point: 目标点
            start_pos: 起始位置
            timeout: 超时时间
            
        Returns:
            True: 成功到位
            False: 超时未到位
        """
        targets = {'yaw': point.yaw, 'pitch': point.pitch, 'roll': point.roll}
        start = time.time()
        
        if self.log:
            self.log.info(f"[Gimbal] Initial move: {start_pos} -> {targets}")
        
        # 使用固定速度运动到目标
        while True:
            if self._stopped:
                return False
                
            elapsed = time.time() - start
            currents = motors.get_all_pos()
            
            # 检查是否到位
            errors = {axis: targets[axis] - currents[axis] for axis in targets}
            done = all(abs(errors[axis]) < self.THRESHOLD_GIMBAL for axis in targets)
            if done:
                if self.log:
                    finals = motors.get_all_pos()
                    self.log.info(f"[Gimbal] Initial position reached: {finals}")
                return True
            
            # 检查超时
            if elapsed >= timeout:
                finals = motors.get_all_pos()
                self.log.warning(f"[Gimbal] Initial position timeout! Current: {finals}, Target: {targets}")
                return False
            
            # 使用最大速度进行初始定位
            for axis in targets:
                motors.set_pos(axis, targets[axis], velocity=20.0)  # 20度/秒
            
            time.sleep(0.05)

    def _move_lift_to_target(self, point: Point, start_pos: float, timeout: float = 5.0) -> bool:
        """升降运动到目标位置（用于初始定位）
        
        Args:
            point: 目标点
            start_pos: 起始位置（脉冲）
            timeout: 超时时间
            
        Returns:
            True: 成功到位
            False: 超时未到位
        """
        target = mm_to_pulse(point.height)
        start = time.time()

        if self.log:
            self.log.info(f"[Lift] Initial move: {start_pos/1e4:.1f}mm -> {point.height:.1f}mm")

        # 使用固定速度运动到目标
        while True:
            if self._stopped:
                return False

            elapsed = time.time() - start
            current = lift.get_position()
            error = target - current

            # 检查是否到位
            if abs(error) < self.THRESHOLD_LIFT:
                if self.log:
                    final = lift.get_position()
                    self.log.info(f"[Lift] Initial position reached: {final/1e6:.3f}m")
                return True

            # 检查超时
            if elapsed >= timeout:
                final = lift.get_position()
                self.log.warning(f"[Lift] Initial position timeout! Current: {final/1e6:.3f}m, Target: {point.height/1e3:.3f}m")
                return False

            # 使用最大速度
            lift.move_to(target, speed=1200)  # 最大速度1200
            time.sleep(0.05)

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()


# 导出主要类
__all__ = ['Orchestrator', 'Point', 'TrajectoryController']
