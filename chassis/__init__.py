"""
底盘控制模块 - 带全局单例

Usage:
    from chassis import chassis, Gear
    
    # 直接使用单例
    chassis.forward(speed=0.5, duration=2.0)
    battery = chassis.get_battery()
    
    # 里程计功能
    odom = chassis.get_odometry()
    print(f"Position: x={odom['x']:.2f}m, y={odom['y']:.2f}m")
    chassis.reset_odometry()
    
    # 或使用控制器类自定义实例
    from chassis import ChassisController
    with ChassisController() as ctrl:
        ctrl.forward(speed=0.5)
        odom = ctrl.get_odometry()

坐标系:
    - X轴: 向前为正
    - Y轴: 向左为正
    - 原点: 初始化位置
    - 航向角: 相对于初始方向（弧度）
"""

import platform
from typing import Optional, Any, Dict

from shared.singleton import SingletonFactory

from .enums import Gear
from .config import CanId, ControlParams, Defaults, CAN_CHANNEL, BITRATE
from .controller import ChassisController

__all__ = [
    'Gear', 'CanId', 'ControlParams', 'Defaults', 'CAN_CHANNEL', 'BITRATE',
    'ChassisController', 'chassis', 'set_chassis_logger'
]


# ==================== 全局单例 ====================

def _create_chassis() -> ChassisController:
    """Factory function for chassis singleton."""
    return ChassisController(
        simulation=platform.system() == 'Windows'
    )


# Create singleton factory
_chassis_factory = SingletonFactory(_create_chassis)


class _ChassisSingleton:
    """底盘控制单例包装器（线程安全）"""
    
    _logger: Optional[Any] = None
    
    @classmethod
    def set_logger(cls, logger: Any) -> None:
        """设置日志接口."""
        cls._logger = logger
        instance = _chassis_factory.get()
        if instance:
            instance.log = logger
    
    @classmethod
    def _get_instance(cls) -> ChassisController:
        """获取单例实例."""
        instance = _chassis_factory.get()
        if cls._logger and instance:
            instance.log = cls._logger
        return instance
    
    # Delegate all methods to instance
    @classmethod
    def move(cls, gear: Gear, speed: float, steering_angle: float = 0.0, brake: int = 0) -> bool:
        """通用移动控制."""
        return cls._get_instance().move(gear, speed, steering_angle, brake)
    
    @classmethod
    def forward(cls, speed: float = 0.5, duration: Optional[float] = None) -> None:
        """前进."""
        cls._get_instance().forward(speed, duration)
    
    @classmethod
    def backward(cls, speed: float = 0.5, duration: Optional[float] = None) -> None:
        """后退."""
        cls._get_instance().backward(speed, duration)
    
    @classmethod
    def stop(cls, duration: Optional[float] = None) -> None:
        """停止."""
        cls._get_instance().stop(duration)
    
    @classmethod
    def get_battery(cls) -> Dict[str, Any]:
        """获取电池状态."""
        return cls._get_instance().get_battery()
    
    @classmethod
    def get_wheels(cls) -> Dict[str, Dict[str, int]]:
        """获取轮速状态."""
        return cls._get_instance().get_wheels()
    
    @classmethod
    def get_state(cls) -> Dict[str, Any]:
        """获取当前状态."""
        return cls._get_instance().get_state()
    
    @classmethod
    def get_odometry(cls) -> Dict[str, float]:
        """获取里程计数据."""
        return cls._get_instance().get_odometry()
    
    @classmethod
    def reset_odometry(cls) -> None:
        """重置里程计."""
        cls._get_instance().reset_odometry()
    
    @classmethod
    def close(cls) -> None:
        """关闭控制器."""
        instance = _chassis_factory.get()
        if instance:
            instance.close()
        _chassis_factory.reset()


# Export singleton
chassis = _ChassisSingleton


def set_chassis_logger(logger: Any) -> None:
    """设置 chassis 模块的日志接口."""
    _ChassisSingleton.set_logger(logger)
