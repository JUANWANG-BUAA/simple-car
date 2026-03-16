"""
极简底盘控制 - 功能完整版
基于 vehicleCtl.py 重构
"""
import time
import threading
import math
from typing import Optional, Any
from can import Bus, Message

from .enums import Gear
from .config import CanId, ControlParams, Defaults, CAN_CHANNEL, BITRATE


class _DummyLog:
    """虚拟日志 - 无日志时使用彩色print"""
    # ANSI 颜色代码
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BRIGHT_CYAN = '\033[96m'
    DIM = '\033[2m'
    RESET = '\033[0m'
    
    def info(self, msg): 
        print(f'{self.CYAN}[Chassis] {self.RESET}{msg}')
    def debug(self, msg): 
        print(f'{self.DIM}[Chassis] {msg}{self.RESET}')
    def warning(self, msg): 
        print(f'{self.YELLOW}[Chassis WARN] {self.RESET}{msg}')
    def error(self, msg): 
        print(f'{self.RED}[Chassis ERR] {self.RESET}{msg}')
    def state(self, **kwargs): 
        if 'gear' in kwargs:
            gear_str = {0: 'N', 1: 'R', 2: 'D', 3: 'P'}.get(kwargs.get('gear', 0), '?')
            print(f'{self.BRIGHT_CYAN}[Chassis] Gear={gear_str} Speed={kwargs.get("speed", 0):.2f}m/s Steering={kwargs.get("steering", 0):.1f}deg{self.RESET}')
        elif 'odom' in kwargs:
            print(f'{self.GREEN}[Chassis] Odom: x={kwargs.get("x", 0):.2f}m y={kwargs.get("y", 0):.2f}m theta={kwargs.get("theta", 0):.2f}rad dist={kwargs.get("distance", 0):.2f}m{self.RESET}')
    def sensor(self, **kwargs): 
        pass
    def can_tx(self, can_id, data): 
        print(f'{self.DIM}[Chassis] TX 0x{can_id:03X} {data.hex().upper()}{self.RESET}')
    def can_rx(self, can_id, data): 
        print(f'{self.DIM}[Chassis] RX 0x{can_id:03X} {data.hex().upper()}{self.RESET}')


class ChassisController:
    """
    底盘控制器 - 功能完整
    
    功能:
    - 发送控制命令(档位、速度、转向角、制动)
    - 接收电池信息(电压、电流、容量、SOC、温度等)
    - 接收轮速反馈(FL/RL/RR/FR)
    - Alive计数器和校验和
    - 自动档位切换(D档负速度自动转R档)
    - 仿真模式支持后台线程实时更新车辆动力学状态
    """
    
    def __init__(self, channel=CAN_CHANNEL, bitrate=BITRATE, simulation=False,
                 logger: Optional[Any] = None):
        self.channel = channel
        self.bitrate = bitrate
        self.simulation = simulation
        self._running = threading.Event()
        self._lock = threading.Lock()  # 线程锁保护共享状态
        self._alive_counter = 0
        
        # 日志接口
        self.log = logger if logger else _DummyLog()
        
        # 状态数据（受锁保护）
        self.battery = {
            'voltage': 48.0,     # 电压(V)
            'current': 0.0,      # 电流(A)
            'capacity': 50.0,    # 剩余容量(Ah)
            'soc': 80,           # 电量百分比
            'high_temp': 30.0,   # 最高温度(℃)
            'low_temp': 28.0,    # 最低温度(℃)
            'protections': {},   # 保护状态
        }
        self.wheels = {
            'FL': {'speed': 0, 'pulse': 0},
            'RL': {'speed': 0, 'pulse': 0},
            'RR': {'speed': 0, 'pulse': 0},
            'FR': {'speed': 0, 'pulse': 0},
        }
        self._last_state = {'gear': Gear.N, 'speed': 0.0, 'steering': 0.0}
        
        # 里程计状态（受锁保护）- 相对于初始化时的位置
        self._odom = {
            'x': 0.0,        # X坐标 (m) - 前进方向为正
            'y': 0.0,        # Y坐标 (m) - 左移方向为正
            'theta': 0.0,    # 航向角 (rad) - 相对于初始方向
            'distance': 0.0, # 总行驶距离 (m)
        }
        self._odom_initialized = False     # 里程计是否已初始化
        self._odom_last_time = None        # 上次更新时间
        
        # 仿真模式用 - 目标状态（受锁保护）
        self._sim_target_speed = 0.0      # 目标速度
        self._sim_target_steering = 0.0   # 目标转向角
        self._sim_target_gear = Gear.N    # 目标档位
        self._sim_target_brake = 0        # 目标制动
        self._sim_wheel_speeds = {        # 仿真模式下的轮速
            'FL': 0, 'FR': 0, 'RL': 0, 'RR': 0
        }
        
        # 初始化CAN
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
                
            except Exception as e:
                # CAN初始化失败，自动切换到仿真模式
                self.log.warning(f'CAN initialization failed: {e}')
                self.log.info('Auto-switching to simulation mode')
                self.simulation = True
                self.bus = None
                self._running.set()
                self._sim_thread = threading.Thread(target=self._sim_loop, daemon=True)
                self._sim_thread.start()
    
    def send_control(self, gear, speed, steering_angle=0.0, brake=0):
        """发送底盘控制命令"""
        if gear == Gear.D and speed < 0:
            gear = Gear.R
            speed = abs(speed)
        
        speed_value = int(speed / ControlParams.SPEED_PRECISION)
        speed_value = max(0, min(ControlParams.MAX_SPEED_VALUE, speed_value))
        
        steering_value = int(steering_angle / ControlParams.STEERING_PRECISION)
        steering_limit = int(ControlParams.STEERING_LIMIT / ControlParams.STEERING_PRECISION)
        steering_value = max(-steering_limit, min(steering_limit, steering_value))
        if steering_value < 0:
            steering_value = steering_value & 0xFFFF
        
        data = bytearray(8)
        data[0] = (gear & 0x0F) | ((speed_value & 0x0F) << 4)
        data[1] = (speed_value >> 4) & 0xFF
        data[2] = ((speed_value >> 12) & 0x0F) | ((steering_value & 0x0F) << 4)
        data[3] = (steering_value >> 4) & 0xFF
        data[4] = ((steering_value >> 12) & 0x0F) | ((brake & 0x0F) << 4)
        data[5] = (brake >> 4) & 0x0F
        data[6] = (self._alive_counter & 0x0F) << 4
        
        checksum = 0
        for i in range(7):
            checksum ^= data[i]
        data[7] = checksum
        
        self._send_frame(CanId.TX_CMD_ID, data, extended=True)
        
        # 模拟模式：更新状态
        if self.simulation:
            self._update_simulation_state(gear, speed, steering_angle, brake)
        
        self._alive_counter = (self._alive_counter + 1) % (ControlParams.ALIVE_COUNTER_MAX + 1)
        
        # 仿真模式：更新目标状态（后台线程会逐步更新实际状态）
        if self.simulation:
            with self._lock:
                self._sim_target_gear = gear
                self._sim_target_speed = speed
                self._sim_target_steering = steering_angle
                self._sim_target_brake = brake
        
        with self._lock:
            self._last_state = {'gear': gear, 'speed': speed, 'steering': steering_angle}
        
        return True
    
    def _sim_loop(self):
        """仿真模式：后台线程实时更新车辆动力学状态"""
        dt = 0.01
        self.log.info('Simulation mode active')
        
        current_speed = 0.0
        current_steering = 0.0
        
        last_status_time = time.time()
        last_odom_log = {'x': 0, 'y': 0, 'distance': 0}
        
        while self._running.is_set():
            with self._lock:
                target_speed = self._sim_target_speed
                target_steering = self._sim_target_steering
                gear = self._sim_target_gear
            
            # 速度控制
            old_speed = current_speed
            if target_speed == 0:
                current_speed = 0.0
            elif gear == Gear.R:
                current_speed = -target_speed
            elif gear == Gear.D:
                current_speed = target_speed
            else:
                current_speed = 0.0
            
            current_steering = target_steering
            speed_changed = abs(old_speed - current_speed) > 0.01
            
            # 更新车辆状态
            if current_speed != 0 or target_speed == 0:
                wheel_speed = int(current_speed * 100)
                
                with self._lock:
                    self.wheels['FL']['speed'] = wheel_speed
                    self.wheels['FR']['speed'] = wheel_speed
                    self.wheels['RL']['speed'] = wheel_speed
                    self.wheels['RR']['speed'] = wheel_speed
                    
                    self.wheels['FL']['pulse'] += wheel_speed
                    self.wheels['FR']['pulse'] += wheel_speed
                    self.wheels['RL']['pulse'] += wheel_speed
                    self.wheels['RR']['pulse'] += wheel_speed
                    
                    self._sim_wheel_speeds['FL'] = wheel_speed
                    self._sim_wheel_speeds['FR'] = wheel_speed
                    self._sim_wheel_speeds['RL'] = wheel_speed
                    self._sim_wheel_speeds['RR'] = wheel_speed
                
                self._update_odometry_sim(current_speed, current_steering, dt)
                
                # 速度变化时记录
                if speed_changed:
                    gear_str = {0: 'N', 1: 'R', 2: 'D', 3: 'P'}.get(gear, '?')
                    direction = "STOP" if current_speed == 0 else ("FWD" if current_speed > 0 else "REV")
                    self.log.state(
                        gear=gear_str,
                        speed_ms=abs(current_speed),
                        steering_deg=current_steering,
                        direction=direction
                    )
                    self.log.info(f'Speed changed: {abs(old_speed):.2f} -> {abs(current_speed):.2f} m/s ({direction})')
            
            # 每3秒记录一次状态（降低频率）
            current_time = time.time()
            if current_time - last_status_time >= 3.0:
                with self._lock:
                    odom = self._odom.copy()
                
                gear_str = {0: 'N', 1: 'R', 2: 'D', 3: 'P'}.get(gear, '?')
                status = 'MOVING' if current_speed != 0 else 'IDLE'
                
                self.log.state(
                    gear=gear_str,
                    speed_ms=abs(current_speed),
                    steering_deg=current_steering,
                    odom_x=odom['x'],
                    odom_y=odom['y'],
                    odom_dist=odom['distance'],
                    status=status
                )
                
                # 只在移动时打印里程信息
                dx = odom['x'] - last_odom_log['x']
                dy = odom['y'] - last_odom_log['y']
                dd = odom['distance'] - last_odom_log['distance']
                
                if dd > 0.01:
                    self.log.info(f'Odom: x={odom["x"]:.2f}m y={odom["y"]:.2f}m dist={odom["distance"]:.2f}m')
                    last_odom_log = {'x': odom['x'], 'y': odom['y'], 'distance': odom['distance']}
                
                last_status_time = current_time
            
            time.sleep(dt)
    
    def _update_simulation_state(self, gear, speed, steering_angle, brake):
        """
        更新仿真状态（由 send_control 调用）
        注意：实际仿真由 _sim_loop 后台线程处理，此方法保留用于兼容性
        """
        pass
    
    def _send_frame(self, can_id, data, extended=False):
        """发送CAN帧"""
        if self.simulation:
            self.log.can_tx(can_id, bytes(data))
            return True
        try:
            msg = Message(arbitration_id=can_id, data=data, is_extended_id=extended)
            self.bus.send(msg)
            return True
        except Exception as e:
            self.log.error(f'Send failed: {e}')
            return False
    
    def _recv_loop(self):
        """CAN接收线程"""
        last_time = time.time()
        while self._running.is_set():
            try:
                msg = self.bus.recv(0.1) if self.bus else None
                if msg:
                    self.log.can_rx(msg.arbitration_id, bytes(msg.data))
                    self._process_frame(msg)
                
                # 更新里程计（基于轮速反馈）
                current_time = time.time()
                dt = current_time - last_time
                if dt >= 0.02:  # 50Hz 更新频率
                    self._update_odometry_real(dt)
                    last_time = current_time
            except Exception:
                pass
    
    def _process_frame(self, msg):
        """处理接收到的CAN帧"""
        aid = msg.arbitration_id
        d = msg.data
        
        if aid == CanId.RX_BATTERY_INFO:
            self._parse_battery_info(d)
        elif aid == CanId.RX_BATTERY_FLAG:
            self._parse_battery_flag(d)
        elif aid == CanId.RX_WHEEL_FL:
            self._parse_wheel(d, 'FL')
        elif aid == CanId.RX_WHEEL_RL:
            self._parse_wheel(d, 'RL')
        elif aid == CanId.RX_WHEEL_RR:
            self._parse_wheel(d, 'RR')
        elif aid == CanId.RX_WHEEL_FR:
            self._parse_wheel(d, 'FR')
    
    def _parse_battery_info(self, data):
        """解析电池基本信息"""
        if len(data) < 8:
            return
        self.battery['voltage'] = ((data[1] << 8) | data[0]) * 0.01
        current_raw = (data[3] << 8) | data[2]
        if current_raw & 0x8000:
            current_raw -= 0x10000
        self.battery['current'] = current_raw * 0.01
        self.battery['capacity'] = ((data[5] << 8) | data[4]) * 0.01
    
    def _parse_battery_flag(self, data):
        """解析电池状态标志"""
        if len(data) < 8:
            return
        self.battery['soc'] = data[0]
        self.battery['protections'] = {
            '单体过压': (data[1] >> 0) & 0x01,
            '单体欠压': (data[1] >> 1) & 0x01,
            '整组过压': (data[1] >> 2) & 0x01,
            '整组欠压': (data[1] >> 3) & 0x01,
        }
        high_temp_raw = ((data[3] << 4) | (data[4] >> 4)) & 0xFFF
        if high_temp_raw & 0x800:
            high_temp_raw -= 0x1000
        self.battery['high_temp'] = high_temp_raw * 0.1
        low_temp_raw = ((data[4] & 0x0F) << 8) | data[5]
        if low_temp_raw & 0x800:
            low_temp_raw -= 0x1000
        self.battery['low_temp'] = low_temp_raw * 0.1
    
    def _parse_wheel(self, data, wheel):
        """解析轮速反馈"""
        if len(data) < 8:
            return
        self.wheels[wheel] = {
            'speed': (data[0] << 4) | (data[1] >> 4),
            'pulse': ((data[1] & 0x0F) << 8) | data[2] | (data[3] << 12)
        }
    
    def move(self, gear, speed, steering_angle=0.0, brake=0):
        """通用移动控制"""
        return self.send_control(gear, speed, steering_angle, brake)
    
    def forward(self, speed=Defaults.SPEED, duration=None):
        """前进"""
        if duration:
            start = time.time()
            while time.time() - start < duration:
                self.send_control(Gear.D, speed, 0, 0)
                time.sleep(Defaults.SEND_INTERVAL)
        else:
            self.send_control(Gear.D, speed, 0, 0)
    
    def backward(self, speed=Defaults.SPEED, duration=None):
        """后退"""
        if duration:
            start = time.time()
            while time.time() - start < duration:
                self.send_control(Gear.R, speed, 0, 0)
                time.sleep(Defaults.SEND_INTERVAL)
        else:
            self.send_control(Gear.R, speed, 0, 0)
    
    def turn_left(self, speed=0.3, angle=Defaults.STEERING_ANGLE, duration=None):
        """左转"""
        if duration:
            start = time.time()
            while time.time() - start < duration:
                self.send_control(Gear.D, speed, angle, 0)
                time.sleep(Defaults.SEND_INTERVAL)
        else:
            self.send_control(Gear.D, speed, angle, 0)
    
    def turn_right(self, speed=0.3, angle=-Defaults.STEERING_ANGLE, duration=None):
        """右转"""
        if duration:
            start = time.time()
            while time.time() - start < duration:
                self.send_control(Gear.D, speed, angle, 0)
                time.sleep(Defaults.SEND_INTERVAL)
        else:
            self.send_control(Gear.D, speed, angle, 0)
    
    def turn_left_backward(self, speed=0.3, angle=Defaults.STEERING_ANGLE, duration=None):
        """左后转"""
        if duration:
            start = time.time()
            while time.time() - start < duration:
                self.send_control(Gear.R, speed, angle, 0)
                time.sleep(Defaults.SEND_INTERVAL)
        else:
            self.send_control(Gear.R, speed, angle, 0)
    
    def turn_right_backward(self, speed=0.3, angle=-Defaults.STEERING_ANGLE, duration=None):
        """右后转"""
        if duration:
            start = time.time()
            while time.time() - start < duration:
                self.send_control(Gear.R, speed, angle, 0)
                time.sleep(Defaults.SEND_INTERVAL)
        else:
            self.send_control(Gear.R, speed, angle, 0)
    
    def stop(self, duration=None):
        """停止"""
        if duration:
            start = time.time()
            while time.time() - start < duration:
                self.send_control(Gear.N, 0, 0, 0)
                time.sleep(Defaults.SEND_INTERVAL)
        else:
            self.send_control(Gear.N, 0, 0, 0)
    
    def get_battery(self):
        """获取电池状态（线程安全）"""
        with self._lock:
            return self.battery.copy()
    
    def get_wheels(self):
        """获取轮速状态（线程安全）"""
        with self._lock:
            return self.wheels.copy()
    
    def get_state(self):
        """获取最后发送的控制状态（线程安全）"""
        with self._lock:
            return self._last_state.copy()
    
    # ==================== 里程计功能 ====================
    
    def _update_odometry_sim(self, speed, steering_angle, dt):
        """
        仿真模式：更新里程计
        
        Args:
            speed: 当前速度 (m/s)
            steering_angle: 当前转向角 (度)
            dt: 时间间隔 (秒)
        """
        with self._lock:
            # 初始化检查
            if not self._odom_initialized:
                self._odom_initialized = True
                self._odom_last_time = time.time()
                # 修复：首次调用也执行更新，不直接返回
            
            # 转向角转弧度
            steering_rad = math.radians(steering_angle)
            
            # 计算位移
            distance = speed * dt
            
            # 更新航向角（简化模型：转向角直接影响航向变化）
            # 假设转向角与航向变化率成正比
            heading_change = steering_rad * dt * 0.1  # 缩放因子
            self._odom['theta'] += heading_change
            
            # 计算 X, Y 位移（基于当前航向角）
            theta = self._odom['theta']
            self._odom['x'] += distance * math.cos(theta)
            self._odom['y'] += distance * math.sin(theta)
            self._odom['distance'] += abs(distance)
    
    def _update_odometry_real(self, dt):
        """
        真实模式：基于轮速反馈更新里程计
        
        Args:
            dt: 时间间隔 (秒)
        """
        with self._lock:
            # 初始化检查
            if not self._odom_initialized:
                self._odom_initialized = True
                # 修复：首次调用也执行更新，不直接返回
            
            # 获取轮速（脉冲值，需要转换为 m/s）
            # 假设：100 脉冲 = 1 m/s（与仿真一致）
            fl_speed = self.wheels['FL']['speed'] / 100.0
            fr_speed = self.wheels['FR']['speed'] / 100.0
            rl_speed = self.wheels['RL']['speed'] / 100.0
            rr_speed = self.wheels['RR']['speed'] / 100.0
            
            # 计算平均速度和转向角
            avg_speed = (fl_speed + fr_speed + rl_speed + rr_speed) / 4.0
            
            # 估算转向角（基于左右轮速差）
            left_avg = (fl_speed + rl_speed) / 2.0
            right_avg = (fr_speed + rr_speed) / 2.0
            if abs(avg_speed) > 0.01:
                # 转向角与左右轮速差成正比
                steering_estimate = (right_avg - left_avg) / abs(avg_speed) * 15.0  # 最大约15度
            else:
                steering_estimate = 0.0
            
            steering_rad = math.radians(steering_estimate)
            
            # 计算位移
            distance = avg_speed * dt
            
            # 更新航向角
            heading_change = steering_rad * dt * 0.1
            self._odom['theta'] += heading_change
            
            # 计算 X, Y 位移
            theta = self._odom['theta']
            self._odom['x'] += distance * math.cos(theta)
            self._odom['y'] += distance * math.sin(theta)
            self._odom['distance'] += abs(distance)
    
    def get_odometry(self):
        """
        获取里程计数据（线程安全）
        
        Returns:
            dict: {
                'x': X坐标 (m), 前进方向为正,
                'y': Y坐标 (m), 左移方向为正,
                'theta': 航向角 (rad), 相对于初始方向,
                'distance': 总行驶距离 (m)
            }
        """
        with self._lock:
            return self._odom.copy()
    
    def reset_odometry(self):
        """重置里程计（线程安全）"""
        with self._lock:
            self._odom = {
                'x': 0.0,
                'y': 0.0,
                'theta': 0.0,
                'distance': 0.0,
            }
            self._odom_initialized = False
            self._odom_last_time = None
        self.log.info('Odometry reset')
    
    def close(self):
        """关闭控制器"""
        self._running.clear()
        if self.simulation:
            if hasattr(self, '_sim_thread'):
                self._sim_thread.join(timeout=1.0)
        else:
            if hasattr(self, '_recv_thread'):
                self._recv_thread.join(timeout=1.0)
        if self.bus:
            self.bus.shutdown()
        self.log.info('Closed')
    
    def __enter__(self):
        return self
    
    def __exit__(self, *args):
        self.close()
