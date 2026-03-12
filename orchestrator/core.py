#!/usr/bin/env python3
"""
极简编排器核心 - 轨迹跟踪 + EMA平滑
"""
import json
import time
import math
from concurrent.futures import ThreadPoolExecutor, wait
from dataclasses import dataclass

from chassis import chassis, Gear, set_chassis_logger
from damiao import motors, set_damiao_logger
from lift import lift, ControlMode, m_to_pulse, set_lift_logger
from log import Logger, ModuleInterface


@dataclass
class Point:
    """时间点数据"""
    time: float
    car_speed: float
    car_direction: str
    car_steering: float
    yaw: float
    pitch: float
    roll: float
    height: float


class TrajectoryController:
    """轨迹跟踪控制器 - 前馈+反馈确保准时准点"""
    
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
        self.v_ff = (target_pos - start_pos) / duration if duration > 0 else 0
    
    def update(self, elapsed: float, current_pos: float) -> float:
        """计算速度命令"""
        remaining = self.duration - elapsed
        
        # 理想位置
        progress = min(elapsed / self.duration, 1.0)
        ideal_pos = self.start_pos + (self.target_pos - self.start_pos) * progress
        
        # 位置误差
        pos_error = ideal_pos - current_pos
        
        # 反馈修正
        if remaining > 0.1:
            v_fb = pos_error / remaining
        else:
            v_fb = pos_error * 10
        
        # 总速度 = 前馈 + 反馈
        v_target = self.v_ff + v_fb
        
        # 限制最大速度
        v_max = abs(self.v_ff) * 3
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
    """极简编排器"""
    
    THRESHOLD_GIMBAL = 0.3      # °
    THRESHOLD_LIFT = 5000       # pulses = 5mm
    PRINT_INTERVAL = 0.5
    
    def __init__(self, sequence_file: str = None, logger: ModuleInterface = None):
        self.timeline = []
        self.gimbal_ctrls = {
            'yaw': TrajectoryController(alpha=0.25, a_max=10.0),
            'pitch': TrajectoryController(alpha=0.25, a_max=10.0),
            'roll': TrajectoryController(alpha=0.25, a_max=10.0)
        }
        self.lift_ctrl = TrajectoryController(alpha=0.8, a_max=2000.0)
        
        # 日志接口
        self.log = logger
        
        if sequence_file:
            self.load(sequence_file)
    
    def __init__(self, sequence_file: str = None):
        self.timeline = []
        self.gimbal_ctrls = {
            'yaw': TrajectoryController(alpha=0.25, a_max=10.0),
            'pitch': TrajectoryController(alpha=0.25, a_max=10.0),
            'roll': TrajectoryController(alpha=0.25, a_max=10.0)
        }
        self.lift_ctrl = TrajectoryController(alpha=0.8, a_max=2000.0)
        
        if sequence_file:
            self.load(sequence_file)
    
    def load(self, path: str):
        """加载序列文件"""
        with open(path) as f:
            data = json.load(f)
        
        self.timeline = []
        for p in data['timeline']:
            self.timeline.append(Point(
                time=p['time'],
                car_speed=p['car']['speed'],
                car_direction=p['car']['direction'],
                car_steering=p['car']['steering'],
                yaw=p['gimbal']['yaw'],
                pitch=p['gimbal']['pitch'],
                roll=p['gimbal']['roll'],
                height=p['gimbal']['height'] / 10
            ))
        return self
    
    def run(self):
        """执行序列"""
        if not self.timeline:
            print("No sequence loaded")
            return
        
        if self.log:
            self.log.info(f"Loaded {len(self.timeline)} points")
        lift.set_mode(ControlMode.ABSOLUTE)
        
        start_time = time.time()
        
        for i, point in enumerate(self.timeline):
            # 等待到达时间点
            elapsed = time.time() - start_time
            wait_time = point.time - elapsed
            if wait_time > 0:
                if self.log:
                    self.log.info(f"Wait {wait_time:.1f}s for t={point.time}s")
                time.sleep(wait_time)
            
            # 计算持续时间
            next_point = self.timeline[i + 1] if i + 1 < len(self.timeline) else None
            duration = (next_point.time - point.time) if next_point else 5.0
            
            if self.log:
                self.log.info(f"Point t={point.time}s, duration={duration:.1f}s")
            
            # 重置控制器
            for ctrl in self.gimbal_ctrls.values():
                ctrl.reset()
            self.lift_ctrl.reset()
            
            # 并行执行
            with ThreadPoolExecutor(3) as executor:
                futures = [
                    executor.submit(self._move_car, point, duration),
                    executor.submit(self._move_gimbal, point, duration),
                    executor.submit(self._move_lift, point, duration),
                ]
                wait(futures)
            
            if self.log:
                self.log.info(f"Completed t={point.time}s")
        
        if self.log:
            self.log.info("Sequence finished")
    
    def _move_car(self, point: Point, duration: float):
        """车辆控制"""
        speed = point.car_speed if point.car_direction == 'forward' else -point.car_speed
        start = time.time()
        
        if self.log:
            self.log.info(f"[Car] Start: speed={speed:.2f}m/s, duration={duration:.1f}s")
        
        while time.time() - start < duration:
            chassis.move(Gear.D, speed, point.car_steering)
            time.sleep(0.05)
        
        chassis.stop()
        if self.log:
            self.log.info("[Car] Done")
    
    def _move_gimbal(self, point: Point, duration: float):
        """云台控制"""
        targets = {'yaw': point.yaw, 'pitch': point.pitch, 'roll': point.roll}
        start = time.time()
        
        if self.log:
            self.log.info(f"[Gimbal] Start: target pitch={targets['pitch']:.1f}°")
        
        # 初始化轨迹
        starts = motors.get_all_pos()
        for axis in targets:
            self.gimbal_ctrls[axis].reset(
                start_pos=starts[axis],
                target_pos=targets[axis],
                duration=duration
            )
        
        while True:
            elapsed = time.time() - start
            currents = motors.get_all_pos()
            
            errors = {axis: targets[axis] - currents[axis] for axis in targets}
            done = all(abs(errors[axis]) < self.THRESHOLD_GIMBAL for axis in targets)
            if done or elapsed >= duration:
                break
            
            for axis in targets:
                v_cmd = self.gimbal_ctrls[axis].update(elapsed, currents[axis])
                motors.set_pos(axis, targets[axis], velocity=abs(v_cmd))
            
            time.sleep(0.05)
        
        finals = motors.get_all_pos()
        if self.log:
            self.log.info(f"[Gimbal] Done: pitch={finals['pitch']:.2f}°")
    
    def _move_lift(self, point: Point, duration: float):
        """升降控制"""
        target = m_to_pulse(point.height)
        start = time.time()
        
        if self.log:
            self.log.info(f"[Lift] Start: target={point.height:.3f}m")
        
        # 初始化轨迹
        start_pos = lift.get_position()
        avg_speed = abs(target - start_pos) / duration / 100
        
        self.lift_ctrl.reset(
            start_pos=start_pos,
            target_pos=target,
            duration=duration
        )
        self.lift_ctrl.v_ff = avg_speed
        
        while True:
            elapsed = time.time() - start
            current = lift.get_position()
            error = target - current
            
            if abs(error) < self.THRESHOLD_LIFT or elapsed >= duration:
                break
            
            v_param = self.lift_ctrl.update(elapsed, current)
            v_param = max(1, min(1200, int(abs(v_param))))
            
            lift.move_to(target, speed=v_param)
            time.sleep(0.05)
        
        final = lift.get_position()
        if self.log:
            self.log.info(f"[Lift] Done: pos={final/1e6:.3f}m")
    
    def close(self):
        """关闭所有系统"""
        chassis.stop()
        lift.close()
        chassis.close()
        motors.close()
        if self.log:
            self.log.info("Orchestrator closed")
    
    def __enter__(self):
        return self
    
    def __exit__(self, *args):
        self.close()
