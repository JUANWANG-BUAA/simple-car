#!/usr/bin/env python3
"""
传感器管理器枚举类型
"""
from enum import Enum


class SensorStatus(Enum):
    """传感器状态"""
    STOPPED = "stopped"
    STARTING = "starting"
    RUNNING = "running"
    ERROR = "error"
    SIMULATION = "simulation"


class RecordStatus(Enum):
    """录制状态"""
    IDLE = "idle"
    RECORDING = "recording"
    REPLAYING = "replaying"
