"""
达妙电机控制模块 - 带全局单例

Usage:
    from damiao import motors
    
    # 直接使用单例
    motors.set_pos('yaw', 15)
    motors.set_multi({'yaw': 15, 'pitch': -10})
    
    # 使用外部日志
    from log import Logger
    log = Logger()
    set_damiao_logger(log.module('damiao'))
    
    # 或使用控制器类自定义实例
    from damiao import MotorController, DmActData
    with MotorController(configs) as ctrl:
        ctrl.set_pos_vel(0x001, 0.5, 0.2)
"""

import math
import platform
from typing import Dict, Optional, Any

from shared.singleton import SingletonFactory

from .enums import DM_Motor_Type, Control_Mode
from .config import (
    CanId, Commands, Defaults, LIMIT_PARAMS,
    CAN_CHANNEL, BITRATE, DmActData, GimbalLimits
)
from .controller import MotorController

__all__ = [
    'DM_Motor_Type', 'Control_Mode', 'CanId', 'Commands', 'Defaults',
    'LIMIT_PARAMS', 'CAN_CHANNEL', 'BITRATE', 'DmActData',
    'MotorController', 'motors', 'set_damiao_logger'
]


# ==================== 全局单例 ====================

# Axis to CAN ID mapping
_AXIS_MAP = {'yaw': 0x001, 'pitch': 0x002, 'roll': 0x003}
_DEFAULT_VEL = 0.5  # rad/s


def _create_motors() -> MotorController:
    """Factory function for motors singleton."""
    configs = [
        DmActData(DM_Motor_Type.DM10010L, Control_Mode.POS_VEL_MODE, 0x001, 0x701),
        DmActData(DM_Motor_Type.DM10010L, Control_Mode.POS_VEL_MODE, 0x002, 0x702),
        DmActData(DM_Motor_Type.DM10010L, Control_Mode.POS_VEL_MODE, 0x003, 0x703),
    ]
    return MotorController(
        configs,
        simulation=platform.system() == 'Windows'
    )


# Create singleton factory
_motors_factory = SingletonFactory(_create_motors)


class _MotorsSingleton:
    """电机控制单例包装器（线程安全）"""
    
    _logger: Optional[Any] = None
    
    @classmethod
    def set_logger(cls, logger: Any) -> None:
        """设置日志接口."""
        cls._logger = logger
        instance = _motors_factory.get()
        if instance:
            instance.log = logger
    
    @classmethod
    def _get_instance(cls) -> MotorController:
        """获取单例实例."""
        instance = _motors_factory.get()
        if cls._logger and instance:
            instance.log = cls._logger
        return instance
    
    @classmethod
    def _get_motor_id(cls, axis: str) -> Optional[int]:
        """获取电机 CAN ID."""
        can_id = _AXIS_MAP.get(axis)
        if not can_id:
            cls._get_instance().log.error(f'Unknown axis: {axis}')
        return can_id
    
    @classmethod
    def set_pos(cls, axis: str, degrees: float, velocity: Optional[float] = None) -> bool:
        """设置电机位置.
        
        Args:
            axis: 'yaw', 'pitch', 或 'roll'
            degrees: 目标角度(度)
            velocity: 速度(度/秒)，None使用默认值
            
        Returns:
            是否设置成功
        """
        can_id = cls._get_motor_id(axis)
        if not can_id:
            return False
        
        # Apply angle limits
        if axis == 'yaw':
            degrees = max(GimbalLimits.YAW_MIN_DEG, min(GimbalLimits.YAW_MAX_DEG, degrees))
        elif axis in ('pitch', 'roll'):
            degrees = max(GimbalLimits.PITCH_MIN_DEG, min(GimbalLimits.PITCH_MAX_DEG, degrees))
        
        pos_rad = math.radians(degrees)
        vel_rad = math.radians(velocity) if velocity else _DEFAULT_VEL
        
        return cls._get_instance().set_pos_vel(can_id, pos_rad, vel_rad)
    
    @classmethod
    def set_multi(cls, positions: Dict[str, float], velocity: Optional[float] = None) -> None:
        """批量设置多个轴位置.
        
        Args:
            positions: {'yaw': 15, 'pitch': -10, ...}
            velocity: 统一速度 (度/秒)
        """
        for axis, deg in positions.items():
            cls.set_pos(axis, deg, velocity)
    
    @classmethod
    def get_pos(cls, axis: str) -> Optional[float]:
        """获取当前角度(度)."""
        can_id = cls._get_motor_id(axis)
        if not can_id:
            return None
        status = cls._get_instance().get_status(can_id)
        if status:
            return math.degrees(status['position'])
        return None
    
    @classmethod
    def get_all_pos(cls) -> Dict[str, Optional[float]]:
        """获取所有轴位置."""
        return {axis: cls.get_pos(axis) for axis in _AXIS_MAP}
    
    @classmethod
    def home(cls, axes: Optional[list] = None) -> None:
        """回零位.
        
        Args:
            axes: 要归零的轴列表，默认全部
        """
        axes = axes or list(_AXIS_MAP.keys())
        for axis in axes:
            cls.set_pos(axis, degrees=0, velocity=20)
    
    @classmethod
    def stop(cls) -> None:
        """停止所有电机."""
        cls._get_instance().stop()
    
    @classmethod
    def enable(cls) -> bool:
        """使能所有电机."""
        return cls._get_instance().enable()
    
    @classmethod
    def disable(cls) -> bool:
        """禁用所有电机."""
        return cls._get_instance().disable()
    
    @classmethod
    def is_enabled(cls) -> bool:
        """获取电机使能状态."""
        return cls._get_instance().is_enabled()
    
    @classmethod
    def close(cls) -> None:
        """关闭控制器."""
        instance = _motors_factory.get()
        if instance:
            instance.close()
        _motors_factory.reset()


# Export singleton
motors = _MotorsSingleton


def set_damiao_logger(logger: Any) -> None:
    """设置 damiao 模块的日志接口."""
    _MotorsSingleton.set_logger(logger)
