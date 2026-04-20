#!/usr/bin/env python3
"""
Factory for selecting the active sensor service implementation.
"""

import os
import threading
from typing import Optional

from .core import SensorManagerV2
from .interfaces import SensorService
from .providers.bridge import BridgeSensorService

_sensor_service: Optional[SensorService] = None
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
        _sensor_service = None


def _build_service(workspace: str, bag_path: str, ros_path: str) -> SensorService:
    provider = os.getenv("SIMPLECAR_SENSOR_PROVIDER", "legacy").strip().lower()
    if provider == "bridge":
        host = os.getenv("SIMPLECAR_SENSOR_BRIDGE_HOST", "127.0.0.1")
        port = int(os.getenv("SIMPLECAR_SENSOR_BRIDGE_PORT", "17831"))
        timeout = float(os.getenv("SIMPLECAR_SENSOR_BRIDGE_TIMEOUT", "2.0"))
        return BridgeSensorService(host=host, port=port, timeout=timeout)
    return SensorManagerV2(workspace, bag_path, ros_path)
