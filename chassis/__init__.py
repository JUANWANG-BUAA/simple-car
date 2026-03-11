"""
底盘控制模块 - 带全局单例

Usage:
    from chassis import chassis, Gear
    
    # 直接使用单例
    chassis.forward(speed=0.5, duration=2.0)
    chassis.turn_left(angle=15, duration=1.0)
    battery = chassis.get_battery()
    
    # 或使用控制器类自定义实例
    from chassis import ChassisController
    with ChassisController() as ctrl:
        ctrl.forward(speed=0.5)
"""
import platform
from typing import Optional
from .enums import Gear
from .config import CanId, ControlParams, Defaults, CAN_CHANNEL, BITRATE
from .controller import ChassisController

__all__ = ['Gear', 'CanId', 'ControlParams', 'Defaults', 'CAN_CHANNEL', 'BITRATE', 
           'ChassisController', 'chassis']


# ==================== 全局单例 ====================

class _ChassisSingleton:
    """底盘控制单例包装器"""
    _instance: Optional[ChassisController] = None
    
    @classmethod
    def _get_instance(cls):
        if cls._instance is None:
            sim = platform.system() == 'Windows'
            cls._instance = ChassisController(simulation=sim)
        return cls._instance
    
    @classmethod
    def move(cls, gear, speed, steering_angle=0.0, brake=0):
        """通用移动控制"""
        return cls._get_instance().move(gear, speed, steering_angle, brake)
    
    @classmethod
    def forward(cls, speed=0.5, duration: Optional[float] = None):
        """前进"""
        cls._get_instance().forward(speed, duration)
    
    @classmethod
    def backward(cls, speed=0.5, duration: Optional[float] = None):
        """后退"""
        cls._get_instance().backward(speed, duration)
    
    @classmethod
    def turn_left(cls, speed=0.3, angle=15.0, duration: Optional[float] = None):
        """左转"""
        cls._get_instance().turn_left(speed, angle, duration)
    
    @classmethod
    def turn_right(cls, speed=0.3, angle=-15.0, duration: Optional[float] = None):
        """右转"""
        cls._get_instance().turn_right(speed, angle, duration)
    
    @classmethod
    def turn_left_backward(cls, speed=0.3, angle=15.0, duration: Optional[float] = None):
        """左后转"""
        cls._get_instance().turn_left_backward(speed, angle, duration)
    
    @classmethod
    def turn_right_backward(cls, speed=0.3, angle=-15.0, duration: Optional[float] = None):
        """右后转"""
        cls._get_instance().turn_right_backward(speed, angle, duration)
    
    @classmethod
    def stop(cls, duration: Optional[float] = None):
        """停止"""
        cls._get_instance().stop(duration)
    
    @classmethod
    def get_battery(cls):
        """获取电池状态"""
        return cls._get_instance().get_battery()
    
    @classmethod
    def get_wheels(cls):
        """获取轮速状态"""
        return cls._get_instance().get_wheels()
    
    @classmethod
    def get_state(cls):
        """获取当前状态"""
        return cls._get_instance().get_state()
    
    @classmethod
    def close(cls):
        """关闭控制器"""
        if cls._instance:
            cls._instance.close()
            cls._instance = None


# 导出全局单例
chassis = _ChassisSingleton
