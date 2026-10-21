"""Shared sequence validation helpers (canonical home).

Pure validation logic with no web dependencies, living in the hardware layer
so ``orchestrator`` can use it without importing the web backend. The web
backend reaches it through a compatibility re-export at
``web_backend.app.services.sequence_validation``.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any

# Sequence numeric boundaries (aligned with current hardware constraints)
CHASSIS_SPEED_MIN = 0.0
CHASSIS_SPEED_MAX = 2.0
CHASSIS_STEERING_MIN = -32.0
CHASSIS_STEERING_MAX = 32.0
GIMBAL_ANGLE_MIN = -30.0
GIMBAL_ANGLE_MAX = 30.0
LIFT_HEIGHT_MIN = -500.0
LIFT_HEIGHT_MAX = 1000.0


def normalize_sequence_filename(
    raw_name: str,
    *,
    allow_auto_json_suffix: bool = False,
    enforce_seq_prefix: bool = False,
) -> str:
    """Validate and normalize a sequence filename.

    Rules:
    - must be a non-empty string
    - must be a plain filename (no directory components)
    - must end with ".json" unless auto-suffix is enabled
    - optional "seq_" prefix enforcement for save endpoint compatibility
    """

    if not isinstance(raw_name, str) or not raw_name.strip():
        raise ValueError("file must be a non-empty string")

    candidate = raw_name.strip()
    parsed = Path(candidate)
    if parsed.name != candidate:
        raise ValueError("file must be a plain filename without path separators")

    normalized = parsed.name
    if allow_auto_json_suffix and not normalized.lower().endswith(".json"):
        normalized = f"{normalized}.json"

    if not normalized.lower().endswith(".json"):
        raise ValueError("file must end with .json")

    if enforce_seq_prefix and "seq" not in normalized.lower():
        normalized = f"seq_{normalized}"

    return normalized


def _require_dict(value: Any, field: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError(f"{field} must be an object")
    return value


def _require_number(value: Any, field: str) -> float:
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        raise ValueError(f"{field} must be a number")
    result = float(value)
    if not math.isfinite(result):
        raise ValueError(f"{field} must be a finite number")
    return result


def _get_number(
    obj: dict[str, Any],
    key: str,
    field: str,
    default: float,
) -> float:
    value = obj.get(key, default)
    return _require_number(value, field)


def _ensure_range(value: float, field: str, lower: float, upper: float) -> float:
    if value < lower or value > upper:
        raise ValueError(f"{field} must be in [{lower}, {upper}]")
    return value


def validate_and_normalize_sequence_data(data: Any) -> list[dict[str, Any]]:
    """Validate sequence payload and return a normalized timeline.

    Normalized point shape:
    {
      "time": float,
      "car": {"speed": float, "direction": str, "steering": float},
      "gimbal": {"yaw": float, "pitch": float, "roll": float},
      "height": float,
    }
    """

    root = _require_dict(data, "sequence")
    timeline_raw = root.get("timeline")
    if not isinstance(timeline_raw, list):
        raise ValueError("timeline must be an array")
    if not timeline_raw:
        raise ValueError("timeline must not be empty")

    normalized: list[dict[str, Any]] = []
    prev_time: float | None = None

    for idx, point_raw in enumerate(timeline_raw):
        point = _require_dict(point_raw, f"timeline[{idx}]")
        time_value = _require_number(point.get("time"), f"timeline[{idx}].time")
        if time_value < 0:
            raise ValueError(f"timeline[{idx}].time must be >= 0")
        if idx == 0 and time_value != 0:
            raise ValueError("timeline[0].time must be 0")
        if prev_time is not None and time_value < prev_time:
            raise ValueError("timeline.time must be monotonic non-decreasing")
        prev_time = time_value

        car = _require_dict(point.get("car"), f"timeline[{idx}].car")
        speed = _ensure_range(
            _get_number(car, "speed", f"timeline[{idx}].car.speed", 0.0),
            f"timeline[{idx}].car.speed",
            CHASSIS_SPEED_MIN,
            CHASSIS_SPEED_MAX,
        )
        direction = car.get("direction", "forward")
        if direction not in {"forward", "backward", "stop"}:
            raise ValueError(
                f"timeline[{idx}].car.direction must be one of: forward, backward, stop"
            )
        steering = _ensure_range(
            _get_number(car, "steering", f"timeline[{idx}].car.steering", 0.0),
            f"timeline[{idx}].car.steering",
            CHASSIS_STEERING_MIN,
            CHASSIS_STEERING_MAX,
        )

        gimbal = _require_dict(point.get("gimbal"), f"timeline[{idx}].gimbal")
        yaw = _ensure_range(
            _get_number(gimbal, "yaw", f"timeline[{idx}].gimbal.yaw", 0.0),
            f"timeline[{idx}].gimbal.yaw",
            GIMBAL_ANGLE_MIN,
            GIMBAL_ANGLE_MAX,
        )
        pitch = _ensure_range(
            _get_number(gimbal, "pitch", f"timeline[{idx}].gimbal.pitch", 0.0),
            f"timeline[{idx}].gimbal.pitch",
            GIMBAL_ANGLE_MIN,
            GIMBAL_ANGLE_MAX,
        )
        roll = _ensure_range(
            _get_number(gimbal, "roll", f"timeline[{idx}].gimbal.roll", 0.0),
            f"timeline[{idx}].gimbal.roll",
            GIMBAL_ANGLE_MIN,
            GIMBAL_ANGLE_MAX,
        )

        lift_raw = point.get("lift")
        if lift_raw is not None:
            lift = _require_dict(lift_raw, f"timeline[{idx}].lift")
            height = _require_number(lift.get("height"), f"timeline[{idx}].lift.height")
        else:
            # Backward-compatible fallback used by existing sequence files.
            height = _get_number(gimbal, "height", f"timeline[{idx}].gimbal.height", 0.0)
        height = _ensure_range(
            height,
            f"timeline[{idx}].height",
            LIFT_HEIGHT_MIN,
            LIFT_HEIGHT_MAX,
        )

        normalized.append(
            {
                "time": time_value,
                "car": {
                    "speed": speed,
                    "direction": direction,
                    "steering": steering,
                },
                "gimbal": {
                    "yaw": yaw,
                    "pitch": pitch,
                    "roll": roll,
                },
                "height": height,
            }
        )

    return normalized
