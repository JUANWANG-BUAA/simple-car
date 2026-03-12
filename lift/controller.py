"""
极简升降控制 - 功能完整版
基于 upDown.py 重构
"""
import struct
import time
import threading
from can import Bus, Message

from .enums import ControlMode
from .config import CanId, SDOCommands, ControlParams, CAN_CHANNEL, BITRATE


class LiftController:
    """
    升降控制器 - 功能完整
    
    功能:
    - 相对/绝对位置模式初始化
    - 上升/下降到位检测(闭环验证)
    - 位置查询
    - 停止控制
    - SDO帧构建
    - 仿真模式支持后台线程实时更新位置
    """
    
    def __init__(self, channel=CAN_CHANNEL, bitrate=BITRATE, 
                 mode=ControlMode.ABSOLUTE, default_speed=ControlParams.SPEED_DEFAULT,
                 simulation=False):
        self.channel = channel
        self.bitrate = bitrate
        self.mode = mode
        self.default_speed = max(ControlParams.SPEED_MIN, 
                                  min(ControlParams.SPEED_MAX, default_speed))
        self.simulation = simulation
        
        self._running = threading.Event()
        self._stop_event = threading.Event()
        self._lock = threading.Lock()  # 线程锁保护共享状态
        
        # 位置状态（受锁保护）
        self._position = 0
        self._target_position = 0
        self._is_moving = False
        
        # 仿真模式用 - 运动参数（受锁保护）
        self._sim_cmd_vel = 0.0      # 当前运动速度(pps)
        self._sim_target_pos = 0     # 目标位置
        
        if simulation:
            self.bus = None
            print(f'[Lift] Simulation mode')
            self._running.set()
            self._sim_thread = threading.Thread(target=self._sim_loop, daemon=True)
            self._sim_thread.start()
        else:
            import os
            os.system(f'sudo ip link set {channel} down 2>/dev/null')
            time.sleep(0.1)
            os.system(f'sudo ip link set {channel} type can bitrate {bitrate}')
            time.sleep(0.1)
            os.system(f'sudo ip link set {channel} up')
            time.sleep(0.3)
            self.bus = Bus(channel=channel, bitrate=bitrate, bustype='socketcan')
            print(f'[Lift] CAN {channel} @ {bitrate}bps')
            
            self._running.set()
            self._recv_thread = threading.Thread(target=self._recv_loop, daemon=True)
            self._recv_thread.start()
            self._init_driver()
    
    def _init_driver(self):
        """初始化驱动器"""
        init_frames = (SDOCommands.INIT_ABSOLUTE if self.mode == ControlMode.ABSOLUTE 
                       else SDOCommands.INIT_RELATIVE)
        
        for frame in init_frames:
            self._send_frame(CanId.TX_SDO_ID, frame)
            time.sleep(ControlParams.INIT_FRAME_DELAY)
        
        self._send_speed_frame(self.default_speed)
        time.sleep(ControlParams.INIT_FRAME_DELAY)
        
        print(f'[Lift] Initialized (mode={"ABS" if self.mode else "REL"})')
    
    def _build_speed_frame(self, speed):
        """构建速度设置帧"""
        speed = max(ControlParams.SPEED_MIN, min(ControlParams.SPEED_MAX, speed))
        speed_bytes = struct.pack('<H', speed)
        return [0x23, 0x80, 0x60, 0x00, speed_bytes[0], speed_bytes[1], 0x00, 0x00]
    
    def _build_move_frame(self, distance):
        """构建移动距离帧"""
        data = [0x23, 0x7A, 0x60, 0x00]
        dist_bytes = struct.pack('<i', distance)
        data.extend(dist_bytes)
        return data
    
    def _send_speed_frame(self, speed):
        """发送速度设置帧"""
        frame = self._build_speed_frame(speed)
        return self._send_frame(CanId.TX_SDO_ID, frame)
    
    def _send_move_frame(self, distance):
        """发送移动帧"""
        frame = self._build_move_frame(distance)
        return self._send_frame(CanId.TX_SDO_ID, frame)
    
    def _send_frame(self, can_id, data):
        """发送CAN帧"""
        if self.simulation:
            print(f'[Lift][SIM TX] ID=0x{can_id:03X} DATA={bytes(data).hex().upper()}')
            return True
        try:
            msg = Message(arbitration_id=can_id, data=data, is_extended_id=False)
            self.bus.send(msg)
            return True
        except Exception as e:
            print(f'[Lift ERR] Send failed: {e}')
            return False
    
    def _sim_loop(self):
        """仿真模式：后台线程实时更新位置（线程安全）"""
        dt = 0.01  # 10ms 更新周期
        print('[Lift] Simulation loop thread started')
        while self._running.is_set():
            with self._lock:
                if self._is_moving and self._sim_cmd_vel != 0:
                    # 计算位置变化
                    step = self._sim_cmd_vel * dt
                    new_pos = self._position + step
                    
                    # 检查是否到达目标
                    if self._sim_cmd_vel > 0:  # 上升
                        if new_pos >= self._sim_target_pos:
                            self._position = self._sim_target_pos
                            self._sim_cmd_vel = 0
                            self._is_moving = False
                            print(f'[Lift][SIM] Position reached: {self._position}')
                        else:
                            self._position = int(new_pos)
                    else:  # 下降
                        if new_pos <= self._sim_target_pos:
                            self._position = self._sim_target_pos
                            self._sim_cmd_vel = 0
                            self._is_moving = False
                            print(f'[Lift][SIM] Position reached: {self._position}')
                        else:
                            self._position = int(new_pos)
            time.sleep(dt)
    
    def _recv_loop(self):
        """CAN接收线程"""
        while self._running.is_set():
            try:
                msg = self.bus.recv(0.1) if self.bus else None
                if msg and msg.arbitration_id == CanId.RX_SDO_ID:
                    self._process_frame(msg)
            except Exception:
                pass
    
    def _process_frame(self, msg):
        """处理反馈帧"""
        d = msg.data
        if len(d) >= 8 and d[0] == 0x43 and d[1] == 0x64 and d[2] == 0x60:
            self._position = int.from_bytes(d[4:8], byteorder='little', signed=True)
    
    def query(self, timeout=ControlParams.QUERY_TIMEOUT):
        """
        查询当前位置
        
        Returns:
            当前位置(脉冲)，失败返回None
        """
        if self.simulation:
            with self._lock:
                return self._position
        
        self._send_frame(CanId.TX_SDO_ID, SDOCommands.QUERY)
        
        start = time.time()
        while time.time() - start < timeout:
            if not self._running.is_set():
                return None
            time.sleep(0.05)
        
        with self._lock:
            return self._position
    
    def _wait_until_position(self, target, timeout=ControlParams.MOVE_TIMEOUT, 
                             tolerance=ControlParams.TOLERANCE_DEFAULT):
        """
        等待到达目标位置 - 闭环到位检测
        
        Args:
            target: 目标位置
            timeout: 超时时间
            tolerance: 到位容差(脉冲)
        
        Returns:
            是否到位
        """
        start = time.time()
        with self._lock:
            self._is_moving = True
        
        try:
            while time.time() - start < timeout:
                if self._stop_event.is_set():
                    return False
                
                pos = self.query(timeout=0.5)
                if pos is not None:
                    if abs(pos - target) <= tolerance:
                        print(f'[Lift] Position reached: {pos} (target: {target}, tol: {tolerance})')
                        return True
                
                time.sleep(ControlParams.CONTROL_INTERVAL)
            
            with self._lock:
                print(f'[Lift] Timeout at position: {self._position} (target: {target})')
            return False
        finally:
            with self._lock:
                self._is_moving = False
    
    def up(self, distance=100000, speed=None, timeout=ControlParams.MOVE_TIMEOUT, wait=True):
        """
        上升
        
        Args:
            distance: 上升距离(脉冲)
            speed: 速度(1-1200)，None使用默认值
            timeout: 超时时间
            wait: 是否等待到位
        
        Returns:
            是否成功
        """
        distance = max(ControlParams.DISTANCE_MIN, distance)
        speed = speed if speed else self.default_speed
        
        if self.mode == ControlMode.RELATIVE:
            start_pos = self.query()
            if start_pos is None:
                print('[Lift ERR] Query failed before up')
                return False
            
            target = start_pos + distance
            with self._lock:
                self._target_position = target
            
            if speed != self.default_speed:
                self._send_speed_frame(speed)
                time.sleep(0.1)
            
            self._send_move_frame(distance)
            
            # 仿真模式：启动运动
            if self.simulation:
                self._start_sim_motion(start_pos, target, speed)
            
            print(f'[Lift] Up: {start_pos} -> {target} (dist: {distance})')
            
            if wait:
                return self._wait_until_position(target, timeout)
            return True
        
        else:  # ABSOLUTE
            target = distance
            with self._lock:
                self._target_position = target
            return self.move_to(target, speed, timeout, wait)
    
    def down(self, distance=100000, speed=None, timeout=ControlParams.MOVE_TIMEOUT, wait=True):
        """
        下降
        
        Args:
            distance: 下降距离(脉冲)
            speed: 速度(1-1200)
            timeout: 超时时间
            wait: 是否等待到位
        
        Returns:
            是否成功
        """
        distance = max(ControlParams.DISTANCE_MIN, distance)
        
        if self.mode == ControlMode.RELATIVE:
            start_pos = self.query()
            if start_pos is None:
                print('[Lift ERR] Query failed before down')
                return False
            
            target = start_pos - distance
            with self._lock:
                self._target_position = target
            
            if speed and speed != self.default_speed:
                self._send_speed_frame(speed)
                time.sleep(0.1)
            
            self._send_move_frame(-distance)
            
            # 仿真模式：启动运动
            if self.simulation:
                self._start_sim_motion(start_pos, target, speed or self.default_speed)
            
            print(f'[Lift] Down: {start_pos} -> {target} (dist: {distance})')
            
            if wait:
                return self._wait_until_position(target, timeout)
            return True
        
        else:  # ABSOLUTE
            target = -distance
            with self._lock:
                self._target_position = target
            return self.move_to(target, speed, timeout, wait)
    
    def move_to(self, position, speed=None, timeout=ControlParams.MOVE_TIMEOUT, wait=True):
        """
        移动到绝对位置
        
        Args:
            position: 目标位置(脉冲)
            speed: 速度
            timeout: 超时时间
            wait: 是否等待到位
        
        Returns:
            是否成功
        """
        if self.mode != ControlMode.ABSOLUTE:
            print('[Lift ERR] move_to requires absolute mode')
            return False
        
        with self._lock:
            self._target_position = position
        
        if speed and speed != self.default_speed:
            self._send_speed_frame(speed)
            time.sleep(0.1)
        
        self._send_move_frame(position)
        
        # 仿真模式：启动运动
        if self.simulation:
            with self._lock:
                start_pos = self._position
            self._start_sim_motion(start_pos, position, speed or self.default_speed)
        
        print(f'[Lift] Move to: {position}')
        
        if wait:
            return self._wait_until_position(position, timeout)
        return True
    
    def _start_sim_motion(self, start, target, speed):
        """仿真模式：启动运动（线程安全）
        
        Args:
            start: 起始位置
            target: 目标位置
            speed: 速度参数(1-1200)
        
        Note:
            速度参数与实际脉冲速度的换算关系：
            - 速度参数 1000 -> 实际速度 100000 脉冲/秒
            - 即：actual_speed = speed * 100 pps
            - 换算成 mm/s: speed * 100 / 1000 = speed * 0.1 mm/s
            
            示例：
            - speed=1000 -> 100000 pps = 100 mm/s = 0.1 m/s
            - speed=500  -> 50000 pps = 50 mm/s = 0.05 m/s
        """
        # 转换速度：参数1-1200，实际速度 = speed * 100 脉冲/秒
        actual_speed = speed * 100  # pps
        
        with self._lock:
            self._sim_target_pos = target
            # 根据方向设置速度符号
            if target > start:
                self._sim_cmd_vel = actual_speed  # 上升
            elif target < start:
                self._sim_cmd_vel = -actual_speed  # 下降
            else:
                self._sim_cmd_vel = 0
            self._is_moving = self._sim_cmd_vel != 0
    
    def stop(self):
        """停止运动"""
        self._stop_event.set()
        with self._lock:
            self._sim_cmd_vel = 0
            self._is_moving = False
        self._send_frame(CanId.TX_SDO_ID, SDOCommands.QUERY)
        print('[Lift] Stopped')
    
    def home(self, timeout=ControlParams.MOVE_TIMEOUT):
        """
        回零位(仅在绝对模式下有效)
        """
        if self.mode != ControlMode.ABSOLUTE:
            print('[Lift ERR] home() requires absolute mode')
            return False
        return self.move_to(0, timeout=timeout)
    
    def get_position(self):
        """获取当前位置（线程安全）"""
        with self._lock:
            return self._position
    
    def get_target(self):
        """获取目标位置（线程安全）"""
        with self._lock:
            return self._target_position
    
    def is_moving(self):
        """是否正在运动（线程安全）"""
        with self._lock:
            return self._is_moving
    
    def close(self):
        """关闭控制器"""
        self._stop_event.set()
        self._running.clear()
        if self.simulation:
            if hasattr(self, '_sim_thread'):
                self._sim_thread.join(timeout=1.0)
        else:
            if hasattr(self, '_recv_thread'):
                self._recv_thread.join(timeout=1.0)
        if self.bus:
            self.bus.shutdown()
        print('[Lift] Closed')
    
    def __enter__(self):
        return self
    
    def __exit__(self, *args):
        self.close()
