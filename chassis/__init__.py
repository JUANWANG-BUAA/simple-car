"""Chassis control module with global singleton."""

from __future__ import annotations

import threading
from typing import Any, ClassVar
from base import HardwareSingleton
from .enums import Gear
from .config import CanId, ControlParams, Defaults, Watchdog, CAN_CHANNEL, BITRATE
from .controller import (
    ChassisController,
    BatteryDict,
    WheelDict,
    OdomDict,
    ControlStateDict,
)

__all__ = [
    "Gear",
    "CanId",
    "ControlParams",
    "Defaults",
    "Watchdog",
    "CAN_CHANNEL",
    "BITRATE",
    "ChassisController",
    "chassis",
    "set_chassis_logger",
    "configure_chassis_runtime",
]


class _ChassisSingleton(HardwareSingleton):
    """Thread-safe chassis control singleton wrapper."""

    _instance: ClassVar[ChassisController | None] = None
    _lock: ClassVar[threading.Lock] = threading.Lock()
    _logger: ClassVar[Any | None] = None
    _force_simulation: ClassVar[bool | None] = None
    _auto_sim_fallback: ClassVar[bool] = True

    @classmethod
    def _create_controller(cls, simulation: bool) -> ChassisController:
        return ChassisController(
            simulation=simulation,
            auto_sim_fallback=cls._auto_sim_fallback,
            logger=cls._logger,
        )

    @classmethod
    def move(
        cls,
        gear: Gear,
        speed: float,
        steering_angle: float = 0.0,
        brake: int = 0,
        manual: bool = False,
    ) -> bool:
        return cls._get_instance().move(gear, speed, steering_angle, brake, manual=manual)

    @classmethod
    def forward(
        cls, speed: float = Defaults.SPEED, duration: float | None = None
    ) -> bool:
        """Drive forward; returns True if all command frames were sent."""
        return cls._get_instance().forward(speed, duration)

    @classmethod
    def backward(
        cls, speed: float = Defaults.SPEED, duration: float | None = None
    ) -> bool:
        """Drive backward; returns True if all command frames were sent."""
        return cls._get_instance().backward(speed, duration)

    @classmethod
    def stop(cls, duration: float | None = None) -> bool:
        """Stop the vehicle; returns True if the stop frame(s) were sent."""
        return cls._get_instance().stop(duration)

    @classmethod
    def heartbeat(cls) -> bool:
        """Refresh the manual-motion dead-man lease (see controller)."""
        return cls._get_instance().heartbeat()

    @classmethod
    def get_battery(cls) -> BatteryDict:
        return cls._get_instance().get_battery()

    @classmethod
    def get_wheels(cls) -> WheelDict:
        return cls._get_instance().get_wheels()

    @classmethod
    def get_state(cls) -> ControlStateDict:
        return cls._get_instance().get_state()

    @classmethod
    def get_odometry(cls) -> OdomDict:
        return cls._get_instance().get_odometry()

    @classmethod
    def reset_odometry(cls) -> None:
        cls._get_instance().reset_odometry()


chassis = _ChassisSingleton


def set_chassis_logger(logger: Any) -> None:
    _ChassisSingleton.set_logger(logger)


def configure_chassis_runtime(
    *, force_simulation: bool | None, auto_sim_fallback: bool
) -> None:
    _ChassisSingleton.configure_runtime(
        force_simulation=force_simulation,
        auto_sim_fallback=auto_sim_fallback,
    )
