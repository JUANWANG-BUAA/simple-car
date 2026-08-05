"""System state snapshot service extracted from HardwareManager."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any
import time

from chassis import Gear
from lift import pulse_to_mm

# Gear 枚举/整型原始值 -> 字母标签（前端契约为 'P'|'R'|'N'|'D'，
# 直接把 IntEnum 序列化会得到 1-4 的裸数字）
_GEAR_LABELS: dict[int, str] = {
    int(Gear.P): "P",
    int(Gear.R): "R",
    int(Gear.N): "N",
    int(Gear.D): "D",
}


def _gear_label(raw: Any) -> str:
    if isinstance(raw, str):
        return raw if raw in {"P", "R", "N", "D"} else "?"
    try:
        return _GEAR_LABELS.get(int(raw), "?")
    except (TypeError, ValueError):
        return "?"


async def build_state_payload(hw: Any) -> dict[str, Any]:
    """Build the state payload shared by /api/state and the WS get_state command."""
    state = await hw.get_state()
    payload = state.to_dict()
    payload["hardware_mode"] = hw.get_hardware_runtime()
    return payload


@dataclass
class GimbalState:
    yaw: float = 0.0
    pitch: float = 0.0
    roll: float = 0.0
    enabled: bool = False

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class LiftState:
    position_mm: float = 0.0
    target_mm: float = 0.0
    enabled: bool = False

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class ChassisState:
    speed: float = 0.0
    steering: float = 0.0
    gear: str = "P"
    battery_voltage: float = 0.0
    battery_soc: float = 0.0
    odom_x: float = 0.0
    odom_y: float = 0.0
    odom_theta: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class SystemState:
    gimbal: GimbalState
    lift: LiftState
    chassis: ChassisState
    timestamp: float
    sequence_running: bool = False
    selected_sequence_file: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "gimbal": self.gimbal.to_dict(),
            "lift": self.lift.to_dict(),
            "chassis": self.chassis.to_dict(),
            "timestamp": self.timestamp,
            "sequence_running": self.sequence_running,
            "selected_sequence_file": self.selected_sequence_file,
        }


class SystemStateService:
    """Build a normalized system snapshot from subsystem singletons."""

    def build_state(
        self,
        motors: Any,
        lift: Any,
        chassis: Any,
        *,
        sequence_running: bool = False,
        selected_sequence_file: str | None = None,
    ) -> SystemState:
        gimbal_pos = motors.get_all_pos()
        gimbal = GimbalState(
            yaw=gimbal_pos.get("yaw", 0.0) or 0.0,
            pitch=gimbal_pos.get("pitch", 0.0) or 0.0,
            roll=gimbal_pos.get("roll", 0.0) or 0.0,
            enabled=motors.is_enabled(),
        )

        lift_state = LiftState(
            position_mm=pulse_to_mm(lift.get_position()),
            target_mm=pulse_to_mm(lift.get_target()),
            enabled=lift.is_enabled(),
        )

        battery = chassis.get_battery() or {}
        odom = chassis.get_odometry() or {}
        chassis_raw = chassis.get_state() or {}
        chassis_state = ChassisState(
            speed=chassis_raw.get("speed", 0.0) or 0.0,
            steering=chassis_raw.get("steering", 0.0) or 0.0,
            gear=_gear_label(chassis_raw.get("gear", "P")),
            battery_voltage=battery.get("voltage", 0.0) or 0.0,
            battery_soc=battery.get("soc", 0.0) or 0.0,
            odom_x=odom.get("x", 0.0) or 0.0,
            odom_y=odom.get("y", 0.0) or 0.0,
            odom_theta=odom.get("theta", 0.0) or 0.0,
        )

        return SystemState(
            gimbal=gimbal,
            lift=lift_state,
            chassis=chassis_state,
            timestamp=time.time(),
            sequence_running=sequence_running,
            selected_sequence_file=selected_sequence_file,
        )
