from __future__ import annotations
from typing import Any
"""Regression tests for safe stop and close semantics."""

import math
from types import SimpleNamespace
from types import MethodType
from unittest.mock import patch

from orchestrator import Orchestrator
from damiao.controller import MotorController
from lift.controller import LiftController


def test_orchestrator_stop_stops_all_motion_subsystems() -> None:
    calls = []

    orch = Orchestrator()

    class _NoopLog:
        """Silent logger stub (orchestrator no longer tolerates log=None)."""

        def info(self, _msg: str) -> None:
            pass

        def warning(self, _msg: str) -> None:
            pass

        def error(self, _msg: str) -> None:
            pass

        def debug(self, _msg: str) -> None:
            pass

    orch.log = _NoopLog()  # type: ignore[assignment]

    with (
        patch("orchestrator.core.chassis.stop", side_effect=lambda: calls.append("chassis")),
        patch("orchestrator.core.motors.stop", side_effect=lambda: calls.append("motors")),
        patch("orchestrator.core.lift.stop", side_effect=lambda: calls.append("lift")),
    ):
        orch.stop()

    assert calls == ["chassis", "motors", "lift"]


def test_damiao_close_disables_before_stopping_recv_thread() -> None:
    calls = []

    ctrl = object.__new__(MotorController)
    ctrl.simulation = False
    ctrl.bus = type("BusStub", (), {"shutdown": lambda self: calls.append("shutdown")})()
    ctrl._recv_thread = type(
        "ThreadStub", (), {"join": lambda self, timeout=1.0: calls.append("join")}
    )()
    ctrl._running = type("EventStub", (), {"clear": lambda self: calls.append("clear")})()
    ctrl.log = type("LogStub", (), {"info": lambda self, msg: calls.append("log")})()
    ctrl.stop = MethodType(lambda self: calls.append("stop"), ctrl)
    ctrl._disable_all = MethodType(lambda self: calls.append("disable"), ctrl)
    ctrl._ensure_safe_pitch_before_close = MethodType(lambda self: calls.append("safe_pitch"), ctrl)

    ctrl.close()

    assert calls == ["safe_pitch", "stop", "disable", "clear", "join", "shutdown", "log"]


def test_lift_close_stops_before_disable_and_shutdown() -> None:
    calls = []

    ctrl = object.__new__(LiftController)
    ctrl.simulation = False
    ctrl.bus = type("BusStub", (), {"shutdown": lambda self: calls.append("shutdown")})()
    ctrl._recv_thread = type(
        "ThreadStub", (), {"join": lambda self, timeout=1.0: calls.append("join")}
    )()
    ctrl._running = type("EventStub", (), {"clear": lambda self: calls.append("clear")})()
    ctrl.log = type("LogStub", (), {"info": lambda self, msg: calls.append("log")})()
    ctrl.stop = MethodType(lambda self: calls.append("stop"), ctrl)
    ctrl.disable = MethodType(lambda self: calls.append("disable"), ctrl)

    with patch("lift.controller.time.sleep", side_effect=lambda _: calls.append("sleep")):
        ctrl.close(disable_on_close=True)

    assert calls == ["stop", "disable", "sleep", "clear", "join", "shutdown", "log"]


def test_damiao_recover_bus_stops_and_disables_before_bus_shutdown() -> None:
    calls = []

    ctrl = object.__new__(MotorController)
    ctrl.simulation = False
    ctrl.channel = "can3"
    ctrl.bitrate = 250000
    ctrl.auto_sim_fallback = True
    ctrl._lock = __import__("threading").RLock()
    ctrl._enabled = True
    ctrl.bus = type("BusStub", (), {"shutdown": lambda self: calls.append("shutdown")})()
    ctrl._recv_thread = type(
        "ThreadStub", (), {"join": lambda self, timeout=1.0: calls.append("join")}
    )()
    ctrl._running = type("EventStub", (), {"clear": lambda self: calls.append("clear")})()
    ctrl.log = type(
        "LogStub",
        (),
        {
            "warning": lambda self, msg: calls.append("warning"),
            "info": lambda self, msg: calls.append("info"),
            "error": lambda self, msg: calls.append("error"),
        },
    )()
    ctrl.stop = MethodType(lambda self: calls.append("stop") or True, ctrl)
    ctrl._disable_all = MethodType(lambda self: calls.append("disable") or True, ctrl)
    ctrl._enable_all = MethodType(lambda self: calls.append("enable") or True, ctrl)
    ctrl._start_runtime_thread = MethodType(lambda self: calls.append("start_thread"), ctrl)

    with patch(
        "damiao.controller.init_can_with_fallback",
        side_effect=lambda *args, **kwargs: (calls.append("init_bus") or object(), False),
    ):
        result = ctrl.recover_bus()

    assert calls == [
        "warning",
        "stop",
        "disable",
        "clear",
        "join",
        "shutdown",
        "init_bus",
        "start_thread",
        "enable",
        "info",
    ]
    assert result["success"] is True
    assert result["level"] == "bus"
    assert result["enabled"] is True


def test_lift_recover_bus_stops_without_disabling_before_bus_shutdown() -> None:
    calls = []

    ctrl = object.__new__(LiftController)
    ctrl.simulation = False
    ctrl.channel = "can1"
    ctrl.bitrate = 250000
    ctrl.auto_sim_fallback = True
    ctrl._lock = __import__("threading").RLock()
    ctrl._enabled = True
    ctrl._position = 120000
    ctrl.bus = type("BusStub", (), {"shutdown": lambda self: calls.append("shutdown")})()
    ctrl._recv_thread = type(
        "ThreadStub", (), {"join": lambda self, timeout=1.0: calls.append("join")}
    )()
    ctrl._running = type("EventStub", (), {"clear": lambda self: calls.append("clear")})()
    ctrl.log = type(
        "LogStub",
        (),
        {
            "warning": lambda self, msg: calls.append("warning"),
            "info": lambda self, msg: calls.append("info"),
            "error": lambda self, msg: calls.append("error"),
        },
    )()
    ctrl.stop = MethodType(lambda self: calls.append("stop") or True, ctrl)
    ctrl._start_runtime_thread = MethodType(lambda self: calls.append("start_thread"), ctrl)

    def init_driver(self) -> None:
        calls.append("init_driver")
        self._enabled = True

    ctrl._init_driver = MethodType(init_driver, ctrl)
    ctrl.query = MethodType(lambda self: calls.append("query") or self._position, ctrl)

    with patch(
        "lift.controller.init_can_with_fallback",
        side_effect=lambda *args, **kwargs: (calls.append("init_bus") or object(), False),
    ):
        result = ctrl.recover_bus()

    assert calls == [
        "warning",
        "stop",
        "clear",
        "join",
        "shutdown",
        "init_bus",
        "start_thread",
        "init_driver",
        "query",
        "info",
    ]
    assert "disable" not in calls
    assert result["success"] is True
    assert result["level"] == "bus"
    assert result["position_mm"] == 12.0


def test_damiao_close_runs_safe_pitch_guard_in_simulation_mode() -> None:
    calls = []

    ctrl = object.__new__(MotorController)
    ctrl.simulation = True
    ctrl.bus = None
    ctrl._sim_thread = type(
        "ThreadStub", (), {"join": lambda self, timeout=1.0: calls.append("join")}
    )()
    ctrl._running = type("EventStub", (), {"clear": lambda self: calls.append("clear")})()
    ctrl.log = type("LogStub", (), {"info": lambda self, msg: calls.append("log")})()
    ctrl._ensure_safe_pitch_before_close = MethodType(lambda self: calls.append("safe_pitch"), ctrl)

    ctrl.close()

    assert calls == ["safe_pitch", "clear", "join", "log"]


def test_damiao_safe_pitch_guard_warns_and_sends_pitch_down_commands() -> None:
    warnings = []
    errors = []
    sent = []
    sleep_calls = []

    ctrl = object.__new__(MotorController)
    ctrl._lock = __import__("threading").RLock()
    ctrl.log = type(
        "LogStub",
        (),
        {
            "warning": lambda self, msg: warnings.append(msg),
            "error": lambda self, msg: errors.append(msg),
        },
    )()

    pitch_motor = SimpleNamespace(pos=math.radians(0.0), can_id=0x002, master_id=0x702)
    ctrl.motors = {0x002: pitch_motor}
    ctrl.is_enabled = MethodType(lambda self: True, ctrl)
    ctrl.enable = MethodType(lambda self: True, ctrl)

    def fake_set_pos_vel(self, motor_id: Any, position: int, velocity: float) -> Any:
        sent.append((motor_id, position, velocity))
        pitch_motor.pos = math.radians(-15.0)
        return True

    ctrl.set_pos_vel = MethodType(fake_set_pos_vel, ctrl)

    with patch("damiao.controller.time.sleep", side_effect=lambda value: sleep_calls.append(value)):
        result = ctrl._ensure_safe_pitch_before_close()

    assert result is True
    assert len(warnings) == 1
    assert not errors
    assert len(sent) == 3
    assert sent[0][0] == 0x002
    assert math.isclose(sent[0][1], math.radians(-30.0), rel_tol=1e-6)
    assert sleep_calls == [0.1, 0.1, 0.1]


def test_damiao_safe_pitch_guard_logs_error_after_timeout_and_returns_false() -> None:
    warnings = []
    errors = []
    sent = []

    ctrl = object.__new__(MotorController)
    ctrl._lock = __import__("threading").RLock()
    ctrl.log = type(
        "LogStub",
        (),
        {
            "warning": lambda self, msg: warnings.append(msg),
            "error": lambda self, msg: errors.append(msg),
        },
    )()

    pitch_motor = SimpleNamespace(pos=math.radians(0.0), can_id=0x002, master_id=0x702)
    ctrl.motors = {0x002: pitch_motor}
    ctrl.is_enabled = MethodType(lambda self: True, ctrl)
    ctrl.enable = MethodType(lambda self: True, ctrl)
    ctrl.set_pos_vel = MethodType(
        lambda self, motor_id, position, velocity: sent.append((motor_id, position, velocity)) or True,
        ctrl,
    )

    times = iter([0.0, 0.3, 0.6, 5.1])
    with (
        patch("damiao.controller.time.sleep", side_effect=lambda _: None),
        patch("damiao.controller.time.time", side_effect=lambda: next(times)),
    ):
        result = ctrl._ensure_safe_pitch_before_close()

    assert result is False
    assert len(warnings) == 1
    assert len(errors) == 1
    assert len(sent) == 3


def test_damiao_safe_pitch_guard_reenables_before_moving_when_disabled() -> None:
    warnings = []
    errors = []
    sent = []
    enable_calls = []

    ctrl = object.__new__(MotorController)
    ctrl._lock = __import__("threading").RLock()
    ctrl.log = type(
        "LogStub",
        (),
        {
            "warning": lambda self, msg: warnings.append(msg),
            "error": lambda self, msg: errors.append(msg),
        },
    )()

    pitch_motor = SimpleNamespace(pos=math.radians(0.0), can_id=0x002, master_id=0x702)
    ctrl.motors = {0x002: pitch_motor}

    enabled_state = {"value": False}
    ctrl.is_enabled = MethodType(lambda self: enabled_state["value"], ctrl)

    def fake_enable(self) -> Any:
        enable_calls.append("enable")
        enabled_state["value"] = True
        return True

    def fake_set_pos_vel(self, motor_id: Any, position: int, velocity: float) -> Any:
        sent.append((motor_id, position, velocity))
        pitch_motor.pos = math.radians(-20.0)
        return True

    ctrl.enable = MethodType(fake_enable, ctrl)
    ctrl.set_pos_vel = MethodType(fake_set_pos_vel, ctrl)

    with patch("damiao.controller.time.sleep", side_effect=lambda _: None):
        result = ctrl._ensure_safe_pitch_before_close()

    assert result is True
    assert enable_calls == ["enable"]
    assert len(warnings) == 2
    assert not errors
    assert len(sent) == 3


def test_damiao_set_pos_vel_is_rejected_when_disabled() -> None:
    warnings = []

    ctrl = object.__new__(MotorController)
    ctrl._lock = __import__("threading").RLock()
    ctrl._enabled = False
    ctrl.log = type("LogStub", (), {"warning": lambda self, msg: warnings.append(msg)})()
    ctrl.motors = {
        0x001: SimpleNamespace(limit=[12.5, 25.0, 200], can_id=0x001, pos=0.0, _cmd_time=0.0, _cmd_pos=0.0, _cmd_vel=0.0)
    }

    result = ctrl.set_pos_vel(0x001, 0.5, 0.1)

    assert result is False
    assert len(warnings) == 1


def test_damiao_stop_returns_false_when_disabled() -> None:
    warnings = []

    ctrl = object.__new__(MotorController)
    ctrl._lock = __import__("threading").RLock()
    ctrl._enabled = False
    ctrl.log = type("LogStub", (), {"warning": lambda self, msg: warnings.append(msg)})()
    ctrl.motors = {}

    result = ctrl.stop()

    assert result is False
    assert len(warnings) == 1