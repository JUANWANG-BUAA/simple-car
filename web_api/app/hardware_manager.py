"""
硬件管理器 - 统一管理三个电机系统的单例
关键：确保单例只被创建一次，生命周期由FastAPI管理
"""
import asyncio
import threading
from typing import Optional, Dict, Any, Callable, List
from dataclasses import dataclass, asdict
from contextlib import asynccontextmanager
import json
import time

# 导入项目模块 - 使用单例模式
import sys
sys.path.insert(0, r'F:\SimpleCar')

from damiao import motors, set_damiao_logger
from lift import lift, ControlMode, mm_to_pulse, pulse_to_mm, set_lift_logger
from chassis import chassis, Gear, set_chassis_logger
from log import Logger


@dataclass
class GimbalState:
    """云台状态"""
    yaw: float = 0.0      # degree
    pitch: float = 0.0    # degree
    roll: float = 0.0     # degree
    
    def to_dict(self):
        return asdict(self)


@dataclass
class LiftState:
    """升降状态 - 使用mm为单位"""
    position_mm: float = 0.0   # mm (0-1000)
    target_mm: float = 0.0     # mm
    speed: int = 0             # 0-1200
    
    def to_dict(self):
        return asdict(self)


@dataclass
class ChassisState:
    """底盘状态"""
    speed: float = 0.0         # m/s
    steering: float = 0.0      # degree
    gear: str = 'P'
    battery_voltage: float = 0.0
    battery_soc: float = 0.0
    odom_x: float = 0.0
    odom_y: float = 0.0
    odom_theta: float = 0.0
    
    def to_dict(self):
        return asdict(self)


@dataclass
class SystemState:
    """完整系统状态"""
    gimbal: GimbalState
    lift: LiftState
    chassis: ChassisState
    timestamp: float
    
    def to_dict(self):
        return {
            'gimbal': self.gimbal.to_dict(),
            'lift': self.lift.to_dict(),
            'chassis': self.chassis.to_dict(),
            'timestamp': self.timestamp
        }


class HardwareManager:
    """
    硬件管理器 - 唯一管理单例的入口
    
    关键设计：
    1. 单例只在这里被访问，不直接导入到其他地方
    2. 所有操作通过async包装，避免阻塞事件循环
    3. 状态广播使用回调机制
    4. 单位统一：云台degree，升降mm，速度0-1200
    """
    
    _instance: Optional['HardwareManager'] = None
    _lock = threading.Lock()
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
            
        # 操作锁 - 防止并发操作冲突
        self._operation_lock = asyncio.Lock()
        
        # 状态回调列表
        self._status_callbacks: List[Callable[[dict], None]] = []
        
        # 广播任务
        self._broadcast_task: Optional[asyncio.Task] = None
        self._running = False
        
        # 日志
        self._logger: Optional[Logger] = None
        
        # 序列执行状态
        self._sequence_running = False
        self._sequence_task: Optional[asyncio.Task] = None
        
        self._initialized = True
    
    def setup_logging(self, log_dir: str = "log_file/web"):
        """设置日志系统"""
        self._logger = Logger(log_dir=log_dir, enable_can=True)
        set_damiao_logger(self._logger.module('damiao'))
        set_lift_logger(self._logger.module('lift'))
        set_chassis_logger(self._logger.module('chassis'))
        self._logger.info("HardwareManager logging initialized")
    
    async def initialize(self):
        """异步初始化 - 触发单例创建"""
        async with self._operation_lock:
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self._do_initialize)
        
        # 启动状态广播
        self._running = True
        self._broadcast_task = asyncio.create_task(self._broadcast_loop())
    
    def _do_initialize(self):
        """同步初始化 - 在线程池中执行"""
        # 关键：这里触发单例的创建，确保只创建一次
        # 云台单例
        self._motors = motors  # 这是单例类，方法都是classmethod
        self._motors._get_instance()  # 触发实际创建
        
        # 升降单例 - 设置为绝对模式
        self._lift = lift
        self._lift._get_instance()
        self._lift.set_mode(ControlMode.ABSOLUTE)
        
        # 底盘单例
        self._chassis = chassis
        self._chassis._get_instance()
        
        if self._logger:
            self._logger.info("HardwareManager: All singletons initialized")
    
    async def shutdown(self):
        """关闭硬件"""
        self._running = False
        
        # 取消序列任务
        if self._sequence_task and not self._sequence_task.done():
            self._sequence_task.cancel()
            try:
                await self._sequence_task
            except asyncio.CancelledError:
                pass
        
        # 取消广播任务
        if self._broadcast_task:
            self._broadcast_task.cancel()
            try:
                await self._broadcast_task
            except asyncio.CancelledError:
                pass
        
        # 关闭硬件
        async with self._operation_lock:
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self._do_shutdown)
        
        # 关闭日志
        if self._logger:
            self._logger.close()
    
    def _do_shutdown(self):
        """同步关闭"""
        self._chassis.stop()
        self._motors.close()
        self._lift.close()
        self._chassis.close()
        if self._logger:
            self._logger.info("HardwareManager: All hardware closed")
    
    # ==================== 云台控制 API (degree) ====================
    
    async def gimbal_set_pos(self, axis: str, degrees: float, velocity: Optional[float] = None) -> bool:
        """设置云台位置 - 单位：degree"""
        async with self._operation_lock:
            loop = asyncio.get_event_loop()
            return await loop.run_in_executor(
                None,
                lambda: self._motors.set_pos(axis, float(degrees), float(velocity) if velocity else None)
            )
    
    async def gimbal_set_multi(self, positions: Dict[str, float], velocity: Optional[float] = None) -> bool:
        """批量设置云台位置 - positions: {'yaw': 15, 'pitch': -10, 'roll': 0}"""
        async with self._operation_lock:
            loop = asyncio.get_event_loop()
            return await loop.run_in_executor(
                None,
                lambda: self._motors.set_multi(positions, float(velocity) if velocity else None)
            )
    
    async def gimbal_home(self):
        """云台回零"""
        async with self._operation_lock:
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self._motors.home)
    
    async def gimbal_stop(self):
        """停止云台"""
        async with self._operation_lock:
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self._motors.stop)
    
    # ==================== 升降控制 API (mm, 速度0-1200) ====================
    
    async def lift_move_to(self, position_mm: float, speed: Optional[int] = None) -> bool:
        """
        升降移动到指定位置
        position_mm: 0-1000 mm
        speed: 0-1200
        """
        async with self._operation_lock:
            # 限制范围
            position_mm = max(0, min(1000, position_mm))
            if speed is not None:
                speed = max(0, min(1200, int(speed)))
            
            # 转换为pulse
            target_pulse = mm_to_pulse(position_mm)
            
            loop = asyncio.get_event_loop()
            return await loop.run_in_executor(
                None,
                lambda: self._lift.move_to(target_pulse, speed)
            )
    
    async def lift_move_relative(self, delta_mm: float, speed: Optional[int] = None) -> bool:
        """相对移动 - delta_mm: 正数上升，负数下降"""
        async with self._operation_lock:
            current_mm = pulse_to_mm(self._lift.get_position())
            target_mm = current_mm + delta_mm
            return await self.lift_move_to(target_mm, speed)
    
    async def lift_home(self):
        """升降回零"""
        await self.lift_move_to(0)
    
    async def lift_stop(self):
        """停止升降"""
        async with self._operation_lock:
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self._lift.stop)
    
    # ==================== 底盘控制 API ====================
    
    async def chassis_move(self, direction: str, speed: float, steering: float = 0.0, duration: Optional[float] = None):
        """
        底盘移动
        direction: 'forward', 'backward', 'stop'
        speed: 0.0-2.0 m/s
        steering: -30 to 30 degree
        duration: 持续时间(秒)，None表示持续运行
        """
        async with self._operation_lock:
            loop = asyncio.get_event_loop()
            
            def _move():
                if direction == 'stop':
                    self._chassis.stop()
                    return
                
                gear = Gear.D if direction == 'forward' else Gear.R
                self._chassis.move(gear, float(speed), float(steering))
                
                if duration:
                    time.sleep(float(duration))
                    self._chassis.stop()
            
            await loop.run_in_executor(None, _move)
    
    async def chassis_stop(self):
        """停止底盘"""
        async with self._operation_lock:
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self._chassis.stop)
    
    async def chassis_reset_odometry(self):
        """重置里程计"""
        async with self._operation_lock:
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self._chassis.reset_odometry)
    
    # ==================== 紧急停止 ====================
    
    async def emergency_stop(self):
        """紧急停止所有"""
        async with self._operation_lock:
            loop = asyncio.get_event_loop()
            
            def _stop():
                self._chassis.stop()
                self._motors.stop()
                self._lift.stop()
            
            await loop.run_in_executor(None, _stop)
            
        if self._logger:
            self._logger.warning("EMERGENCY STOP triggered")
    
    # ==================== 序列执行 ====================
    
    async def run_sequence(self, sequence_file: str, progress_callback: Optional[Callable[[dict], None]] = None):
        """运行序列文件"""
        if self._sequence_running:
            raise RuntimeError("Sequence already running")
        
        self._sequence_running = True
        
        try:
            from orchestrator import Orchestrator
            
            # 创建编排器，使用当前日志
            orch = Orchestrator(sequence_file, logger=self._logger.module('orchestrator') if self._logger else None)
            
            # 在线程池中运行同步的序列
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, orch.run)
            
            if progress_callback:
                progress_callback({'status': 'completed', 'file': sequence_file})
        
        except Exception as e:
            if progress_callback:
                progress_callback({'status': 'error', 'error': str(e)})
            raise
        finally:
            self._sequence_running = False
    
    def is_sequence_running(self) -> bool:
        """检查序列是否正在运行"""
        return self._sequence_running
    
    # ==================== 状态查询 ====================
    
    async def get_state(self) -> SystemState:
        """获取完整状态"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self._do_get_state)
    
    def _do_get_state(self) -> SystemState:
        """同步获取状态"""
        # 云台状态 - degree
        gimbal_pos = self._motors.get_all_pos()
        gimbal = GimbalState(
            yaw=gimbal_pos.get('yaw', 0.0) or 0.0,
            pitch=gimbal_pos.get('pitch', 0.0) or 0.0,
            roll=gimbal_pos.get('roll', 0.0) or 0.0
        )
        
        # 升降状态 - mm
        lift_pos = self._lift.get_position()
        lift_target = self._lift.get_target()
        lift = LiftState(
            position_mm=pulse_to_mm(lift_pos),
            target_mm=pulse_to_mm(lift_target)
        )
        
        # 底盘状态
        battery = self._chassis.get_battery() or {}
        odom = self._chassis.get_odometry() or {}
        state = self._chassis.get_state() or {}
        
        chassis_state = ChassisState(
            speed=state.get('speed', 0.0) or 0.0,
            steering=state.get('steering', 0.0) or 0.0,
            gear=state.get('gear', 'P'),
            battery_voltage=battery.get('voltage', 0.0) or 0.0,
            battery_soc=battery.get('soc', 0.0) or 0.0,
            odom_x=odom.get('x', 0.0) or 0.0,
            odom_y=odom.get('y', 0.0) or 0.0,
            odom_theta=odom.get('theta', 0.0) or 0.0
        )
        
        return SystemState(
            gimbal=gimbal,
            lift=lift,
            chassis=chassis_state,
            timestamp=time.time()
        )
    
    # ==================== 状态广播 ====================
    
    def register_callback(self, callback: Callable[[dict], None]):
        """注册状态回调"""
        if callback not in self._status_callbacks:
            self._status_callbacks.append(callback)
    
    def unregister_callback(self, callback: Callable[[dict], None]):
        """注销状态回调"""
        if callback in self._status_callbacks:
            self._status_callbacks.remove(callback)
    
    async def _broadcast_loop(self):
        """状态广播循环 - 20Hz"""
        while self._running:
            try:
                state = await self.get_state()
                data = state.to_dict()
                
                # 调用所有回调
                for callback in self._status_callbacks:
                    try:
                        if asyncio.iscoroutinefunction(callback):
                            asyncio.create_task(callback(data))
                        else:
                            callback(data)
                    except Exception as e:
                        if self._logger:
                            self._logger.error(f"Broadcast callback error: {e}")
                
                await asyncio.sleep(0.05)  # 20Hz
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                if self._logger:
                    self._logger.error(f"Broadcast loop error: {e}")
                await asyncio.sleep(0.1)
    
    # ==================== 日志访问 ====================
    
    def get_log_files(self) -> List[dict]:
        """获取日志文件列表"""
        import os
        from pathlib import Path
        
        log_base = Path("log_file")
        if not log_base.exists():
            return []
        
        files = []
        for session_dir in sorted(log_base.iterdir(), reverse=True):
            if session_dir.is_dir():
                for module_dir in session_dir.iterdir():
                    if module_dir.is_dir():
                        for log_file in module_dir.glob("*.log"):
                            files.append({
                                'session': session_dir.name,
                                'module': module_dir.name,
                                'file': log_file.name,
                                'path': str(log_file.relative_to("log_file")),
                                'size': log_file.stat().st_size
                            })
        return files[:100]  # 限制数量
    
    def read_log_file(self, path: str, lines: int = 100) -> List[str]:
        """读取日志文件内容"""
        import os
        
        full_path = os.path.join("log_file", path)
        if not os.path.exists(full_path):
            return []
        
        try:
            with open(full_path, 'r', encoding='utf-8') as f:
                all_lines = f.readlines()
                return all_lines[-lines:] if len(all_lines) > lines else all_lines
        except Exception as e:
            return [f"Error reading log: {e}"]


# 全局硬件管理器实例 - 整个应用共享
hardware = HardwareManager()
