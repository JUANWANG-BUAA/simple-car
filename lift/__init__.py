"""Lift control module with global singleton.

Usage:
    from lift import lift, mm_to_pulse, m_to_pulse

    lift.up(distance=mm_to_pulse(10))
    lift.move_to(position=m_to_pulse(0.1))

    pos = lift.query()
    pos = lift.get_position()

    with LiftController(mode=ControlMode.ABSOLUTE) as ctrl:
        ctrl.move_to(10000)
"""
from __future__ import annotations
import threading
from typing import Any, ClassVar
from base import HardwareSingleton
from .enums import ControlMode
from .config import CanId, SDOCommands, ControlParams, Units, CAN_CHANNEL, BITRATE
from .controller import LiftController

__all__ = ['ControlMode', 'CanId', 'SDOCommands', 'ControlParams', 'Units',
           'CAN_CHANNEL', 'BITRATE', 'LiftController', 'lift',
           'mm_to_pulse', 'pulse_to_mm', 'm_to_pulse', 'pulse_to_m',
           'set_lift_logger', 'configure_lift_runtime']


def mm_to_pulse(mm: float) -> int:
    return int(mm * Units.PULSES_PER_MM)


def pulse_to_mm(pulse: int) -> float:
    return pulse * Units.MM_PER_PULSE


def m_to_pulse(m: float) -> int:
    return int(m * Units.PULSES_PER_M)


def pulse_to_m(pulse: int) -> float:
    return pulse / Units.PULSES_PER_M


class _LiftSingleton(HardwareSingleton):
    """Thread-safe lift singleton wrapper."""
    _instance: ClassVar[LiftController | None] = None
    _lock: ClassVar[threading.Lock] = threading.Lock()
    _logger: ClassVar[Any | None] = None
    _mode: ClassVar[ControlMode] = ControlMode.ABSOLUTE
    _default_speed: ClassVar[int] = ControlParams.SPEED_DEFAULT
    _force_simulation: ClassVar[bool | None] = None
    _auto_sim_fallback: ClassVar[bool] = True

    @classmethod
    def _create_controller(cls, simulation: bool) -> LiftController:
        return LiftController(
            mode=cls._mode,
            default_speed=cls._default_speed,
            simulation=simulation,
            auto_sim_fallback=cls._auto_sim_fallback,
            logger=cls._logger,
        )

    @classmethod
    def set_mode(cls, mode: ControlMode) -> None:
        with cls._lock:
            if cls._instance is not None:
                raise RuntimeError("Cannot change mode after initialization")
            cls._mode = mode

    @classmethod
    def up(cls, distance: int = 100000, speed: int | None = None) -> bool:
        """Move up by ``distance`` pulses; True if all frames were sent."""
        return cls._get_instance().up(distance, speed)

    @classmethod
    def down(cls, distance: int = 100000, speed: int | None = None) -> bool:
        """Move down by ``distance`` pulses; True if all frames were sent."""
        return cls._get_instance().down(distance, speed)

    @classmethod
    def move_to(cls, position: int, speed: int | None = None) -> bool:
        """Move to absolute ``position`` pulses; True if all frames were sent."""
        return cls._get_instance().move_to(position, speed)

    @classmethod
    def query(cls) -> int | None:
        return cls._get_instance().query()

    @classmethod
    def get_position(cls) -> int:
        return cls._get_instance().get_position()

    @classmethod
    def get_target(cls) -> int:
        return cls._get_instance().get_target()

    @classmethod
    def stop(cls) -> bool:
        """Stop and hold current position; True if the hold frame was sent."""
        return cls._get_instance().stop()

    @classmethod
    def enable(cls) -> bool:
        """Reinitialize the driver; True if all init frames were sent."""
        return cls._get_instance().enable()

    @classmethod
    def is_enabled(cls) -> bool:
        return cls._get_instance().is_enabled()

    @classmethod
    def disable(cls) -> bool:
        """Disable driver (cuts current). Warning: platform may slide down!

        Returns True if the disable frame was sent successfully.
        """
        return cls._get_instance().disable()

    @classmethod
    def recover_driver(cls) -> dict[str, Any]:
        return cls._get_instance().recover_driver()

    @classmethod
    def recover_bus(cls) -> dict[str, Any]:
        return cls._get_instance().recover_bus()

    @classmethod
    def home(cls) -> bool:
        """Return to position 0; True when homing command(s) were sent."""
        return cls._get_instance().home()

    @classmethod
    def close(cls, disable_on_close: bool = True) -> None:
        """Close the singleton instance.

        ``disable_on_close=True``（默认）在关闭时卸流断电：保护电机避免长时间
        堵转过热，代价是失去保持力、平台可能下滑——这是调用方选择的已知权衡；
        若平台带载且断电下滑不可接受，传 False 仅停止运动并保持驱动器使能。
        """
        with cls._lock:
            if cls._instance:
                try:
                    cls._instance.close(disable_on_close=disable_on_close)
                finally:
                    # 与 base.HardwareSingleton.close 语义一致：close 抛异常也必须
                    # 清空引用，避免后续 _get_instance() 拿到半关闭的控制器
                    cls._instance = None


lift = _LiftSingleton


def set_lift_logger(logger: Any) -> None:
    _LiftSingleton.set_logger(logger)


def configure_lift_runtime(*, force_simulation: bool | None, auto_sim_fallback: bool) -> None:
    _LiftSingleton.configure_runtime(
        force_simulation=force_simulation,
        auto_sim_fallback=auto_sim_fallback,
    )
