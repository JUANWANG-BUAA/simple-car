#!/usr/bin/env python3
"""
传感器管理模块

Usage:
    from sensor_manager_module import get_sensor_service, set_sensor_logger
    
    # 设置日志器
    set_sensor_logger(logger)
    
    # 获取服务实例
    sensors = get_sensor_service()
    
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
from .factory import create_sensor_service, reset_sensor_service
from .interfaces import SensorService
from .providers.bridge import BridgeSensorService
from .utils import set_sensor_logger


def get_sensor_service(
    workspace: str = "/home/nvidia/Documents/camera/src",
    bag_path: str = "/home/nvidia/Documents/camera/kitti_data",
    ros_path: str = "/opt/ros/melodic/setup.bash",
) -> SensorService:
    """Get the process-local sensor service singleton."""
    return create_sensor_service(workspace, bag_path, ros_path)


def get_sensor_manager(
    workspace: str = "/home/nvidia/Documents/camera/src",
    bag_path: str = "/home/nvidia/Documents/camera/kitti_data",
    ros_path: str = "/opt/ros/melodic/setup.bash",
) -> SensorService:
    """Backward-compatible alias for the legacy call site."""
    return get_sensor_service(workspace, bag_path, ros_path)


def reset_sensor_manager():
    """重置单例（用于测试）"""
    reset_sensor_service()


__all__ = [
    'SensorStatus',
    'RecordStatus',
    'ProcessInfo',
    'SensorNodeInfo',
    'SensorManagerState',
    'SystemResources',
    'SensorService',
    'SensorManagerV2',
    'BridgeSensorService',
    'get_sensor_service',
    'get_sensor_manager',
    'reset_sensor_manager',
    'set_sensor_logger',
]
