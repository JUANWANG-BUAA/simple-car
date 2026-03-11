"""
极简达妙电机控制 - 功能完整版
基于 damiao.py 重构
"""
import struct
import time
import threading
from can import Bus, Message

from .enums import DM_Motor_Type, Control_Mode
from .config import CanId, Commands, Defaults, LIMIT_PARAMS, CAN_CHANNEL, BITRATE, DmActData


class Motor:
    """单个电机状态"""
    def __init__(self, motor_type, mode, can_id, master_id):
        self.motor_type = motor_type
        self.mode = mode
        self.can_id = can_id
        self.master_id = master_id
        self.limit = LIMIT_PARAMS[motor_type.value] if motor_type.value < len(LIMIT_PARAMS) else [12.5, 25, 200]
        self.pos = 0.0
        self.vel = 0.0
        self.tau = 0.0


class MotorController:
    """
    电机控制器 - 功能完整
    
    功能:
    - 多电机管理(yaw/pitch/roll)
    - 位置/速度控制(POS_VEL_MODE)
    - 电机使能/禁用
    - 状态反馈解析(位置、速度、力矩)
    - 数值转换(uint<->float)
    """
    
    def __init__(self, motor_configs, channel=CAN_CHANNEL, bitrate=BITRATE, simulation=False):
        self.channel = channel
        self.bitrate = bitrate
        self.simulation = simulation
        self._running = threading.Event()
        self.motors = {}
        
        for cfg in motor_configs:
            motor = Motor(cfg.motor_type, cfg.mode, cfg.can_id, cfg.mst_id)
            self.motors[cfg.can_id] = motor
            self.motors[cfg.mst_id] = motor
        
        if simulation:
            self.bus = None
            print(f'[Damiao] Simulation mode')
        else:
            import os
            os.system(f'sudo ip link set {channel} down 2>/dev/null')
            time.sleep(0.1)
            os.system(f'sudo ip link set {channel} type can bitrate {bitrate}')
            time.sleep(0.1)
            os.system(f'sudo ip link set {channel} up')
            time.sleep(0.3)
            self.bus = Bus(channel=channel, bitrate=bitrate, bustype='socketcan')
            print(f'[Damiao] CAN {channel} @ {bitrate}bps')
        
        self._running.set()
        self._recv_thread = threading.Thread(target=self._recv_loop, daemon=True)
        self._recv_thread.start()
        self._enable_all()
    
    @staticmethod
    def _uint_to_float(x, xmin, xmax, bits):
        """无符号整数转浮点数"""
        span = xmax - xmin
        return (x / ((1 << bits) - 1)) * span + xmin
    
    def _send_frame(self, can_id, data, extended=False):
        """发送CAN帧"""
        if self.simulation:
            print(f'[SIM TX] ID=0x{can_id:03X} DATA={bytes(data).hex().upper()}')
            return True
        try:
            msg = Message(arbitration_id=can_id, data=data, is_extended_id=extended)
            self.bus.send(msg)
            return True
        except Exception as e:
            print(f'[Damiao ERR] Send failed: {e}')
            return False
    
    def _recv_loop(self):
        """CAN接收线程"""
        while self._running.is_set():
            try:
                msg = self.bus.recv(0.1) if self.bus else None
                if msg:
                    self._process_frame(msg)
            except Exception:
                pass
    
    def _process_frame(self, msg):
        """处理反馈帧"""
        can_id = msg.arbitration_id
        if can_id not in self.motors:
            return
        
        motor = self.motors[can_id]
        d = msg.data
        
        pos_uint = (d[1] << 8) | d[2]
        motor.pos = self._uint_to_float(pos_uint, -motor.limit[0], motor.limit[0], 16)
        
        vel_uint = (d[3] << 4) | (d[4] >> 4)
        motor.vel = self._uint_to_float(vel_uint, -motor.limit[1], motor.limit[1], 12)
        
        tau_uint = ((d[4] & 0x0F) << 8) | d[5]
        motor.tau = self._uint_to_float(tau_uint, -motor.limit[2], motor.limit[2], 12)
    
    def _enable_all(self):
        """使能所有电机"""
        for can_id in self.motors:
            motor = self.motors[can_id]
            if motor.can_id == can_id:
                for _ in range(5):
                    self._send_frame(can_id, [0xFF] * 7 + [Commands.ENABLE])
                    time.sleep(0.002)
        print('[Damiao] All motors enabled')
    
    def _disable_all(self):
        """禁用所有电机"""
        for can_id in self.motors:
            motor = self.motors[can_id]
            if motor.can_id == can_id:
                for _ in range(5):
                    self._send_frame(can_id, [0xFF] * 7 + [Commands.DISABLE])
                    time.sleep(0.002)
        print('[Damiao] All motors disabled')
    
    def set_pos_vel(self, motor_id, position, velocity):
        """
        设置电机位置和速度 - 与原代码control_pos_vel一致
        
        Args:
            motor_id: 电机CAN ID
            position: 目标位置(rad)
            velocity: 目标速度(rad/s)
        """
        motor = self.motors.get(motor_id)
        if not motor:
            return False
        
        position = max(-motor.limit[0], min(motor.limit[0], position))
        velocity = max(-motor.limit[1], min(motor.limit[1], velocity))
        
        can_id = motor.can_id | CanId.CMD_OFFSET
        pos_bytes = struct.pack('<f', position)
        vel_bytes = struct.pack('<f', velocity)
        data = list(pos_bytes) + list(vel_bytes)
        
        self._send_frame(can_id, data)
        
        if self.simulation:
            motor.pos = position
            motor.vel = velocity
        
        return True
    
    def get_status(self, motor_id):
        """获取电机状态"""
        motor = self.motors.get(motor_id)
        if motor:
            return {'position': motor.pos, 'velocity': motor.vel, 'torque': motor.tau}
        return None
    
    def stop(self):
        """停止所有电机 (保持当前位置)"""
        for can_id in self.motors:
            motor = self.motors[can_id]
            if motor.can_id == can_id:
                self.set_pos_vel(can_id, motor.pos, 0)
    
    def close(self):
        """关闭控制器"""
        self._disable_all()
        self._running.clear()
        if self.bus:
            self.bus.shutdown()
        print('[Damiao] Closed')
    
    def __enter__(self):
        return self
    
    def __exit__(self, *args):
        self.close()
