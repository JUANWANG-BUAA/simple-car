"""Damiao motor control module with global singleton.

Usage:
    from damiao import motors

    motors.set_pos('yaw', 15)
    motors.set_multi({'yaw': 15, 'pitch': -10, 'roll': 5})
    motors.home()
"""
from __future__ import annotations
import math
import threading
from typing import Any, ClassVar
from base import HardwareSingleton
from .enums import DM_Motor_Type, Control_Mode
from .config import CanId, Commands, Defaults, LIMIT_PARAMS, CAN_CHANNEL, BITRATE, DmActData, GimbalLimits
from .controller import MotorController

__all__ = ['DM_Motor_Type', 'Control_Mode', 'CanId', 'Commands', 'Defaults',
           'LIMIT_PARAMS', 'CAN_CHANNEL', 'BITRATE', 'DmActData',
           'MotorController', 'motors', 'set_damiao_logger', 'configure_damiao_runtime']


class _MotorsSingleton(HardwareSingleton):
    """Thread-safe motor singleton wrapper."""
    _instance: ClassVar[MotorController | None] = None
    _lock: ClassVar[threading.Lock] = threading.Lock()
    _axis_map: ClassVar[dict[str, int]] = {'yaw': 0x001, 'pitch': 0x002, 'roll': 0x003}
    _vel_default: ClassVar[float] = 0.5
    _logger: ClassVar[Any | None] = None
    _force_simulation: ClassVar[bool | None] = None
    _auto_sim_fallback: ClassVar[bool] = True

    @classmethod
    def _create_controller(cls, simulation: bool) -> MotorController:
        configs = [
            DmActData(DM_Motor_Type.DM10010L, Control_Mode.POS_VEL_MODE, 0x001, 0x701),
            DmActData(DM_Motor_Type.DM10010L, Control_Mode.POS_VEL_MODE, 0x002, 0x702),
            DmActData(DM_Motor_Type.DM10010L, Control_Mode.POS_VEL_MODE, 0x003, 0x703),
        ]
        return MotorController(
            configs,
            simulation=simulation,
            auto_sim_fallback=cls._auto_sim_fallback,
            logger=cls._logger,
        )

    @classmethod
    def _get_motor_id(cls, axis: str) -> int | None:
        can_id = cls._axis_map.get(axis)
        if not can_id:
            cls._get_instance().log.error(f'Unknown axis: {axis}')
        return can_id

    @classmethod
    def set_pos(cls, axis: str, degrees: float, velocity: float | None = None) -> bool:
        can_id = cls._get_motor_id(axis)
        if not can_id:
            return False

        if axis == 'yaw':
            degrees = max(GimbalLimits.YAW_MIN_DEG, min(GimbalLimits.YAW_MAX_DEG, degrees))
        elif axis in ('pitch', 'roll'):
            degrees = max(GimbalLimits.PITCH_MIN_DEG, min(GimbalLimits.PITCH_MAX_DEG, degrees))

        pos_rad = math.radians(degrees)
        vel_rad = math.radians(velocity) if velocity else cls._vel_default

        return cls._get_instance().set_pos_vel(can_id, pos_rad, vel_rad)

    @classmethod
    def set_multi(cls, positions: dict[str, float], velocity: float | None = None) -> None:
        for axis, deg in positions.items():
            cls.set_pos(axis, deg, velocity)

    @classmethod
    def get_pos(cls, axis: str) -> float | None:
        can_id = cls._get_motor_id(axis)
        if not can_id:
            return None
        status = cls._get_instance().get_status(can_id)
        if status:
            return math.degrees(status['position'])
        return None

    @classmethod
    def get_all_pos(cls) -> dict[str, float | None]:
        return {axis: cls.get_pos(axis) for axis in cls._axis_map}

    @classmethod
    def home(cls, axes: list[str] | None = None) -> None:
        axes = axes or ['yaw', 'pitch', 'roll']
        for axis in axes:
            cls.set_pos(axis, degrees=0, velocity=20)

    @classmethod
    def stop(cls) -> None:
        cls._get_instance().stop()

    @classmethod
    def enable(cls) -> None:
        cls._get_instance().enable()

    @classmethod
    def disable(cls) -> None:
        cls._get_instance().disable()

    @classmethod
    def recover_driver(cls) -> dict[str, Any]:
        return cls._get_instance().recover_driver()

    @classmethod
    def recover_bus(cls) -> dict[str, Any]:
        return cls._get_instance().recover_bus()

    @classmethod
    def is_enabled(cls) -> bool:
        return cls._get_instance().is_enabled()


motors = _MotorsSingleton


def set_damiao_logger(logger: Any) -> None:
    _MotorsSingleton.set_logger(logger)


def configure_damiao_runtime(*, force_simulation: bool | None, auto_sim_fallback: bool) -> None:
    _MotorsSingleton.configure_runtime(
        force_simulation=force_simulation,
        auto_sim_fallback=auto_sim_fallback,
    )
