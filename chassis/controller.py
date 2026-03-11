"""
极简底盘控制 - 功能完整版
基于 vehicleCtl.py 重构
"""
import time
import threading
from can import Bus, Message

from .enums import Gear
from .config import CanId, ControlParams, Defaults, CAN_CHANNEL, BITRATE


class ChassisController:
    """
    底盘控制器 - 功能完整
    
    功能:
    - 发送控制命令(档位、速度、转向角、制动)
    - 接收电池信息(电压、电流、容量、SOC、温度等)
    - 接收轮速反馈(FL/RL/RR/FR)
    - Alive计数器和校验和
    - 自动档位切换(D档负速度自动转R档)
    """
    
    def __init__(self, channel=CAN_CHANNEL, bitrate=BITRATE, simulation=False):
        self.channel = channel
        self.bitrate = bitrate
        self.simulation = simulation
        self._running = threading.Event()
        self._alive_counter = 0
        
        # 状态数据
        self.battery = {
            'voltage': 0.0,      # 电压(V)
            'current': 0.0,      # 电流(A)
            'capacity': 0.0,     # 剩余容量(Ah)
            'soc': 0,            # 电量百分比
            'high_temp': 0.0,    # 最高温度(℃)
            'low_temp': 0.0,     # 最低温度(℃)
            'protections': {},   # 保护状态
        }
        self.wheels = {
            'FL': {'speed': 0, 'pulse': 0},
            'RL': {'speed': 0, 'pulse': 0},
            'RR': {'speed': 0, 'pulse': 0},
            'FR': {'speed': 0, 'pulse': 0},
        }
        self._last_state = {'gear': Gear.N, 'speed': 0.0, 'steering': 0.0}
        
        # 初始化CAN
        if simulation:
            self.bus = None
            print(f'[Chassis] Simulation mode')
        else:
            import os
            os.system(f'sudo ip link set {channel} down 2>/dev/null')
            time.sleep(0.1)
            os.system(f'sudo ip link set {channel} type can bitrate {bitrate}')
            time.sleep(0.1)
            os.system(f'sudo ip link set {channel} up')
            time.sleep(0.3)
            self.bus = Bus(channel=channel, bitrate=bitrate, bustype='socketcan')
            print(f'[Chassis] CAN {channel} @ {bitrate}bps')
        
        self._running.set()
        self._recv_thread = threading.Thread(target=self._recv_loop, daemon=True)
        self._recv_thread.start()
    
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
        self._last_state = {'gear': gear, 'speed': speed, 'steering': steering_angle}
        return True
    
    def _update_simulation_state(self, gear, speed, steering_angle, brake):
        """模拟模式：根据控制命令更新状态"""
        # 模拟车轮速度 (速度值转换为轮速脉冲)
        wheel_speed = int(speed * 100)  # 简单换算
        if gear == Gear.R:
            wheel_speed = -wheel_speed
        
        # 转向时内外轮速度差
        if steering_angle > 0:  # 左转
            self.wheels['FL']['speed'] = int(wheel_speed * 0.9)
            self.wheels['FR']['speed'] = int(wheel_speed * 1.1)
            self.wheels['RL']['speed'] = int(wheel_speed * 0.9)
            self.wheels['RR']['speed'] = int(wheel_speed * 1.1)
        elif steering_angle < 0:  # 右转
            self.wheels['FL']['speed'] = int(wheel_speed * 1.1)
            self.wheels['FR']['speed'] = int(wheel_speed * 0.9)
            self.wheels['RL']['speed'] = int(wheel_speed * 1.1)
            self.wheels['RR']['speed'] = int(wheel_speed * 0.9)
        else:  # 直行
            self.wheels['FL']['speed'] = wheel_speed
            self.wheels['FR']['speed'] = wheel_speed
            self.wheels['RL']['speed'] = wheel_speed
            self.wheels['RR']['speed'] = wheel_speed
        
        # 更新脉冲计数
        for wheel in self.wheels:
            self.wheels[wheel]['pulse'] += self.wheels[wheel]['speed']
        
        # 模拟电池状态
        self.battery['voltage'] = 48.0  # 基础电压
        if gear == Gear.D or gear == Gear.R:
            self.battery['current'] = -speed * 2  # 放电（负值）
            self.battery['voltage'] -= speed * 0.5  # 负载电压下降
        elif brake > 0:
            self.battery['current'] = speed * 1.5  # 制动能量回收
        else:
            self.battery['current'] = 0
        
        # SOC根据电流积分（简化）
        if self.battery['current'] < 0:
            self.battery['soc'] = min(100, self.battery['soc'] + 1)
        
        # 温度随功率上升
        power = abs(self.battery['voltage'] * self.battery['current'])
        self.battery['high_temp'] = 30 + power * 0.5
        self.battery['low_temp'] = 28 + power * 0.3
    
    def _send_frame(self, can_id, data, extended=False):
        """发送CAN帧"""
        if self.simulation:
            print(f'[SIM TX] ID=0x{can_id:08X} DATA={bytes(data).hex().upper()}')
            return True
        try:
            msg = Message(arbitration_id=can_id, data=data, is_extended_id=extended)
            self.bus.send(msg)
            return True
        except Exception as e:
            print(f'[Chassis ERR] Send failed: {e}')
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
        """获取电池状态"""
        return self.battery.copy()
    
    def get_wheels(self):
        """获取轮速状态"""
        return self.wheels.copy()
    
    def get_state(self):
        """获取最后发送的控制状态"""
        return self._last_state.copy()
    
    def close(self):
        """关闭控制器"""
        self._running.clear()
        if self.bus:
            self.bus.shutdown()
        print('[Chassis] Closed')
    
    def __enter__(self):
        return self
    
    def __exit__(self, *args):
        self.close()
