"""
升降控制模块 - 带全局单例

Usage:
    from lift import lift, mm_to_pulse, m_to_pulse
    
    # 直接使用单例
    lift.up(distance=100000)       # 相对上升 100000 脉冲
    lift.down(distance=100000)     # 相对下降 100000 脉冲
    
    # 使用单位转换函数
    lift.up(distance=mm_to_pulse(10))       # 上升 10mm
    lift.move_to(position=m_to_pulse(0.1))  # 移动到 0.1m (100mm)
    
    # 绝对模式
    lift.move_to(position=20000)  # 移动到绝对位置 (20mm)
    
    pos = lift.query()            # 查询当前位置 (脉冲)
    pos = lift.get_position()     # 获取缓存位置 (脉冲)
    
    # 或使用控制器类自定义实例
    from lift import LiftController, ControlMode
    with LiftController(mode=ControlMode.ABSOLUTE) as ctrl:
        ctrl.move_to(10000)       # 移动到 10000 脉冲 (10mm)

单位说明：
    - 10000 脉冲 = 1 mm
    - 10,000,000 脉冲 = 1 m
"""
import threading
from typing import Optional, Any
from .enums import ControlMode
from .config import CanId, SDOCommands, ControlParams, Units, CAN_CHANNEL, BITRATE
from .controller import LiftController

__all__ = ['ControlMode', 'CanId', 'SDOCommands', 'ControlParams', 'Units', 
           'CAN_CHANNEL', 'BITRATE', 'LiftController', 'lift',
           'mm_to_pulse', 'pulse_to_mm', 'm_to_pulse', 'pulse_to_m',
           'set_lift_logger', 'configure_lift_runtime']


def mm_to_pulse(mm: float) -> int:
    """毫米转脉冲 (1mm = 10000脉冲)"""
    return int(mm * Units.PULSES_PER_MM)


def pulse_to_mm(pulse: int) -> float:
    """脉冲转毫米 (10000脉冲 = 1mm)"""
    return pulse * Units.MM_PER_PULSE


def m_to_pulse(m: float) -> int:
    """米转脉冲 (1m = 10000000脉冲)"""
    return int(m * Units.PULSES_PER_M)


def pulse_to_m(pulse: int) -> float:
    """脉冲转米 (10000000脉冲 = 1m)"""
    return pulse / Units.PULSES_PER_M


# ==================== 全局单例 ====================

class _LiftSingleton:
    """升降控制单例包装器（线程安全）"""
    _instance: Optional[LiftController] = None
    _lock = threading.Lock()
    _logger: Optional[Any] = None
    _mode = ControlMode.ABSOLUTE  # 默认使用绝对模式
    _default_speed = ControlParams.SPEED_DEFAULT
    _force_simulation: Optional[bool] = None
    _auto_sim_fallback: bool = True
    
    @classmethod
    def set_logger(cls, logger):
        """设置日志接口"""
        cls._logger = logger
        if cls._instance:
            cls._instance.log = logger
    
    @classmethod
    def _get_instance(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = LiftController(
                        mode=cls._mode,
                        default_speed=cls._default_speed,
                        simulation=cls._force_simulation,
                        auto_sim_fallback=cls._auto_sim_fallback,
                        logger=cls._logger
                    )
        return cls._instance

    @classmethod
    def configure_runtime(
        cls,
        *,
        force_simulation: Optional[bool],
        auto_sim_fallback: bool,
    ):
        with cls._lock:
            if cls._instance is not None:
                raise RuntimeError("Cannot configure lift runtime after initialization")
            cls._force_simulation = force_simulation
            cls._auto_sim_fallback = auto_sim_fallback
    
    @classmethod
    def set_mode(cls, mode: ControlMode):
        """设置控制模式（必须在首次使用前调用）"""
        with cls._lock:
            if cls._instance is not None:
                raise RuntimeError("Cannot change mode after initialization")
            cls._mode = mode
    
    @classmethod
    def up(cls, distance: int = 100000, speed: Optional[int] = None):
        """上升
        
        Args:
            distance: 上升距离(脉冲)，默认 100000
            speed: 速度(1-1200)，None使用默认值
        """
        cls._get_instance().up(distance, speed)
    
    @classmethod
    def down(cls, distance: int = 100000, speed: Optional[int] = None):
        """下降
        
        Args:
            distance: 下降距离(脉冲)，默认 100000
            speed: 速度(1-1200)，None使用默认值
        """
        cls._get_instance().down(distance, speed)
    
    @classmethod
    def move_to(cls, position: int, speed: Optional[int] = None):
        """移动到绝对位置(仅绝对模式)
        
        Args:
            position: 目标位置(脉冲)
            speed: 速度(1-1200)，None使用默认值
        """
        cls._get_instance().move_to(position, speed)
    
    @classmethod
    def query(cls) -> Optional[int]:
        """查询当前位置
        
        Returns:
            当前位置(脉冲)，失败返回None
        """
        return cls._get_instance().query()
    
    @classmethod
    def get_position(cls) -> int:
        """获取缓存的当前位置(脉冲)"""
        return cls._get_instance().get_position()
    
    @classmethod
    def get_target(cls) -> int:
        """获取目标位置(脉冲)"""
        return cls._get_instance().get_target()
    
    @classmethod
    def stop(cls):
        """停止运动"""
        cls._get_instance().stop()
    
    @classmethod
    def enable(cls):
        """使能驱动器（重新初始化，不关闭CAN连接，用于手动重启）"""
        cls._get_instance().enable()
    
    @classmethod
    def is_enabled(cls):
        """获取驱动器使能状态
        
        Returns:
            True: 驱动器已使能
            False: 驱动器已失能
        """
        return cls._get_instance().is_enabled()
    
    @classmethod
    def disable(cls):
        """禁用驱动器（切断电流，消除嗡嗡声）
        
        警告：禁用后电机失去保持力，升降平台可能下滑！
        """
        cls._get_instance().disable()
    
    @classmethod
    def home(cls):
        """回零位"""
        cls._get_instance().home()
    
    @classmethod
    def close(cls, disable_on_close=True):
        """关闭控制器
        
        Args:
            disable_on_close: 关闭前是否禁用驱动器（切断电流）
        """
        if cls._instance:
            cls._instance.close(disable_on_close=disable_on_close)
            cls._instance = None
            
    


# 全局单例
lift = _LiftSingleton

def set_lift_logger(logger):
    """设置lift模块的日志接口"""
    _LiftSingleton.set_logger(logger)


def configure_lift_runtime(*, force_simulation: Optional[bool], auto_sim_fallback: bool):
    """Configure singleton runtime mode before first initialization."""
    _LiftSingleton.configure_runtime(
        force_simulation=force_simulation,
        auto_sim_fallback=auto_sim_fallback,
    )
