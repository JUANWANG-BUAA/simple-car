"""Damiao motor control module with global singleton.

Usage:
    from damiao import motors

    motors.set_pos('yaw', 15)
    motors.set_multi({'yaw': 15, 'pitch': -10, 'roll': 5})
    motors.home()
"""
from __future__ import annotations
import logging
import math
import threading
from typing import Any, ClassVar
from base import HardwareSingleton
from .enums import DM_Motor_Type, Control_Mode
from .config import CanId, Commands, LIMIT_PARAMS, CAN_CHANNEL, BITRATE, DmActData, GimbalLimits
from .controller import MotorController

__all__ = ['DM_Motor_Type', 'Control_Mode', 'CanId', 'Commands',
           'LIMIT_PARAMS', 'CAN_CHANNEL', 'BITRATE', 'DmActData',
           'MotorController', 'motors', 'set_damiao_logger', 'configure_damiao_runtime']

# 模块级 logger：错误路径不为打日志而实例化整个控制器
_logger = logging.getLogger(__name__)


class _MotorsSingleton(HardwareSingleton):
    """Thread-safe motor singleton wrapper."""
    _instance: ClassVar[MotorController | None] = None
    _lock: ClassVar[threading.Lock] = threading.Lock()
    _axis_map: ClassVar[dict[str, int]] = {'yaw': 0x001, 'pitch': 0x002, 'roll': 0x003}
    # 缺省角速度（弧度/秒）：对外 velocity 入参单位为度/秒，缺省 0.5°/s 换算为弧度制，
    # 与显式入参保持同一单位语义，避免度/弧度混用
    _vel_default: ClassVar[float] = math.radians(0.5)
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
            # 不调用 _get_instance()：避免仅为打错误日志触发整套 CAN 初始化
            _logger.error('Unknown axis: %s', axis)
        return can_id

    @classmethod
    def set_pos(cls, axis: str, degrees: float, velocity: float | None = None) -> bool:
        """Move one axis to ``degrees``.

        Args:
            axis: ``'yaw'`` / ``'pitch'`` / ``'roll'``.
            degrees: Target angle in degrees (clamped to gimbal limits).
            velocity: Angular velocity in **degrees/second**; ``None`` uses the
                default (~0.5 deg/s). Converted to rad/s internally.

        Returns:
            ``True`` if the command frame was sent successfully.
        """
        can_id = cls._get_motor_id(axis)
        if not can_id:
            return False

        if axis == 'yaw':
            degrees = max(GimbalLimits.YAW_MIN_DEG, min(GimbalLimits.YAW_MAX_DEG, degrees))
        elif axis == 'pitch':
            degrees = max(GimbalLimits.PITCH_MIN_DEG, min(GimbalLimits.PITCH_MAX_DEG, degrees))
        elif axis == 'roll':
            degrees = max(GimbalLimits.ROLL_MIN_DEG, min(GimbalLimits.ROLL_MAX_DEG, degrees))

        pos_rad = math.radians(degrees)
        # velocity 入参为度/秒；显式传 0 也是合法值（不能用 falsy 判断）
        vel_rad = math.radians(velocity) if velocity is not None else cls._vel_default

        return cls._get_instance().set_pos_vel(can_id, pos_rad, vel_rad)

    @classmethod
    def set_multi(cls, positions: dict[str, float], velocity: float | None = None) -> bool:
        """Move multiple axes; True only if every axis command was sent."""
        ok = True
        for axis, deg in positions.items():
            ok = cls.set_pos(axis, deg, velocity) and ok
        return ok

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
    def home(cls, axes: list[str] | None = None) -> bool:
        """Move axes back to 0 deg; True only if every command was sent."""
        axes = axes or ['yaw', 'pitch', 'roll']
        ok = True
        for axis in axes:
            ok = cls.set_pos(axis, degrees=0, velocity=20) and ok
        return ok

    @classmethod
    def stop(cls) -> bool:
        """Hold current positions; True if the hold-stop frames were sent."""
        return cls._get_instance().stop()

    @classmethod
    def enable(cls) -> bool:
        """Enable all motors; True if all enable frames were sent."""
        return cls._get_instance().enable()

    @classmethod
    def disable(cls) -> bool:
        """Disable all motors; True if all disable frames were sent."""
        return cls._get_instance().disable()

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
