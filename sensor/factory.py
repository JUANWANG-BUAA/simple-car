#!/usr/bin/env python3
"""
Factory for the process-local sensor service singleton.
"""

from __future__ import annotations

import os
import threading

from .core import SensorManagerV2
from .interfaces import SensorService
from .utils import _log_warning

_sensor_service: SensorService | None = None
_sensor_lock = threading.Lock()


def create_sensor_service(
    workspace: str = "/home/nvidia/Documents/camera/src",
    bag_path: str = "/home/nvidia/Documents/camera/kitti_data",
    ros_path: str = "/opt/ros/melodic/setup.bash",
) -> SensorService:
    """Create or return the configured process-local sensor service."""
    global _sensor_service
    if _sensor_service is None:
        with _sensor_lock:
            if _sensor_service is None:
                _sensor_service = _build_service(workspace, bag_path, ros_path)
    return _sensor_service


def reset_sensor_service() -> None:
    global _sensor_service
    with _sensor_lock:
        service = _sensor_service
        if service is not None:
            try:
                service.close()
            except Exception as e:
                _log_warning(f"Failed to close sensor service during reset: {e}")
        _sensor_service = None


def _build_service(workspace: str, bag_path: str, ros_path: str) -> SensorService:
    workspace = os.environ.get("SIMPLECAR_SENSOR_WORKSPACE", workspace)
    bag_path = os.environ.get("SIMPLECAR_SENSOR_BAG_PATH", bag_path)
    ros_path = os.environ.get("SIMPLECAR_SENSOR_ROS_PATH", ros_path)
    profile = os.environ.get("SIMPLECAR_SENSOR_PROFILE", "real").strip().lower() or "real"
    return SensorManagerV2(workspace, bag_path, ros_path, profile=profile)
