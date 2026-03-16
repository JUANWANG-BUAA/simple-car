"""
极简达妙电机控制 - 功能完整版
基于 damiao.py 重构
"""
import struct
import time
import math
import threading
from typing import Optional, Dict, List, Any
from can import Bus, Message

from .enums import DM_Motor_Type, Control_Mode
from .config import CanId, Commands, Defaults, LIMIT_PARAMS, CAN_CHANNEL, BITRATE, DmActData


class _DummyLog:
    """虚拟日志 - 无日志时使用彩色print"""
    # ANSI 颜色代码
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    MAGENTA = '\033[95m'
    DIM = '\033[2m'
    RESET = '\033[0m'
    
    def info(self, msg): 
        print(f'{self.CYAN}[Damiao] {self.RESET}{msg}')
    def debug(self, msg): 
        print(f'{self.DIM}[Damiao] {msg}{self.RESET}')
    def warning(self, msg): 
        print(f'{self.YELLOW}[Damiao WARN] {self.RESET}{msg}')
    def error(self, msg): 
        print(f'{self.RED}[Damiao ERR] {self.RESET}{msg}')
    def state(self, **kwargs): 
        # 模拟模式下打印到达信息
        if 'target_pos' in kwargs:
            print(f'{self.GREEN}[Damiao] Motor {kwargs.get("motor_id", "?")} reached target {kwargs["target_pos"]:.2f} deg{self.RESET}')
        elif 'position' in kwargs:
            print(f'{self.MAGENTA}[Damiao] {kwargs.get("motor_id", "?")}: pos={kwargs["position"]:.2f} deg vel={kwargs.get("velocity", 0):.2f} deg/s{self.RESET}')
    def sensor(self, **kwargs): 
        pass
    def can_tx(self, can_id, data): 
        print(f'{self.DIM}[Damiao] TX 0x{can_id:03X} {data.hex().upper()}{self.RESET}')
    def can_rx(self, can_id, data): 
        print(f'{self.DIM}[Damiao] RX 0x{can_id:03X} {data.hex().upper()}{self.RESET}')


class Motor:
    """单个电机状态"""
    def __init__(self, motor_type: DM_Motor_Type, mode: Control_Mode, can_id: int, master_id: int):
        self.motor_type: DM_Motor_Type = motor_type
        self.mode: Control_Mode = mode
        self.can_id: int = can_id
        self.master_id: int = master_id
        self.limit: List[float] = LIMIT_PARAMS[motor_type.value] if motor_type.value < len(LIMIT_PARAMS) else [12.5, 25, 200]
        self.pos: float = 0.0
        self.vel: float = 0.0
        self.tau: float = 0.0
        # 模拟模式用
        self._cmd_time: float = 0.0     # 命令发送时间
        self._cmd_pos: float = 0.0      # 命令目标位置
        self._cmd_vel: float = 0.0      # 命令速度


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
    
    def __init__(self, motor_configs: List[DmActData], channel: str = CAN_CHANNEL, 
                 bitrate: int = BITRATE, simulation: bool = False,
                 logger: Optional[Any] = None) -> None:
        self.channel = channel
        self.bitrate = bitrate
        self.simulation = simulation
        self._running = threading.Event()
        self.motors : Dict[int, Motor] = {}
        self._sim_threads = {}  # 模拟模式下的更新线程
        self._lock = threading.Lock()  # 线程锁保护 motor 状态
        
        # 使能状态
        self._enabled = False
        
        # 日志接口
        self.log = logger if logger else _DummyLog()
        
        for cfg in motor_configs:
            motor = Motor(cfg.motor_type, cfg.mode, cfg.can_id, cfg.mst_id)
            self.motors[cfg.can_id] = motor
            self.motors[cfg.mst_id] = motor
        
        if simulation:
            self.bus = None
            self.log.info('Simulation mode')
            self._running.set()
            self._sim_thread = threading.Thread(target=self._sim_loop, daemon=True)
            self._sim_thread.start()
            
        else:
            try:
                import os
                import subprocess
                
                # 检查CAN接口是否存在
                result = subprocess.run(['ip', 'link', 'show', channel], 
                                      capture_output=True, text=True)
                if result.returncode != 0:
                    raise RuntimeError(f'CAN interface {channel} not found')
                
                # 配置CAN接口
                os.system(f'sudo ip link set {channel} down 2>/dev/null')
                time.sleep(0.1)
                os.system(f'sudo ip link set {channel} type can bitrate {bitrate}')
                time.sleep(0.1)
                os.system(f'sudo ip link set {channel} up')
                time.sleep(0.3)
                
                # 尝试创建CAN总线连接
                self.bus = Bus(channel=channel, bitrate=bitrate, bustype='socketcan')
                self.log.info(f'CAN {channel} @ {bitrate}bps')
                
                self._running.set()
                self._recv_thread = threading.Thread(target=self._recv_loop, daemon=True)
                self._recv_thread.start()
                
                # 等待接收线程启动并收到第一个反馈帧
                time.sleep(0.5)
                
            except Exception as e:
                # CAN初始化失败，自动切换到仿真模式
                self.log.warning(f'CAN initialization failed: {e}')
                self.log.info('Auto-switching to simulation mode')
                self.simulation = True
                self.bus = None
                self._running.set()
                self._sim_thread = threading.Thread(target=self._sim_loop, daemon=True)
                self._sim_thread.start()

        self._enable_all()
        
        # 使能后等待电机反馈稳定
        if not simulation:
            time.sleep(0.5)
    
    @staticmethod
    def _uint_to_float(x, xmin, xmax, bits):
        """无符号整数转浮点数"""
        span = xmax - xmin
        return (x / ((1 << bits) - 1)) * span + xmin
    
    def _send_frame(self, can_id, data, extended=False):
        """发送CAN帧"""
        self.log.can_tx(can_id, bytes(data))
        if self.simulation:
            return True
        try:
            msg = Message(arbitration_id=can_id, data=data, is_extended_id=extended)
            self.bus.send(msg)
            return True
        except Exception as e:
            self.log.error(f'Send failed: {e}')
            return False
            return False
    
    def _recv_loop(self):
        """CAN接收线程"""
        self.log.info('CAN receive thread started')
        while self._running.is_set():
            try:
                msg = self.bus.recv(0.1) if self.bus else None
                if msg:
                    self.log.can_rx(msg.arbitration_id, bytes(msg.data))
                    self._process_frame(msg)
            except Exception:
                pass
    
    def _process_frame(self, msg : Message):
        """处理反馈帧（线程安全）"""
        can_id = msg.arbitration_id
        
        # 只处理电机反馈 ID (0x701, 0x702, 0x703)
        motor: Optional[Motor] = self.motors.get(can_id)
        if not motor or motor.master_id != can_id:
            return
        
        d = msg.data
        
        # 解析数据（按达妙协议）
        pos_uint = (d[1] << 8) | d[2]
        vel_uint = (d[3] << 4) | (d[4] >> 4)
        tau_uint = ((d[4] & 0x0F) << 8) | d[5]
        
        with self._lock:
            motor.pos = self._uint_to_float(pos_uint, -motor.limit[0], motor.limit[0], 16)
            motor.vel = self._uint_to_float(vel_uint, -motor.limit[1], motor.limit[1], 12)
            motor.tau = self._uint_to_float(tau_uint, -motor.limit[2], motor.limit[2], 12)
            
            # 修复：在锁内复制数据，避免竞争条件
            pos_deg = math.degrees(motor.pos)
            vel_deg = math.degrees(motor.vel)
            tau = motor.tau
        
        # 记录状态日志（使用复制的数据）
        self.log.state(
            motor_id=f'0x{motor.can_id:03X}',
            position=pos_deg,
            velocity=vel_deg,
            torque=tau
        )
    
    def _enable_all(self):
        """使能所有电机"""
        for can_id in self.motors:
            motor = self.motors[can_id]
            if motor.can_id == can_id:
                for _ in range(5):
                    self._send_frame(can_id, [0xFF] * 7 + [Commands.ENABLE])
                    time.sleep(0.002)
        with self._lock:
            self._enabled = True
        self.log.info('All motors enabled')
    
    def _disable_all(self):
        """禁用所有电机"""
        for can_id in self.motors:
            motor = self.motors[can_id]
            if motor.can_id == can_id:
                for _ in range(5):
                    self._send_frame(can_id, [0xFF] * 7 + [Commands.DISABLE])
                    time.sleep(0.002)
        self.log.info('All motors disabled')
    
    def enable(self):
        """使能所有电机（公共接口，不关闭CAN连接）"""
        self._enable_all()
        with self._lock:
            self._enabled = True
    
    def disable(self):
        """禁用所有电机（公共接口，不关闭CAN连接）"""
        self._disable_all()
        with self._lock:
            self._enabled = False
    
    def is_enabled(self):
        """获取电机使能状态"""
        with self._lock:
            return self._enabled
    
    def set_pos_vel(self, motor_id: int, position: float, velocity: float) -> bool:
        """
        设置电机位置和速度 - 与原代码control_pos_vel一致（线程安全）
        
        Args:
            motor_id: 电机CAN ID (如 0x001, 0x002, 0x003)
            position: 目标位置(rad), 范围 [-12.5, 12.5]
            velocity: 目标速度(rad/s), 范围 [-25.0, 25.0]
        
        Returns:
            是否发送成功
        """
        motor : Motor = self.motors.get(motor_id)
        if not motor:
            return False
        
        position = max(-motor.limit[0], min(motor.limit[0], position))
        velocity = max(-motor.limit[1], min(motor.limit[1], velocity))
        
        with self._lock:
            motor._cmd_time = time.time()
            motor._cmd_pos = position
            motor._cmd_vel = velocity
        
        # print(f'[Damiao] Set motor 0x{motor_id:03X} pos={math.degrees(position):.2f} deg vel={math.degrees(velocity):.2f} deg/s')
        
        can_id = motor.can_id | CanId.CMD_OFFSET
        pos_bytes = struct.pack('<f', position)
        vel_bytes = struct.pack('<f', velocity)
        data = list(pos_bytes) + list(vel_bytes)
        
        self._send_frame(can_id, data)
        
        return True
    
    def _sim_loop(self):
        """模拟模式下的循环（线程安全）"""
        dt = 0.01
        self.log.info('Simulation mode active')
        
        last_status_time = time.time()
        
        while self._running.is_set():
            with self._lock:
                for motor in self.motors.values():
                    if motor.can_id not in [m.can_id for m in self.motors.values()]:
                        continue
                    
                    error = motor._cmd_pos - motor.pos
                    step = motor._cmd_vel * dt
                    
                    if abs(error) <= step or abs(error) < 0.001:
                        # 到达目标
                        if motor.vel != 0:
                            pos_deg = math.degrees(motor.pos)
                            self.log.state(
                                motor_id=f'0x{motor.can_id:03X}',
                                position=pos_deg,
                                velocity=0.0,
                                torque=motor.tau,
                                status='ARRIVED'
                            )
                            self.log.sensor(
                                motor_id=f'0x{motor.can_id:03X}',
                                pos_rad=motor.pos,
                                pos_deg=pos_deg,
                                vel_rad_s=motor.vel,
                                vel_deg_s=math.degrees(motor.vel),
                                torque=motor.tau
                            )
                            self.log.info(f'Motor 0x{motor.can_id:03X} arrived at {math.degrees(motor._cmd_pos):.2f} deg')
                        motor.pos = motor._cmd_pos
                        motor.vel = 0.0
                    else:
                        # 继续移动
                        direction = 1 if error > 0 else -1
                        motor.vel = motor._cmd_vel
                        motor.pos += step * direction
            
            # 每2秒记录一次状态（降低频率）
            current_time = time.time()
            if current_time - last_status_time >= 2.0:
                with self._lock:
                    for motor in self.motors.values():
                        if motor.can_id not in [m.can_id for m in self.motors.values()]:
                            continue
                        status = 'MOVING' if motor.vel != 0 else 'IDLE'
                        self.log.state(
                            motor_id=f'0x{motor.can_id:03X}',
                            position=math.degrees(motor.pos),
                            velocity=math.degrees(motor.vel),
                            torque=motor.tau,
                            status=status
                        )
                        # 只在运动时打印简要信息
                        if motor.vel != 0:
                            self.log.info(f'Motor 0x{motor.can_id:03X} moving: {math.degrees(motor.pos):.1f} -> {math.degrees(motor._cmd_pos):.1f} deg')
                last_status_time = current_time
            
            time.sleep(dt)
            
    def _query_sdo(self, motor: Motor, index: int, subindex: int = 0) -> Optional[bytes]:
        """
        SDO 查询寄存器值（阻塞等待响应）
        
        Args:
            motor: 电机对象
            index: 寄存器索引 (如 0x50 表示位置)
            subindex: 子索引，默认为 0
        
        Returns:
            响应数据（4字节），超时返回 None
        """
        if self.simulation:
            if index == 0x50:
                return struct.pack('<f', motor.pos)
            return None
        
        # SDO 读取命令: 0x40 = 读取请求
        sdo_tx_id = 0x600 + motor.can_id
        data = [0x40, index & 0xFF, (index >> 8) & 0xFF, subindex, 0, 0, 0, 0]
        
        self._send_frame(sdo_tx_id, data)
        
        # 等待响应
        sdo_rx_id = 0x580 + motor.can_id
        start = time.time()
        while time.time() - start < 0.1:
            try:
                msg = self.bus.recv(0.01)
                if msg and msg.arbitration_id == sdo_rx_id:
                    if msg.data[0] in [0x43, 0x4B, 0x4F]:
                        return bytes(msg.data[4:8])
                    elif msg.data[0] == 0x80:
                        return None
            except Exception:
                pass
        
        return None
    
    def query_position(self, motor_id: int) -> Optional[float]:
        """
        主动查询电机当前位置（通过 SDO）
        
        Args:
            motor_id: 电机CAN ID
        
        Returns:
            当前位置（弧度），失败返回 None
        """
        motor: Optional[Motor] = self.motors.get(motor_id)
        if not motor:
            return None
        
        data = self._query_sdo(motor, 0x50)
        if data:
            return struct.unpack('<f', data)[0]
        return None
    
    def get_status(self, motor_id: int) -> Optional[Dict[str, float]]:
        """
        获取电机状态（线程安全）
        
        注意：此函数返回的是上次收到反馈帧时的缓存值。
        如需获取实时位置，请使用 query_position()
        
        Args:
            motor_id: 电机CAN ID
        
        Returns:
            {'position': float, 'velocity': float, 'torque': float} 或 None
        """
        motor: Optional[Motor] = self.motors.get(motor_id)
        if not motor:
            print(f'[Damiao ERR] Motor 0x{motor_id:03X} not found')
            return None
        
        with self._lock:
            return {'position': motor.pos, 'velocity': motor.vel, 'torque': motor.tau}
    
    def stop(self):
        """停止所有电机 (保持当前位置) - 线程安全"""
        for can_id in self.motors:
            motor : Motor = self.motors[can_id]
            if motor.can_id == can_id:
                with self._lock:
                    current_pos = motor.pos
                self.set_pos_vel(can_id, current_pos, 0)
    
    def close(self):
        """关闭控制器"""
        self._running.clear()
        if self.simulation:
            self._sim_thread.join(timeout=1.0)
        else:
            self._recv_thread.join(timeout=1.0)
        self._disable_all()
        if self.bus:
            self.bus.shutdown()
        self.log.info('Closed')
    
    def __enter__(self):
        return self
    
    def __exit__(self, *args):
        self.close()
