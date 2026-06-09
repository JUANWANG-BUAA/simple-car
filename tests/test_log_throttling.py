from __future__ import annotations
"""Regression tests for repeated control-log throttling."""
from typing import Any

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from base import RepeatedLogLimiter  # noqa: E402
from chassis.controller import ChassisController  # noqa: E402
from chassis.enums import Gear  # noqa: E402
from damiao.config import DmActData  # noqa: E402
from damiao.controller import MotorController  # noqa: E402
from damiao.enums import Control_Mode, DM_Motor_Type  # noqa: E402
from lift.controller import LiftController  # noqa: E402


class MemoryLogger:
    def __init__(self) -> None:
        self.info_messages = []

    def info(self, msg: str) -> None:
        self.info_messages.append(msg)

    def warning(self, _msg: str) -> None:
        pass

    def error(self, _msg: str) -> None:
        pass

    def state(self, **_kwargs: Any) -> None:
        pass

    def sensor(self, **_kwargs: Any) -> None:
        pass

    def can_tx(self, *_args: Any, **_kwargs: Any) -> None:
        pass

    def can_rx(self, *_args: Any, **_kwargs: Any) -> None:
        pass


def test_repeated_log_limiter_reports_suppressed_count() -> None:
    limiter = RepeatedLogLimiter(interval=0.05)

    assert limiter.check("move", ("D", 0.1)) == (True, 0)
    assert limiter.check("move", ("D", 0.1)) == (False, 0)

    time.sleep(0.06)
    assert limiter.check("move", ("D", 0.1)) == (True, 1)


def test_chassis_control_log_is_throttled_for_duplicate_commands() -> None:
    logger = MemoryLogger()
    ctrl = ChassisController(simulation=True, logger=logger)
    try:
        logger.info_messages.clear()
        ctrl._control_log_limiter.interval = 0.05

        ctrl.send_control(Gear.D, 0.1, 0.0, 0)
        ctrl.send_control(Gear.D, 0.1, 0.0, 0)
        assert [m for m in logger.info_messages if m.startswith("Control:")] == [
            "Control: gear=D speed=0.10m/s steer=0.0deg brake=0"
        ]

        time.sleep(0.06)
        ctrl.send_control(Gear.D, 0.1, 0.0, 0)
        assert any("suppressed 1 repeats" in msg for msg in logger.info_messages)
    finally:
        ctrl.close()


def test_lift_move_to_log_is_throttled_for_duplicate_commands() -> None:
    logger = MemoryLogger()
    ctrl = LiftController(simulation=True, logger=logger)
    try:
        logger.info_messages.clear()
        ctrl._command_log_limiter.interval = 0.05

        ctrl.move_to(1000000, speed=1000)
        ctrl.move_to(1000000, speed=1000)
        assert [m for m in logger.info_messages if m.startswith("Move to:")] == [
            "Move to: 100.0mm (speed: 1000)"
        ]

        time.sleep(0.06)
        ctrl.move_to(1000000, speed=1000)
        assert any("suppressed 1 repeats" in msg for msg in logger.info_messages)
    finally:
        ctrl.close()


def test_damiao_move_log_is_throttled_for_duplicate_commands() -> None:
    logger = MemoryLogger()
    configs = [
        DmActData(DM_Motor_Type.DM10010L, Control_Mode.POS_VEL_MODE, 0x001, 0x701),
    ]
    ctrl = MotorController(configs, simulation=True, logger=logger)
    try:
        logger.info_messages.clear()
        ctrl._command_log_limiter.interval = 0.05
        ctrl._ensure_safe_pitch_before_close = lambda: True

        ctrl.set_pos_vel(0x001, 0.1, 0.2)
        ctrl.set_pos_vel(0x001, 0.1, 0.2)
        assert [m for m in logger.info_messages if m.startswith("Motor 0x001:")] == [
            "Motor 0x001: pos=5.7deg vel=11.5deg/s"
        ]

        time.sleep(0.06)
        ctrl.set_pos_vel(0x001, 0.1, 0.2)
        assert any("suppressed 1 repeats" in msg for msg in logger.info_messages)
    finally:
        ctrl.close()