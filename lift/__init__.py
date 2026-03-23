"""
升降控制模块 - 带全局单例

Usage:
    from lift import lift, mm_to_pulse, m_to_pulse
    
    # 直接使用单例
    lift.up(distance=mm_to_pulse(10))       # 上升 10mm
    lift.move_to(m_to_pulse(0.1))           # 移动到 0.1m
    
    pos = lift.query()                      # 查询当前位置
    
    # 或使用控制器类自定义实例
    from lift import LiftController, ControlMode
    with LiftController(mode=ControlMode.ABSOLUTE) as ctrl:
        ctrl.move_to(mm_to_pulse(10))

单位:
    - 10000 脉冲 = 1 mm
    - 10,000,000 脉冲 = 1 m
"""

from typing import Optional, Any

from shared.singleton import SingletonFactory

from .enums import ControlMode
from .config import (
    CanId, SDOCommands, ControlParams, Units,
    CAN_CHANNEL, BITRATE
)
from .controller import LiftController

__all__ = [
    'ControlMode', 'CanId', 'SDOCommands', 'ControlParams', 'Units',
    'CAN_CHANNEL', 'BITRATE', 'LiftController', 'lift',
    'mm_to_pulse', 'pulse_to_mm', 'm_to_pulse', 'pulse_to_m',
    'set_lift_logger'
]


# ==================== 单位转换 ====================

def mm_to_pulse(mm: float) -> int:
    """毫米转脉冲 (1mm = 10000脉冲)."""
    return int(mm * Units.PULSES_PER_MM)


def pulse_to_mm(pulse: int) -> float:
    """脉冲转毫米."""
    return pulse * Units.MM_PER_PULSE


def m_to_pulse(m: float) -> int:
    """米转脉冲 (1m = 10000000脉冲)."""
    return int(m * Units.PULSES_PER_M)


def pulse_to_m(pulse: int) -> float:
    """脉冲转米."""
    return pulse / Units.PULSES_PER_M


# ==================== 全局单例 ====================

_DEFAULT_MODE = ControlMode.ABSOLUTE
_DEFAULT_SPEED = ControlParams.SPEED_DEFAULT


def _create_lift() -> LiftController:
    """Factory function for lift singleton."""
    return LiftController(
        mode=_DEFAULT_MODE,
        default_speed=_DEFAULT_SPEED
    )


# Create singleton factory
_lift_factory = SingletonFactory(_create_lift)


class _LiftSingleton:
    """升降控制单例包装器（线程安全）."""
    
    _logger: Optional[Any] = None
    _mode: ControlMode = _DEFAULT_MODE
    
    @classmethod
    def set_logger(cls, logger: Any) -> None:
        """设置日志接口."""
        cls._logger = logger
        instance = _lift_factory.get()
        if instance:
            instance.log = logger
    
    @classmethod
    def _get_instance(cls) -> LiftController:
        """获取单例实例."""
        instance = _lift_factory.get()
        if cls._logger and instance:
            instance.log = cls._logger
        return instance
    
    @classmethod
    def set_mode(cls, mode: ControlMode) -> None:
        """设置控制模式（必须在首次使用前调用）."""
        if _lift_factory.get() is not None:
            raise RuntimeError("Cannot change mode after initialization")
        cls._mode = mode
    
    @classmethod
    def up(cls, distance: int = 100000, speed: Optional[int] = None) -> None:
        """上升."""
        cls._get_instance().up(distance, speed)
    
    @classmethod
    def down(cls, distance: int = 100000, speed: Optional[int] = None) -> None:
        """下降."""
        cls._get_instance().down(distance, speed)
    
    @classmethod
    def move_to(cls, position: int, speed: Optional[int] = None) -> None:
        """移动到绝对位置."""
        cls._get_instance().move_to(position, speed)
    
    @classmethod
    def query(cls) -> Optional[int]:
        """查询当前位置."""
        return cls._get_instance().query()
    
    @classmethod
    def get_position(cls) -> int:
        """获取缓存的当前位置."""
        return cls._get_instance().get_position()
    
    @classmethod
    def get_target(cls) -> int:
        """获取目标位置."""
        return cls._get_instance().get_target()
    
    @classmethod
    def stop(cls) -> None:
        """停止运动."""
        cls._get_instance().stop()
    
    @classmethod
    def enable(cls) -> None:
        """使能驱动器."""
        cls._get_instance().enable()
    
    @classmethod
    def is_enabled(cls) -> bool:
        """获取驱动器使能状态."""
        return cls._get_instance().is_enabled()
    
    @classmethod
    def disable(cls) -> None:
        """禁用驱动器."""
        cls._get_instance().disable()
    
    @classmethod
    def home(cls) -> None:
        """回零位."""
        cls._get_instance().home()
    
    @classmethod
    def close(cls, disable_on_close: bool = True) -> None:
        """关闭控制器."""
        instance = _lift_factory.get()
        if instance:
            instance.close(disable_on_close=disable_on_close)
        _lift_factory.reset()


# Export singleton
lift = _LiftSingleton


def set_lift_logger(logger: Any) -> None:
    """设置 lift 模块的日志接口."""
    _LiftSingleton.set_logger(logger)
