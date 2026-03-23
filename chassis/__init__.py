"""
底盘控制模块 - 带全局单例

Usage:
    from chassis import chassis, Gear
    
    # 直接使用单例
    chassis.forward(speed=0.5, duration=2.0)
    chassis.turn_left(angle=15, duration=1.0)
    battery = chassis.get_battery()
    
    # 里程计功能
    odom = chassis.get_odometry()  # 获取当前位置
    print(f"Position: x={odom['x']:.2f}m, y={odom['y']:.2f}m")
    chassis.reset_odometry()       # 重置里程计
    
    # 或使用控制器类自定义实例
    from chassis import ChassisController
    with ChassisController() as ctrl:
        ctrl.forward(speed=0.5)
        odom = ctrl.get_odometry()

里程计说明:
    - 坐标系：X轴向前为正，Y轴向左为正
    - 原点：初始化时的位置
    - 航向角：相对于初始化时的方向（弧度）
    - 更新频率：50Hz（真实模式）/ 50Hz（仿真模式）
"""
import platform
import threading
from typing import Optional, Any, Dict
from .enums import Gear
from .config import CanId, ControlParams, Defaults, CAN_CHANNEL, BITRATE
from .controller import ChassisController

__all__ = ['Gear', 'CanId', 'ControlParams', 'Defaults', 'CAN_CHANNEL', 'BITRATE', 
           'ChassisController', 'chassis', 'set_chassis_logger']


# ==================== 全局单例 ====================

class _ChassisSingleton:
    """底盘控制单例包装器（线程安全）"""
    _instance: Optional[ChassisController] = None
    _lock = threading.Lock()
    _logger: Optional[Any] = None
    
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
                    sim = platform.system() == 'Windows'
                    cls._instance = ChassisController(simulation=sim, logger=cls._logger)
        return cls._instance
    
    @classmethod
    def move(cls, gear: 'Gear', speed: float, steering_angle: float = 0.0, brake: int = 0) -> bool:
        """通用移动控制
        
        Args:
            gear: 档位 (Gear.P/R/N/D)
            speed: 速度 (m/s)
            steering_angle: 转向角 (度)
            brake: 制动力 (0-100)
            
        Returns:
            是否发送成功
        """
        return cls._get_instance().move(gear, speed, steering_angle, brake)
    
    @classmethod
    def forward(cls, speed: float = 0.5, duration: Optional[float] = None) -> None:
        """前进
        
        Args:
            speed: 速度 (m/s)，默认 0.5
            duration: 持续时间 (秒)，None 表示持续前进
        """
        cls._get_instance().forward(speed, duration)
    
    @classmethod
    def backward(cls, speed: float = 0.5, duration: Optional[float] = None) -> None:
        """后退
        
        Args:
            speed: 速度 (m/s)，默认 0.5
            duration: 持续时间 (秒)，None 表示持续后退
        """
        cls._get_instance().backward(speed, duration)
    
    @classmethod
    def stop(cls, duration: Optional[float] = None) -> None:
        """停止
        
        Args:
            duration: 持续时间 (秒)，None 表示立即停止
        """
        cls._get_instance().stop(duration)
    
    @classmethod
    def get_battery(cls) -> Dict[str, Any]:
        """获取电池状态
        
        Returns:
            电池状态字典，包含 voltage, current, capacity, soc 等
        """
        return cls._get_instance().get_battery()
    
    @classmethod
    def get_wheels(cls) -> Dict[str, Dict[str, int]]:
        """获取轮速状态
        
        Returns:
            轮速状态字典，格式: {'FL': {'speed': int, 'pulse': int}, ...}
        """
        return cls._get_instance().get_wheels()
    
    @classmethod
    def get_state(cls) -> Dict[str, Any]:
        """获取当前状态
        
        Returns:
            当前控制状态字典，包含 gear, speed, steering
        """
        return cls._get_instance().get_state()
    
    @classmethod
    def get_odometry(cls):
        """
        获取里程计数据
        
        Returns:
            dict: {
                'x': X坐标 (m), 前进方向为正,
                'y': Y坐标 (m), 左移方向为正,
                'theta': 航向角 (rad), 相对于初始方向,
                'distance': 总行驶距离 (m)
            }
        """
        return cls._get_instance().get_odometry()
    
    @classmethod
    def reset_odometry(cls):
        """重置里程计"""
        cls._get_instance().reset_odometry()
    
    @classmethod
    def close(cls):
        """关闭控制器"""
        if cls._instance:
            cls._instance.close()
            cls._instance = None


# 导出全局单例
chassis = _ChassisSingleton

def set_chassis_logger(logger):
    """设置chassis模块的日志接口"""
    _ChassisSingleton.set_logger(logger)
