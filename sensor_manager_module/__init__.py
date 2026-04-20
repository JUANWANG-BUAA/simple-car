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

from typing import Optional

from .enums import SensorStatus, RecordStatus
from .models import (
    ProcessInfo, 
    SensorNodeInfo, 
    SensorManagerState,
    SystemResources
)
import threading

from .core import SensorManagerV2
from .interfaces import SensorService
from .utils import set_sensor_logger

# 全局单例
_sensor_service: Optional[SensorService] = None
_sensor_lock = threading.Lock()


def get_sensor_service(
    workspace: str = "/home/nvidia/Documents/camera/src",
    bag_path: str = "/home/nvidia/Documents/camera/kitti_data",
    ros_path: str = "/opt/ros/melodic/setup.bash",
) -> SensorService:
    """Get the process-local sensor service singleton."""
    global _sensor_service
    if _sensor_service is None:
        with _sensor_lock:
            if _sensor_service is None:
                _sensor_service = SensorManagerV2(workspace, bag_path, ros_path)
    return _sensor_service


def get_sensor_manager(
    workspace: str = "/home/nvidia/Documents/camera/src",
    bag_path: str = "/home/nvidia/Documents/camera/kitti_data",
    ros_path: str = "/opt/ros/melodic/setup.bash",
) -> SensorService:
    """Backward-compatible alias for the legacy call site."""
    return get_sensor_service(workspace, bag_path, ros_path)


def reset_sensor_manager():
    """重置单例（用于测试）"""
    global _sensor_service
    with _sensor_lock:
        _sensor_service = None


__all__ = [
    'SensorStatus',
    'RecordStatus',
    'ProcessInfo',
    'SensorNodeInfo',
    'SensorManagerState',
    'SystemResources',
    'SensorService',
    'SensorManagerV2',
    'get_sensor_service',
    'get_sensor_manager',
    'reset_sensor_manager',
    'set_sensor_logger',
]
