#!/usr/bin/env python3
"""
开环编排器核心 - 速度预设 + time0先到位的逻辑

时间线逻辑：
- 每个 Point 的 time 字段表示"到达该状态的目标时间"
- 编排器计算速度 = 距离 / 时间，然后发送命令
- 保留 time0 先到位的逻辑（初始定位阶段）
"""

import json
import time
import threading
from concurrent.futures import ThreadPoolExecutor, wait
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Dict, Any, List

from chassis import chassis, Gear
from damiao import motors
from lift import lift, mm_to_pulse
from log import ModuleInterface
from web_backend.app.services.sequence_validation import (
    normalize_sequence_filename,
    validate_and_normalize_sequence_data,
)


class _DummyLog:
    """虚拟日志 - 无日志时使用彩色print"""

    # ANSI 颜色代码
    CYAN = "\033[96m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    MAGENTA = "\033[95m"
    BLUE = "\033[94m"
    DIM = "\033[2m"
    RESET = "\033[0m"

    def info(self, msg):
        print(f"{self.CYAN}[Orchestrator] {self.RESET}{msg}")

    def debug(self, msg):
        print(f"{self.DIM}[Orchestrator] {msg}{self.RESET}")

    def warning(self, msg):
        print(f"{self.YELLOW}[Orchestrator WARN] {self.RESET}{msg}")

    def error(self, msg):
        print(f"{self.RED}[Orchestrator ERR] {self.RESET}{msg}")

    def state(self, **kwargs):
        status = kwargs.get("status", "")
        if status == "started":
            print(
                f"{self.GREEN}[Orchestrator] Sequence started: {kwargs.get('points', 0)} points{self.RESET}"
            )
        elif status == "completed":
            print(f"{self.GREEN}[Orchestrator] Sequence completed{self.RESET}")
        elif status == "stopped":
            print(
                f"{self.YELLOW}[Orchestrator] Sequence stopped{self.RESET}"
            )
        elif status == "point_start":
            print(
                f"{self.BLUE}[Orchestrator] Point "
                f"{kwargs.get('current', 0)}/{kwargs.get('total', 0)}: "
                f"t={kwargs.get('time', 0)}s{self.RESET}"
            )
        elif status == "point_done":
            print(
                f"{self.GREEN}[Orchestrator] Point {kwargs.get('current', 0)} completed{self.RESET}"
            )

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


class Orchestrator:
    """开环编排器

    核心逻辑（开环控制）：
    - 每个 Point 的 time 表示"目标到达时间"
    - 计算速度 = 距离 / 时间
    - 云台：直接设置目标位置和速度（deg/s 转 rad/s）
    - 升降：计算 speed_param，使用绝对位置模式
    - 保留 time0 先到位的逻辑

    使用方法:
        orch = Orchestrator("sequence.json", logger=log)
        orch.start()  # 检查硬件使能状态
        orch.run()    # 执行序列
        orch.stop()   # 停止并关闭
    """

    # 到位阈值
    THRESHOLD_GIMBAL = 0.3  # °，云台到位阈值
    THRESHOLD_LIFT = 5000  # pulses = 0.5mm，升降到位阈值

    # 速度限制
    MAX_GIMBAL_VELOCITY_DEG = 30.0  # 云台最大速度 30 deg/s
    MAX_LIFT_SPEED_PARAM = 1200  # 升降最大速度参数
    MIN_LIFT_SPEED_PARAM = 1  # 升降最小速度参数
    _PROJECT_ROOT = Path(__file__).resolve().parent.parent

    def __init__(self, sequence_file: str = None, logger: ModuleInterface = None):
        self.timeline: List[Point] = []

        # 运行时状态
        self._running = False
        self._stopped = threading.Event()
        self._sequence_file: Optional[str] = None

        # 日志接口
        if logger:
            self.log = logger
        else:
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
            self.log.info(
                f"Gimbal enabled: {gimbal_enabled}, Lift enabled: {lift_enabled}"
            )

        # 如果未使能，发出警告但不主动使能
        if not gimbal_enabled:
            if self.log:
                self.log.warning(
                    "Gimbal not enabled! Please enable before running sequence."
                )

        if not lift_enabled:
            if self.log:
                self.log.warning(
                    "Lift not enabled! Please enable before running sequence."
                )

        return gimbal_enabled and lift_enabled

    def stop(self):
        """紧急停止所有运动"""
        self._stopped.set()
        self._running = False
        self._stop_all_motion()

        if self.log:
            self.log.info("Orchestrator stopped")

    def _stop_all_motion(self):
        """停止所有受编排器控制的运动子系统。"""
        stop_actions = (
            ("chassis", chassis.stop),
            ("motors", motors.stop),
            ("lift", lift.stop),
        )
        for name, action in stop_actions:
            try:
                action()
            except Exception as e:
                if self.log:
                    self.log.warning(f"Failed to stop {name}: {e}")

    def close(self):
        """关闭所有系统"""
        self.stop()
        if self.log:
            self.log.info("Orchestrator closed (hardware remains active)")

    def _wait(self, wait_time: float):
        """等待指定时间"""
        if wait_time <= 0:
            return

        elapsed = 0.0
        while elapsed < wait_time and not self._stopped.is_set():
            sleep_interval = min(0.5, wait_time - elapsed)
            time.sleep(sleep_interval)
            elapsed += sleep_interval

    def load(self, path: str) -> "Orchestrator":
        """加载序列文件"""
        found_path = self._resolve_sequence_path(path)
        self._sequence_file = str(found_path)

        with open(found_path, encoding="utf-8") as f:
            data = json.load(f)

        normalized_timeline = validate_and_normalize_sequence_data(data)
        self.timeline = []
        for p in normalized_timeline:
            self.timeline.append(
                Point(
                    time=p["time"],
                    car_speed=p["car"]["speed"],
                    car_direction=p["car"]["direction"],
                    car_steering=p["car"]["steering"],
                    yaw=p["gimbal"]["yaw"],
                    pitch=p["gimbal"]["pitch"],
                    roll=p["gimbal"]["roll"],
                    height=p["height"],
                )
            )

        if self.log:
            self.log.info(f"Loaded {len(self.timeline)} points from {path}")

        return self

    def _resolve_sequence_path(self, path: str) -> Path:
        """Resolve a sequence file path while keeping access inside the project root."""
        project_root = self._PROJECT_ROOT
        raw_path = Path(path)
        candidate_paths: list[Path] = []

        if raw_path.is_absolute():
            candidate_paths.append(raw_path)
        else:
            try:
                normalized = normalize_sequence_filename(path)
                candidate_paths.append(project_root / normalized)
            except ValueError:
                pass

            candidate_paths.append(project_root / raw_path)
            candidate_paths.append(Path.cwd() / raw_path)

        search_paths: list[str] = []
        for candidate in candidate_paths:
            try:
                resolved = candidate.resolve(strict=False)
                search_paths.append(str(resolved))
                resolved.relative_to(project_root)
            except ValueError as exc:
                raise ValueError(
                    f"Sequence path must stay within project root: {path}"
                ) from exc

            if resolved.exists() and resolved.is_file():
                return resolved

        raise FileNotFoundError(
            f"Sequence file not found: {path} (searched: {search_paths})"
        )

    def run(self) -> Dict[str, Any]:
        """执行序列（开环控制）

        核心逻辑：
        1. 首先运动到第一个点 (time=0) 的状态作为初始位置
        2. 到达后，正式开始按照时间线执行
        3. 对于每个后续 Point，计算速度 = 距离 / duration
        4. 发送命令后立即返回，不等待到位
        5. 在 target_time 检查是否到位（仅用于日志记录）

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
        self._stopped.clear()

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
                    executor.submit(self._move_car_to_target, first_point, 2.0): "car",
                    executor.submit(
                        self._move_gimbal_to_target, first_point, current_gimbal, 10.0
                    ): "gimbal",
                    executor.submit(
                        self._move_lift_to_target, first_point, current_lift, 10.0
                    ): "lift",
                }

                for future in futures:
                    name = futures[future]
                    try:
                        result = future.result()
                        if result is False:
                            if self.log:
                                self.log.error(
                                    f"{name} failed to reach initial position within timeout"
                                )
                            self._running = False
                            return {
                                "status": "error",
                                "message": f"{name} initial positioning timeout",
                            }
                    except Exception as e:
                        if self.log:
                            self.log.error(
                                f"{name} error during initial positioning: {e}"
                            )
                        self._running = False
                        return {"status": "error", "message": str(e)}

            if self._stopped.is_set():
                if self.log:
                    self.log.info("Sequence stopped during initial positioning")
                self._running = False
                return {"status": "stopped", "message": "Sequence stopped"}

            if self.log:
                self.log.info(
                    "Initial position reached. Starting timeline execution..."
                )

            # ========== 阶段2：按时间线执行（开环控制）==========
            start_time = time.time()

            # 记录上一位置（用于计算距离）
            prev_gimbal_pos = {
                "yaw": first_point.yaw,
                "pitch": first_point.pitch,
                "roll": first_point.roll,
            }
            prev_lift_pos = mm_to_pulse(first_point.height)

            for i, point in enumerate(self.timeline):
                if self._stopped.is_set():
                    if self.log:
                        self.log.info("Sequence stopped by user")
                    break

                if i == 0:
                    # 第一个点已经在初始位置，跳过
                    if self.log:
                        self.log.info(
                            f"Point 1/{len(self.timeline)}: t=0s (initial position)"
                        )
                    continue

                prev_point = self.timeline[i - 1]
                prev_time = prev_point.time
                target_time = point.time
                duration = target_time - prev_time

                # 计算等待时间（确保在正确的时间点开始运动）
                elapsed = time.time() - start_time
                expected_start_time = target_time - duration
                wait_time = expected_start_time - elapsed

                if wait_time > 0:
                    if self.log:
                        self.log.info(
                            f"Wait {wait_time:.1f}s before moving to t={point.time}s"
                        )
                    self._wait(wait_time)

                if self._stopped.is_set():
                    break

                if self.log:
                    self.log.info(
                        f"Point {i + 1}/{len(self.timeline)}: t={point.time}s, duration={duration:.1f}s"
                    )

                # ========== 开环控制：计算速度并发送命令 ==========

                # 1. 计算云台各轴的速度 (deg/s)
                gimbal_speeds = self._calc_gimbal_speeds(
                    prev_gimbal_pos, point, duration
                )

                # 2. 计算升降速度参数
                lift_speed_param = self._calc_lift_speed(prev_lift_pos, point, duration)

                # 3. 并行发送命令
                # 注意：_send_car_command 会在 duration 期间持续发送命令
                # 云台和升降是位置控制，只需发送一次命令
                # 车辆使用 prev_point 的速度（在当前时间段内保持该速度）
                with ThreadPoolExecutor(3) as executor:
                    # 车辆控制在单独的线程中持续发送命令（使用前一个点的速度）
                    car_future = executor.submit(
                        self._send_car_command, prev_point, duration
                    )
                    # 云台和升降只需发送一次命令（运动到当前点的目标位置）
                    gimbal_future = executor.submit(
                        self._send_gimbal_command, point, gimbal_speeds
                    )
                    lift_future = executor.submit(
                        self._send_lift_command, point, lift_speed_param
                    )
                    # 等待所有任务完成（超时保护，防止 CAN 线程永久挂起）
                    done, not_done = wait(
                        [car_future, gimbal_future, lift_future],
                        timeout=max(duration * 2, 10.0),
                    )
                    if not_done:
                        if self.log:
                            self.log.warning(
                                f"Timeout waiting for futures at t={point.time}s"
                            )
                        for f in not_done:
                            f.cancel()

                # 5. 更新上一位置
                prev_gimbal_pos = {
                    "yaw": point.yaw,
                    "pitch": point.pitch,
                    "roll": point.roll,
                }
                prev_lift_pos = mm_to_pulse(point.height)

                if self.log:
                    self.log.info(f"Completed point {i + 1} at t={point.time}s")

        except Exception as e:
            if self.log:
                self.log.error(f"Sequence error: {e}")
            self._running = False
            return {"status": "error", "message": str(e)}

        finally:
            # 确保车辆停止
            try:
                chassis.stop()
            except Exception as e:
                if self.log:
                    self.log.warning(f"Failed to stop chassis in finally block: {e}")
            self._running = False

        status = "stopped" if self._stopped.is_set() else "completed"
        if self.log:
            self.log.info(f"Sequence {status}")

        return {"status": status, "message": f"Sequence {status}"}

    # ========== 速度计算（开环控制核心）==========

    def _calc_gimbal_speeds(
        self, start_pos: Dict[str, float], point: Point, duration: float
    ) -> Dict[str, float]:
        """计算云台各轴的速度 (deg/s)

        Args:
            start_pos: 起始位置 {'yaw': x, 'pitch': y, 'roll': z} (度)
            point: 目标点
            duration: 运动时间 (秒)

        Returns:
            各轴速度 (deg/s)
        """
        targets = {"yaw": point.yaw, "pitch": point.pitch, "roll": point.roll}
        speeds = {}

        for axis in targets:
            distance = targets[axis] - start_pos[axis]
            if duration > 0:
                speed = abs(distance) / duration
            else:
                speed = self.MAX_GIMBAL_VELOCITY_DEG

            # 限制最大速度
            speed = min(speed, self.MAX_GIMBAL_VELOCITY_DEG)
            speeds[axis] = speed

        return speeds

    def _calc_lift_speed(self, start_pos: float, point: Point, duration: float) -> int:
        """计算升降速度参数

        Args:
            start_pos: 起始位置 (脉冲)
            point: 目标点
            duration: 运动时间 (秒)

        Returns:
            速度参数 (1-1200)
        """
        target = mm_to_pulse(point.height)
        distance = abs(target - start_pos)

        if duration > 0:
            # 计算需要的实际速度 (脉冲/秒)
            # speed_param * 100 = 实际速度 (pps)
            # 所以 speed_param = 距离 / (时间 * 100)
            speed_param = int(distance / (duration * 100))
        else:
            speed_param = 1000

        # 限制范围
        speed_param = max(
            self.MIN_LIFT_SPEED_PARAM, min(self.MAX_LIFT_SPEED_PARAM, speed_param)
        )

        return speed_param

    # ========== 命令发送（开环控制）==========

    def _send_car_command(self, point: Point, duration: float):
        """发送车辆命令（开环）

        Args:
            point: 目标点（使用此点的速度在 duration 期间运动）
            duration: 持续时间（秒），在此期间以 0.01s 间隔持续发送 CAN 命令
        """
        speed = (
            point.car_speed if point.car_direction == "forward" else -point.car_speed
        )

        if self.log:
            self.log.info(
                f"[Car] Command: speed={speed:.2f}m/s, steering={point.car_steering}°, duration={duration:.2f}s"
            )

        # 在 duration 期间持续发送 CAN 命令（每 0.01s 一次）
        start = time.time()
        while time.time() - start < duration:
            if self._stopped.is_set():
                break
            gear = Gear.D if point.car_direction == "forward" else Gear.R
            chassis.move(gear, abs(speed), point.car_steering)
            time.sleep(0.01)

        if self.log:
            self.log.info(f"[Car] Command completed: speed={speed:.2f}m/s for {duration:.2f}s")

    def _send_gimbal_command(self, point: Point, speeds: Dict[str, float]):
        """发送云台命令（开环）

        Args:
            point: 目标点
            speeds: 各轴速度 (deg/s)
        """
        targets = {"yaw": point.yaw, "pitch": point.pitch, "roll": point.roll}

        if self.log:
            self.log.info(f"[Gimbal] Command: targets={targets}, speeds={speeds}")

        # 发送命令（速度单位是 deg/s，set_pos 内部会转换为 rad/s）
        for axis in targets:
            motors.set_pos(axis, targets[axis], velocity=speeds[axis])

    def _send_lift_command(self, point: Point, speed_param: int):
        """发送升降命令（开环）

        Args:
            point: 目标点
            speed_param: 速度参数 (1-1200)
        """
        target = mm_to_pulse(point.height)

        if self.log:
            self.log.info(
                f"[Lift] Command: target={point.height:.1f}mm ({target} pulses), speed_param={speed_param}"
            )

        lift.move_to(target, speed=speed_param)

    # ========== 初始定位（闭环，保留 time0 先到位的逻辑）==========

    def _move_car_to_target(self, point: Point, timeout: float = 2.0) -> bool:
        """车辆初始定位（仅设置初始状态，不实际运动）

        车辆在初始定位阶段保持静止，实际运动在正式执行阶段进行。
        这样可以确保底盘、云台、升降在正式执行时同步开始运动。
        """
        if self.log:
            self.log.info(
                f"[Car] Initial position: speed={point.car_speed:.2f}m/s (will start at t=0)"
            )

        # 初始定位阶段保持静止，不发送运动命令
        # 实际运动在正式执行阶段 _send_car_command 中进行
        chassis.stop()

        if self.log:
            self.log.info("[Car] Initial position ready (stopped, waiting for t=0)")
        return True

    def _move_gimbal_to_target(
        self, point: Point, start_pos: Dict[str, float], timeout: float = 5.0
    ) -> bool:
        """云台运动到目标位置（初始定位，闭环）"""
        targets = {"yaw": point.yaw, "pitch": point.pitch, "roll": point.roll}
        start = time.time()

        if self.log:
            self.log.info(f"[Gimbal] Initial move: {start_pos} -> {targets}")

        while True:
            if self._stopped.is_set():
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
                self.log.warning(
                    f"[Gimbal] Initial position timeout! Current: {finals}, Target: {targets}"
                )
                return False

            # 使用固定速度进行初始定位（20 deg/s，set_pos 内部会转换）
            for axis in targets:
                motors.set_pos(axis, targets[axis], velocity=20.0)

            time.sleep(0.05)

    def _move_lift_to_target(
        self, point: Point, start_pos: float, timeout: float = 5.0
    ) -> bool:
        """升降运动到目标位置（初始定位，闭环）"""
        target = mm_to_pulse(point.height)
        start = time.time()

        if self.log:
            self.log.info(
                f"[Lift] Initial move: {start_pos / 1e4:.1f}mm -> {point.height:.1f}mm"
            )

        while True:
            if self._stopped.is_set():
                return False

            elapsed = time.time() - start
            current = lift.get_position()
            error = target - current

            # 检查是否到位
            if abs(error) < self.THRESHOLD_LIFT:
                if self.log:
                    final = lift.get_position()
                    self.log.info(
                        f"[Lift] Initial position reached: {final / 1e6:.3f}m"
                    )
                return True

            # 检查超时
            if elapsed >= timeout:
                final = lift.get_position()
                self.log.warning(
                    f"[Lift] Initial position timeout! Current: {final / 1e6:.3f}m, Target: {point.height / 1e3:.3f}m"
                )
                return False

            # 使用最大速度
            lift.move_to(target, speed=1000)
            time.sleep(0.05)

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()


# 导出主要类
__all__ = ["Orchestrator", "Point"]
