"""Payload validation helpers for websocket command handlers."""

from __future__ import annotations

import math
from typing import Any

from ..services.sequence_validation import (
    CHASSIS_SPEED_MAX,
    CHASSIS_SPEED_MIN,
    normalize_sequence_filename,
)


class PayloadValidationError(ValueError):
    """Raised when a websocket command payload is invalid."""


def ensure_data_dict(data: object) -> dict[str, Any]:
    if not isinstance(data, dict):
        raise PayloadValidationError("data must be an object")
    return data


def require_string(data: dict[str, Any], field: str) -> str:
    value = data.get(field)
    if not isinstance(value, str) or not value.strip():
        raise PayloadValidationError(f"{field} must be a non-empty string")
    return value


def require_number(data: dict[str, Any], field: str) -> float:
    value = data.get(field)
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        raise PayloadValidationError(f"{field} must be a number")
    number = float(value)
    if not math.isfinite(number):
        raise PayloadValidationError(f"{field} must be a finite number")
    return number


def optional_number(data: dict[str, Any], field: str) -> float | None:
    value = data.get(field)
    if value is None:
        return None
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        raise PayloadValidationError(f"{field} must be a number")
    number = float(value)
    if not math.isfinite(number):
        raise PayloadValidationError(f"{field} must be a finite number")
    return number


def optional_bool(data: dict[str, Any], field: str, default: bool = False) -> bool:
    value = data.get(field, default)
    if not isinstance(value, bool):
        raise PayloadValidationError(f"{field} must be a boolean")
    return value


def optional_string(data: dict[str, Any], field: str) -> str | None:
    value = data.get(field)
    if value is None:
        return None
    if not isinstance(value, str) or not value.strip():
        raise PayloadValidationError(f"{field} must be a non-empty string")
    return value.strip()


def require_dict(data: dict[str, Any], field: str) -> dict[str, Any]:
    value = data.get(field)
    if not isinstance(value, dict):
        raise PayloadValidationError(f"{field} must be an object")
    return value


def validate_gimbal_set_pos(data: dict[str, Any]) -> dict[str, Any]:
    axis = require_string(data, "axis")
    if axis not in {"yaw", "pitch", "roll"}:
        raise PayloadValidationError("axis must be one of: yaw, pitch, roll")
    return {
        "axis": axis,
        "degrees": require_number(data, "degrees"),
        "velocity": optional_number(data, "velocity"),
    }


def validate_gimbal_set_multi(data: dict[str, Any]) -> dict[str, Any]:
    positions = require_dict(data, "positions")
    if not positions:
        raise PayloadValidationError("positions must not be empty")
    normalized: dict[str, float] = {}
    for axis, value in positions.items():
        if axis not in {"yaw", "pitch", "roll"}:
            raise PayloadValidationError("positions keys must be yaw, pitch, or roll")
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            raise PayloadValidationError(f"positions.{axis} must be a number")
        number = float(value)
        if not math.isfinite(number):
            raise PayloadValidationError(f"positions.{axis} must be a finite number")
        normalized[axis] = number
    return {
        "positions": normalized,
        "velocity": optional_number(data, "velocity"),
    }


def validate_lift_move_to(data: dict[str, Any]) -> dict[str, Any]:
    speed = data.get("speed")
    if speed is not None and (not isinstance(speed, int) or isinstance(speed, bool)):
        raise PayloadValidationError("speed must be an integer")
    return {
        "position_mm": require_number(data, "position_mm"),
        "speed": speed,
    }


def validate_lift_stop(data: dict[str, Any]) -> dict[str, Any]:
    return {
        "reason": optional_string(data, "reason"),
    }


def validate_recover_level(data: dict[str, Any]) -> dict[str, Any]:
    level = data.get("level", "driver")
    if not isinstance(level, str) or level not in {"driver", "bus"}:
        raise PayloadValidationError("level must be one of: driver, bus")
    return {"level": level}


def validate_chassis_move(data: dict[str, Any]) -> dict[str, Any]:
    direction = require_string(data, "direction")
    if direction not in {"forward", "backward", "stop"}:
        raise PayloadValidationError("direction must be one of: forward, backward, stop")
    # 与序列校验安全包线对齐：手动指令速度同样截断到 0-2.0 m/s；
    # 转向角 ±32° 已由底盘控制器内部截断，无需重复
    speed = require_number(data, "speed")
    speed = min(max(speed, CHASSIS_SPEED_MIN), CHASSIS_SPEED_MAX)
    # steering 为 null 时与缺省等价，统一归一为 0.0，
    # 避免下游 chassis_move 对 float(None) 抛 TypeError
    return {
        "direction": direction,
        "speed": speed,
        "steering": optional_number(data, "steering") if data.get("steering") is not None else 0.0,
    }


def validate_sequence_run(data: dict[str, Any]) -> dict[str, Any]:
    file_name = require_string(data, "file")
    try:
        normalized = normalize_sequence_filename(file_name)
    except ValueError as e:
        raise PayloadValidationError(str(e))
    return {"file": normalized}


def validate_sensor_replay(data: dict[str, Any]) -> dict[str, Any]:
    bag_file = data.get("bag_file")
    if bag_file is not None and not isinstance(bag_file, str):
        raise PayloadValidationError("bag_file must be a string")
    return {
        "bag_file": bag_file,
        "loop": optional_bool(data, "loop", False),
    }
