import os
import time
import sys
import threading
import signal
import struct
from enum import IntEnum
from dataclasses import dataclass
from can import Bus, Message, CanError

# 导入统一日志系统
from logging_system import (
    log_gimbal, log_motor, log_can, log_debug, log_error, log_success, log_warning, log_info
)

class DM_Motor_Type(IntEnum):
    """
    达妙电机类型枚举类
    
    定义了支持的所有达妙（DM）伺服电机型号，每种型号具有不同的
    额定扭矩、转速和功率特性，适用于不同的应用场景。
    
    Attributes:
        DM3507: 小型伺服电机，适用于轻载应用
        DM4310/DM4310_48V: 中型伺服电机，24V/48V版本
        DM4340/DM4340_48V: 中大型伺服电机，高扭矩输出
        DM6006: 工业级伺服电机
        DM6248: 高扭矩工业伺服电机
        DM8006/DM8009: 大型伺服电机，重载应用
        DM10010L/DM10010: 超大扭矩伺服电机，用于云台系统
        DMH3510: 高转速伺服电机
        DMG6220: 高性能伺服电机
        DMS3519: 特殊应用伺服电机
        Num_Of_Motor: 电机类型总数（用于数组边界）
    """
    DM3507 = 0
    DM4310 = 1
    DM4310_48V = 2
    DM4340 = 3
    DM4340_48V = 4
    DM6006 = 5
    DM6248 = 6
    DM8006 = 7
    DM8009 = 8
    DM10010L = 9
    DM10010 = 10
    DMH3510 = 11
    DMG6220 = 12
    DMS3519 = 13
    Num_Of_Motor = 14

class Control_Mode(IntEnum):
    """
    电机控制模式枚举类
    
    定义了达妙电机支持的各种控制模式，用于设置电机的工作方式。
    不同模式适用于不同的应用需求，如位置控制、速度控制或力矩控制。
    
    Attributes:
        MIT_MODE (0x000): MIT模式，支持位置、速度、力矩的混合控制
        POS_VEL_MODE (0x100): 位置速度模式，同时控制目标位置和最大速度
        VEL_MODE (0x200): 纯速度模式，控制电机以指定速度运行
        POS_FORCE_MODE (0x300): 位置力矩模式，同时控制位置和输出力矩
    """
    MIT_MODE = 0x000
    POS_VEL_MODE = 0x100
    VEL_MODE = 0x200
    POS_FORCE_MODE = 0x300

class Control_Mode_Code(IntEnum):
    """
    控制模式代码枚举类
    
    用于CAN通信中切换电机控制模式的命令代码。
    这些代码被写入电机的控制模式寄存器（寄存器地址10）来切换工作模式。
    
    Attributes:
        MIT (1): MIT控制模式代码
        POS_VEL (2): 位置速度控制模式代码
        VEL (3): 速度控制模式代码
        POS_FORCE (4): 位置力矩控制模式代码
    """
    MIT = 1
    POS_VEL = 2
    VEL = 3
    POS_FORCE = 4

@dataclass
class DmActData:
    """
    达妙电机动作数据类
    
    用于配置单个电机的基本信息，包含电机类型、控制模式、
    CAN通信ID和主机ID。通常作为MotorController的初始化参数。
    
    Attributes:
        motorType (DM_Motor_Type): 电机型号类型
        mode (Control_Mode): 控制模式
        can_id (int): 电机CAN通信ID（电机发送数据时使用）
        mst_id (int): 主机ID（主机发送命令时使用）
    
    Example:
        >>> config = DmActData(DM_Motor_Type.DM10010L, Control_Mode.POS_VEL_MODE, 0x001, 0x701)
    """
    motorType: DM_Motor_Type
    mode: Control_Mode
    can_id: int
    mst_id: int

class ValueUnion:
    """
    值联合类
    
    用于在电机参数存储中同时支持浮点数和整数值。
    通过此类可以在同一个参数位置存储不同类型的数值。
    
    Attributes:
        floatValue (float): 浮点数值，默认为0.0
        intValue (int): 整数值，默认为0
    """
    def __init__(self):
        self.floatValue = 0.0
        self.intValue = 0

class ValueType:
    """
    值类型类
    
    封装了ValueUnion并添加类型标记，用于在电机参数系统中
    区分存储的是浮点数还是整数。
    
    Attributes:
        value (ValueUnion): 实际存储的数值（浮点或整数）
        isFloat (bool): 标记存储的是否为浮点数，True表示浮点数，False表示整数
    """
    def __init__(self):
        self.value = ValueUnion()
        self.isFloat = False

class Motor:
    """
    电机类
    
    表示单个达妙伺服电机的状态和数据。包含电机的类型、控制模式、
    CAN通信ID、运动状态（位置、速度、力矩）以及参数存储功能。
    
    Attributes:
        Motor_Type (DM_Motor_Type): 电机型号类型
        mode (Control_Mode): 当前控制模式
        Can_id (int): 电机CAN通信ID
        Master_id (int): 主机通信ID
        limit_param (list): 电机限制参数 [最大位置, 最大速度, 最大力矩]
        param_map (dict): 存储的电机参数字典
        last_time_ (float): 上次更新时间戳
        delta_time_ (float): 时间间隔
        state_q (float): 当前位置状态
        state_dq (float): 当前速度状态
        state_tau (float): 当前力矩状态
    
    Methods:
        updateTimeInterval: 更新并返回时间间隔
        receive_data: 接收并更新电机状态数据
        set_param/get_param_as_float/get_param_as_uint32: 参数存取方法
    """
    def __init__(self, motor_type, ctrl_mode, can_id, master_id):
        self.Motor_Type = motor_type
        self.mode = ctrl_mode
        self.Can_id = can_id
        self.Master_id = master_id
        if motor_type.value < len(limit_param):
            self.limit_param = limit_param[motor_type.value]
        else:
            raise ValueError(f"Invalid motor type: {motor_type}")
        self.param_map = {}
        self.last_time_ = time.monotonic()
        self.delta_time_ = 0.0
        self.state_q = 0.0
        self.state_dq = 0.0
        self.state_tau = 0.0

    def updateTimeInterval(self):
        now = time.monotonic()
        self.delta_time_ = now - self.last_time_
        self.last_time_ = now
        return self.delta_time_

    def getTimeInterval(self):
        return self.delta_time_

    def receive_data(self, q, dq, tau):
        self.state_q = q
        self.state_dq = dq
        self.state_tau = tau

    def set_param(self, key, value):
        v = ValueType()
        if isinstance(value, int):
            v.value.intValue = value
            v.isFloat = False
        elif isinstance(value, float):
            v.value.floatValue = value
            v.isFloat = True
        self.param_map[key] = v

    def get_param_as_float(self, key):
        v = self.param_map.get(key)
        if v and v.isFloat:
            return v.value.floatValue
        return 0.0

    def get_param_as_uint32(self, key):
        v = self.param_map.get(key)
        if v and not v.isFloat:
            return v.value.intValue
        return 0

    def is_have_param(self, key):
        return key in self.param_map

    def GetMotorType(self):
        return self.Motor_Type

    def GetMotorMode(self):
        return self.mode

    def get_limit_param(self):
        return self.limit_param

    def GetMasterId(self):
        return self.Master_id

    def GetCanId(self):
        return self.Can_id

    def Get_Position(self):
        return self.state_q

    def Get_Velocity(self):
        return self.state_dq

    def Get_tau(self):
        return self.state_tau

    def set_mode(self, value):
        self.mode = value

limit_param = [
    [12.566, 50, 5],   # DM3507
    [12.5, 30, 10],   # DM4310
    [12.5, 50, 10],   # DM4310_48V
    [12.5, 10, 28],   # DM4340
    [12.5, 20, 28],   # DM4340_48V
    [12.5, 45, 12],   # DM6006
    [12.566, 20, 120],   # DM6248
    [12.5, 45, 20],   # DM8006
    [12.5, 45, 54],   # DM8009
    [12.5, 25, 200],  # DM10010L
    [12.5, 20, 200],  # DM10010
    [12.5, 280, 1],   # DMH3510
    [12.5, 2000, 2],    # DMS3519
    [12.5, 45, 10]    # DMG6220
]

class MotorController:
    """
    电机控制器类，提供初始化、位置速度控制和清空命令功能
    """
    
    def __init__(self, sn: str, motor_configs: list, can_channel: str = 'can3', bitrate: int = 250000):
        """
        初始化电机控制器
        
        :param sn: 序列号
        :param motor_configs: 电机配置列表，包含DmActData对象
        :param can_channel: CAN通道名称
        :param bitrate: CAN总线波特率
        """
        self.sn = sn
        self.motor_configs = motor_configs
        self.can_channel = can_channel
        self.bitrate = bitrate
        
        # 线程控制
        self.running = threading.Event()
        self.running.set()
        self.clean_cmd_event = threading.Event()
        
        # 电机字典
        self.motors = {}
        
        # 初始化CAN总线
        self._setup_can_interface()
        
        # 初始化电机
        self._init_motors()
        
        # 启动CAN接收线程
        self.receive_thread = threading.Thread(target=self._receive_can_frames)
        self.receive_thread.daemon = True
        self.receive_thread.start()
        
        # 使能所有电机
        self._enable_all()
        
        log_success("Motor_Controller init success")

    def _setup_can_interface(self):
        """配置CAN硬件接口"""
        try:
            # 关闭CAN接口（防止残留配置）
            os.system(f"sudo ifconfig {self.can_channel} down")
            time.sleep(0.5)

            # 设置CAN接口参数
            os.system(f"sudo ip link set {self.can_channel} type can bitrate {self.bitrate}")
            time.sleep(0.5)

            # 启动CAN接口
            os.system(f"sudo ifconfig {self.can_channel} up")
            time.sleep(0.5)

            # 初始化CAN总线
            self.bus = Bus(channel=self.can_channel, bitrate=self.bitrate, bustype='socketcan')
            print(f"✅ CAN接口 [{self.can_channel}] 配置完成（波特率：{self.bitrate}）")
            
        except CanError as e:
            print(f"❌ CAN接口初始化失败: {e}")
            sys.exit(1)
        except Exception as e:
            print(f"❌ CAN接口配置错误: {str(e)}")
            sys.exit(1)

    def _init_motors(self):
        """初始化所有电机"""
        for act_data in self.motor_configs:
            motor = Motor(act_data.motorType, act_data.mode, act_data.can_id, act_data.mst_id)
            self.motors[motor.GetCanId()] = motor
            self.motors[motor.GetMasterId()] = motor

    def _receive_can_frames(self):
        """CAN接收线程"""
        while self.running.is_set():
            try:
                message = self.bus.recv(timeout=0.1)
                if message:
                    self._process_can_frame(message)
            except CanError as e:
                print(f"❌ CAN帧接收错误: {e}")
                break

    def _process_can_frame(self, message):
        """处理接收到的CAN帧"""
        can_id = message.arbitration_id
        data = message.data
      
        # 调试信息
        # print(f"📥 收到CAN帧: ID=0x{can_id:x}, 数据={[hex(b) for b in data]}")
      
        # 处理电机状态反馈
        if can_id in self.motors:
            motor = self.motors[can_id]
            # 解析状态位（第一个字节的高4位）
            status = (data[0] >> 4) & 0xF
            status_str = {
                0: "Disabled", 1: "Enabled", 8: "Overvoltage", 
                9: "Undervoltage", 10: "Overcurrent", 11: "MOS Overheat",
                12: "Motor Overheat", 13: "Comm Loss", 14: "Overload"
            }.get(status, f"Unknown({status})")
            # print(f"⚡ 电机 0x{can_id:03X} 状态: {status_str}")
        
            # 解析位置、速度、力矩
            q_uint = (data[1] << 8) | data[2]
            dq_uint = (data[3] << 4) | (data[4] >> 4)
            tau_uint = ((data[4] & 0xF) << 8) | data[5]
        
            # 转换为实际值
            limit_cmd = motor.get_limit_param()
            q = self._uint_to_float(q_uint, -limit_cmd[0], limit_cmd[0], 16)
            dq = self._uint_to_float(dq_uint, -limit_cmd[1], limit_cmd[1], 12)
            tau = self._uint_to_float(tau_uint, -limit_cmd[2], limit_cmd[2], 12)
        
            # 更新电机状态
            motor.receive_data(q, dq, tau)

    def _uint_to_float(self, x, xmin, xmax, bits):
        """将无符号整数转换为浮点数"""
        span = xmax - xmin
        return (x / ((1 << bits) - 1)) * span + xmin

    def _enable_all(self):
        """使能所有电机"""
        for motor in self.motors.values():
            self._switch_control_mode(motor, Control_Mode_Code.POS_VEL)
            time.sleep(0.01)
      
        for motor in self.motors.values():
            for _ in range(5):
                self._control_cmd(motor.GetCanId(), 0xFC)
                time.sleep(0.002)
      
        log_success("所有电机已使能")

    def _disable_all(self):
        """禁用所有电机"""
        for motor in self.motors.values():
            for _ in range(5):
                self._control_cmd(motor.GetCanId(), 0xFD)
                time.sleep(0.002)
        log_success("所有电机已禁用")

    def _control_cmd(self, can_id, cmd):
        """发送控制命令"""
        data = [0xFF] * 8
        data[-1] = cmd
        self._send_can_frame(can_id, data)

    def _send_can_frame(self, can_id, data):
        """发送CAN帧"""
        try:
            message = Message(
                arbitration_id=can_id,
                data=data,
                is_extended_id=False
            )
            self.bus.send(message)
            # 调试用：显示发送的CAN帧
            # print(f"📤 发送CAN帧: ID=0x{can_id:x}, 数据={[hex(b) for b in data]}")
        except CanError as e:
            print(f"❌ CAN帧发送失败: {e}")

    def _switch_control_mode(self, motor, mode):
        """切换控制模式"""
        cmd = [mode, 0, 0, 0]
        self._write_motor_param(motor, 10, cmd)  # 10是控制模式寄存器

    def _write_motor_param(self, motor, reg_id, data):
        """写入电机参数"""
        can_id = 0x7FF  # 使用固定ID发送参数命令
        payload = [0x55, reg_id] + data
        # 补零到8字节
        while len(payload) < 8:
            payload.append(0)
        self._send_can_frame(can_id, payload)

    def control_pos_vel(self, motor_id: int, position: float, velocity: float) -> bool:
        """
        控制电机位置和速度
        
        :param motor_id: 电机ID
        :param position: 目标位置
        :param velocity: 目标速度
        :return: 成功返回True，失败返回False
        """
        if not self.running.is_set() or self.clean_cmd_event.is_set():
            return False
            
        motor = self.getMotor(motor_id)
        if not motor:
            log_warning(f"未找到电机 ID: 0x{motor_id:03X}")
            return False
            
        try:
            can_id = motor.GetCanId() | 0x100
            pos_bytes = struct.pack('<f', position)
            vel_bytes = struct.pack('<f', velocity)
            data = list(pos_bytes) + list(vel_bytes)
            if len(data) < 8:
                data += [0] * (8 - len(data))
                print(f"[DEBUG] control_pos_vel: motor_id=0x{motor_id:03X}, position={position}, velocity={velocity}, can_id=0x{can_id:03X}, data={data}")
            self._send_can_frame(can_id, data)
            return True
        except Exception as e:
            log_error(f"位置速度控制失败 (电机 0x{motor_id:03X}): {e}")
            return False

    def getMotor(self, motor_id: int):
        """
        获取电机对象
        
        :param motor_id: 电机ID
        :return: 电机对象，如果未找到返回None
        """
        return self.motors.get(motor_id)

    def cleanCMD(self):
        """
        清空命令：停止所有电机的运动
        当前正在执行的命令会继续执行，但后续命令会被忽略
        """
        log_motor("执行清空命令，停止所有电机运动...")
        self.clean_cmd_event.set()
        
        # 将所有电机的速度设置为0，使其停止运动
        for motor_id, motor in self.motors.items():
            if hasattr(motor, 'GetCanId') and motor_id == motor.GetCanId():
                try:
                    self.control_pos_vel(motor_id, motor.Get_Position(), 0.0)
                    log_motor(f"电机 0x{motor_id:03X} 已停止")
                except Exception as e:
                    log_warning(f"停止电机 0x{motor_id:03X} 失败: {e}")
        
        time.sleep(0.1)
        log_success("所有电机已停止")

    def get_motor_status(self, motor_id: int):
        """
        获取电机状态
        
        :param motor_id: 电机ID
        :return: 包含位置、速度、力矩的字典，如果未找到返回None
        """
        motor = self.getMotor(motor_id)
        if motor:
            return {
                'position': motor.Get_Position(),
                'velocity': motor.Get_Velocity(),
                'torque': motor.Get_tau()
            }
        return None

    def close(self, disable_motors=True):
        """
        关闭控制器，清理资源
        
        :param disable_motors: 是否禁用电机，默认True。设为False可保持电机使能状态
        """
        log_motor("正在关闭电机控制器...")
        self.running.clear()
        self.clean_cmd_event.set()
        
        # 根据参数决定是否禁用电机
        if disable_motors:
            self._disable_all()
        else:
            log_motor("保持电机使能状态，未禁用电机")
        
        # 关闭CAN总线
        if hasattr(self, 'bus'):
            self.bus.shutdown()
            print("✅ CAN接口已关闭")
        
        # 等待接收线程结束
        if hasattr(self, 'receive_thread') and self.receive_thread.is_alive():
            self.receive_thread.join(timeout=2.0)
            print("✅ 接收线程已停止")
            
        if disable_motors:
            print("🎉 电机控制器已完全关闭")
        else:
            print("🎉 电机控制器已关闭（电机保持使能）")

    def __enter__(self):
        """支持with语句"""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """支持with语句自动关闭"""
        self.close(disable_motors=False)  # 默认不关闭电机
        if exc_type:
            print(f"❌ 发生异常: {exc_type.__name__} - {exc_val}")
        return False  # 不抑制异常


# 测试程序
def test_three_motors():
    """测试三个电机的程序"""
    
    # 电机配置
    canid1, mstid1 = 0x001, 0x701
    canid2, mstid2 = 0x002, 0x702
    canid3, mstid3 = 0x003, 0x703
    
    motor_configs = [
        DmActData(DM_Motor_Type.DM10010L, Control_Mode.POS_VEL_MODE, canid1, mstid1),
        DmActData(DM_Motor_Type.DM10010L, Control_Mode.POS_VEL_MODE, canid2, mstid2),
        DmActData(DM_Motor_Type.DM10010L, Control_Mode.POS_VEL_MODE, canid3, mstid3)
    ]
    
    # 创建电机控制器
    with MotorController("1CE4A0B5880DF4F43B274D9975DAB065", motor_configs, 'can3', 250000) as controller:
        
        print("🚀 开始测试三个电机...")
        
        try:
            # 测试循环
            for cycle in range(3):  # 运行3个循环
                if not controller.running.is_set():
                    break
                    
                print(f"\n🔄 第 {cycle + 1} 个循环开始")
                
                # 控制所有电机运动到正方向
                print("⬆️ 控制电机向正方向运动...")
                for motor_id in [canid1, canid2, canid3]:
                    controller.control_pos_vel(motor_id, 0.2, 0.2)
                    time.sleep(0.01)  # 短暂延时
                
                # 显示电机状态
                print("📊 电机状态:")
                for motor_id in [canid1, canid2, canid3]:
                    status = controller.get_motor_status(motor_id)
                    if status:
                        print(f"  电机 0x{motor_id:03X}: 位置={status['position']:.4f}, "
                              f"速度={status['velocity']:.4f}, 力矩={status['torque']:.4f}")
                
                time.sleep(3)  # 等待3秒
                
                # 控制所有电机运动到负方向
                print("⬇️ 控制电机向负方向运动...")
                for motor_id in [canid1, canid2, canid3]:
                    controller.control_pos_vel(motor_id, -0.2, 0.2)
                    time.sleep(0.01)  # 短暂延时
                
                # 显示电机状态
                print("📊 电机状态:")
                for motor_id in [canid1, canid2, canid3]:
                    status = controller.get_motor_status(motor_id)
                    if status:
                        print(f"  电机 0x{motor_id:03X}: 位置={status['position']:.4f}, "
                              f"速度={status['velocity']:.4f}, 力矩={status['torque']:.4f}")
                
                time.sleep(3)  # 等待3秒
                
                # 每完成一个循环后，测试cleanCMD功能
                if cycle == 1:
                    print("\n🧪 测试 cleanCMD 功能...")
                    controller.cleanCMD()
                    time.sleep(2)  # 等待2秒观察电机是否停止
                    
                    # 重新开始运动
                    print("🔄 重新开始运动...")
            
            print("\n✅ 测试完成")
            
        except KeyboardInterrupt:
            print("\n⚠️ 用户中断测试")
            controller.cleanCMD()


if __name__ == "__main__":
    # 设置信号处理
    def signal_handler(signum, frame):
        print(f"\n⚠️ 收到中断信号 ({signum})，正在退出...")
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    
    # 运行测试
    try:
        test_three_motors()
    except Exception as e:
        print(f"❌ 测试过程中发生错误: {e}")
    finally:
        print("🎉 程序结束")