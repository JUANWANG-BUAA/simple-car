#!/usr/bin/env python3
"""
序列执行器 - 根据JSON时序控制车辆、云台和升降系统
Sequence Executor - Controls vehicle, gimbal, and lift systems according to JSON timeline
"""

import json
import time
import threading
import math
import sys
import os
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from motor_speed_coordinator import MotorSpeedCoordinator

######################################################################
if 0:
    import debugpy
    debugpy.listen(('0.0.0.0', 7777))
    print("Waiting for debugger attach")
    debugpy.wait_for_client()
    debugpy.breakpoint()
    print('break on this line')

# 导入统一日志系统
from logging_system import (
    log_lift, log_lift_detail, log_gimbal, log_vehicle, log_vehicle_detail, log_common, log_debug, log_can, log_motor,
    log_error, log_success, log_warning, log_info, show_log_config, configure_logs_from_args
)

# 导入各个控制模块
try:
    from upDown import CANController
except ImportError:
    log_warning("未找到upDown模块，升降功能将被禁用")
    CANController = None

try:
    from damiao import DmActData, MotorController, DM_Motor_Type, Control_Mode
except ImportError:
    log_warning("未找到damiao模块，云台功能将被禁用")
    DmActData = None
    MotorController = None
    DM_Motor_Type = None
    Control_Mode = None

try:
    import vehicleCtl
    from vehicleCtl import init_can_bus, send_control_command, move_forward, move_backward, turn_left, turn_right, turn_left_backward, turn_right_backward, GEAR_D, GEAR_R
    VEHICLE_MODULE_AVAILABLE = True
except ImportError:
    log_warning("未找到vehicleCtl模块，车辆功能将被禁用")
    VEHICLE_MODULE_AVAILABLE = False

class VehicleController:
    """车辆控制器包装类"""
    def __init__(self):
        self.bus = None
        self.current_x = 0.0
        self.current_y = 0.0
        
        if VEHICLE_MODULE_AVAILABLE:
            try:
                self.bus = init_can_bus()
                log_success("车辆CAN总线初始化成功")
            except Exception as e:
                log_error(f"车辆CAN总线初始化失败: {e}")
                self.bus = None
        
    def move_to_position(self, target_x: float, target_y: float):
        """相对移动 - target_x和target_y是相对于当前位置的移动距离"""
        # target_x和target_y是相对移动距离，不是绝对坐标
        dx = target_x  # 直接使用JSON中的x值作为相对移动距离
        dy = target_y  # 直接使用JSON中的y值作为相对移动距离
        distance = math.sqrt(dx*dx + dy*dy)
        
        log_vehicle(f"相对移动: 当前位置({self.current_x:.1f}, {self.current_y:.1f})")
        log_vehicle(f"相对移动: dx={dx:.2f}m, dy={dy:.2f}m, 距离={distance:.2f}m")
        
        if not self.bus:
            log_vehicle(f"[模拟] 相对移动: dx={dx}, dy={dy}")
            self.current_x += dx  # 累加相对移动
            self.current_y += dy  # 累加相对移动
            return
        
        # 移除距离阈值，即使很小的距离也尝试移动
        if distance < 0.01:  # 只过滤极小的距离
            log_vehicle("距离极小，跳过移动")
            return
            
        try:
            if VEHICLE_MODULE_AVAILABLE:
                # 计算移动方向
                angle = math.atan2(dy, dx)
                steering_angle = math.degrees(angle)
                
                log_vehicle(f"移动角度: {steering_angle:.1f}°")
                
                # 计算移动时间（降低速度确保可控）
                speed = 0.3  # 降低到0.3m/s确保控制精度
                duration = max(1.0, distance / speed)  # 最少1秒移动时间
                
                log_vehicle(f"执行移动: 速度={speed}m/s, 时间={duration:.1f}s")
                
                # 因为Y总是0，主要是X方向移动，简化控制逻辑
                if dx > 0:  # 向前移动
                    log_vehicle(f"前进 {distance:.2f}m")
                    move_forward(self.bus, speed=speed, duration=duration)
                elif dx < 0:  # 向后移动
                    log_vehicle(f"后退 {abs(distance):.2f}m")
                    move_backward(self.bus, speed=speed, duration=duration)
                else:
                    log_vehicle("无X方向移动")
                
                # 如果有Y方向移动（虽然JSON中Y=0）
                if abs(dy) > 0.01:
                    log_vehicle(f"Y方向移动: {dy:.2f}m")
                    if dy > 0:  # 需要左转移动
                        turn_left(self.bus, speed=speed, steering_angle=15.0, duration=duration/2)
                    else:  # 需要右转移动
                        turn_right(self.bus, speed=speed, steering_angle=15.0, duration=duration/2)
                
                # 停车
                log_vehicle("停车...")
                send_control_command(self.bus, gear=GEAR_D, speed=0.0, steering_angle=0.0, brake=1)
                time.sleep(0.5)  # 确保停车命令发送
            else:
                log_error("vehicleCtl模块不可用")
            
            # 更新当前位置（累加相对移动）
            self.current_x += dx
            self.current_y += dy
            log_vehicle(f"完成相对移动，当前位置: ({self.current_x:.1f}, {self.current_y:.1f})")
            
        except Exception as e:
            log_error(f"车辆移动失败: {e}")
            import traceback
            traceback.print_exc()
    
    def stop(self):
        """停止车辆"""
        if self.bus and VEHICLE_MODULE_AVAILABLE:
            try:
                log_vehicle("停止车辆...")
                send_control_command(self.bus, gear=GEAR_D, speed=0.0, steering_angle=0.0, brake=1)
                time.sleep(0.1)
            except Exception as e:
                log_error(f"停止车辆失败: {e}")
    
    def execute_vehicle_command(self, speed: float, direction: str, steering: float, duration: float):
        """执行车辆控制命令（新的速度/方向/转向模式）
        
        Args:
            speed: 速度值 (m/s)
            direction: 方向 ("forward" 或 "backward") 
            steering: 转向角度 (°)
            duration: 持续时间 (s)
        """
        log_vehicle(f"执行命令: 速度={speed}m/s, 方向={direction}, 转向={steering}°, 时间={duration:.1f}s")
        
        if not self.bus:
            log_vehicle(f"[模拟] 命令: 速度={speed}, 方向={direction}, 转向={steering}, 时间={duration:.1f}s")
            time.sleep(duration)
            return
        
        if not VEHICLE_MODULE_AVAILABLE:
            log_vehicle("vehicleCtl模块不可用，模拟执行")
            time.sleep(duration)
            return
        
        try:
            # 根据方向确定速度符号
            actual_speed = speed if direction == "forward" else -speed
            
            log_debug(f"开始执行: 实际速度={actual_speed}m/s, 转向={steering}°")
            
            # 持续发送控制命令
            start_time = time.time()
            while time.time() - start_time < duration:
                if direction == "forward":
                    if abs(steering) > 1:  # 有转向
                        if steering > 0:
                            turn_left(self.bus, speed=speed, steering_angle=steering, duration=0.1)
                        else:
                            turn_right(self.bus, speed=speed, steering_angle=steering, duration=0.1)
                    else:
                        move_forward(self.bus, speed=speed, duration=0.1)
                else:  # backward
                    if abs(steering) > 1:  # 有转向
                        if steering > 0:
                            turn_left_backward(self.bus, speed=speed, steering_angle=steering, duration=0.1)
                        else:
                            turn_right_backward(self.bus, speed=speed, steering_angle=steering, duration=0.1)
                    else:
                        move_backward(self.bus, speed=speed, duration=0.1)
                
                time.sleep(0.05)  # 短暂间隔
            
            # 停车
            log_vehicle("停车...")
            send_control_command(self.bus, gear=GEAR_D, speed=0.0, steering_angle=0.0, brake=1)
            time.sleep(0.1)
            
            log_vehicle("命令执行完成")
            
        except Exception as e:
            log_error(f"车辆命令执行失败: {e}")
            time.sleep(duration)  # 即使失败也要等待时间保持同步

@dataclass
class TimelinePoint:
    """时间线上的一个点"""
    time: float
    car_speed: float
    car_direction: str
    car_steering: float
    gimbal_yaw: float
    gimbal_pitch: float
    gimbal_roll: float
    gimbal_height: float

class SequenceExecutor:
    """序列执行器主类"""
    
    def __init__(self, sequence_file: str, disable_motors_on_exit=False):
        """初始化序列执行器
        
        Args:
            sequence_file: JSON序列文件路径
            disable_motors_on_exit: 程序结束时是否禁用电机
        """
        self.sequence_file = sequence_file
        self.timeline: List[TimelinePoint] = []
        self.running = False
        self.disable_motors_on_exit = disable_motors_on_exit
        
        # 速度协调器
        self.speed_coordinator = MotorSpeedCoordinator()
        
        # 控制器实例
        self.vehicle_controller = None
        self.lift_controller = None
        self.gimbal_controller = None
        
        # 云台电机配置
        self.yaw_motor_id = 0x001
        self.pitch_motor_id = 0x002
        self.roll_motor_id = 0x003
        
        # 当前状态
        self.current_car_state = {"speed": 0.0, "direction": "forward", "steering": 0.0}
        self.current_gimbal = {"yaw": 0.0, "pitch": 0.0, "roll": 0.0, "height": 0.0}
        
        # 加载序列
        self.load_sequence()
        
    def load_sequence(self):
        """从JSON文件加载序列"""
        try:
            with open(self.sequence_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            self.timeline = []
            for point in data.get('timeline', []):
                timeline_point = TimelinePoint(
                    time=point['time'],
                    car_speed=point['car']['speed'],
                    car_direction=point['car']['direction'],
                    car_steering=point['car']['steering'],
                    gimbal_yaw=point['gimbal']['yaw'],
                    gimbal_pitch=point['gimbal']['pitch'],
                    gimbal_roll=point['gimbal']['roll'],
                    gimbal_height=point['gimbal']['height']
                )
                self.timeline.append(timeline_point)
            
            log_success(f"已加载 {len(self.timeline)} 个时间点的序列")
            for i, point in enumerate(self.timeline):
                log_common(f"时间点 {i+1}: t={point.time}s, 车辆=(速度:{point.car_speed}m/s, 方向:{point.car_direction}, 转向:{point.car_steering}°), "
                      f"云台=(yaw:{point.gimbal_yaw}°, pitch:{point.gimbal_pitch}°, roll:{point.gimbal_roll}°, h:{point.gimbal_height}m)")
                
        except Exception as e:
            log_error(f"加载序列文件失败: {e}")
            sys.exit(1)
    
    def initialize_controllers(self):
        """初始化所有控制器"""
        log_common("初始化控制器...")
        
        # 初始化车辆控制器
        try:
            self.vehicle_controller = VehicleController()
            log_success("车辆控制器初始化成功")
        except Exception as e:
            log_error(f"车辆控制器初始化失败: {e}")
            self.vehicle_controller = VehicleController()  # 使用模拟控制器
        
        # 初始化升降控制器
        if CANController:
            try:
                self.lift_controller = CANController(
                    can_channel="can1", 
                    bitrate=250000, 
                    mode=0,  # 相对位置模式，和test_lift.py一致
                    speed=1000  # 默认速度1000
                )
                if self.lift_controller.start():
                    log_success("升降控制器初始化成功")
                else:
                    log_warning("升降控制器启动失败")
                    self.lift_controller = None
            except Exception as e:
                log_error(f"升降控制器初始化失败: {e}")
                self.lift_controller = None
        
        # 初始化云台控制器
        if DmActData and MotorController:
            try:
                motor_configs = [
                    DmActData(DM_Motor_Type.DM10010L, Control_Mode.POS_VEL_MODE, self.yaw_motor_id, 0x701),
                    DmActData(DM_Motor_Type.DM10010L, Control_Mode.POS_VEL_MODE, self.pitch_motor_id, 0x702),
                    DmActData(DM_Motor_Type.DM10010L, Control_Mode.POS_VEL_MODE, self.roll_motor_id, 0x703)
                ]
                self.gimbal_controller = MotorController(
                    "1CE4A0B5880DF4F43B274D9975DAB065", 
                    motor_configs, 
                    'can3', 
                    250000
                )
                log_success("云台控制器初始化成功")
                
                # 读取电机实际位置作为初始状态
                time.sleep(1.0)  # 等待电机状态稳定
                yaw_status = self.gimbal_controller.get_motor_status(self.yaw_motor_id)
                pitch_status = self.gimbal_controller.get_motor_status(self.pitch_motor_id)
                roll_status = self.gimbal_controller.get_motor_status(self.roll_motor_id)
                
                if yaw_status and pitch_status and roll_status:
                    actual_yaw = math.degrees(yaw_status['position'])
                    actual_pitch = math.degrees(pitch_status['position'])
                    actual_roll = math.degrees(roll_status['position'])
                    
                    log_gimbal(f"读取云台实际位置: yaw={actual_yaw:.1f}°, pitch={actual_pitch:.1f}°, roll={actual_roll:.1f}°")
                    
                    # 使用实际位置作为初始状态
                    self.current_gimbal['yaw'] = actual_yaw
                    self.current_gimbal['pitch'] = actual_pitch
                    self.current_gimbal['roll'] = actual_roll
                    
                    log_gimbal(f"设置软件初始状态为实际位置: yaw={self.current_gimbal['yaw']:.1f}°, pitch={self.current_gimbal['pitch']:.1f}°, roll={self.current_gimbal['roll']:.1f}°")
                else:
                    log_warning("无法读取云台实际位置，使用默认初始值")
            except Exception as e:
                log_error(f"云台控制器初始化失败: {e}")
                self.gimbal_controller = None
        
        log_common("控制器初始化完成")
    
    def move_vehicle_to(self, speed: float, direction: str, steering: float, duration: float = None):
        """移动车辆（新的速度/方向/转向模式）"""
        if self.vehicle_controller:
            try:
                log_vehicle(f"开始移动: 速度={speed}m/s, 方向={direction}, 转向={steering}°")
                if duration:
                    log_debug(f"协调参数: 持续时间={duration:.1f}s")
                
                self.vehicle_controller.execute_vehicle_command(speed, direction, steering, duration)
                
                # 更新当前状态
                self.current_car_state["speed"] = speed
                self.current_car_state["direction"] = direction  
                self.current_car_state["steering"] = steering
                log_vehicle(f"移动完成: 速度={speed}m/s, 方向={direction}, 转向={steering}°")
            except Exception as e:
                log_error(f"车辆移动失败: {e}")
    
    def move_gimbal_to(self, yaw: float, pitch: float, roll: float, yaw_speed: float = None, pitch_speed: float = None, roll_speed: float = None, duration: float = None, force_move: bool = False):
        """移动云台到指定角度（协调速度版本）"""
        if self.gimbal_controller:
            try:
                log_gimbal(f"开始移动: yaw={yaw}°, pitch={pitch}°, roll={roll}°")
                # if duration:
                    # log_debug(f"协调参数: yaw_speed={yaw_speed:.1f}°/s, pitch_speed={pitch_speed:.1f}°/s, roll_speed={roll_speed:.1f}°/s, 持续时间={duration:.1f}s")
                
                # 使用协调的速度进行移动
                self.move_gimbal_coordinated(yaw, pitch, roll, yaw_speed, pitch_speed, roll_speed, duration, force_move)
                
                log_gimbal(f"移动完成: yaw={yaw}°, pitch={pitch}°, roll={roll}°")
            except Exception as e:
                log_error(f"云台移动失败: {e}")
    
    def move_lift_to(self, height: float, speed: float = 1000, duration: float = None):
        """移动升降机到指定高度（协调速度版本）
        
        Args:
            height: 目标高度（米）
            speed: 运动速度（升降机速度单位，最大1200）
            duration: 持续时间（秒）
        """
        try:
            current_height = self.current_gimbal['height']
            log_lift(f"开始移动: {current_height:.2f}m → {height:.2f}m")
            if duration:
                log_debug(f"协调参数: 速度={speed:.0f}, 持续时间={duration:.1f}s")
            
            if self.lift_controller:
                # 计算移动距离和方向
                # height_diff = height - current_height
                height_diff = height # here directly use height as relative movement
                
                print(f"🏗️ [升降机] 移动参数:")
                print(f"  - 高度差: {height_diff:.2f}m")
                
                # 使用协调的时间进行移动
                if duration:
                    # 使用固定时间移动，让升降机在指定时间内完成动作
                    self.move_lift_coordinated(height_diff, speed, duration)
                else:
                    # 使用原始的相对移动方法
                    # 转换为升降机单位 (1m = 1,000,000 units)
                    target_distance = int(height_diff * 1000000)
                    print(f"  - 对应距离: {target_distance} units")
                    
                    # 限制速度在1-1200范围内
                    limited_speed = min(max(int(speed), 1), 1200)
                    
                    # 使用新的up/down接口
                    if height_diff > 0:
                        # 上升
                        self.lift_controller.up(duration=10.0, distance=abs(target_distance), speed=limited_speed)
                    else:
                        # 下降
                        self.lift_controller.down(duration=10.0, distance=abs(target_distance), speed=limited_speed)
                
                self.current_gimbal['height'] = height
                print(f"�️ [升降机] 移动完成: 高度={height:.2f}m")
            else:
                print(f"🏗️ [升降机] [模拟] 移动到高度: {height:.2f}m")
                if duration:
                    time.sleep(duration)  # 模拟移动时间
                self.current_gimbal['height'] = height
                
        except Exception as e:
            print(f"🏗️ [升降机] ❌ 移动失败: {e}")
            import traceback
            traceback.print_exc()
    
    def move_gimbal_coordinated(self, yaw: float, pitch: float, roll: float, yaw_speed: float, pitch_speed: float, roll_speed: float, duration: float, force_move=False):
        """云台协调移动（考虑速度和时间）
        
        Args:
            yaw, pitch, roll: 目标角度
            yaw_speed, pitch_speed, roll_speed: 角速度 (可选)
            duration: 运动时间
            force_move: 是否强制移动（忽略角度差值检查）
        """
        print(f"🔧 [DEBUG] move_gimbal_coordinated 输入参数:")
        print(f"    yaw={yaw}, pitch={pitch}, roll={roll}")
        print(f"    duration={duration}, yaw_speed={yaw_speed}, pitch_speed={pitch_speed}, roll_speed={roll_speed}")
        print(f"    force_move={force_move}")
        
        if self.gimbal_controller:
            print(f"🔧 [DEBUG] 云台控制器存在，继续处理")
            # 计算每个轴的目标角度变化
            dyaw = yaw - self.current_gimbal['yaw']
            dpitch = pitch - self.current_gimbal['pitch'] 
            droll = roll - self.current_gimbal['roll']
            
            print(f"🎭 [云台] 协调移动: Δyaw={dyaw:.1f}°, Δpitch={dpitch:.1f}°, Δroll={droll:.1f}°")
            
            # 读取电机实际位置进行对比
            if self.gimbal_controller:
                actual_yaw_status = self.gimbal_controller.get_motor_status(self.yaw_motor_id)
                actual_pitch_status = self.gimbal_controller.get_motor_status(self.pitch_motor_id)
                actual_roll_status = self.gimbal_controller.get_motor_status(self.roll_motor_id)
                
                if actual_yaw_status and actual_pitch_status and actual_roll_status:
                    actual_yaw = math.degrees(actual_yaw_status['position'])
                    actual_pitch = math.degrees(actual_pitch_status['position'])
                    actual_roll = math.degrees(actual_roll_status['position'])
                    print(f"🎭 [云台] 电机实际位置: yaw={actual_yaw:.1f}°, pitch={actual_pitch:.1f}°, roll={actual_roll:.1f}°")
                    print(f"🎭 [云台] 目标位置: yaw={yaw:.1f}°, pitch={pitch:.1f}°, roll={roll:.1f}°")
            
            # 检查是否需要移动（如果force_move=True或有角度变化）
            # 降低阈值以检测更小的变化，强制移动时无视阈值
            movement_threshold = 0.01  # 降低到0.01度
            has_change = abs(dyaw) > movement_threshold or abs(dpitch) > movement_threshold or abs(droll) > movement_threshold
            
            if force_move or has_change:
                if force_move:
                    print(f"🎭 [云台] 🎯 强制执行云台运动（第一个时间点）")
                    print(f"🎭 [云台] 即使角度差很小也执行控制命令，确保到达精确位置")
                else:
                    print(f"🎭 [云台] 正常执行云台运动")
                
                # 转换角度到弧度
                yaw_rad = math.radians(yaw)
                pitch_rad = math.radians(pitch)
                roll_rad = math.radians(roll)
                
                # 使用协调的速度控制电机
                # 根据角度变化和可用时间动态计算所需速度
                print(f"🔧 [DEBUG] 开始计算速度，duration={duration}")
                
                if duration > 0:
                    print(f"🔧 [DEBUG] duration > 0，进入正常速度计算分支")
                    # 如果强制移动，使用足够的速度确保电机移动
                    if force_move:
                        print(f"🔧 [DEBUG] 强制移动分支")
                        # 强制移动时，确保有足够的速度，即使角度差为0
                        min_force_speed = 10.0  # 强制移动时最小10°/s，确保电机一定移动
                        required_yaw_speed = min_force_speed
                        required_pitch_speed = min_force_speed
                        required_roll_speed = min_force_speed
                        print(f"🎭 [云台] 🎯 强制移动，统一使用 {min_force_speed}°/s 确保电机运动")
                        print(f"🔧 [DEBUG] 强制移动速度设置完成: yaw={required_yaw_speed}, pitch={required_pitch_speed}, roll={required_roll_speed}")
                    else:
                        print(f"🔧 [DEBUG] 正常移动分支")
                        # 计算每个轴所需的实际速度 (度/秒)
                        required_yaw_speed = abs(dyaw) / duration if dyaw != 0 else 0
                        required_pitch_speed = abs(dpitch) / duration if dpitch != 0 else 0
                        required_roll_speed = abs(droll) / duration if droll != 0 else 0
                        print(f"🔧 [DEBUG] 正常移动速度计算完成: yaw={required_yaw_speed}, pitch={required_pitch_speed}, roll={required_roll_speed}")
                    
                    print(f"🔧 [DEBUG] 准备打印计算所需速度...")
                    print(f"🔧 [DEBUG] required_yaw_speed type: {type(required_yaw_speed)}, value: {required_yaw_speed}")
                    print(f"🔧 [DEBUG] required_pitch_speed type: {type(required_pitch_speed)}, value: {required_pitch_speed}")
                    print(f"🔧 [DEBUG] required_roll_speed type: {type(required_roll_speed)}, value: {required_roll_speed}")
                    
                    try:
                        print(f"🎭 [云台] 计算所需速度: yaw={required_yaw_speed:.2f}°/s, pitch={required_pitch_speed:.2f}°/s, roll={required_roll_speed:.2f}°/s")
                    except Exception as e:
                        print(f"❌ [错误] 格式化计算速度时出错: {e}")
                        print(f"    required_yaw_speed={required_yaw_speed} (type: {type(required_yaw_speed)})")
                        print(f"    required_pitch_speed={required_pitch_speed} (type: {type(required_pitch_speed)})")
                        print(f"    required_roll_speed={required_roll_speed} (type: {type(required_roll_speed)})")
                        return False
                    
                    # 转换为弧度/秒，并增加安全系数以确保及时到达
                    safety_factor = 1.5  # 增加50%速度余量
                    yaw_vel = min(max(math.radians(required_yaw_speed * safety_factor), 0.01), 2.0)
                    pitch_vel = min(max(math.radians(required_pitch_speed * safety_factor), 0.01), 2.0)
                    roll_vel = min(max(math.radians(required_roll_speed * safety_factor), 0.01), 2.0)
                else:
                    print(f"🔧 [DEBUG] duration <= 0，进入默认速度分支")
                    # 如果时间为0，使用较高的默认速度
                    default_speed = 1.0  # 默认1度/秒
                    required_yaw_speed = default_speed
                    required_pitch_speed = default_speed
                    required_roll_speed = default_speed
                    print(f"🎭 [云台] 时间为0，使用默认速度: {default_speed}°/s")
                    print(f"🔧 [DEBUG] 默认速度设置完成: yaw={required_yaw_speed}, pitch={required_pitch_speed}, roll={required_roll_speed}")
                    
                    yaw_vel = min(max(math.radians(required_yaw_speed), 0.01), 2.0)
                    pitch_vel = min(max(math.radians(required_pitch_speed), 0.01), 2.0)
                    roll_vel = min(max(math.radians(required_roll_speed), 0.01), 2.0)
                
                print(f"🔧 [DEBUG] 准备打印使用协调速度...")
                try:
                    print(f"🎭 [云台] 使用协调速度: yaw={math.degrees(yaw_vel):.2f}°/s, pitch={math.degrees(pitch_vel):.2f}°/s, roll={math.degrees(roll_vel):.2f}°/s")
                except Exception as e:
                    print(f"❌ [错误] 格式化协调速度时出错: {e}")
                    print(f"    yaw_vel={yaw_vel} (type: {type(yaw_vel)})")
                    print(f"    pitch_vel={pitch_vel} (type: {type(pitch_vel)})")
                    print(f"    roll_vel={roll_vel} (type: {type(roll_vel)})")
                    return False
                
                # 控制电机到目标位置
                print(f"🔧 [DEBUG] 准备发送控制命令到电机...")
                print(f"🔧 [DEBUG] yaw_rad={yaw_rad}, pitch_rad={pitch_rad}, roll_rad={roll_rad}")
                print(f"🔧 [DEBUG] yaw_vel={yaw_vel}, pitch_vel={pitch_vel}, roll_vel={roll_vel}")
                
                try:
                    print(f"🎭 [云台] 发送控制命令到电机:")
                    print(f"  - Yaw 电机 (ID:{self.yaw_motor_id}): 位置={yaw_rad:.4f}rad ({yaw:.1f}°), 速度={yaw_vel:.4f}rad/s ({math.degrees(yaw_vel):.2f}°/s)")
                    print(f"  - Pitch 电机 (ID:{self.pitch_motor_id}): 位置={pitch_rad:.4f}rad ({pitch:.1f}°), 速度={pitch_vel:.4f}rad/s ({math.degrees(pitch_vel):.2f}°/s)")
                    print(f"  - Roll 电机 (ID:{self.roll_motor_id}): 位置={roll_rad:.4f}rad ({roll:.1f}°), 速度={roll_vel:.4f}rad/s ({math.degrees(roll_vel):.2f}°/s)")
                except Exception as e:
                    print(f"❌ [错误] 格式化电机控制命令时出错: {e}")
                    print(f"    yaw={yaw} (type: {type(yaw)}), yaw_rad={yaw_rad} (type: {type(yaw_rad)})")
                    print(f"    pitch={pitch} (type: {type(pitch)}), pitch_rad={pitch_rad} (type: {type(pitch_rad)})")
                    print(f"    roll={roll} (type: {type(roll)}), roll_rad={roll_rad} (type: {type(roll_rad)})")
                    print(f"    yaw_vel={yaw_vel} (type: {type(yaw_vel)})")
                    print(f"    pitch_vel={pitch_vel} (type: {type(pitch_vel)})")
                    print(f"    roll_vel={roll_vel} (type: {type(roll_vel)})")
                    return False
                
                print(f"🔧 [DEBUG] 开始发送电机控制命令...")
                self.gimbal_controller.control_pos_vel(self.yaw_motor_id, yaw_rad, yaw_vel)
                self.gimbal_controller.control_pos_vel(self.pitch_motor_id, pitch_rad, pitch_vel)
                self.gimbal_controller.control_pos_vel(self.roll_motor_id, roll_rad, roll_vel)
                
                if force_move:
                    print(f"🎭 [云台] 🎯 强制移动已发送控制命令，等待 {duration:.1f}s")
                else:
                    print(f"🎭 [云台] 正常移动已发送控制命令，等待 {duration:.1f}s")
                
                # 等待指定时间
                time.sleep(duration)
                
                # 强制移动后验证位置
                if force_move:
                    print(f"🎭 [云台] 🎯 强制移动完成，验证最终位置...")
                    max_retry = 3
                    for attempt in range(max_retry):
                        actual_yaw_status = self.gimbal_controller.get_motor_status(self.yaw_motor_id)
                        actual_pitch_status = self.gimbal_controller.get_motor_status(self.pitch_motor_id)
                        actual_roll_status = self.gimbal_controller.get_motor_status(self.roll_motor_id)
                        if actual_yaw_status and actual_pitch_status and actual_roll_status:
                            final_yaw = math.degrees(actual_yaw_status['position'])
                            final_pitch = math.degrees(actual_pitch_status['position'])
                            final_roll = math.degrees(actual_roll_status['position'])
                            yaw_error = abs(final_yaw - yaw)
                            pitch_error = abs(final_pitch - pitch)
                            roll_error = abs(final_roll - roll)
                            print(f"🎭 [云台] 🎯 第{attempt+1}次校验: yaw={final_yaw:.1f}°, pitch={final_pitch:.1f}°, roll={final_roll:.1f}°，误差 yaw={yaw_error:.2f}°, pitch={pitch_error:.2f}°, roll={roll_error:.2f}°")
                            if yaw_error < 1.0 and pitch_error < 1.0 and roll_error < 1.0:
                                print("🎭 [云台] ✅ 云台已到达目标位置")
                                break
                            else:
                                print("🎭 [云台] ⚠️ 误差较大，重新发送目标命令")
                                self.gimbal_controller.control_pos_vel(self.yaw_motor_id, math.radians(yaw), yaw_vel)
                                self.gimbal_controller.control_pos_vel(self.pitch_motor_id, math.radians(pitch), pitch_vel)
                                self.gimbal_controller.control_pos_vel(self.roll_motor_id, math.radians(roll), roll_vel)
                                time.sleep(1.0)
                        else:
                            print("🎭 [云台] ❌ 无法读取电机状态")
                            break
                
                # 更新当前状态
                self.current_gimbal['yaw'] = yaw
                self.current_gimbal['pitch'] = pitch  
                self.current_gimbal['roll'] = roll
            else:
                print(f"🎭 [云台] 跳过移动 - 角度变化太小 (阈值: {movement_threshold}°)")
                if force_move:
                    print(f"🎭 [云台] ⚠️ 警告: 强制移动被跳过，这不应该发生！")
        else:
            print(f"🎭 [云台] [模拟] 协调移动: yaw={yaw}°, pitch={pitch}°, roll={roll}°, 时间={duration:.1f}s")
            if force_move:
                print(f"🎭 [云台] [模拟] 🎯 强制移动模式")
            time.sleep(duration)
            # 更新当前状态（即使在模拟模式下）
            self.current_gimbal['yaw'] = yaw
            self.current_gimbal['pitch'] = pitch  
            self.current_gimbal['roll'] = roll
    
    def move_lift_coordinated(self, height_diff: float, speed: float, duration: float):
        """升降机协调移动（在指定时间内完成）
        
        Args:
            height_diff: 高度差（米）
            speed: 运动速度（升降机速度单位，最大1200）
            duration: 持续时间（秒）
        """
        print(f"🏗️ [升降机] 协调移动: 高度差={height_diff:.3f}m, 速度={speed:.0f}, 时间={duration:.1f}s")
        
        # 转换为升降机单位
        distance_units = int(height_diff * 1000000)
        
        if abs(distance_units) < 50000:  # 距离太小
            print(f"🏗️ [升降机] 距离太小({distance_units} units)，跳过移动")
            time.sleep(duration)  # 保持时间同步
            return
        
        if self.lift_controller:
            # 限制速度在1-1200范围内
            limited_speed = min(max(int(speed), 1), 1200)
            
            # 计算根据速度和距离的协调移动
            start_time = time.time()
            
            # 使用新的up/down接口
            if height_diff > 0:
                # 上升
                self.lift_controller.up(duration=duration, distance=abs(distance_units), speed=limited_speed)
            else:
                # 下降
                self.lift_controller.down(duration=duration, distance=abs(distance_units), speed=limited_speed)
            
            elapsed = time.time() - start_time
            
            # 等待剩余时间以保持同步
            remaining = max(0, duration - elapsed)
            # 限制最大等待时间，避免异常长的等待
            max_wait_time = 30.0  # 最大等待30秒
            if remaining > max_wait_time:
                print(f"🏗️ [升降机] 警告：计算的等待时间过长({remaining:.1f}s)，限制为{max_wait_time}s")
                remaining = max_wait_time
            
            if remaining > 0:
                print(f"🏗️ [升降机] 等待剩余时间: {remaining:.1f}s")
                time.sleep(remaining)
        else:
            print(f"🏗️ [升降机] [模拟] 协调移动: 高度差={height_diff:.3f}m, 速度={speed:.0f}, 时间={duration:.1f}s")
            time.sleep(duration)

    def execute_timeline_point(self, point: TimelinePoint, next_point: TimelinePoint = None):
        """执行时间线上的一个点"""
        print(f"\n{'='*80}")
        print(f"⏰ 执行时间点: t={point.time}s")
        print(f"{'='*80}")
        
        # 显示目标状态
        print(f"📋 JSON目标状态:")
        print(f"   🚗 车辆: 速度={point.car_speed}m/s, 方向={point.car_direction}, 转向={point.car_steering}°")
        print(f"   🎭 云台: yaw={point.gimbal_yaw}°, pitch={point.gimbal_pitch}°, roll={point.gimbal_roll}°")
        print(f"   ⬆️ 升降: height={point.gimbal_height}m")
        
        # 显示当前状态
        print(f"📍 当前状态:")
        print(f"   🚗 车辆: 速度={self.current_car_state['speed']}m/s, 方向={self.current_car_state['direction']}, 转向={self.current_car_state['steering']}°")
        print(f"   🎭 云台: yaw={self.current_gimbal['yaw']}°, pitch={self.current_gimbal['pitch']}°, roll={self.current_gimbal['roll']}°")
        print(f"   ⬆️ 升降: height={self.current_gimbal['height']}m")
        
        # 计算云台和升降机的变化（车辆直接使用目标值）
        gimbal_yaw_diff = point.gimbal_yaw - self.current_gimbal['yaw']
        gimbal_pitch_diff = point.gimbal_pitch - self.current_gimbal['pitch']
        gimbal_roll_diff = point.gimbal_roll - self.current_gimbal['roll']
        height_diff = point.gimbal_height - self.current_gimbal['height']
        
        print(f"📏 需要改变的参数:")
        print(f"   🚗 车辆: 速度变化={(point.car_speed - self.current_car_state['speed']):+.1f}m/s, 方向={point.car_direction}, 转向变化={(point.car_steering - self.current_car_state['steering']):+.1f}°")
        print(f"   🎭 云台: yaw={gimbal_yaw_diff:+.1f}°, pitch={gimbal_pitch_diff:+.1f}°, roll={gimbal_roll_diff:+.1f}°")
        print(f"   ⬆️ 升降: height={height_diff:+.2f}m")
        
        print(f"\n🚀 开始执行动作...")
        print(f"-" * 80)
        
        # 🎯 第1步：确定需要执行的动作
        movements = {}
        
        # 车辆动作 - 直接使用目标值，不需要计算差值
        movements['vehicle'] = {
            'speed': point.car_speed,
            'direction': point.car_direction, 
            'steering': point.car_steering
        }
        
        # 云台移动 - 检查是否是第一个时间点（t=0），如果是则强制执行
        gimbal_changes = {}
        is_first_point = point.time == 0
        
        if point.gimbal_yaw != self.current_gimbal['yaw'] or is_first_point:
            gimbal_changes['dyaw'] = abs(point.gimbal_yaw - self.current_gimbal['yaw'])
        if point.gimbal_pitch != self.current_gimbal['pitch'] or is_first_point:
            gimbal_changes['dpitch'] = abs(point.gimbal_pitch - self.current_gimbal['pitch'])
        if point.gimbal_roll != self.current_gimbal['roll'] or is_first_point:
            gimbal_changes['droll'] = abs(point.gimbal_roll - self.current_gimbal['roll'])
        
        if gimbal_changes:
            movements['gimbal'] = gimbal_changes
            if is_first_point:
                print("🎯 检测到第一个时间点，强制执行云台移动")
        
        # 升降移动
        if point.gimbal_height != self.current_gimbal['height']:
            height_diff = abs(point.gimbal_height - self.current_gimbal['height'])
            movements['lift'] = {'dheight': height_diff}
        
        # 🎯 第2步：计算协调的速度和时间
        # 计算可用时间：如果有下一个点，使用时间间隔；否则使用默认时间
        available_time = None
        if next_point:
            available_time = next_point.time - point.time
            print(f"📅 序列时间间隔: {available_time:.1f}秒 (从 t={point.time}s 到 t={next_point.time}s)")
        
        coordination = self.speed_coordinator.calculate_coordinated_movement(movements, available_time)
        duration = coordination['duration']
        speeds = coordination['speeds']
        
        print(f"⏱️ 协调执行时间: {duration:.1f}秒")
        print(f"🎛️ 协调速度: {speeds}")
        
        # 🎯 第3步：并行执行所有动作
        threads = []
        
        # 车辆移动线程（使用目标值直接控制）
        vehicle_thread = threading.Thread(
            target=self.move_vehicle_to,
            args=(point.car_speed, point.car_direction, point.car_steering, duration)
        )
        threads.append(vehicle_thread)
        
        # 云台移动线程（使用协调的速度和时间）
        if 'gimbal' in movements:
            yaw_speed = speeds.get('gimbal_yaw', None)
            pitch_speed = speeds.get('gimbal_pitch', None)
            roll_speed = speeds.get('gimbal_roll', None)
            gimbal_thread = threading.Thread(
                target=self.move_gimbal_to,
                kwargs={
                    'yaw': point.gimbal_yaw,
                    'pitch': point.gimbal_pitch,
                    'roll': point.gimbal_roll,
                    'yaw_speed': yaw_speed,
                    'pitch_speed': pitch_speed,
                    'roll_speed': roll_speed,
                    'duration': duration,
                    'force_move': is_first_point
                }
            )
            threads.append(gimbal_thread)
        else:
            log_gimbal("无需移动")
        
        # 升降移动线程（使用协调的速度和时间）
        if 'lift' in movements:
            lift_speed = speeds.get('lift', 1000)
            lift_thread = threading.Thread(
                target=self.move_lift_to,
                args=(point.gimbal_height, lift_speed, duration)
            )
            threads.append(lift_thread)
        else:
            log_lift("无需移动")
        
        # 启动所有线程
        for thread in threads:
            thread.start()
        
        # 等待所有线程完成
        for thread in threads:
            thread.join()
        
        print(f"\n📊 执行结果对比:")
        print(f"-" * 80)
        
        # 查询实际最终位置
        actual_lift_pos = None
        if self.lift_controller:
            try:
                actual_lift_pos = self.lift_controller.query()
                if actual_lift_pos is not None:
                    actual_lift_height = actual_lift_pos / 1000000.0
                    print(f"⬆️ 升降实际位置: {actual_lift_pos}单位 ({actual_lift_height:.3f}m)")
                else:
                    print("⬆️ 升降实际位置: 查询失败")
            except:
                print("⬆️ 升降实际位置: 查询异常")
        
        # 显示最终对比
        print(f"📋 状态对比 (目标 vs 当前):")
        print(f"   🚗 车辆: 目标=(速度:{point.car_speed}m/s, 方向:{point.car_direction}, 转向:{point.car_steering}°)")
        print(f"          当前=(速度:{self.current_car_state['speed']}m/s, 方向:{self.current_car_state['direction']}, 转向:{self.current_car_state['steering']}°)")
        print(f"   🎭 云台: 目标=(yaw:{point.gimbal_yaw}°, pitch:{point.gimbal_pitch}°, roll:{point.gimbal_roll}°)")
        print(f"          当前=(yaw:{self.current_gimbal['yaw']}°, pitch:{self.current_gimbal['pitch']}°, roll:{self.current_gimbal['roll']}°)")
        print(f"   ⬆️ 升降: 目标={point.gimbal_height}m vs 当前={self.current_gimbal['height']}m")
        
        # 计算误差
        speed_error = abs(point.car_speed - self.current_car_state['speed'])
        steering_error = abs(point.car_steering - self.current_car_state['steering'])
        direction_match = point.car_direction == self.current_car_state['direction']
        yaw_error = abs(point.gimbal_yaw - self.current_gimbal['yaw'])
        pitch_error = abs(point.gimbal_pitch - self.current_gimbal['pitch'])
        roll_error = abs(point.gimbal_roll - self.current_gimbal['roll'])
        height_error = abs(point.gimbal_height - self.current_gimbal['height'])
        
        print(f"📏 参数误差:")
        print(f"   🚗 车辆误差: 速度={speed_error:.2f}m/s, 方向={'✅' if direction_match else '❌'}, 转向={steering_error:.1f}°")
        print(f"   🎭 云台误差: yaw={yaw_error:.1f}°, pitch={pitch_error:.1f}°, roll={roll_error:.1f}°")
        print(f"   ⬆️ 升降误差: {height_error:.3f}m")
        
        # 判断是否到位
        car_ok = speed_error < 0.1 and direction_match and steering_error < 2.0
        gimbal_ok = yaw_error < 1.0 and pitch_error < 1.0 and roll_error < 1.0
        lift_ok = height_error < 0.01
        
        print(f"✅ 到位状态:")
        print(f"   🚗 车辆: {'✅ 到位' if car_ok else '❌ 未到位'}")
        print(f"   🎭 云台: {'✅ 到位' if gimbal_ok else '❌ 未到位'}")
        print(f"   ⬆️ 升降: {'✅ 到位' if lift_ok else '❌ 未到位'}")
        
        overall_status = "✅ 全部到位" if (car_ok and gimbal_ok and lift_ok) else "⚠️ 部分未到位"
        print(f"🎯 总体状态: {overall_status}")
        
        print(f"{'='*80}")
        print(f"✅ 时间点 t={point.time}s 执行完成")
        print(f"{'='*80}\n")
    
    def run_sequence(self):
        """运行整个序列"""
        if not self.timeline:
            print("❌ 没有加载序列数据")
            return
        
        print("\n🚀 开始执行序列...")
        self.running = True
        start_time = time.time()
        
        try:
            for i, point in enumerate(self.timeline):
                if not self.running:
                    break
                
                # 等待到达时间点
                elapsed_time = time.time() - start_time
                wait_time = point.time - elapsed_time
                
                if wait_time > 0:
                    print(f"⏳ 等待 {wait_time:.1f}s 到达时间点 t={point.time}s")
                    time.sleep(wait_time)
                
                # 确定下一个时间点（用于计算可用时间）
                next_point = self.timeline[i + 1] if i < len(self.timeline) - 1 else None
                
                # 执行时间点
                self.execute_timeline_point(point, next_point)
                
                # 如果不是最后一个点，等待一段时间
                if next_point:
                    interval = next_point.time - point.time
                    if interval > 0:
                        print(f"📝 动作完成，等待下一个时间点...")
        
        except KeyboardInterrupt:
            print("\n⏹️ 用户中断序列执行")
        except Exception as e:
            print(f"\n❌ 序列执行出错: {e}")
        finally:
            self.running = False
            print("\n🏁 序列执行结束")
    
    def stop_sequence(self):
        """停止序列执行"""
        self.running = False
        
        # 停止所有控制器
        try:
            if self.vehicle_controller:
                self.vehicle_controller.stop()
            
            if self.lift_controller:
                self.lift_controller.stop()
            
            if self.gimbal_controller:
                self.gimbal_controller.close(disable_motors=self.disable_motors_on_exit)
                
        except Exception as e:
            print(f"⚠️ 停止控制器时出错: {e}")
    
    def __enter__(self):
        """上下文管理器入口"""
        self.initialize_controllers()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """上下文管理器出口"""
        self.stop_sequence()


def main():
    """主函数"""
    if len(sys.argv) < 2:
        print("使用方法: python3 sequence_executor.py <sequence_file.json> [选项]")
        print("示例: python3 sequence_executor.py SequenceExample.json")
        print("\n日志控制选项:")
        print("  --log-lift-off           关闭升降系统日志")
        print("  --log-lift-detail-off    关闭升降详细日志（位置反馈等）")
        print("  --log-gimbal-off         关闭云台系统日志")
        print("  --log-vehicle-off        关闭车辆系统日志")
        print("  --log-vehicle-detail-off 关闭车辆详细日志（转向详情等）")
        print("  --log-common-off         关闭通用系统日志")
        print("  --log-can-off            关闭CAN通信日志")
        print("  --log-motor-off          关闭电机控制日志")
        print("  --log-all-off            关闭所有模块日志")
        print("  --log-quiet              静默模式（只显示错误和成功）")
        print("  --debug                  开启调试日志")
        print("\n电机控制选项:")
        print("  --disable-motors    程序结束时禁用所有电机（默认保持使能）")
        sys.exit(1)
    
    # 配置日志系统
    configure_logs_from_args()
    
    sequence_file = sys.argv[1]
    
    # 检查是否要在退出时禁用电机
    disable_motors_on_exit = '--disable-motors' in sys.argv
    if disable_motors_on_exit:
        print("⚠️ 程序结束时将禁用所有电机")
    else:
        print("✅ 程序结束时将保持电机使能状态")
    
    if not os.path.exists(sequence_file):
        log_error(f"序列文件不存在: {sequence_file}")
        sys.exit(1)
    
    print(f"🎬 数据采集车序列执行器")
    print(f"📁 序列文件: {sequence_file}")
    
    # 显示当前日志配置
    show_log_config()
    print()
    
    try:
        with SequenceExecutor(sequence_file, disable_motors_on_exit) as executor:
            executor.run_sequence()
    except KeyboardInterrupt:
        print("\n👋 程序被用户中断")
    except Exception as e:
        log_error(f"程序执行失败: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()