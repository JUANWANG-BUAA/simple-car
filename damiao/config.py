"""Damiao motor configuration."""
from __future__ import annotations
import math
from dataclasses import dataclass
from .enums import DM_Motor_Type, Control_Mode


CAN_CHANNEL: str = 'can3'
BITRATE: int = 250000


class CanId:
    """CAN ID definitions."""
    MOTOR_YAW: int = 0x001
    MOTOR_PITCH: int = 0x002
    MOTOR_ROLL: int = 0x003
    MASTER_YAW: int = 0x701
    MASTER_PITCH: int = 0x702
    MASTER_ROLL: int = 0x703
    CMD_OFFSET: int = 0x100
    QUERY: int = 0x7FF


class GimbalLimits:
    """Gimbal angle limits (degrees and radians)."""
    YAW_MAX_DEG: float = 30.0
    YAW_MIN_DEG: float = -30.0
    PITCH_MAX_DEG: float = 30.0
    PITCH_MIN_DEG: float = -30.0
    ROLL_MAX_DEG: float = 30.0
    ROLL_MIN_DEG: float = -30.0

    YAW_MAX: float = math.radians(YAW_MAX_DEG)
    YAW_MIN: float = math.radians(YAW_MIN_DEG)
    PITCH_MAX: float = math.radians(PITCH_MAX_DEG)
    PITCH_MIN: float = math.radians(PITCH_MIN_DEG)
    ROLL_MAX: float = math.radians(ROLL_MAX_DEG)
    ROLL_MIN: float = math.radians(ROLL_MIN_DEG)


LIMIT_PARAMS: list[list[float]] = [
    [12.566, 50, 5],
    [12.5, 30, 10],
    [12.5, 50, 10],
    [12.5, 10, 28],
    [12.5, 20, 28],
    [12.5, 45, 12],
    [12.566, 20, 120],
    [12.5, 45, 20],
    [12.5, 45, 54],
    [12.5, 25, 200],
    [12.5, 20, 200],
    [12.5, 280, 1],
    [12.5, 2000, 2],
    [12.5, 45, 10],
]


class Commands:
    """Control command bytes."""
    ENABLE: int = 0xFC
    DISABLE: int = 0xFD
    QUERY: int = 0xCC


class Defaults:
    """Default parameters."""
    VELOCITY: float = 0.5


@dataclass
class DmActData:
    """Motor configuration data."""
    motor_type: DM_Motor_Type
    mode: Control_Mode
    can_id: int
    mst_id: int
