"""
硬件管理器 - 统一管理三个电机系统的单例

关键设计原则:
1. 单例只在这里被访问，通过_hardware_manager全局实例
2. 所有同步操作通过run_in_executor包装为异步
3. 单位统一: 云台-degree, 升降-mm(0-1000), 速度-0-1200
4. 生命周期由FastAPI lifespan管理
"""
import asyncio
import threading
from typing import Optional, Dict, Any, Callable, List
from dataclasses import dataclass, asdict
from datetime import datetime
import time
import sys
from pathlib import Path

# 添加项目根目录
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

# 导入项目模块 - 使用单例模式
from damiao import motors, set_damiao_logger
from lift import lift, ControlMode, mm_to_pulse, pulse_to_mm, set_lift_logger
from chassis import chassis, Gear, set_chassis_logger
from log import Logger


@dataclass
class GimbalState:
    yaw: float = 0.0
    pitch: float = 0.0
    roll: float = 0.0
    enabled: bool = False  # 电机使能状态
    
    def to_dict(self): return asdict(self)


@dataclass
class LiftState:
    position_mm: float = 0.0
    target_mm: float = 0.0
    speed: int = 0
    enabled: bool = False  # 驱动器使能状态
    
    def to_dict(self): return asdict(self)


@dataclass
class ChassisState:
    speed: float = 0.0
    steering: float = 0.0
    gear: str = 'P'
    battery_voltage: float = 0.0
    battery_soc: float = 0.0
    odom_x: float = 0.0
    odom_y: float = 0.0
    odom_theta: float = 0.0
    
    def to_dict(self): return asdict(self)


@dataclass
class SystemState:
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
    
    解决"离开界面后运动停止"问题的关键:
    - 单例在initialize()中一次性创建
    - 所有操作通过classmethod访问，不重新实例化
    - 生命周期与FastAPI应用绑定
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
            
        self._operation_lock = asyncio.Lock()
        self._status_callbacks: List[Callable[[dict], None]] = []
        self._broadcast_task: Optional[asyncio.Task] = None
        self._running = False
        self._logger: Optional[Logger] = None
        self._sequence_running = False
        
        self._initialized = True
    
    def setup_logging(self, log_dir: str = None):
        """设置日志系统"""
        if log_dir is None:
            # 使用项目根目录作为日志根目录
            project_root = Path(__file__).parent.parent.parent.parent
            log_dir = str(project_root / "log_file" / "web")
        """设置日志系统"""
        self._logger = Logger(log_dir=log_dir, enable_can=True)
        set_damiao_logger(self._logger.module('damiao'))
        set_lift_logger(self._logger.module('lift'))
        set_chassis_logger(self._logger.module('chassis'))
        self._logger.module('hardware').info("HardwareManager logging initialized")
    
    async def initialize(self):
        """异步初始化 - 关键：这里触发单例创建"""
        async with self._operation_lock:
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self._do_initialize)
        
        self._running = True
        self._broadcast_task = asyncio.create_task(self._broadcast_loop())
    
    def _do_initialize(self):
        """同步初始化 - 在线程池中执行，创建单例"""
        # 关键：触发单例创建，确保只创建一次
        # 升降单例 - 先设置模式再创建实例
        self._lift = lift
        self._lift.set_mode(ControlMode.ABSOLUTE)  # 在创建前设置
        self._lift._get_instance()
        
        self._motors = motors
        self._motors._get_instance()
        
        self._chassis = chassis
        self._chassis._get_instance()
        
        if self._logger:
            self._logger.module('hardware').info("HardwareManager: All singletons initialized")
    
    async def shutdown(self):
        """关闭硬件"""
        self._running = False
        
        if self._broadcast_task:
            self._broadcast_task.cancel()
            try:
                await self._broadcast_task
            except asyncio.CancelledError:
                pass
        
        async with self._operation_lock:
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self._do_shutdown)
        
        if self._logger:
            self._logger.close()
    
    def _do_shutdown(self):
        """同步关闭"""
        self._chassis.stop()
        self._motors.close()
        self._lift.close()
        self._chassis.close()
        if self._logger:
            self._logger.module('hardware').info("HardwareManager: All hardware closed")
    
    # ==================== 云台控制 (degree) ====================
    async def gimbal_set_pos(self, axis: str, degrees: float, velocity: Optional[float] = None) -> bool:
        async with self._operation_lock:
            loop = asyncio.get_event_loop()
            return await loop.run_in_executor(
                None,
                lambda: self._motors.set_pos(axis, float(degrees), float(velocity) if velocity else None)
            )
    
    async def gimbal_set_multi(self, positions: Dict[str, float], velocity: Optional[float] = None) -> bool:
        async with self._operation_lock:
            loop = asyncio.get_event_loop()
            return await loop.run_in_executor(
                None,
                lambda: self._motors.set_multi(positions, float(velocity) if velocity else None)
            )
    
    async def gimbal_home(self):
        async with self._operation_lock:
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self._motors.home)
    
    async def gimbal_stop(self):
        async with self._operation_lock:
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self._motors.stop)
    
    async def gimbal_enable(self):
        """使能云台电机（不关闭CAN连接，用于手动重启）"""
        async with self._operation_lock:
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self._motors.enable)
    
    async def gimbal_disable(self):
        """禁用云台电机（不关闭CAN连接，用于手动停止）"""
        async with self._operation_lock:
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self._motors.disable)
    
    # ==================== 升降控制 (mm, 0-1200) ====================
    async def lift_move_to(self, position_mm: float, speed: Optional[int] = None) -> bool:
        position_mm = max(0, min(1000, position_mm))
        if speed is not None:
            speed = max(0, min(1200, int(speed)))
        
        target_pulse = mm_to_pulse(position_mm)
        
        async with self._operation_lock:
            loop = asyncio.get_event_loop()
            return await loop.run_in_executor(
                None,
                lambda: self._lift.move_to(target_pulse, speed)
            )
    
    async def lift_home(self):
        await self.lift_move_to(0)
    
    async def lift_stop(self):
        async with self._operation_lock:
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self._lift.stop)
    
    async def lift_enable(self):
        """使能升降驱动器（不关闭CAN连接，用于手动重启）"""
        async with self._operation_lock:
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self._lift.enable)
    
    async def lift_is_enabled(self) -> bool:
        """获取升降驱动器使能状态"""
        async with self._operation_lock:
            loop = asyncio.get_event_loop()
            return await loop.run_in_executor(None, self._lift.is_enabled)
    
    async def lift_disable(self):
        """禁用升降驱动器（不关闭CAN连接，用于手动停止）"""
        async with self._operation_lock:
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self._lift.disable)
    
    # ==================== 底盘控制 ====================
    async def chassis_move(self, direction: str, speed: float, steering: float = 0.0):
        async with self._operation_lock:
            loop = asyncio.get_event_loop()
            
            def _move():
                if direction == 'stop':
                    self._chassis.stop()
                    return
                gear = Gear.D if direction == 'forward' else Gear.R
                self._chassis.move(gear, float(speed), float(steering))
            
            await loop.run_in_executor(None, _move)
    
    async def chassis_stop(self):
        async with self._operation_lock:
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self._chassis.stop)
    
    async def chassis_reset_odometry(self):
        async with self._operation_lock:
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self._chassis.reset_odometry)
    
    # ==================== 紧急停止 ====================
    async def emergency_stop(self):
        async with self._operation_lock:
            loop = asyncio.get_event_loop()
            def _stop():
                self._chassis.stop()
                self._motors.stop()
                self._lift.stop()
            await loop.run_in_executor(None, _stop)
        
        if self._logger:
            self._logger.module('hardware').warning("EMERGENCY STOP triggered")
    
    # ==================== 序列执行 ====================
    async def run_sequence(self, sequence_file: str, progress_callback: Optional[Callable[[dict], None]] = None):
        if self._sequence_running:
            raise RuntimeError("Sequence already running")
        
        self._sequence_running = True
        
        try:
            from orchestrator import Orchestrator
            orch = Orchestrator(sequence_file, logger=self._logger.module('orchestrator') if self._logger else None)
            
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
        return self._sequence_running
    
    # ==================== 状态查询 ====================
    async def get_state(self) -> SystemState:
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self._do_get_state)
    
    def _do_get_state(self) -> SystemState:
        gimbal_pos = self._motors.get_all_pos()
        gimbal_enabled = self._motors.is_enabled()
        gimbal = GimbalState(
            yaw=gimbal_pos.get('yaw', 0.0) or 0.0,
            pitch=gimbal_pos.get('pitch', 0.0) or 0.0,
            roll=gimbal_pos.get('roll', 0.0) or 0.0,
            enabled=gimbal_enabled
        )
        
        lift_pos = self._lift.get_position()
        lift_target = self._lift.get_target()
        lift_enabled = self._lift.is_enabled()
        lift = LiftState(
            position_mm=pulse_to_mm(lift_pos),
            target_mm=pulse_to_mm(lift_target),
            enabled=lift_enabled
        )
        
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
        if callback not in self._status_callbacks:
            self._status_callbacks.append(callback)
    
    def unregister_callback(self, callback: Callable[[dict], None]):
        if callback in self._status_callbacks:
            self._status_callbacks.remove(callback)
    
    async def _broadcast_loop(self):
        """状态广播循环 - 20Hz"""
        while self._running:
            try:
                state = await self.get_state()
                data = state.to_dict()
                
                for callback in self._status_callbacks:
                    try:
                        if asyncio.iscoroutinefunction(callback):
                            asyncio.create_task(callback(data))
                        else:
                            callback(data)
                    except Exception as e:
                        if self._logger:
                            self._logger.error(f"Broadcast callback error: {e}")
                
                await asyncio.sleep(0.05)
            except asyncio.CancelledError:
                break
            except Exception as e:
                if self._logger:
                    self._logger.module('hardware').error(f"Broadcast loop error: {e}")
                await asyncio.sleep(0.1)
    
    # ==================== 日志访问 ====================
    def _get_log_base(self) -> Path:
        """获取日志根目录"""
        project_root = Path(__file__).parent.parent.parent.parent
        return project_root / "log_file"
    
    def get_log_files(self) -> List[dict]:
        log_base = self._get_log_base()
        if not log_base.exists():
            return []
        
        files = []
        # 递归遍历所有子目录查找 .log 文件
        for log_file in log_base.rglob("*.log"):
            # 计算相对路径
            rel_path = log_file.relative_to(log_base)
            parts = list(rel_path.parts)
            
            # 路径结构: [subdirs...]/session/module/filename.log
            if len(parts) >= 2:
                session = parts[-3] if len(parts) >= 3 else parts[0]
                module = parts[-2]
                files.append({
                    'session': session,
                    'module': module,
                    'file': log_file.name,
                    'path': str(rel_path).replace('\\', '/'),
                    'size': log_file.stat().st_size
                })
        
        # 按时间倒序排序
        files.sort(key=lambda x: x['session'], reverse=True)
        return files[:100]
    
    def read_log_file(self, path: str, lines: int = 100) -> List[str]:
        """读取日志文件（安全版本）
        
        Args:
            path: 相对于日志根目录的路径
            lines: 返回的行数
            
        Returns:
            日志行列表
        """
        # 安全验证：防止路径遍历攻击
        # 1. 检查是否包含路径遍历字符
        if '..' in path or path.startswith('/') or path.startswith('\\'):
            return ["Error: Invalid path - directory traversal detected"]
        
        # 2. 规范化路径
        try:
            rel_path = Path(path)
            # 确保路径是相对的
            if rel_path.is_absolute():
                return ["Error: Absolute paths are not allowed"]
        except Exception as e:
            return [f"Error: Invalid path format - {e}"]
        
        # 3. 构建完整路径并解析
        log_base = self._get_log_base().resolve()
        full_path = (log_base / rel_path).resolve()
        
        # 4. 确保解析后的路径仍在日志目录内
        try:
            full_path.relative_to(log_base)
        except ValueError:
            return ["Error: Access denied - path outside log directory"]
        
        # 5. 验证文件存在且是文件
        if not full_path.exists():
            return ["Error: File not found"]
        
        if not full_path.is_file():
            return ["Error: Not a file"]
        
        # 6. 读取文件（使用deque限制内存使用）
        try:
            from collections import deque
            result = deque(maxlen=lines)
            with open(full_path, 'r', encoding='utf-8') as f:
                for line in f:
                    result.append(line.rstrip('\n'))
            return list(result)
        except Exception as e:
            return [f"Error reading log: {e}"]


# 全局硬件管理器实例
_hardware_manager: Optional[HardwareManager] = None


def get_hardware_manager() -> HardwareManager:
    """获取硬件管理器单例"""
    global _hardware_manager
    if _hardware_manager is None:
        _hardware_manager = HardwareManager()
    return _hardware_manager
