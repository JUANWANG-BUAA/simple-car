#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据采集车交互软件
Data Collection Vehicle Control Software
"""
import can
import struct
import time
import socket
import subprocess
import sys
import math
import threading
import json
import os
import random
from typing import List, Optional
from PyQt6.QtWidgets import (QApplication, QMainWindow, QVBoxLayout, QHBoxLayout, 
                             QWidget, QLabel, QLineEdit, QPushButton, QTextEdit,
                             QGroupBox, QGridLayout, QMessageBox, QFrame, QComboBox, QTabWidget)
from PyQt6.QtCore import QTimer, Qt, pyqtSignal, QThread

os.environ['PYTHONIOENCODING'] = 'utf-8'

try:
    from upDown import CANController  # 导入CAN控制器类
except ImportError:
    print("⚠️ 未找到upDown模块，将使用模拟CAN控制器")
    CANController = None

try:
    from damiao import DmActData, MotorController,DM_Motor_Type,Control_Mode,Control_Mode_Code  # 导入电机控制器类
except ImportError:
    print("⚠️ 未找到damiao模块，将使用模拟电机控制器")
    # 创建模拟的枚举和类
    class DM_Motor_Type:
        DM10010L = "DM10010L"
    
    class Control_Mode:
        POS_VEL_MODE = "POS_VEL_MODE"
    
    class Control_Mode_Code:
        pass
    
    class DmActData:
        def __init__(self, motor_type, control_mode, can_id, mst_id):
            self.motor_type = motor_type
            self.control_mode = control_mode
            self.CAN_ID = can_id
            self.MST_ID = mst_id
            # 为了兼容性，同时设置其他可能的属性名
            self.can_id = can_id
            self.mst_id = mst_id
    
    MotorController = None
if 0:
    import debugpy
    debugpy.listen(('0.0.0.0', 7777))
    print("Waiting for debugger attach")
    debugpy.wait_for_client()
    debugpy.breakpoint()
    print('break on this line')

class SimulatedCANMessage:
    """模拟CAN消息类"""
    def __init__(self, arbitration_id=0x18C4EBEF):
        self.arbitration_id = arbitration_id
        self.data = [0] * 8
        self.timestamp = time.time()
        
    def simulate_remote_control(self):
        """模拟遥控器输入数据"""
        # 模拟摇杆数据 (2048为中性位置)
        lr_joystick = 2048 + random.randint(-500, 500)  # 左右摇杆
        ud_joystick = 2048 + random.randint(-500, 500)  # 上下摇杆
        
        # 将摇杆数据编码到CAN消息中
        self.data[0] = lr_joystick & 0xFF
        self.data[1] = (lr_joystick >> 8) & 0x0F | ((ud_joystick & 0x0F) << 4)
        self.data[2] = (ud_joystick >> 4) & 0xFF
        
        # 模拟按键状态
        if random.random() < 0.1:  # 10%概率按下左键
            self.data[4] |= 0x01
        else:
            self.data[4] &= 0xFE
            
        if random.random() < 0.1:  # 10%概率按下右键
            self.data[5] |= 0x70
        else:
            self.data[5] &= 0x8F
            
        return self


class SimulatedCANBus:
    """模拟CAN总线类"""
    def __init__(self, interface='socketcan', channel='can2', baudrate=500000):
        self.interface = interface
        self.channel = channel
        self.baudrate = baudrate
        self.is_simulation = True
        self.message_generator = SimulatedCANMessage()
        
    def recv(self, timeout=0.01):
        """模拟接收CAN消息"""
        time.sleep(timeout)  # 模拟接收延迟
        
        # 80%概率返回消息，20%概率返回None（模拟没有消息的情况）
        if random.random() < 0.8:
            return self.message_generator.simulate_remote_control()
        else:
            return None
            
    def shutdown(self):
        """模拟关闭总线"""
        pass


class SimulatedMotorController:
    """模拟电机控制器类"""
    def __init__(self, device_key, motor_configs, can_channel, bitrate):
        self.device_key = device_key
        self.motor_configs = motor_configs
        self.can_channel = can_channel
        self.bitrate = bitrate
        self.motor_positions = {}
        self.motor_velocities = {}
        self.motor_torques = {}
        
        # 初始化电机状态
        for config in motor_configs:
            # 尝试不同的属性名，确保兼容性
            can_id = None
            if hasattr(config, 'CAN_ID'):
                can_id = config.CAN_ID
            elif hasattr(config, 'can_id'):
                can_id = config.can_id
            else:
                # 如果都没有，尝试从构造函数参数中获取
                print(f"⚠️ 无法获取电机配置的CAN ID，使用默认值")
                can_id = 0x001  # 默认值
                
            self.motor_positions[can_id] = 0.0
            self.motor_velocities[can_id] = 0.0
            self.motor_torques[can_id] = 0.0
            print(f"🔧 模拟电机 {can_id:#x} 已初始化")
    
    def control_pos_vel(self, can_id, position, velocity):
        """模拟位置速度控制"""
        self.motor_positions[can_id] = position
        self.motor_velocities[can_id] = velocity
        # 模拟一些扭矩反馈
        self.motor_torques[can_id] = random.uniform(-0.1, 0.1)
        
    def get_motor_status(self, can_id):
        """模拟获取电机状态"""
        if can_id in self.motor_positions:
            # 添加一些随机噪声模拟真实传感器
            position_noise = random.uniform(-0.01, 0.01)
            velocity_noise = random.uniform(-0.005, 0.005)
            torque_noise = random.uniform(-0.02, 0.02)
            
            return {
                'position': self.motor_positions[can_id] + position_noise,
                'velocity': self.motor_velocities[can_id] + velocity_noise,
                'torque': self.motor_torques[can_id] + torque_noise
            }
        return None
        
    def cleanCMD(self):
        """模拟清除命令"""
        for can_id in self.motor_velocities:
            self.motor_velocities[can_id] = 0.0
            
    def close(self):
        """模拟关闭控制器"""
        pass


class SimulatedCANController:
    """模拟升降CAN控制器类"""
    def __init__(self, can_channel, bitrate, enable_tcp=False):
        self.can_channel = can_channel
        self.bitrate = bitrate
        self.enable_tcp = enable_tcp
        self.initialized = True
        self.position = 0.0  # 当前位置（脉冲数）
        self.is_moving = False
        self.move_direction = 0  # 1: 上升, -1: 下降, 0: 停止
        
    def start(self):
        """模拟启动"""
        return True
        
    def stop(self):
        """模拟停止"""
        pass
        
    def up(self, duration=0.01):
        """模拟上升"""
        self.is_moving = True
        self.move_direction = 1
        # 模拟位置变化 (假设速度为100000脉冲/秒)
        self.position += duration * 100000
        
    def down(self, duration=0.01):
        """模拟下降"""
        self.is_moving = True
        self.move_direction = -1
        # 模拟位置变化
        self.position -= duration * 100000
        self.position = max(0, self.position)  # 不能低于0
        
    def cleanCmd(self):
        """模拟清除命令"""
        self.is_moving = False
        self.move_direction = 0
        
    def query(self):
        """模拟查询位置"""
        # 添加一些随机噪声
        noise = random.uniform(-100, 100)
        return self.position + noise


class MotorStatusThread(QThread):
    """电机状态监测线程 - 独立获取电机状态数据"""
    status_updated = pyqtSignal(dict)  # 电机状态更新信号
    
    def __init__(self, controller, can_controller):
        super().__init__()
        self.running = True
        self.controller = controller
        self.can_controller = can_controller
        
        # 电机配置
        self.canid1, self.mstid1 = 0x001, 0x701  # 偏航角(Yaw)
        self.canid2, self.mstid2 = 0x002, 0x702  # 俯仰角(Pitch)
        self.canid3, self.mstid3 = 0x003, 0x703  # 翻滚角(Roll)
        
        # 升降状态
        self.lift_status = "停止"
        self.lift_position = 0.0  # 升降位置，单位：米
        
    def run(self):
        """线程主函数 - 持续获取电机状态"""
        print("电机状态监测线程已启动")
        while self.running:
            try:
                # 获取电机状态
                motor_status = {}
                for motor_id, motor_name in [(self.canid1, "偏航角(Yaw)"), 
                                            (self.canid2, "俯仰角(Pitch)"), 
                                            (self.canid3, "翻滚角(Roll)")]:
                    status = self.controller.get_motor_status(motor_id)
                    if status:
                        motor_status[motor_name] = {
                            'position': math.degrees(status['position']),
                            'velocity': status['velocity'],
                            'torque': status['torque']
                        }
                    else:
                        # 如果获取状态失败，使用默认值
                        motor_status[motor_name] = {
                            'position': 0.0,
                            'velocity': 0.0,
                            'torque': 0.0
                        }
                
                # 尝试获取升降位置
                try:
                    if self.can_controller and hasattr(self.can_controller, 'query'):
                        position = self.can_controller.query()
                        if position is not None:
                            # 将位置值转换为米（假设位置单位是毫米，需要转换为米）10000 pulse = 1毫米
                            self.lift_position = position / 10000.0 * 0.001  # 单位：米
                            print(f"升降位置: {self.lift_position}米")
                        else:
                            # 如果查询失败，使用默认值
                            self.lift_position = 0.0
                except Exception as e:
                    # 如果查询失败，保持当前位置不变
                    print(f"查询升降位置失败: {e}")
                
                # 添加升降状态
                motor_status['lift_status'] = self.lift_status
                motor_status['lift_position'] = self.lift_position
                
                # 发送状态更新信号
                self.status_updated.emit(motor_status)
                
                # 休眠一段时间，避免过于频繁的查询
                time.sleep(0.05)  # 20Hz更新频率
                
            except Exception as e:
                # 如果出现异常，继续运行但记录错误
                print(f"电机状态监测线程异常: {e}")
                time.sleep(0.1)
    
    def stop(self):
        """停止线程"""
        self.running = False
        self.wait()
        
    def update_lift_status(self, status):
        """更新升降状态"""
        self.lift_status = status


class MotorControlThread(QThread):
    """电机控制线程"""
    message_received = pyqtSignal(str)  # 消息接收信号
    status_updated = pyqtSignal(dict)   # 状态更新信号 - 新增
    presets_loaded = pyqtSignal(dict)   # 预设加载完成信号
    control_params_loaded = pyqtSignal(dict)  # 控制参数加载完成信号
    
    def __init__(self):
        super().__init__()
        self.running = True
        self.controller = None
        self.can_controller = None
        self.bus = None
        self.status_thread = None
        
        # 电机配置 - 按照要求调整CAN ID分配
        self.canid1, self.mstid1 = 0x001, 0x701  # 偏航角(Yaw)
        self.canid2, self.mstid2 = 0x002, 0x702  # 俯仰角(Pitch)
        self.canid3, self.mstid3 = 0x003, 0x703  # 翻滚角(Roll)
        
        # 控制参数 - 为每个电机设置不同的参数
        self.motor_params = {
            self.canid1: {  # 偏航角(Yaw)
                'angular_velocity': 0.15,  # 默认角速度
                'angle_increment': 0.01,   # 角度增量
                'max_angle': math.pi / 8,  # 最大角度 ±22.5度
                'min_angle': -math.pi / 8  # 最小角度 -22.5度
            },
            self.canid2: {  # 俯仰角(Pitch)
                'angular_velocity': 0.12,  # 默认角速度
                'angle_increment': 0.008,  # 角度增量
                'max_angle': math.pi / 12, # 最大角度 ±15度
                'min_angle': -math.pi / 12 # 最小角度 -15度
            },
            self.canid3: {  # 翻滚角(Roll)
                'angular_velocity': 0.1,   # 默认角速度
                'angle_increment': 0.015,  # 角度增量
                'max_angle': math.pi / 12,  # 最大角度 ±30度
                'min_angle': -math.pi / 12  # 最小角度 -30度
            }
        }
        
        # 当前角度状态
        self.current_angles = {
            self.canid1: 0.0,  # 偏航角(Yaw)当前角度
            self.canid2: 0.0,  # 俯仰角(Pitch)当前角度
            self.canid3: 0.0   # 翻滚角(Roll)当前角度
        }
        
        # 死区阈值
        self.dead_zone = 100
        
        # 预设参数
        self.presets = {
            'preset1': {
                'yaw_position': 0.0,
                'pitch_position': 0.0,
                'roll_position': 0.0,
                'lift_position': 0.0,
                'yaw_velocity': 0.15,
                'pitch_velocity': 0.12,
                'roll_velocity': 0.1
            },
            'preset2': {
                'yaw_position': 10.0,
                'pitch_position': 5.0,
                'roll_position': 5.0,
                'lift_position': 0.1,
                'yaw_velocity': 0.15,
                'pitch_velocity': 0.12,
                'roll_velocity': 0.1
            },
            'preset3': {
                'yaw_position': -10.0,
                'pitch_position': -5.0,
                'roll_position': -5.0,
                'lift_position': 0.2,
                'yaw_velocity': 0.15,
                'pitch_velocity': 0.12,
                'roll_velocity': 0.1
            },
            'preset4': {
                'yaw_position': 0.0,
                'pitch_position': 0.0,
                'roll_position': 0.0,
                'lift_position': 0.0,
                'yaw_velocity': 0.15,
                'pitch_velocity': 0.12,
                'roll_velocity': 0.1
            },
            'preset5': {
                'yaw_position': 0.0,
                'pitch_position': 0.0,
                'roll_position': 0.0,
                'lift_position': 0.0,
                'yaw_velocity': 0.15,
                'pitch_velocity': 0.12,
                'roll_velocity': 0.1
            },
            'preset6': {
                'yaw_position': 0.0,
                'pitch_position': 0.0,
                'roll_position': 0.0,
                'lift_position': 0.0,
                'yaw_velocity': 0.15,
                'pitch_velocity': 0.12,
                'roll_velocity': 0.1
            }
        }
        
        # 控制参数配置
        self.control_params = {
            'yaw': {
                'velocity': 0.15,
                'increment': 0.57,  # 角度增量，单位：度
                'min_angle': -22.5,
                'max_angle': 22.5
            },
            'pitch': {
                'velocity': 0.12,
                'increment': 0.46,  # 角度增量，单位：度
                'min_angle': -15,
                'max_angle': 15
            },
            'roll': {
                'velocity': 0.1,
                'increment': 0.86,  # 角度增量，单位：度
                'min_angle': -15,
                'max_angle': 15
            }
        }
        
        # 配置文件路径
        self.presets_file = "motor_presets.json"
        self.control_params_file = "motor_control_params.json"
        
    def load_presets(self):
        """从文件加载预设数据"""
        try:
            if os.path.exists(self.presets_file):
                with open(self.presets_file, 'r', encoding='utf-8') as f:
                    loaded_presets = json.load(f)
                    # 更新预设数据，但保持原有结构
                    for key in self.presets:
                        if key in loaded_presets:
                            self.presets[key].update(loaded_presets[key])
                    self.message_received.emit(f"预设数据已从 {self.presets_file} 加载")
                    return True
            else:
                self.message_received.emit("未找到预设配置文件，使用默认预设")
                return False
        except Exception as e:
            self.message_received.emit(f"加载预设数据失败: {e}")
            return False
    
    def save_presets(self):
        """保存预设数据到文件"""
        try:
            with open(self.presets_file, 'w', encoding='utf-8') as f:
                json.dump(self.presets, f, indent=4, ensure_ascii=False)
            self.message_received.emit(f"预设数据已保存到 {self.presets_file}")
            return True
        except Exception as e:
            self.message_received.emit(f"保存预设数据失败: {e}")
            return False
            
    def load_control_params(self):
        """从文件加载控制参数"""
        try:
            if os.path.exists(self.control_params_file):
                with open(self.control_params_file, 'r', encoding='utf-8') as f:
                    loaded_params = json.load(f)
                    # 更新控制参数
                    self.control_params.update(loaded_params)
                    self.message_received.emit(f"控制参数已从 {self.control_params_file} 加载")
                    return True
            else:
                self.message_received.emit("未找到控制参数配置文件，使用默认控制参数")
                return False
        except Exception as e:
            self.message_received.emit(f"加载控制参数失败: {e}")
            return False
            
    def save_control_params(self):
        """保存控制参数到文件"""
        try:
            with open(self.control_params_file, 'w', encoding='utf-8') as f:
                json.dump(self.control_params, f, indent=4, ensure_ascii=False)
            self.message_received.emit(f"控制参数已保存到 {self.control_params_file}")
            return True
        except Exception as e:
            self.message_received.emit(f"保存控制参数失败: {e}")
            return False
        
    def configure_can2(self, simulation_mode=False):
        """配置can2接口"""
        if simulation_mode:
            self.message_received.emit("🔧 模拟模式: 跳过can2配置")
            self.message_received.emit("🔧 模拟模式: can2接口已模拟启动")
            return True
            
        try:
            # 关闭can2接口
            subprocess.run(["sudo", "ifconfig", "can2", "down"], check=True)
            self.message_received.emit("can2接口已关闭")
        
            # 设置can2波特率为500k
            subprocess.run(["sudo", "ip", "link", "set", "can2", "type", "can", "bitrate", "500000"], check=True)
            self.message_received.emit("can2波特率设置为500k")
        
            # 启动can2接口
            subprocess.run(["sudo", "ifconfig", "can2", "up"], check=True)
            self.message_received.emit("can2接口已启动")
        
            return True
        except subprocess.CalledProcessError as e:
            self.message_received.emit(f"配置can2时出错: {e}")
            self.message_received.emit("🔧 自动启用模拟模式")
            return False
        except PermissionError:
            self.message_received.emit("需要root权限配置CAN接口! 请使用sudo运行此程序.")
            self.message_received.emit("🔧 自动启用模拟模式")
            return False

    def parse_can_signal(self, data: List[int], start_bit: int, length: int, signed: bool = False) -> int:
        """解析CAN信号（支持任意位起始位置）"""
        # 将数据转换为64位整数
        raw_value = 0
        for i in range(8):
            raw_value |= (data[i] << (8 * i))

        # 计算信号在64位中的起始位置
        bit_start = start_bit
        bit_end = start_bit + length
        mask = (1 << length) - 1

        # 提取指定位
        signal_value = (raw_value >> bit_start) & mask

        # 处理有符号值
        if signed and (signal_value & (1 << (length - 1))):
            signal_value -= (1 << length)

        return signal_value

    def run(self):
        """线程主函数"""
        # 配置can2接口
        simulation_mode = False
        if not self.configure_can2():
            simulation_mode = True
            self.message_received.emit("⚠️ can2配置失败，启用模拟模式")

        # 初始化can2接口
        try:
            if simulation_mode:
                self.bus = SimulatedCANBus(interface='socketcan', channel='can2', baudrate=500000)
                self.message_received.emit("🔧 模拟模式: 正在模拟监听can2上的0x18C4EBEF消息...")
            else:
                self.bus = can.interface.Bus(interface='socketcan', channel='can2', baudrate=500000)
                self.message_received.emit("正在监听can2上的0x18C4EBEF消息...")
        except can.CanError as e:
            self.message_received.emit(f"初始化can2失败: {e}")
            self.message_received.emit("🔧 启用模拟模式")
            simulation_mode = True
            self.bus = SimulatedCANBus(interface='socketcan', channel='can2', baudrate=500000)

        # 初始化CAN1控制器
        can_channel = "can1"
        bitrate = 250000
        
        if simulation_mode or CANController is None:
            self.can_controller = SimulatedCANController(
                can_channel=can_channel,
                bitrate=bitrate,
                enable_tcp=False
            )
            self.message_received.emit("🔧 模拟模式: 升降CAN控制器已模拟启动")
        else:
            self.can_controller = CANController(
                can_channel=can_channel,
                bitrate=bitrate,
                enable_tcp=False
            )  

            if not self.can_controller.start():
                self.message_received.emit("CAN控制器启动失败，启用模拟模式")
                simulation_mode = True
                self.can_controller = SimulatedCANController(
                    can_channel=can_channel,
                    bitrate=bitrate,
                    enable_tcp=False
                )

        if not self.can_controller.initialized:
            self.message_received.emit("CAN控制器初始化失败，启用模拟模式")
            simulation_mode = True
            self.can_controller = SimulatedCANController(
                can_channel=can_channel,
                bitrate=bitrate,
                enable_tcp=False
            )

        self.message_received.emit("CAN控制器初始化成功")

        # 初始化电机控制器
        motor_configs = [
            DmActData(DM_Motor_Type.DM10010L, Control_Mode.POS_VEL_MODE, self.canid1, self.mstid1),
            DmActData(DM_Motor_Type.DM10010L, Control_Mode.POS_VEL_MODE, self.canid2, self.mstid2),
            DmActData(DM_Motor_Type.DM10010L, Control_Mode.POS_VEL_MODE, self.canid3, self.mstid3)
        ]
        
        if simulation_mode or MotorController is None:
            self.controller = SimulatedMotorController("simulation_key", motor_configs, 'can3', 250000)
            self.message_received.emit("🔧 模拟模式: 三个电机控制器已模拟初始化")
        else:
            try:
                self.controller = MotorController("1CE4A0B5880DF4F43B274D9975DAB065", motor_configs, 'can3', 250000)
                self.message_received.emit("三个电机控制器初始化成功")
            except Exception as e:
                self.message_received.emit(f"电机控制器初始化失败: {e}，启用模拟模式")
                simulation_mode = True
                self.controller = SimulatedMotorController("simulation_key", motor_configs, 'can3', 250000)
        
        # 加载预设数据和控制参数
        self.load_presets()
        self.load_control_params()
        
        # 发送预设数据和控制参数到GUI
        self.presets_loaded.emit(self.presets)
        self.control_params_loaded.emit(self.control_params)
        
        # 应用加载的控制参数
        self.apply_control_params()

        # 上电初始化到0点位置
        self.message_received.emit("上电初始化，所有电机回到0点位置...")
        self.controller.control_pos_vel(self.canid1, 0.0, self.motor_params[self.canid1]['angular_velocity'])
        self.controller.control_pos_vel(self.canid2, 0.0, self.motor_params[self.canid2]['angular_velocity'])
        self.controller.control_pos_vel(self.canid3, 0.0, self.motor_params[self.canid3]['angular_velocity'])
        time.sleep(2)
        self.message_received.emit("所有电机已回到0点位置")

        # 启动电机状态监测线程
        self.status_thread = MotorStatusThread(self.controller, self.can_controller)
        # 连接状态线程的信号到控制线程的信号
        self.status_thread.status_updated.connect(self.status_updated)
        self.status_thread.start()
        if simulation_mode:
            self.message_received.emit("🔧 模拟模式: 电机状态监测线程已启动")
        else:
            self.message_received.emit("电机状态监测线程已启动")

        # 主循环 - 只处理控制逻辑
        try:
            while self.running:
                # 接收CAN消息，使用较短超时时间避免阻塞
                msg = self.bus.recv(timeout=0.01)  # 10ms超时
                
                if msg and msg.arbitration_id == 0x18C4EBEF:
                    # 解析遥控器信号
                    lr_joystick = self.parse_can_signal(msg.data, 0, 12)
                    ud_joystick = self.parse_can_signal(msg.data, 12, 12)
                
                    # 解析按键状态
                    byte4 = msg.data[4]
                    byte5 = msg.data[5]
                
                    # 左按键在字节4的最低位
                    l_button = byte4 & 0x01
                
                    # 右按键：检查字节5的位4-6
                    r_button = (byte5 & 0x70) == 0x70
                
                    # 应用死区过滤
                    if abs(lr_joystick - 2048) < self.dead_zone:
                        lr_joystick = 2048
                    if abs(ud_joystick - 2048) < self.dead_zone:
                        ud_joystick = 2048
                
                    # 根据按键状态切换控制模式
                    if l_button and r_button:
                        # 同时按下左键和右键 - 所有电机回到初始状态
                        self.current_angles[self.canid1] = 0.0
                        self.current_angles[self.canid2] = 0.0
                        self.current_angles[self.canid3] = 0.0
                        
                        # 发送控制命令使所有电机回到0点
                        self.controller.control_pos_vel(self.canid1, 0.0, self.motor_params[self.canid1]['angular_velocity'])
                        self.controller.control_pos_vel(self.canid2, 0.0, self.motor_params[self.canid2]['angular_velocity'])
                        self.controller.control_pos_vel(self.canid3, 0.0, self.motor_params[self.canid3]['angular_velocity'])
                        
                        # 记录回零操作
                        if simulation_mode:
                            self.message_received.emit("🔧 模拟模式: 左键和右键同时按下，所有电机回到初始位置")
                        else:
                            self.message_received.emit("左键和右键同时按下，所有电机回到初始位置")
                    
                    # 根据按键状态切换控制模式（只有当不是同时按下时）
                    elif r_button:
                        # 右键按下 - 控制整体高度和倾斜
                        height = ((ud_joystick - 2048) * 100) / 2048.0
                        tilt = ((lr_joystick - 2048) * 100) / 2048.0
                    
                        height = max(min(height, 100), -100)
                        tilt = max(min(tilt, 100), -100)
                    
                        # 获取翻滚角(Roll)电机的参数
                        params = self.motor_params[self.canid3]
                        
                        # 控制翻滚角(Roll)电机
                        if (100+tilt) > 50:
                            self.current_angles[self.canid3] += params['angle_increment']
                        elif (100+tilt) < 50:
                            self.current_angles[self.canid3] -= params['angle_increment']
                    
                        self.current_angles[self.canid3] = max(min(self.current_angles[self.canid3], params['max_angle']), params['min_angle'])
                        self.controller.control_pos_vel(self.canid3, self.current_angles[self.canid3], params['angular_velocity'])
                    
                        # 控制升降
                        if (100.0+height) > 50:
                            self.can_controller.up(duration=0.01)
                            if self.status_thread:
                                self.status_thread.update_lift_status("上升")
                        elif (100.0+height) < 50:
                            self.can_controller.down(duration=0.01)
                            if self.status_thread:
                                self.status_thread.update_lift_status("下降")
                        else:
                            self.can_controller.cleanCmd()
                            if self.status_thread:
                                self.status_thread.update_lift_status("停止")
                    
                    elif l_button:
                        # 左键按下 - 控制俯仰和偏航
                        pitch = ((2048 - ud_joystick) * 100) / 2048.0
                        yaw = ((lr_joystick - 2048) * 100) / 2048.0
                    
                        pitch = max(min(pitch, 100), -100)
                        yaw = max(min(yaw, 100), -100)
                    
                        # 获取偏航角(Yaw)和俯仰角(Pitch)电机的参数
                        params_yaw = self.motor_params[self.canid1]
                        params_pitch = self.motor_params[self.canid2]
                        
                        # 控制俯仰角(Pitch)和偏航角(Yaw)
                        if pitch > 50:
                            self.current_angles[self.canid2] += params_pitch['angle_increment']
                        elif pitch < 50:
                            self.current_angles[self.canid2] -= params_pitch['angle_increment']
                    
                        if (100+yaw) > 50:
                            self.current_angles[self.canid1] += params_yaw['angle_increment']
                        elif (100+yaw) < 50:
                            self.current_angles[self.canid1] -= params_yaw['angle_increment']
                    
                        self.current_angles[self.canid1] = max(min(self.current_angles[self.canid1], params_yaw['max_angle']), params_yaw['min_angle'])
                        self.current_angles[self.canid2] = max(min(self.current_angles[self.canid2], params_pitch['max_angle']), params_pitch['min_angle'])
                    
                        self.controller.control_pos_vel(self.canid2, self.current_angles[self.canid2], params_pitch['angular_velocity'])
                        self.controller.control_pos_vel(self.canid1, self.current_angles[self.canid1], params_yaw['angular_velocity'])
                
                # 即使没有收到CAN消息，也要确保状态线程继续运行
                # 状态线程会独立更新状态，这里不需要额外处理
                
        except Exception as e:
            self.message_received.emit(f"控制线程异常: {e}")
        finally:
            # 清理资源（保持电机使能状态）
            if self.status_thread:
                self.status_thread.stop()
            if self.can_controller:
                self.can_controller.stop()
            # 注意：不调用 controller.close() 以保持电机使能状态
            # if self.controller:
            #     self.controller.close()
            if self.bus:
                self.bus.shutdown()

    def stop(self):
        """停止线程（保持电机使能状态）"""
        self.running = False
        if self.status_thread:
            self.status_thread.stop()
        # 注意：不等待线程结束，避免触发finally中的清理代码
        # self.wait()
        
    def set_angular_velocity(self, motor_id, velocity):
        """设置指定电机的角速度"""
        if motor_id in self.motor_params:
            self.motor_params[motor_id]['angular_velocity'] = velocity
        
    def set_angle_increment(self, motor_id, increment):
        """设置指定电机的角度增量"""
        if motor_id in self.motor_params:
            self.motor_params[motor_id]['angle_increment'] = increment
        
    def set_angle_limits(self, motor_id, min_angle, max_angle):
        """设置指定电机的角度限制"""
        if motor_id in self.motor_params:
            self.motor_params[motor_id]['min_angle'] = math.radians(min_angle)
            self.motor_params[motor_id]['max_angle'] = math.radians(max_angle)
            
    def update_control_params(self, params):
        """更新控制参数"""
        self.control_params = params
        # 应用新的控制参数
        self.apply_control_params()
        # 保存到文件
        self.save_control_params()
        self.message_received.emit("控制参数已更新并保存")
        
    def apply_control_params(self):
        """应用控制参数到电机参数"""
        # 偏航角(Yaw)电机
        self.set_angular_velocity(self.canid1, self.control_params['yaw']['velocity'])
        self.set_angle_increment(self.canid1, math.radians(self.control_params['yaw']['increment']))
        self.set_angle_limits(self.canid1, self.control_params['yaw']['min_angle'], self.control_params['yaw']['max_angle'])
        
        # 俯仰角(Pitch)电机
        self.set_angular_velocity(self.canid2, self.control_params['pitch']['velocity'])
        self.set_angle_increment(self.canid2, math.radians(self.control_params['pitch']['increment']))
        self.set_angle_limits(self.canid2, self.control_params['pitch']['min_angle'], self.control_params['pitch']['max_angle'])
        
        # 翻滚角(Roll)电机
        self.set_angular_velocity(self.canid3, self.control_params['roll']['velocity'])
        self.set_angle_increment(self.canid3, math.radians(self.control_params['roll']['increment']))
        self.set_angle_limits(self.canid3, self.control_params['roll']['min_angle'], self.control_params['roll']['max_angle'])

    def direct_lift_control(self, target_height):
        """直接控制升降高度，参考 sequence_executor.py 的逻辑"""
        try:
            # current_height = getattr(self, 'current_lift_height', 0.0)
            height_diff = target_height
            speed = 1000  # 默认速度
            duration = 10.0  # 可根据距离动态调整
            if self.can_controller:
                if height_diff > 0:
                    self.can_controller.up(duration=duration, distance=int(abs(height_diff * 1000000)), speed=speed)
                else:
                    self.can_controller.down(duration=duration, distance=int(abs(height_diff * 1000000)), speed=speed)
                print(f"升降机移动到高度: {target_height:.2f}m，速度: {speed}")
                # self.current_lift_height = target_height
            else:
                print(f"[模拟] 升降机移动到高度: {target_height:.2f}m")
                # self.current_lift_height = target_height
        except Exception as e:
            print(f"升降控制失败: {e}")


    def execute_preset(self, preset_name):
        """执行预设动作（升降采用upDown.py新逻辑）"""
        if preset_name in self.presets:
            preset = self.presets[preset_name]
            # 转换为弧度
            yaw_target = math.radians(preset['yaw_position'])
            pitch_target = math.radians(preset['pitch_position'])
            roll_target = math.radians(preset['roll_position'])
            # 设置电机位置
            self.controller.control_pos_vel(self.canid1, yaw_target, preset['yaw_velocity'])
            self.controller.control_pos_vel(self.canid2, pitch_target, preset['pitch_velocity'])
            self.controller.control_pos_vel(self.canid3, roll_target, preset['roll_velocity'])
            # 更新当前角度状态
            self.current_angles[self.canid1] = yaw_target
            self.current_angles[self.canid2] = pitch_target
            self.current_angles[self.canid3] = roll_target
            # 升降目标
            lift_target = preset['lift_position']
            current_lift = self.status_thread.lift_position if self.status_thread else 0.0
            tolerance = 0.001  # 1毫米容差

             # 获取预设升降高度并调用 direct_lift_control
            try:
                if lift_target is not None:
                    self.direct_lift_control(lift_target)
            except Exception as e:
                print(f"预设升降高度解析失败: {e}")
            # 只发一次up/down命令，然后循环查询到位
            # if abs(current_lift - lift_target) > tolerance:
            #     if lift_target > current_lift:
            #         self.can_controller.up(duration=2.0)  # duration可适当设置
            #         if self.status_thread:
            #             self.status_thread.update_lift_status("上升")
            #         self.message_received.emit(f"升降杆上升: 当前高度{current_lift:.3f}m, 目标高度{lift_target:.3f}m")
            #     else:
            #         self.can_controller.down(duration=2.0)
            #         if self.status_thread:
            #             self.status_thread.update_lift_status("下降")
            #         self.message_received.emit(f"升降杆下降: 当前高度{current_lift:.3f}m, 目标高度{lift_target:.3f}m")
            #     # 查询到位
            #     start_time = time.time()
            #     timeout = 10.0
            #     while time.time() - start_time < timeout:
            #         pos = self.can_controller.query()
            #         if pos is not None:
            #             pos_m = pos / 10000.0 * 0.001
            #             if abs(pos_m - lift_target) <= tolerance:
            #                 self.message_received.emit(f"升降杆已到目标位置: {pos_m:.3f}m")
            #                 break
            #         time.sleep(0.2)
            #     self.can_controller.cleanCmd()
            #     if self.status_thread:
            #         self.status_thread.update_lift_status("停止")
            else:
                self.can_controller.cleanCmd()
                if self.status_thread:
                    self.status_thread.update_lift_status("停止")
                self.message_received.emit(f"升降杆已在目标位置: {current_lift:.3f}m")
            self.message_received.emit(f"执行预设 {preset_name}: Yaw={preset['yaw_position']}°, Pitch={preset['pitch_position']}°, Roll={preset['roll_position']}°, 升降={preset['lift_position']}m")
            
    def update_preset(self, preset_name, preset_data):
        """更新预设参数"""
        if preset_name in self.presets:
            self.presets[preset_name] = preset_data
            # 保存到文件
            self.save_presets()
            self.message_received.emit(f"预设 {preset_name} 已更新并保存")


class MotorControlGUI(QMainWindow):
    """数据采集车交互软件GUI界面"""
    
    def __init__(self):
        super().__init__()
        self.control_thread = None
        self.motor_status = {}  # 初始化电机状态字典
        self.init_ui()
        self.start_control_thread()
        
    def init_ui(self):
        # 统一样式变量，确保所有标签都能引用
        label_style = "font-size: 16px; padding: 2px 12px; min-width: 120px; letter-spacing: 2px;"
        value_style = "font-size: 16px; padding: 2px 12px; min-width: 60px; text-align: right;"
        unit_style = "font-size: 16px; padding: 2px 6px; min-width: 30px; color: #888;"
        # 修复 central_widget 未定义问题
        # central_widget = QWidget()
        # self.setCentralWidget(central_widget)
        # self.setWindowTitle("数据采集车交互软件")
        # self.setGeometry(100, 100, 1280, 600)  # 更适合小屏幕
        # self.setWindowFlags(
        #     Qt.WindowType.Window |
        #     Qt.WindowType.WindowMinimizeButtonHint |
        #     Qt.WindowType.WindowMaximizeButtonHint |
        #     Qt.WindowType.WindowCloseButtonHint
        # )
        # # 主布局优化：标题栏+标签页
        # main_layout = QVBoxLayout()
        # main_layout.setContentsMargins(10, 10, 10, 10)
        # main_layout.setSpacing(8)
        # central_widget.setLayout(main_layout)

        # # 初始化 tab_widget 并添加到主布局
        # self.tab_widget = QTabWidget()
        # self.tab_widget.setStyleSheet("QTabWidget::pane { border: 1px solid #bdc3c7; background-color: #ecf0f1; } QTabWidget::tab-bar { alignment: left; } QTabBar::tab { background-color: #95a5a6; color: white; padding: 6px 14px; margin-right: 2px; border-top-left-radius: 4px; border-top-right-radius: 4px; font-weight: bold; font-size: 13px; } QTabBar::tab:selected { background-color: #3498db; } QTabBar::tab:hover { background-color: #7f8c8d; }")
        # main_layout.addWidget(self.tab_widget)


        # 修复 central_widget 未定义问题
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        # 使用英文标题
        self.setWindowTitle("Data Collection Vehicle Control System")
        self.setGeometry(100, 100, 1280, 600)  # 更适合小屏幕
        self.setWindowFlags(
            Qt.WindowType.Window |
            Qt.WindowType.WindowMinimizeButtonHint |
            Qt.WindowType.WindowMaximizeButtonHint |
            Qt.WindowType.WindowCloseButtonHint
        )
        # 主布局优化：标题栏+标签页
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(8)
        central_widget.setLayout(main_layout)
        # 标题栏
        title_layout = QHBoxLayout()
        title_layout.setContentsMargins(0, 0, 0, 0)
        title_layout.setSpacing(6)
        # title_label = QLabel("数据采集车交互软件")
        # title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        # title_label.setStyleSheet("font-size: 22px; font-weight: bold; color: #2c3e50; padding: 8px; background-color: #ecf0f1; border-bottom: 2px solid #bdc3c7; margin: 0px;")
        # title_layout.addWidget(title_label)
        # self.minimize_btn = QPushButton("─")
        # self.minimize_btn.setFixedSize(32, 24)
        # self.minimize_btn.setStyleSheet("background-color: #95a5a6; color: white; border: none; border-radius: 4px; font-size: 16px; font-weight: bold; margin: 2px;")
        # self.minimize_btn.clicked.connect(self.showMinimized)
        # title_layout.addWidget(self.minimize_btn)
        # self.close_btn = QPushButton("✕")
        # self.close_btn.setFixedSize(32, 24)
        # self.close_btn.setStyleSheet("background-color: #e74c3c; color: white; border: none; border-radius: 4px; font-size: 16px; font-weight: bold; margin: 2px;")
        # self.close_btn.clicked.connect(self.close)
        # title_layout.addWidget(self.close_btn)
        title_container = QWidget()
        title_container.setLayout(title_layout)
        title_container.setStyleSheet("background-color: #ecf0f1; border-bottom: 2px solid #bdc3c7;")
        main_layout.addWidget(title_container)
        # 标签页布局
        self.tab_widget = QTabWidget()
        self.tab_widget.setStyleSheet("QTabWidget::pane { border: 1px solid #bdc3c7; background-color: #ecf0f1; } QTabWidget::tab-bar { alignment: left; } QTabBar::tab { background-color: #95a5a6; color: white; padding: 6px 14px; margin-right: 2px; border-top-left-radius: 4px; border-top-right-radius: 4px; font-weight: bold; font-size: 13px; } QTabBar::tab:selected { background-color: #3498db; } QTabBar::tab:hover { background-color: #7f8c8d; }")
        main_layout.addWidget(self.tab_widget)

        # 确保 tab_widget 初始化在所有 tab 添加之前
        self.tab_widget = QTabWidget()
        self.tab_widget.setStyleSheet("QTabWidget::pane { border: 1px solid #bdc3c7; background-color: #ecf0f1; } QTabWidget::tab-bar { alignment: left; } QTabBar::tab { background-color: #95a5a6; color: white; padding: 6px 14px; margin-right: 2px; border-top-left-radius: 4px; border-top-right-radius: 4px; font-weight: bold; font-size: 13px; } QTabBar::tab:selected { background-color: #3498db; } QTabBar::tab:hover { background-color: #7f8c8d; }")
        main_layout.addWidget(self.tab_widget)

        # 新增“录制与回放”标签页
        record_tab = QWidget()
        record_layout = QVBoxLayout()
        record_tab.setLayout(record_layout)

        record_btn = QPushButton("record launcher")
        record_btn.setStyleSheet(self.button_style())
        record_btn.clicked.connect(lambda: subprocess.Popen(["gnome-terminal", "--", "bash", "-c", "/home/nvidia/record.sh; exec bash"]))
        record_layout.addWidget(record_btn)

        replay_btn = QPushButton("replay launcher")
        replay_btn.setStyleSheet(self.button_style())
        replay_btn.clicked.connect(lambda: subprocess.Popen(["gnome-terminal", "--", "bash", "-c", "/home/nvidia/replay.sh; exec bash"]))
        record_layout.addWidget(replay_btn)

    # ...已移除最后一个“录制与回放”tab...

        # 系统监控tab内容
        monitor_tab = QWidget()
        monitor_layout = QHBoxLayout()
        monitor_tab.setLayout(monitor_layout)
        
        # 第一列 - 位置状态
        column1_layout = QVBoxLayout()
        column1_widget = QWidget()
        column1_widget.setLayout(column1_layout)
        # 移除宽度限制，让三列等宽
        
        # 当前位置状态组
        position_group = QGroupBox("当前位置状态")
        position_group.setStyleSheet(self.group_box_style())
        position_layout = QGridLayout()
        
        # 升降状态显示
        self.lift_status_label = QLabel("升降状态: 停止")
        self.lift_position_label = QLabel("升降高度: 0.00 m")
        position_layout.addWidget(QLabel("升降系统:"), 0, 0)
        position_layout.addWidget(self.lift_status_label, 0, 1)
        position_layout.addWidget(self.lift_position_label, 1, 1)

        # 增加车辆电池SOC等信息显示（定时刷新）
        # 电池基本信息（电压、电流、剩余容量）
        self.voltage_label = QLabel("电池电压:")
        self.voltage_label.setStyleSheet(label_style)
        self.voltage_value = QLabel("N/A")
        self.voltage_value.setStyleSheet(value_style)
        self.voltage_unit = QLabel("V")
        self.voltage_unit.setStyleSheet(unit_style)
        position_layout.addWidget(self.voltage_label, 7, 0)
        position_layout.addWidget(self.voltage_value, 7, 1)
        position_layout.addWidget(self.voltage_unit, 7, 2)

        self.current_label = QLabel("电池电流:")
        self.current_label.setStyleSheet(label_style)
        self.current_value = QLabel("N/A")
        self.current_value.setStyleSheet(value_style)
        self.current_unit = QLabel("A")
        self.current_unit.setStyleSheet(unit_style)
        position_layout.addWidget(self.current_label, 8, 0)
        position_layout.addWidget(self.current_value, 8, 1)
        position_layout.addWidget(self.current_unit, 8, 2)

        self.capacity_label = QLabel("剩余容量:")
        self.capacity_label.setStyleSheet(label_style)
        self.capacity_value = QLabel("N/A")
        self.capacity_value.setStyleSheet(value_style)
        self.capacity_unit = QLabel("Ah")
        self.capacity_unit.setStyleSheet(unit_style)
        position_layout.addWidget(self.capacity_label, 9, 0)
        position_layout.addWidget(self.capacity_value, 9, 1)
        position_layout.addWidget(self.capacity_unit, 9, 2)
        # 优化显示为两列，彻底避免字符重叠
        label_style = "font-size: 16px; padding: 2px 12px; min-width: 120px; letter-spacing: 2px;"
        value_style = "font-size: 16px; padding: 2px 12px; min-width: 60px; text-align: right;"
        unit_style = "font-size: 16px; padding: 2px 6px; min-width: 30px; color: #888;"

        self.soc_label = QLabel("  ")
        self.soc_label.setStyleSheet(label_style)
        self.soc_value = QLabel("  ")
        self.soc_value.setStyleSheet(value_style)
        self.soc_unit = QLabel("%")
        self.soc_unit.setStyleSheet(unit_style)
        position_layout.addWidget(self.soc_label, 3, 0)
        position_layout.addWidget(self.soc_value, 3, 1)
        position_layout.addWidget(self.soc_unit, 3, 2)

        self.high_temp_label = QLabel("  ")
        self.high_temp_label.setStyleSheet(label_style)
        self.high_temp_value = QLabel("  ")
        self.high_temp_value.setStyleSheet(value_style)
        self.high_temp_unit = QLabel("℃")
        self.high_temp_unit.setStyleSheet(unit_style)
        position_layout.addWidget(self.high_temp_label, 4, 0)
        position_layout.addWidget(self.high_temp_value, 4, 1)
        position_layout.addWidget(self.high_temp_unit, 4, 2)

        self.low_temp_label = QLabel("  ")
        self.low_temp_label.setStyleSheet(label_style)
        self.low_temp_value = QLabel("  ")
        self.low_temp_value.setStyleSheet(value_style)
        self.low_temp_unit = QLabel("℃")
        self.low_temp_unit.setStyleSheet(unit_style)
        position_layout.addWidget(self.low_temp_label, 5, 0)
        position_layout.addWidget(self.low_temp_value, 5, 1)
        position_layout.addWidget(self.low_temp_unit, 5, 2)

        self.charge_state_label = QLabel("  :")
        self.charge_state_label.setStyleSheet(label_style)
        self.charge_state_value = QLabel("  ")
        self.charge_state_value.setStyleSheet(value_style)
        position_layout.addWidget(self.charge_state_label, 6, 0)
        position_layout.addWidget(self.charge_state_value, 6, 1, 1, 2)

        def update_vehicle_status():
            try:
                from vehicleCtl import battery_data
                voltage = battery_data.get('电压', 'N/A')
                current = battery_data.get('电流', 'N/A')
                capacity = battery_data.get('剩余容量', 'N/A')
            except Exception:
                voltage = current = capacity = 'N/A'
            self.voltage_value.setText(str(voltage))
            self.current_value.setText(str(current))
            self.capacity_value.setText(str(capacity))
            try:
                from vehicleCtl import battery_flag_data
                soc = battery_flag_data.get('SOC', '  ')
                high_temp = battery_flag_data.get('最高温度', 'N/A')
                low_temp = battery_flag_data.get('最低温度', 'N/A')
                charge_state = battery_flag_data.get('充电状态反馈', 'N/A')
            except Exception:
                soc = high_temp = low_temp = charge_state = 'N/A'
            self.soc_value.setText(str(soc))
            self.high_temp_value.setText(str(high_temp))
            self.low_temp_value.setText(str(low_temp))
            self.charge_state_value.setText(str(charge_state))

        self.vehicle_status_timer = QTimer(self)
        self.vehicle_status_timer.timeout.connect(update_vehicle_status)
        self.vehicle_status_timer.start(500)  # 每秒刷新一次

        # 增加车辆电池SOC等信息显示
        try:
            from vehicleCtl import battery_flag_data
            soc = battery_flag_data.get('SOC', ' ')
            high_temp = battery_flag_data.get('最高温度', 'N/A')
            low_temp = battery_flag_data.get('最低温度', 'N/A')
            charge_state = battery_flag_data.get('充电状态反馈', 'N/A')
        except Exception:
            soc = high_temp = low_temp = charge_state = 'N/A'
        self.soc_label = QLabel(f"电池SOC: {soc} %")
        self.high_temp_label = QLabel(f"最高温度: {high_temp} ℃")
        self.low_temp_label = QLabel(f"最低温度: {low_temp} ℃")
        self.charge_state_label = QLabel(f"充电状态: {charge_state}")
        position_layout.addWidget(self.soc_label, 3, 0, 1, 2)
        position_layout.addWidget(self.high_temp_label, 4, 0, 1, 2)
        position_layout.addWidget(self.low_temp_label, 5, 0, 1, 2)
        position_layout.addWidget(self.charge_state_label, 6, 0, 1, 2)
        
        # 分隔线
        line0 = QFrame()
        line0.setFrameShape(QFrame.Shape.HLine)
        line0.setFrameShadow(QFrame.Shadow.Sunken)
        position_layout.addWidget(line0, 2, 0, 1, 2)
        
        # 云台角度状态
        # self.yaw_position_label = QLabel("偏航角: 0.0 °")
        # self.pitch_position_label = QLabel("俯仰角: 0.0 °")
        # self.roll_position_label = QLabel("翻滚角: 0.0 °")
        # position_layout.addWidget(QLabel("云台角度:"), 3, 0)
        # position_layout.addWidget(self.yaw_position_label, 3, 1)
        # position_layout.addWidget(self.pitch_position_label, 4, 1)
        # position_layout.addWidget(self.roll_position_label, 5, 1)
        
        position_group.setLayout(position_layout)
        column1_layout.addWidget(position_group)
        
        # 第二列 - 电机状态
        column2_layout = QVBoxLayout()
        column2_widget = QWidget()
        column2_widget.setLayout(column2_layout)
        # 移除宽度限制，让三列等宽
        
        # 电机状态组
        status_group = QGroupBox("电机状态")
        status_group.setStyleSheet(self.group_box_style())
        status_layout = QGridLayout()
        
        # 偏航角(Yaw)电机状态
        self.yaw_label = QLabel("偏航角(Yaw): 0.0 °")
        self.yaw_vel_label = QLabel("速度: 0.0 rad/s")
        self.yaw_torque_label = QLabel("力矩: 0.0 N·m")
        status_layout.addWidget(QLabel("偏航角(Yaw) (电机 0x001):"), 0, 0)
        status_layout.addWidget(self.yaw_label, 0, 1)
        status_layout.addWidget(self.yaw_vel_label, 1, 1)
        status_layout.addWidget(self.yaw_torque_label, 2, 1)
        
        # 分隔线
        line1 = QFrame()
        line1.setFrameShape(QFrame.Shape.HLine)
        line1.setFrameShadow(QFrame.Shadow.Sunken)
        status_layout.addWidget(line1, 3, 0, 1, 2)
        
        # 俯仰角(Pitch)电机状态
        self.pitch_label = QLabel("俯仰角(Pitch): 0.0 °")
        self.pitch_vel_label = QLabel("速度: 0.0 rad/s")
        self.pitch_torque_label = QLabel("力矩: 0.0 N·m")
        status_layout.addWidget(QLabel("俯仰角(Pitch) (电机 0x002):"), 4, 0)
        status_layout.addWidget(self.pitch_label, 4, 1)
        status_layout.addWidget(self.pitch_vel_label, 5, 1)
        status_layout.addWidget(self.pitch_torque_label, 6, 1)
        
        # 分隔线
        line2 = QFrame()
        line2.setFrameShape(QFrame.Shape.HLine)
        line2.setFrameShadow(QFrame.Shadow.Sunken)
        status_layout.addWidget(line2, 7, 0, 1, 2)
        
        # 翻滚角(Roll)电机状态
        self.roll_label = QLabel("翻滚角(Roll): 0.0 °")
        self.roll_vel_label = QLabel("速度: 0.0 rad/s")
        self.roll_torque_label = QLabel("力矩: 0.0 N·m")
        status_layout.addWidget(QLabel("翻滚角(Roll) (电机 0x003):"), 8, 0)
        status_layout.addWidget(self.roll_label, 8, 1)
        status_layout.addWidget(self.roll_vel_label, 9, 1)
        status_layout.addWidget(self.roll_torque_label, 10, 1)
        
        status_group.setLayout(status_layout)
        column2_layout.addWidget(status_group)
        
        # 第三列 - 遥控器说明和消息
        column3_layout = QVBoxLayout()
        column3_widget = QWidget()
        column3_widget.setLayout(column3_layout)
        
        # 将三列添加到主布局，使用stretch因子确保等宽
        monitor_layout.addWidget(column1_widget, 1)  # stretch=1，等比例占用空间
        monitor_layout.addWidget(column2_widget, 1)  # stretch=1，等比例占用空间
        monitor_layout.addWidget(column3_widget, 1)  # stretch=1，等比例占用空间
        
        # 右侧布局 - 遥控器说明和消息（现在移到第三列）
        right_layout = column3_layout
        
        # 遥控器说明组
        remote_group = QGroupBox("遥控器使用说明")
        remote_group.setStyleSheet(self.group_box_style())
        remote_layout = QVBoxLayout()
        
        remote_text = QTextEdit()
        remote_text.setReadOnly(True)
        remote_text.setHtml("""
        <h3 style="color: #2c3e50;">遥控器控制说明</h3>
        <p><b style="color: #e74c3c;">正常模式 (左键按下):</b></p>
        <ul>
            <li><b>上下摇杆</b> - 控制俯仰角(Pitch)</li>
            <li><b>左右摇杆</b> - 控制偏航角(Yaw)</li>
        </ul>
        
        <p><b style="color: #e74c3c;">高度控制模式 (右键按下):</b></p>
        <ul>
            <li><b>上下摇杆</b> - 控制整体高度</li>
            <li><b>左右摇杆</b> - 控制翻滚角(Roll)</li>
        </ul>
        
        <p><b style="color: #e74c3c;">回零操作 (同时按下左键和右键):</b></p>
        <ul>
            <li>所有电机回到初始位置</li>
        </ul>
        
        <p><b style="color: #2c3e50;">控制范围:</b></p>
        <ul>
            <li>偏航角(Yaw): -22.5° 到 +22.5°</li>
            <li>俯仰角(Pitch): -15° 到 +15°</li>
            <li>翻滚角(Roll): -15° 到 +15°</li>
            <li>高度(Height): -24cm 到 50cm</li>
            <li>高度0cm位置在传感器平台距离底部固定平台33cm位置处</li>
        </ul>
        
        <p><b style="color: #2c3e50;">操作提示:</b></p>
        <ul>
            <li>摇杆在中立位置时，电机保持当前位置</li>
            <li>摇杆偏离中立位置时，电机按设定速度运动</li>
            <li>角度达到极限时会自动停止</li>
            <li>状态显示会实时更新，不受按键状态影响</li>
        </ul>
        
        <h3 style="color: #e67e22;">🔧 模拟模式键盘控制</h3>
        <p><b style="color: #27ae60;">当没有CAN设备时，可以使用以下键盘快捷键测试功能:</b></p>
        <ul>
            <li><b>W/S</b> - 控制俯仰角(上/下)</li>
            <li><b>A/D</b> - 控制偏航角(左/右)</li>
            <li><b>Q/E</b> - 控制翻滚角(左/右)</li>
            <li><b>↑/↓</b> - 控制升降(上/下)</li>
            <li><b>Space</b> - 所有电机回零</li>
            <li><b>R</b> - 随机模拟遥控器输入</li>
        </ul>
        """)
        remote_text.setStyleSheet("""
            QTextEdit {
                background-color: #ecf0f1;
                color: #2c3e50;
                border: 1px solid #bdc3c7;
                border-radius: 5px;
                padding: 10px;
                font-size: 12px;
            }
        """)
        remote_layout.addWidget(remote_text)
        remote_group.setLayout(remote_layout)
        right_layout.addWidget(remote_group)
        
        # 消息日志组
        log_group = QGroupBox("系统消息")
        log_group.setStyleSheet(self.group_box_style())
        log_layout = QVBoxLayout()
        
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setStyleSheet("""
            QTextEdit {
                background-color: #ffffff;
                color: #2c3e50;
                border: 1px solid #bdc3c7;
                border-radius: 5px;
                padding: 5px;
                font-family: 'Courier New';
                font-size: 11px;
            }
        """)
        log_layout.addWidget(self.log_text)
        
        log_group.setLayout(log_layout)
        right_layout.addWidget(log_group)
        
        self.tab_widget.addTab(monitor_tab, "📊 系统监控")
        # 控制设置tab内容
        control_tab = QWidget()
        control_layout = QHBoxLayout()
        control_tab.setLayout(control_layout)
        
        
        # 第二个标签页 - 控制设置
        control_tab = QWidget()
        self.tab_widget.addTab(control_tab, "⚙️ 控制设置")
        
        # 第二个标签页的布局
        control_tab_layout = QVBoxLayout()
        control_tab.setLayout(control_tab_layout)
        
        
        # 第二个标签页的内容布局
        control_content_layout = QHBoxLayout()
        control_tab_layout.addLayout(control_content_layout)
        
        # 左侧: 控制参数
        control_left_layout = QVBoxLayout()
        control_left_widget = QWidget()
        control_left_widget.setLayout(control_left_layout)
        control_left_widget.setMaximumWidth(650)
        
        # 控制参数组 - 为每个电机分别设置参数
        control_group = QGroupBox("控制参数")
        control_group.setStyleSheet(self.group_box_style())
        control_layout = QGridLayout()
        
        # 偏航角(Yaw)电机参数
        control_layout.addWidget(QLabel("偏航角(Yaw):"), 0, 0)
        control_layout.addWidget(QLabel("角速度 (rad/s):"), 1, 0)
        self.velocity_edit_yaw = QLineEdit("0.15")
        self.velocity_edit_yaw.setStyleSheet(self.line_edit_style())
        control_layout.addWidget(self.velocity_edit_yaw, 1, 1)
        
        control_layout.addWidget(QLabel("角度增量 (°):"), 2, 0)
        self.increment_edit_yaw = QLineEdit("0.57")
        self.increment_edit_yaw.setStyleSheet(self.line_edit_style())
        control_layout.addWidget(self.increment_edit_yaw, 2, 1)
        
        control_layout.addWidget(QLabel("最小角度 (°):"), 3, 0)
        self.min_angle_edit_yaw = QLineEdit("-22.5")
        self.min_angle_edit_yaw.setStyleSheet(self.line_edit_style())
        control_layout.addWidget(self.min_angle_edit_yaw, 3, 1)
        
        control_layout.addWidget(QLabel("最大角度 (°):"), 4, 0)
        self.max_angle_edit_yaw = QLineEdit("22.5")
        self.max_angle_edit_yaw.setStyleSheet(self.line_edit_style())
        control_layout.addWidget(self.max_angle_edit_yaw, 4, 1)
        
        # 分隔线
        line3 = QFrame()
        line3.setFrameShape(QFrame.Shape.HLine)
        line3.setFrameShadow(QFrame.Shadow.Sunken)
        control_layout.addWidget(line3, 5, 0, 1, 2)
        
        # 俯仰角(Pitch)电机参数
        control_layout.addWidget(QLabel("俯仰角(Pitch):"), 6, 0)
        control_layout.addWidget(QLabel("角速度 (rad/s):"), 7, 0)
        self.velocity_edit_pitch = QLineEdit("0.12")
        self.velocity_edit_pitch.setStyleSheet(self.line_edit_style())
        control_layout.addWidget(self.velocity_edit_pitch, 7, 1)
        
        control_layout.addWidget(QLabel("角度增量 (°):"), 8, 0)
        self.increment_edit_pitch = QLineEdit("0.46")
        self.increment_edit_pitch.setStyleSheet(self.line_edit_style())
        control_layout.addWidget(self.increment_edit_pitch, 8, 1)
        
        control_layout.addWidget(QLabel("最小角度 (°):"), 9, 0)
        self.min_angle_edit_pitch = QLineEdit("-15")
        self.min_angle_edit_pitch.setStyleSheet(self.line_edit_style())
        control_layout.addWidget(self.min_angle_edit_pitch, 9, 1)
        
        control_layout.addWidget(QLabel("最大角度 (°):"), 10, 0)
        self.max_angle_edit_pitch = QLineEdit("15")
        self.max_angle_edit_pitch.setStyleSheet(self.line_edit_style())
        control_layout.addWidget(self.max_angle_edit_pitch, 10, 1)
        
        # 分隔线
        line4 = QFrame()
        line4.setFrameShape(QFrame.Shape.HLine)
        line4.setFrameShadow(QFrame.Shadow.Sunken)
        control_layout.addWidget(line4, 11, 0, 1, 2)
        
        # 翻滚角(Roll)电机参数
        control_layout.addWidget(QLabel("翻滚角(Roll):"), 12, 0)
        control_layout.addWidget(QLabel("角速度 (rad/s):"), 13, 0)
        self.velocity_edit_roll = QLineEdit("0.1")
        self.velocity_edit_roll.setStyleSheet(self.line_edit_style())
        control_layout.addWidget(self.velocity_edit_roll, 13, 1)
        
        control_layout.addWidget(QLabel("角度增量 (°):"), 14, 0)
        self.increment_edit_roll = QLineEdit("0.86")
        self.increment_edit_roll.setStyleSheet(self.line_edit_style())
        control_layout.addWidget(self.increment_edit_roll, 14, 1)
        
        control_layout.addWidget(QLabel("最小角度 (°):"), 15, 0)
        self.min_angle_edit_roll = QLineEdit("-15")
        self.min_angle_edit_roll.setStyleSheet(self.line_edit_style())
        control_layout.addWidget(self.min_angle_edit_roll, 15, 1)
        
        control_layout.addWidget(QLabel("最大角度 (°):"), 16, 0)
        self.max_angle_edit_roll = QLineEdit("15")
        self.max_angle_edit_roll.setStyleSheet(self.line_edit_style())
        control_layout.addWidget(self.max_angle_edit_roll, 16, 1)
        
        # 应用按钮
        self.apply_btn = QPushButton("应用设置")
        self.apply_btn.setStyleSheet(self.button_style())
        self.apply_btn.clicked.connect(self.apply_settings)
        control_layout.addWidget(self.apply_btn, 17, 0, 1, 2)
        
        control_group.setLayout(control_layout)
        control_group.setFixedWidth(260)  # 你可以根据实际需求调整数值
        control_group.setFixedHeight(500)

        control_left_layout.addWidget(control_group)

        preset_row2 = QHBoxLayout()
        # preset_row2.addStretch()  # 左侧弹性空间
        
    
        # preset_row2.addStretch()  # 右侧弹性空间
        placeholder = QWidget()
        placeholder.setFixedHeight(320)
        preset_row2.addWidget(placeholder)
        control_left_layout.addLayout(preset_row2)

        
        # 系统控制按钮 - 紧急停止按钮已注释
        # self.emergency_stop_btn = QPushButton("紧急停止")
        # self.emergency_stop_btn.setStyleSheet("""
        #     QPushButton {
        #         background-color: #e74c3c;
        #         color: white;
        #         font-weight: bold;
        #         border: none;
        #         border-radius: 5px;
        #         padding: 12px;
        #         margin: 5px;
        #         font-size: 16px;
        #     }
        #     QPushButton:hover {
        #         background-color: #c0392b;
        #     }
        # """)
        # self.emergency_stop_btn.clicked.connect(self.emergency_stop)
        # control_left_layout.addWidget(self.emergency_stop_btn)
        

        
        control_content_layout.addWidget(control_left_widget)
        
        # 右侧: 预设控制
        control_right_layout = QVBoxLayout()
        
        # 预设控制组
        preset_group = QGroupBox("预设控制")
        preset_group.setStyleSheet(self.group_box_style())
        preset_layout = QVBoxLayout()
        
        # 第一行：预设1和预设2
        preset_row1 = QHBoxLayout()
        
        # 预设1
        preset1_group = QGroupBox("预设 1")
        preset1_group.setStyleSheet(self.group_box_style())
        preset1_group.setMaximumWidth(320)
        preset1_layout = QGridLayout()
        
        preset1_layout.addWidget(QLabel("偏航角 (°):"), 0, 0)
        self.preset1_yaw = QLineEdit("0.0")
        self.preset1_yaw.setStyleSheet(self.line_edit_style())
        preset1_layout.addWidget(self.preset1_yaw, 0, 1)
        
        preset1_layout.addWidget(QLabel("俯仰角 (°):"), 1, 0)
        self.preset1_pitch = QLineEdit("0.0")
        self.preset1_pitch.setStyleSheet(self.line_edit_style())
        preset1_layout.addWidget(self.preset1_pitch, 1, 1)
        
        preset1_layout.addWidget(QLabel("翻滚角 (°):"), 2, 0)
        self.preset1_roll = QLineEdit("0.0")
        self.preset1_roll.setStyleSheet(self.line_edit_style())
        preset1_layout.addWidget(self.preset1_roll, 2, 1)
        
        preset1_layout.addWidget(QLabel("升降高度 (m):"), 3, 0)
        self.preset1_lift = QLineEdit("0.0")
        self.preset1_lift.setStyleSheet(self.line_edit_style())
        preset1_layout.addWidget(self.preset1_lift, 3, 1)
        
        preset1_layout.addWidget(QLabel("偏航速度:"), 4, 0)
        self.preset1_yaw_vel = QLineEdit("0.15")
        self.preset1_yaw_vel.setStyleSheet(self.line_edit_style())
        preset1_layout.addWidget(self.preset1_yaw_vel, 4, 1)
        
        preset1_layout.addWidget(QLabel("俯仰速度:"), 5, 0)
        self.preset1_pitch_vel = QLineEdit("0.12")
        self.preset1_pitch_vel.setStyleSheet(self.line_edit_style())
        preset1_layout.addWidget(self.preset1_pitch_vel, 5, 1)
        
        preset1_layout.addWidget(QLabel("翻滚速度:"), 6, 0)
        self.preset1_roll_vel = QLineEdit("0.1")
        self.preset1_roll_vel.setStyleSheet(self.line_edit_style())
        preset1_layout.addWidget(self.preset1_roll_vel, 6, 1)
        
        self.preset1_save_btn = QPushButton("保存预设1")
        self.preset1_save_btn.setStyleSheet(self.button_style())
        self.preset1_save_btn.clicked.connect(lambda: self.save_preset('preset1'))
        preset1_layout.addWidget(self.preset1_save_btn, 7, 0)
        
        self.preset1_execute_btn = QPushButton("执行预设1")
        self.preset1_execute_btn.setStyleSheet(self.button_style())
        self.preset1_execute_btn.clicked.connect(lambda: self.execute_preset('preset1'))
        preset1_layout.addWidget(self.preset1_execute_btn, 7, 1)
        
        preset1_group.setLayout(preset1_layout)
        preset_row1.addWidget(preset1_group)
        
        # 预设2
        preset2_group = QGroupBox("预设 2")
        preset2_group.setStyleSheet(self.group_box_style())
        preset2_group.setMaximumWidth(320)
        preset2_layout = QGridLayout()
        
        preset2_layout.addWidget(QLabel("偏航角 (°):"), 0, 0)
        self.preset2_yaw = QLineEdit("10.0")
        self.preset2_yaw.setStyleSheet(self.line_edit_style())
        preset2_layout.addWidget(self.preset2_yaw, 0, 1)
        
        preset2_layout.addWidget(QLabel("俯仰角 (°):"), 1, 0)
        self.preset2_pitch = QLineEdit("5.0")
        self.preset2_pitch.setStyleSheet(self.line_edit_style())
        preset2_layout.addWidget(self.preset2_pitch, 1, 1)
        
        preset2_layout.addWidget(QLabel("翻滚角 (°):"), 2, 0)
        self.preset2_roll = QLineEdit("5.0")
        self.preset2_roll.setStyleSheet(self.line_edit_style())
        preset2_layout.addWidget(self.preset2_roll, 2, 1)
        
        preset2_layout.addWidget(QLabel("升降高度 (m):"), 3, 0)
        self.preset2_lift = QLineEdit("0.1")
        self.preset2_lift.setStyleSheet(self.line_edit_style())
        preset2_layout.addWidget(self.preset2_lift, 3, 1)
        
        preset2_layout.addWidget(QLabel("偏航速度:"), 4, 0)
        self.preset2_yaw_vel = QLineEdit("0.15")
        self.preset2_yaw_vel.setStyleSheet(self.line_edit_style())
        preset2_layout.addWidget(self.preset2_yaw_vel, 4, 1)
        
        preset2_layout.addWidget(QLabel("俯仰速度:"), 5, 0)
        self.preset2_pitch_vel = QLineEdit("0.12")
        self.preset2_pitch_vel.setStyleSheet(self.line_edit_style())
        preset2_layout.addWidget(self.preset2_pitch_vel, 5, 1)
        
        preset2_layout.addWidget(QLabel("翻滚速度:"), 6, 0)
        self.preset2_roll_vel = QLineEdit("0.1")
        self.preset2_roll_vel.setStyleSheet(self.line_edit_style())
        preset2_layout.addWidget(self.preset2_roll_vel, 6, 1)
        
        self.preset2_save_btn = QPushButton("保存预设2")
        self.preset2_save_btn.setStyleSheet(self.button_style())
        self.preset2_save_btn.clicked.connect(lambda: self.save_preset('preset2'))
        preset2_layout.addWidget(self.preset2_save_btn, 7, 0)
        
        self.preset2_execute_btn = QPushButton("执行预设2")
        self.preset2_execute_btn.setStyleSheet(self.button_style())
        self.preset2_execute_btn.clicked.connect(lambda: self.execute_preset('preset2'))
        preset2_layout.addWidget(self.preset2_execute_btn, 7, 1)
        
        preset2_group.setLayout(preset2_layout)
        preset_row1.addWidget(preset2_group)


        # 预设3
        preset3_group = QGroupBox("预设 3")
        preset3_group.setStyleSheet(self.group_box_style())
        preset3_group.setMaximumWidth(320)
        preset3_layout = QGridLayout()
        
        preset3_layout.addWidget(QLabel("偏航角 (°):"), 0, 0)
        self.preset3_yaw = QLineEdit("-10.0")
        self.preset3_yaw.setStyleSheet(self.line_edit_style())
        preset3_layout.addWidget(self.preset3_yaw, 0, 1)
        
        preset3_layout.addWidget(QLabel("俯仰角 (°):"), 1, 0)
        self.preset3_pitch = QLineEdit("-5.0")
        self.preset3_pitch.setStyleSheet(self.line_edit_style())
        preset3_layout.addWidget(self.preset3_pitch, 1, 1)
        
        preset3_layout.addWidget(QLabel("翻滚角 (°):"), 2, 0)
        self.preset3_roll = QLineEdit("-5.0")
        self.preset3_roll.setStyleSheet(self.line_edit_style())
        preset3_layout.addWidget(self.preset3_roll, 2, 1)
        
        preset3_layout.addWidget(QLabel("升降高度 (m):"), 3, 0)
        self.preset3_lift = QLineEdit("0.2")
        self.preset3_lift.setStyleSheet(self.line_edit_style())
        preset3_layout.addWidget(self.preset3_lift, 3, 1)
        
        preset3_layout.addWidget(QLabel("偏航速度:"), 4, 0)
        self.preset3_yaw_vel = QLineEdit("0.15")
        self.preset3_yaw_vel.setStyleSheet(self.line_edit_style())
        preset3_layout.addWidget(self.preset3_yaw_vel, 4, 1)
        
        preset3_layout.addWidget(QLabel("俯仰速度:"), 5, 0)
        self.preset3_pitch_vel = QLineEdit("0.12")
        self.preset3_pitch_vel.setStyleSheet(self.line_edit_style())
        preset3_layout.addWidget(self.preset3_pitch_vel, 5, 1)
        
        preset3_layout.addWidget(QLabel("翻滚速度:"), 6, 0)
        self.preset3_roll_vel = QLineEdit("0.1")
        self.preset3_roll_vel.setStyleSheet(self.line_edit_style())
        preset3_layout.addWidget(self.preset3_roll_vel, 6, 1)
        
        self.preset3_save_btn = QPushButton("保存预设3")
        self.preset3_save_btn.setStyleSheet(self.button_style())
        self.preset3_save_btn.clicked.connect(lambda: self.save_preset('preset3'))
        preset3_layout.addWidget(self.preset3_save_btn, 7, 0)
        
        self.preset3_execute_btn = QPushButton("执行预设3")
        self.preset3_execute_btn.setStyleSheet(self.button_style())
        self.preset3_execute_btn.clicked.connect(lambda: self.execute_preset('preset3'))
        preset3_layout.addWidget(self.preset3_execute_btn, 7, 1)
        
        preset3_group.setLayout(preset3_layout)
        preset_row1.addWidget(preset3_group)


        fixed_height = 320  # 你可以根据实际需求调整高度
        preset1_group.setFixedHeight(fixed_height)
        preset2_group.setFixedHeight(fixed_height)
        preset3_group.setFixedHeight(fixed_height)

        preset_layout.setContentsMargins(0, 0, 0, 0)
        preset_layout.setSpacing(0)
        preset_layout.addLayout(preset_row1)
        # 第二行：预设4、预设5、预设6
        preset_row2 = QHBoxLayout()

        # 预设4
        preset4_group = QGroupBox("预设 4")
        preset4_group.setStyleSheet(self.group_box_style())
        preset4_group.setMaximumWidth(320)
        preset4_layout = QGridLayout()
        preset4_layout.addWidget(QLabel("偏航角 (°):"), 0, 0)
        self.preset4_yaw = QLineEdit("0.0")
        self.preset4_yaw.setStyleSheet(self.line_edit_style())
        preset4_layout.addWidget(self.preset4_yaw, 0, 1)
        preset4_layout.addWidget(QLabel("俯仰角 (°):"), 1, 0)
        self.preset4_pitch = QLineEdit("0.0")
        self.preset4_pitch.setStyleSheet(self.line_edit_style())
        preset4_layout.addWidget(self.preset4_pitch, 1, 1)
        preset4_layout.addWidget(QLabel("翻滚角 (°):"), 2, 0)
        self.preset4_roll = QLineEdit("0.0")
        self.preset4_roll.setStyleSheet(self.line_edit_style())
        preset4_layout.addWidget(self.preset4_roll, 2, 1)
        preset4_layout.addWidget(QLabel("升降高度 (m):"), 3, 0)
        self.preset4_lift = QLineEdit("0.0")
        self.preset4_lift.setStyleSheet(self.line_edit_style())
        preset4_layout.addWidget(self.preset4_lift, 3, 1)
        preset4_layout.addWidget(QLabel("偏航速度:"), 4, 0)
        self.preset4_yaw_vel = QLineEdit("0.15")
        self.preset4_yaw_vel.setStyleSheet(self.line_edit_style())
        preset4_layout.addWidget(self.preset4_yaw_vel, 4, 1)
        preset4_layout.addWidget(QLabel("俯仰速度:"), 5, 0)
        self.preset4_pitch_vel = QLineEdit("0.12")
        self.preset4_pitch_vel.setStyleSheet(self.line_edit_style())
        preset4_layout.addWidget(self.preset4_pitch_vel, 5, 1)
        preset4_layout.addWidget(QLabel("翻滚速度:"), 6, 0)
        self.preset4_roll_vel = QLineEdit("0.1")
        self.preset4_roll_vel.setStyleSheet(self.line_edit_style())
        preset4_layout.addWidget(self.preset4_roll_vel, 6, 1)
        self.preset4_save_btn = QPushButton("保存预设4")
        self.preset4_save_btn.setStyleSheet(self.button_style())
        self.preset4_save_btn.clicked.connect(lambda: self.save_preset('preset4'))
        preset4_layout.addWidget(self.preset4_save_btn, 7, 0)
        self.preset4_execute_btn = QPushButton("执行预设4")
        self.preset4_execute_btn.setStyleSheet(self.button_style())
        self.preset4_execute_btn.clicked.connect(lambda: self.execute_preset('preset4'))
        preset4_layout.addWidget(self.preset4_execute_btn, 7, 1)
        preset4_group.setLayout(preset4_layout)
        preset_row2.addWidget(preset4_group)

        # 预设5
        preset5_group = QGroupBox("预设 5")
        preset5_group.setStyleSheet(self.group_box_style())
        preset5_group.setMaximumWidth(320)
        preset5_layout = QGridLayout()
        preset5_layout.addWidget(QLabel("偏航角 (°):"), 0, 0)
        self.preset5_yaw = QLineEdit("0.0")
        self.preset5_yaw.setStyleSheet(self.line_edit_style())
        preset5_layout.addWidget(self.preset5_yaw, 0, 1)
        preset5_layout.addWidget(QLabel("俯仰角 (°):"), 1, 0)
        self.preset5_pitch = QLineEdit("0.0")
        self.preset5_pitch.setStyleSheet(self.line_edit_style())
        preset5_layout.addWidget(self.preset5_pitch, 1, 1)
        preset5_layout.addWidget(QLabel("翻滚角 (°):"), 2, 0)
        self.preset5_roll = QLineEdit("0.0")
        self.preset5_roll.setStyleSheet(self.line_edit_style())
        preset5_layout.addWidget(self.preset5_roll, 2, 1)
        preset5_layout.addWidget(QLabel("升降高度 (m):"), 3, 0)
        self.preset5_lift = QLineEdit("0.0")
        self.preset5_lift.setStyleSheet(self.line_edit_style())
        preset5_layout.addWidget(self.preset5_lift, 3, 1)
        preset5_layout.addWidget(QLabel("偏航速度:"), 4, 0)
        self.preset5_yaw_vel = QLineEdit("0.15")
        self.preset5_yaw_vel.setStyleSheet(self.line_edit_style())
        preset5_layout.addWidget(self.preset5_yaw_vel, 4, 1)
        preset5_layout.addWidget(QLabel("俯仰速度:"), 5, 0)
        self.preset5_pitch_vel = QLineEdit("0.12")
        self.preset5_pitch_vel.setStyleSheet(self.line_edit_style())
        preset5_layout.addWidget(self.preset5_pitch_vel, 5, 1)
        preset5_layout.addWidget(QLabel("翻滚速度:"), 6, 0)
        self.preset5_roll_vel = QLineEdit("0.1")
        self.preset5_roll_vel.setStyleSheet(self.line_edit_style())
        preset5_layout.addWidget(self.preset5_roll_vel, 6, 1)
        self.preset5_save_btn = QPushButton("保存预设5")
        self.preset5_save_btn.setStyleSheet(self.button_style())
        self.preset5_save_btn.clicked.connect(lambda: self.save_preset('preset5'))
        preset5_layout.addWidget(self.preset5_save_btn, 7, 0)
        self.preset5_execute_btn = QPushButton("执行预设5")
        self.preset5_execute_btn.setStyleSheet(self.button_style())
        self.preset5_execute_btn.clicked.connect(lambda: self.execute_preset('preset5'))
        preset5_layout.addWidget(self.preset5_execute_btn, 7, 1)
        preset5_group.setLayout(preset5_layout)
        preset_row2.addWidget(preset5_group)

        # 预设6
        preset6_group = QGroupBox("预设 6")
        preset6_group.setStyleSheet(self.group_box_style())
        preset6_group.setMaximumWidth(320)
        preset6_layout = QGridLayout()
        preset6_layout.addWidget(QLabel("偏航角 (°):"), 0, 0)
        self.preset6_yaw = QLineEdit("0.0")
        self.preset6_yaw.setStyleSheet(self.line_edit_style())
        preset6_layout.addWidget(self.preset6_yaw, 0, 1)
        preset6_layout.addWidget(QLabel("俯仰角 (°):"), 1, 0)
        self.preset6_pitch = QLineEdit("0.0")
        self.preset6_pitch.setStyleSheet(self.line_edit_style())
        preset6_layout.addWidget(self.preset6_pitch, 1, 1)
        preset6_layout.addWidget(QLabel("翻滚角 (°):"), 2, 0)
        self.preset6_roll = QLineEdit("0.0")
        self.preset6_roll.setStyleSheet(self.line_edit_style())
        preset6_layout.addWidget(self.preset6_roll, 2, 1)
        preset6_layout.addWidget(QLabel("升降高度 (m):"), 3, 0)
        self.preset6_lift = QLineEdit("0.0")
        self.preset6_lift.setStyleSheet(self.line_edit_style())
        preset6_layout.addWidget(self.preset6_lift, 3, 1)
        preset6_layout.addWidget(QLabel("偏航速度:"), 4, 0)
        self.preset6_yaw_vel = QLineEdit("0.15")
        self.preset6_yaw_vel.setStyleSheet(self.line_edit_style())
        preset6_layout.addWidget(self.preset6_yaw_vel, 4, 1)
        preset6_layout.addWidget(QLabel("俯仰速度:"), 5, 0)
        self.preset6_pitch_vel = QLineEdit("0.12")
        self.preset6_pitch_vel.setStyleSheet(self.line_edit_style())
        preset6_layout.addWidget(self.preset6_pitch_vel, 5, 1)
        preset6_layout.addWidget(QLabel("翻滚速度:"), 6, 0)
        self.preset6_roll_vel = QLineEdit("0.1")
        self.preset6_roll_vel.setStyleSheet(self.line_edit_style())
        preset6_layout.addWidget(self.preset6_roll_vel, 6, 1)
        self.preset6_save_btn = QPushButton("保存预设6")
        self.preset6_save_btn.setStyleSheet(self.button_style())
        self.preset6_save_btn.clicked.connect(lambda: self.save_preset('preset6'))
        preset6_layout.addWidget(self.preset6_save_btn, 7, 0)
        self.preset6_execute_btn = QPushButton("执行预设6")
        self.preset6_execute_btn.setStyleSheet(self.button_style())
        self.preset6_execute_btn.clicked.connect(lambda: self.execute_preset('preset6'))
        preset6_layout.addWidget(self.preset6_execute_btn, 7, 1)
        preset6_group.setLayout(preset6_layout)
        preset_row2.addWidget(preset6_group)

        # 设置高度一致
        fixed_height = 320
        preset4_group.setFixedHeight(fixed_height)
        preset5_group.setFixedHeight(fixed_height)
        preset6_group.setFixedHeight(fixed_height)

        preset_layout.addLayout(preset_row2)
        preset_group.setLayout(preset_layout)
        control_right_layout.addWidget(preset_group)
        
        control_content_layout.addLayout(control_right_layout)

        # 新增第三个标签页：序列执行器
        try:
            from sequence_executor_ui import SequenceExecutorUI
            seq_tab = QWidget()
            seq_layout = QVBoxLayout()
            seq_tab.setLayout(seq_layout)
            self.seq_executor_ui = SequenceExecutorUI()
            seq_layout.addWidget(self.seq_executor_ui)
            self.tab_widget.addTab(seq_tab, "🗂️ 序列执行器")
        except Exception as e:
            error_tab = QWidget()
            error_layout = QVBoxLayout()
            error_tab.setLayout(error_layout)
            error_label = QLabel(f"无法加载序列执行器UI: {e}")
            error_layout.addWidget(error_label)
            self.tab_widget.addTab(error_tab, "🗂️ 序列执行器")
        
   
        # 新增“录制与回放”标签页（统一在tab添加区）
        record_tab = QWidget()
        record_layout = QVBoxLayout()
        record_tab.setLayout(record_layout)

        record_btn = QPushButton("record launcher")
        record_btn.setStyleSheet(self.button_style())
        record_btn.clicked.connect(lambda: subprocess.Popen(["gnome-terminal", "--", "bash", "-c", "/home/nvidia/record.sh; exec bash"]))
        record_layout.addWidget(record_btn)

        replay_btn = QPushButton("replay launcher")
        replay_btn.setStyleSheet(self.button_style())
        replay_btn.clicked.connect(lambda: subprocess.Popen(["gnome-terminal", "--", "bash", "-c", "/home/nvidia/replay.sh; exec bash"]))
        record_layout.addWidget(replay_btn)

        # 录制关闭按钮
        record_close_btn = QPushButton("recorder close")
        record_close_btn.setStyleSheet(self.button_style())
        record_close_btn.clicked.connect(lambda: subprocess.Popen(["bash", "-c", "pkill -f 'roscore|roslaunch|rqt_bag|sensorgpsstar|opencv_camera_publisher|zed_wrapper|livox_ros_driver2|kitti_recorder'; pkill -f 'gnome-terminal.*ros'"]))
        record_layout.addWidget(record_close_btn)

        # 回放关闭按钮
        replay_close_btn = QPushButton("replayer close")
        replay_close_btn.setStyleSheet(self.button_style())
        replay_close_btn.clicked.connect(lambda: subprocess.Popen(["bash", "-c", "pkill -f 'roscore|roslaunch|rqt_bag|livox_ros_driver2'; pkill -f 'gnome-terminal.*ros'"]))
        record_layout.addWidget(replay_close_btn)

        self.tab_widget.addTab(record_tab, "录制与回放")


    def set_gray_theme(self):
        """设置灰色主题"""
        self.setStyleSheet("""
            QMainWindow {
                background-color: #ecf0f1;
            }
            QWidget {
                background-color: #ecf0f1;
                color: #2c3e50;
                font-size: 14px;
            }
            QLabel {
                color: #2c3e50;
                padding: 2px;
            }
        """)
    
    def group_box_style(self):
        """返回组框样式"""
        return """
            QGroupBox {
                font-weight: bold;
                font-size: 12px;
                border: 2px solid #95a5a6;
                border-radius: 8px;
                margin-top: 8px;
                padding-top: 8px;
                background-color: #ffffff;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
                color: #2c3e50;
            }
        """

    def set_gray_theme(self):
        """设置灰色主题"""
        self.setStyleSheet("""
            QMainWindow {
                background-color: #ecf0f1;
            }
            QWidget {
                background-color: #ecf0f1;
                color: #2c3e50;
                font-size: 11px;
                font-family: Arial, sans-serif;
            }
            QLabel {
                color: #2c3e50;
                padding: 2px;
                font-size: 11px;
            }
        """)
    
    def button_style(self):
        """返回按钮样式"""
        return """
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 6px;
                margin: 2px;
                font-weight: bold;
                font-size: 11px;
                min-height: 20px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:pressed {
                background-color: #21618c;
            }
        """
    
    def line_edit_style(self):
        """返回文本框样式"""
        return """
            QLineEdit {
                background-color: #ffffff;
                color: #2c3e50;
                border: 1px solid #bdc3c7;
                border-radius: 3px;
                padding: 3px;
                font-size: 11px;
                min-height: 16px;
            }
        """
        
        
    def start_control_thread(self):
        """启动控制线程"""
        self.control_thread = MotorControlThread()
        self.control_thread.message_received.connect(self.add_log_message)
        self.control_thread.status_updated.connect(self.update_motor_status)  # 直接连接状态更新信号
        self.control_thread.presets_loaded.connect(self.update_preset_ui)  # 连接预设加载信号
        self.control_thread.control_params_loaded.connect(self.update_control_params_ui)  # 连接控制参数加载信号
        self.control_thread.start()
        
        # 启动定时器更新UI
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_ui)
        self.timer.start(100)  # 每100ms更新一次
        
    def update_preset_ui(self, presets):
        """更新预设UI显示"""
        # 更新预设1
        if 'preset1' in presets:
            preset = presets['preset1']
            self.preset1_yaw.setText(str(preset['yaw_position']))
            self.preset1_pitch.setText(str(preset['pitch_position']))
            self.preset1_roll.setText(str(preset['roll_position']))
            self.preset1_lift.setText(str(preset['lift_position']))
            self.preset1_yaw_vel.setText(str(preset['yaw_velocity']))
            self.preset1_pitch_vel.setText(str(preset['pitch_velocity']))
            self.preset1_roll_vel.setText(str(preset['roll_velocity']))
        
        # 更新预设2
        if 'preset2' in presets:
            preset = presets['preset2']
            self.preset2_yaw.setText(str(preset['yaw_position']))
            self.preset2_pitch.setText(str(preset['pitch_position']))
            self.preset2_roll.setText(str(preset['roll_position']))
            self.preset2_lift.setText(str(preset['lift_position']))
            self.preset2_yaw_vel.setText(str(preset['yaw_velocity']))
            self.preset2_pitch_vel.setText(str(preset['pitch_velocity']))
            self.preset2_roll_vel.setText(str(preset['roll_velocity']))
        
        # 更新预设3
        if 'preset3' in presets:
            preset = presets['preset3']
            self.preset3_yaw.setText(str(preset['yaw_position']))
            self.preset3_pitch.setText(str(preset['pitch_position']))
            self.preset3_roll.setText(str(preset['roll_position']))
            self.preset3_lift.setText(str(preset['lift_position']))
            self.preset3_yaw_vel.setText(str(preset['yaw_velocity']))
            self.preset3_pitch_vel.setText(str(preset['pitch_velocity']))
            self.preset3_roll_vel.setText(str(preset['roll_velocity']))

        # 更新预设4
        if 'preset4' in presets:
            preset = presets['preset4']
            self.preset4_yaw.setText(str(preset['yaw_position']))
            self.preset4_pitch.setText(str(preset['pitch_position']))
            self.preset4_roll.setText(str(preset['roll_position']))
            self.preset4_lift.setText(str(preset['lift_position']))
            self.preset4_yaw_vel.setText(str(preset['yaw_velocity']))
            self.preset4_pitch_vel.setText(str(preset['pitch_velocity']))
            self.preset4_roll_vel.setText(str(preset['roll_velocity']))

        # 更新预设5
        if 'preset5' in presets:
            preset = presets['preset5']
            self.preset5_yaw.setText(str(preset['yaw_position']))
            self.preset5_pitch.setText(str(preset['pitch_position']))
            self.preset5_roll.setText(str(preset['roll_position']))
            self.preset5_lift.setText(str(preset['lift_position']))
            self.preset5_yaw_vel.setText(str(preset['yaw_velocity']))
            self.preset5_pitch_vel.setText(str(preset['pitch_velocity']))
            self.preset5_roll_vel.setText(str(preset['roll_velocity']))

        # 更新预设6
        if 'preset6' in presets:
            preset = presets['preset6']
            self.preset6_yaw.setText(str(preset['yaw_position']))
            self.preset6_pitch.setText(str(preset['pitch_position']))
            self.preset6_roll.setText(str(preset['roll_position']))
            self.preset6_lift.setText(str(preset['lift_position']))
            self.preset6_yaw_vel.setText(str(preset['yaw_velocity']))
            self.preset6_pitch_vel.setText(str(preset['pitch_velocity']))
            self.preset6_roll_vel.setText(str(preset['roll_velocity']))
            
    def update_control_params_ui(self, control_params):
        """更新控制参数UI显示"""
        # 更新偏航角(Yaw)控制参数
        if 'yaw' in control_params:
            params = control_params['yaw']
            self.velocity_edit_yaw.setText(str(params['velocity']))
            self.increment_edit_yaw.setText(str(params['increment']))
            self.min_angle_edit_yaw.setText(str(params['min_angle']))
            self.max_angle_edit_yaw.setText(str(params['max_angle']))
        
        # 更新俯仰角(Pitch)控制参数
        if 'pitch' in control_params:
            params = control_params['pitch']
            self.velocity_edit_pitch.setText(str(params['velocity']))
            self.increment_edit_pitch.setText(str(params['increment']))
            self.min_angle_edit_pitch.setText(str(params['min_angle']))
            self.max_angle_edit_pitch.setText(str(params['max_angle']))
        
        # 更新翻滚角(Roll)控制参数
        if 'roll' in control_params:
            params = control_params['roll']
            self.velocity_edit_roll.setText(str(params['velocity']))
            self.increment_edit_roll.setText(str(params['increment']))
            self.min_angle_edit_roll.setText(str(params['min_angle']))
            self.max_angle_edit_roll.setText(str(params['max_angle']))
        
    def update_motor_status(self, status):
        """更新电机状态"""
        self.motor_status = status
        
    def update_ui(self):
        """更新UI显示"""
        if hasattr(self, 'motor_status') and self.motor_status:
            # 更新升降状态
            if 'lift_status' in self.motor_status:
                self.lift_status_label.setText(f"升降状态: {self.motor_status['lift_status']}")
            
            if 'lift_position' in self.motor_status:
                self.lift_position_label.setText(f"升降高度: {self.motor_status['lift_position']:.2f} m")
            
            # 更新云台角度状态
            # if '偏航角(Yaw)' in self.motor_status:
            #     status = self.motor_status['偏航角(Yaw)']
            #     self.yaw_position_label.setText(f"偏航角: {status['position']:.1f} °")
            
            # if '俯仰角(Pitch)' in self.motor_status:
            #     status = self.motor_status['俯仰角(Pitch)']
            #     self.pitch_position_label.setText(f"俯仰角: {status['position']:.1f} °")
            
            # if '翻滚角(Roll)' in self.motor_status:
            #     status = self.motor_status['翻滚角(Roll)']
            #     self.roll_position_label.setText(f"翻滚角: {status['position']:.1f} °")
            
            # 更新偏航角(Yaw)状态
            if '偏航角(Yaw)' in self.motor_status:
                status = self.motor_status['偏航角(Yaw)']
                self.yaw_label.setText(f"偏航角(Yaw): {status['position']:.1f} °")
                self.yaw_vel_label.setText(f"速度: {status['velocity']:.3f} rad/s")
                self.yaw_torque_label.setText(f"力矩: {status['torque']:.3f} N·m")
            
            # 更新俯仰角(Pitch)状态
            if '俯仰角(Pitch)' in self.motor_status:
                status = self.motor_status['俯仰角(Pitch)']
                self.pitch_label.setText(f"俯仰角(Pitch): {status['position']:.1f} °")
                self.pitch_vel_label.setText(f"速度: {status['velocity']:.3f} rad/s")
                self.pitch_torque_label.setText(f"力矩: {status['torque']:.3f} N·m")
            
            # 更新翻滚角(Roll)状态
            if '翻滚角(Roll)' in self.motor_status:
                status = self.motor_status['翻滚角(Roll)']
                self.roll_label.setText(f"翻滚角(Roll): {status['position']:.1f} °")
                self.roll_vel_label.setText(f"速度: {status['velocity']:.3f} rad/s")
                self.roll_torque_label.setText(f"力矩: {status['torque']:.3f} N·m")
    
    def add_log_message(self, message):
        """添加日志消息"""
        timestamp = time.strftime("%H:%M:%S")
        self.log_text.append(f"[{timestamp}] {message}")
        
        # 自动滚动到底部
        scrollbar = self.log_text.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
        
    def apply_settings(self):
        """应用设置"""
        try:
            # 构建控制参数字典
            control_params = {
                'yaw': {
                    'velocity': float(self.velocity_edit_yaw.text()),
                    'increment': float(self.increment_edit_yaw.text()),
                    'min_angle': float(self.min_angle_edit_yaw.text()),
                    'max_angle': float(self.max_angle_edit_yaw.text())
                },
                'pitch': {
                    'velocity': float(self.velocity_edit_pitch.text()),
                    'increment': float(self.increment_edit_pitch.text()),
                    'min_angle': float(self.min_angle_edit_pitch.text()),
                    'max_angle': float(self.max_angle_edit_pitch.text())
                },
                'roll': {
                    'velocity': float(self.velocity_edit_roll.text()),
                    'increment': float(self.increment_edit_roll.text()),
                    'min_angle': float(self.min_angle_edit_roll.text()),
                    'max_angle': float(self.max_angle_edit_roll.text())
                }
            }
            
            # 验证参数
            for motor_type, params in control_params.items():
                if params['velocity'] <= 0:
                    raise ValueError(f"{motor_type}角速度必须大于0")
                if params['increment'] <= 0:
                    raise ValueError(f"{motor_type}角度增量必须大于0")
                if params['min_angle'] >= params['max_angle']:
                    raise ValueError(f"{motor_type}最小角度必须小于最大角度")
            
            # 更新控制参数
            if self.control_thread:
                self.control_thread.update_control_params(control_params)
                
            self.add_log_message(f"控制参数已应用: 偏航角[速度={control_params['yaw']['velocity']} rad/s, 增量={control_params['yaw']['increment']}°, 范围=[{control_params['yaw']['min_angle']}°, {control_params['yaw']['max_angle']}°]]")
            self.add_log_message(f"          俯仰角[速度={control_params['pitch']['velocity']} rad/s, 增量={control_params['pitch']['increment']}°, 范围=[{control_params['pitch']['min_angle']}°, {control_params['pitch']['max_angle']}°]]")
            self.add_log_message(f"          翻滚角[速度={control_params['roll']['velocity']} rad/s, 增量={control_params['roll']['increment']}°, 范围=[{control_params['roll']['min_angle']}°, {control_params['roll']['max_angle']}°]]")
            
        except ValueError as e:
            QMessageBox.warning(self, "输入错误", f"参数设置错误: {e}")
            
    def save_preset(self, preset_name):
        """保存预设参数"""
        try:
            if preset_name == 'preset1':
                preset_data = {
                    'yaw_position': float(self.preset1_yaw.text()),
                    'pitch_position': float(self.preset1_pitch.text()),
                    'roll_position': float(self.preset1_roll.text()),
                    'lift_position': float(self.preset1_lift.text()),
                    'yaw_velocity': float(self.preset1_yaw_vel.text()),
                    'pitch_velocity': float(self.preset1_pitch_vel.text()),
                    'roll_velocity': float(self.preset1_roll_vel.text())
                }
            elif preset_name == 'preset2':
                preset_data = {
                    'yaw_position': float(self.preset2_yaw.text()),
                    'pitch_position': float(self.preset2_pitch.text()),
                    'roll_position': float(self.preset2_roll.text()),
                    'lift_position': float(self.preset2_lift.text()),
                    'yaw_velocity': float(self.preset2_yaw_vel.text()),
                    'pitch_velocity': float(self.preset2_pitch_vel.text()),
                    'roll_velocity': float(self.preset2_roll_vel.text())
                }
            elif preset_name == 'preset3':
                preset_data = {
                    'yaw_position': float(self.preset3_yaw.text()),
                    'pitch_position': float(self.preset3_pitch.text()),
                    'roll_position': float(self.preset3_roll.text()),
                    'lift_position': float(self.preset3_lift.text()),
                    'yaw_velocity': float(self.preset3_yaw_vel.text()),
                    'pitch_velocity': float(self.preset3_pitch_vel.text()),
                    'roll_velocity': float(self.preset3_roll_vel.text())
                }
            elif preset_name == 'preset4':
                preset_data = {
                    'yaw_position': float(self.preset4_yaw.text()),
                    'pitch_position': float(self.preset4_pitch.text()),
                    'roll_position': float(self.preset4_roll.text()),
                    'lift_position': float(self.preset4_lift.text()),
                    'yaw_velocity': float(self.preset4_yaw_vel.text()),
                    'pitch_velocity': float(self.preset4_pitch_vel.text()),
                    'roll_velocity': float(self.preset4_roll_vel.text())
                }
            elif preset_name == 'preset5':
                preset_data = {
                    'yaw_position': float(self.preset5_yaw.text()),
                    'pitch_position': float(self.preset5_pitch.text()),
                    'roll_position': float(self.preset5_roll.text()),
                    'lift_position': float(self.preset5_lift.text()),
                    'yaw_velocity': float(self.preset5_yaw_vel.text()),
                    'pitch_velocity': float(self.preset5_pitch_vel.text()),
                    'roll_velocity': float(self.preset5_roll_vel.text())
                }
            elif preset_name == 'preset6':
                preset_data = {
                    'yaw_position': float(self.preset6_yaw.text()),
                    'pitch_position': float(self.preset6_pitch.text()),
                    'roll_position': float(self.preset6_roll.text()),
                    'lift_position': float(self.preset6_lift.text()),
                    'yaw_velocity': float(self.preset6_yaw_vel.text()),
                    'pitch_velocity': float(self.preset6_pitch_vel.text()),
                    'roll_velocity': float(self.preset6_roll_vel.text())
                }
            
            # 动态获取当前控制参数范围
            try:
                yaw_min = float(self.min_angle_edit_yaw.text())
                yaw_max = float(self.max_angle_edit_yaw.text())
                pitch_min = float(self.min_angle_edit_pitch.text())
                pitch_max = float(self.max_angle_edit_pitch.text())
                roll_min = float(self.min_angle_edit_roll.text())
                roll_max = float(self.max_angle_edit_roll.text())
            except Exception:
                yaw_min, yaw_max = -180, 180
                pitch_min, pitch_max = -90, 90
                roll_min, roll_max = -90, 90

            if (preset_data['yaw_position'] < yaw_min or preset_data['yaw_position'] > yaw_max or
                preset_data['pitch_position'] < pitch_min or preset_data['pitch_position'] > pitch_max or
                preset_data['roll_position'] < roll_min or preset_data['roll_position'] > roll_max):
                QMessageBox.warning(self, "输入错误", f"预设角度超出允许范围\nYaw范围: [{yaw_min}, {yaw_max}]\nPitch范围: [{pitch_min}, {pitch_max}]\nRoll范围: [{roll_min}, {roll_max}]")
                return
                
            if (preset_data['yaw_velocity'] <= 0 or preset_data['pitch_velocity'] <= 0 or 
                preset_data['roll_velocity'] <= 0):
                QMessageBox.warning(self, "输入错误", "速度值必须大于0")
                return
                
            # 更新预设
            if self.control_thread:
                self.control_thread.update_preset(preset_name, preset_data)
            
        except ValueError as e:
            QMessageBox.warning(self, "输入错误", f"预设参数设置错误: {e}")
            
    def execute_preset(self, preset_name):
        """执行预设动作"""
        if self.control_thread:
            self.control_thread.execute_preset(preset_name)
            
    def emergency_stop(self):
        """紧急停止"""
        if self.control_thread and self.control_thread.controller:
            # self.control_thread.controller.cleanCMD()
            self.add_log_message("紧急停止已执行")
            
    def closeEvent(self, event):
        """关闭事件处理：先执行预设1，保持电机使能，然后关闭软件"""
        # 执行预设1
        self.add_log_message("关闭软件前自动执行预设1...")
        self.execute_preset('preset1')
        
        # 等待预设1执行完成
        import time
        self.add_log_message("等待预设1执行完成...")
        time.sleep(5.0)  # 等待3秒让预设1完成执行
        
        # 停止控制线程，但保持电机使能（不调用cleanCMD或禁用电机）
        if self.control_thread:
            self.control_thread.running = False  # 直接设置running为False
            # 不调用stop()方法，避免触发电机关闭
        
        self.add_log_message("软件已关闭，电机保持使能状态")
        event.accept()


def main():
    # 配置can2接口
    def configure_can2():
        try:
            subprocess.run(["sudo", "ifconfig", "can2", "down"], check=True)
            subprocess.run(["sudo", "ip", "link", "set", "can2", "type", "can", "bitrate", "500000"], check=True)
            subprocess.run(["sudo", "ifconfig", "can2", "up"], check=True)
            return True
        except Exception as e:
            print(f"配置can2失败: {e}")
            print("🔧 将在模拟模式下运行程序")
            return False

    # 尝试配置can2，失败也继续运行
    can_available = configure_can2()
    if not can_available:
        print("⚠️ CAN接口不可用，程序将在模拟模式下运行")
        print("🔧 在模拟模式下，您可以：")
        print("   - 测试GUI界面")
        print("   - 查看模拟的电机状态")
        print("   - 测试预设功能")
        print("   - 验证控制参数设置")

    # 启动Qt应用
    app = QApplication(sys.argv)
    
    # 设置应用程序基本信息（使用英文避免编码问题）
    app.setApplicationName("VehicleControlSystem")
    app.setApplicationDisplayName("Vehicle Control System")
    
    gui = MotorControlGUI()
    gui.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()