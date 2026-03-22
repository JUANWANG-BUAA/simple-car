#!/usr/bin/env python3
"""
传感器管理模块

Usage:
    from sensor_manager_module import get_sensor_manager, set_sensor_logger
    
    # 设置日志器
    set_sensor_logger(logger)
    
    # 获取管理器实例
    sensors = get_sensor_manager()
    
    # 启动传感器
    sensors.start()
    
    # 获取状态
    status = sensors.status()
    
    # 开始录制
    sensors.record()
    
    # 停止录制
    sensors.stop_record()
    
    # 停止所有
    sensors.stop()
"""

from .enums import SensorStatus, RecordStatus
from .models import (
    ProcessInfo, 
    SensorNodeInfo, 
    SensorManagerState,
    SystemResources
)
from .core import SensorManagerV2
from .utils import set_sensor_logger

# 全局单例
_sensor_manager = None


def get_sensor_manager(
    workspace: str = "/home/nvidia/Documents/camera/src",
    bag_path: str = "/home/nvidia/Documents/camera/kitti_data",
    ros_path: str = "/opt/ros/melodic/setup.bash",
) -> SensorManagerV2:
    """获取传感器管理器单例"""
    global _sensor_manager
    if _sensor_manager is None:
        _sensor_manager = SensorManagerV2(workspace, bag_path, ros_path)
    return _sensor_manager


def reset_sensor_manager():
    """重置单例（用于测试）"""
    global _sensor_manager
    _sensor_manager = None


__all__ = [
    'SensorStatus',
    'RecordStatus',
    'ProcessInfo',
    'SensorNodeInfo',
    'SensorManagerState',
    'SystemResources',
    'SensorManagerV2',
    'get_sensor_manager',
    'reset_sensor_manager',
    'set_sensor_logger',
]
