from __future__ import annotations
import asyncio
import threading
import time
from types import SimpleNamespace
import sys
from pathlib import Path
from unittest.mock import Mock, patch
from typing import Any

import pytest
from fastapi import HTTPException

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from chassis.controller import ChassisController
from chassis.enums import Gear
from damiao.controller import Motor, MotorController
from damiao.enums import Control_Mode, DM_Motor_Type
from lift.config import ControlParams
from lift.controller import LiftController
from orchestrator.core import Orchestrator, Point
from web_backend.app.core.auth import (
    ensure_auth_configuration,
    is_auth_required,
    is_token_valid,
)
from web_backend.app.core import cleanup
from web_backend.app.core.hardware import HardwareManager
from web_backend.app.core.hardware_mode import resolve_hardware_mode_policy
from web_backend.app.main import _get_allowed_origins, _resolve_static_asset
from base import HardwareSingleton


class CountingRLock:
    def __init__(self) -> None:
        self._lock = threading.RLock()
        self.enter_count = 0
        self.held_count = 0

    def __enter__(self) -> Any:
        self._lock.acquire()
        self.enter_count += 1
        self.held_count += 1
        return self

    def __exit__(self, exc_type: Any, exc: Exception, tb: Any) -> None:
        self.held_count -= 1
        self._lock.release()


def _build_manager() -> HardwareManager:
    manager = object.__new__(HardwareManager)
    manager._initialized = True
    manager._operation_lock = None
    manager._operation_lock_loop = None
    manager._exec_timeout = 0.05
    manager._emergency_timeout = 0.05
    manager._logger = None
    manager._shutdown_started = False
    manager._shutdown_completed = False
    manager._shutdown_state_lock = threading.Lock()
    manager._running = True
    return manager


@pytest.mark.asyncio
async def test_exec_async_times_out_blocking_call() -> None:
    manager = _build_manager()

    def slow_call() -> None:
        time.sleep(0.2)

    with pytest.raises(TimeoutError):
        await manager._exec_async(slow_call, timeout=0.01, op_name="slow_call")


@pytest.mark.asyncio
async def test_exec_async_keeps_blocking_operations_serialized_after_timeout() -> None:
    manager = _build_manager()
    entered = threading.Event()
    release = threading.Event()
    order = []

    def slow_call() -> None:
        order.append("slow_enter")
        entered.set()
        release.wait(timeout=1.0)
        order.append("slow_exit")

    def fast_call() -> Any:
        order.append("fast_enter")
        return True

    slow_task = asyncio.create_task(
        manager._exec_async(slow_call, timeout=0.01, op_name="slow_call")
    )

    for _ in range(20):
        if entered.is_set():
            break
        await asyncio.sleep(0.01)

    with pytest.raises(TimeoutError):
        await slow_task

    fast_task = asyncio.create_task(
        manager._exec_async(fast_call, timeout=0.2, op_name="fast_call")
    )
    await asyncio.sleep(0.03)
    assert order == ["slow_enter"]

    release.set()
    assert await fast_task is True
    assert order == ["slow_enter", "slow_exit", "fast_enter"]


@pytest.mark.asyncio
async def test_emergency_stop_bypasses_operation_lock() -> None:
    manager = _build_manager()
    stops = []

    manager._chassis = SimpleNamespace(stop=lambda: stops.append("chassis"))
    manager._motors = SimpleNamespace(stop=lambda: stops.append("gimbal"))
    manager._lift = SimpleNamespace(stop=lambda: stops.append("lift"))

    lock = manager._get_operation_lock()
    await lock.acquire()
    try:
        await asyncio.wait_for(manager.emergency_stop(), timeout=0.03)
    finally:
        lock.release()

    assert stops == ["chassis", "gimbal", "lift"]


def test_request_shutdown_is_single_owner() -> None:
    manager = _build_manager()

    assert manager.request_shutdown() is True
    assert manager.request_shutdown() is False


def test_signal_handler_only_requests_shutdown(monkeypatch: pytest.MonkeyPatch) -> None:
    """SIGBREAK handler: sets event + calls callback + os._exit (mocked)."""
    import os as _os

    called = []
    exit_codes = []
    monkeypatch.setattr(cleanup, "_cleanup_func", lambda: called.append("requested"))
    monkeypatch.setattr(_os, "_exit", lambda code: exit_codes.append(code))
    cleanup._shutdown_requested.clear()

    cleanup._sigbreak_handler(cleanup.signal.SIGBREAK, None)

    assert cleanup.shutdown_requested() is True
    assert called == ["requested"]
    assert exit_codes == [0]
    cleanup._shutdown_requested.clear()


def test_resolve_static_asset_rejects_path_traversal(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("web_backend.app.main.static_path", Path(__file__).resolve().parents[1] / "web_backend" / "app" / "static")

    with pytest.raises(HTTPException) as exc_info:
        _resolve_static_asset("../secret.txt")

    assert exc_info.value.status_code == 403


def test_get_allowed_origins_defaults_and_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("SIMPLECAR_ALLOWED_ORIGINS", raising=False)
    defaults = _get_allowed_origins()
    assert "http://localhost:5173" in defaults

    monkeypatch.setenv("SIMPLECAR_ALLOWED_ORIGINS", "http://a.test, http://b.test ")
    assert _get_allowed_origins() == ["http://a.test", "http://b.test"]


def test_lift_query_returns_on_response_event_without_fixed_sleep() -> None:
    ctrl = object.__new__(LiftController)
    ctrl.simulation = False
    ctrl._lock = threading.RLock()
    ctrl._running = threading.Event()
    ctrl._running.set()
    ctrl._position = 123456
    ctrl._query_response_event = threading.Event()

    def delayed_response(*_args: Any, **_kwargs: Any) -> Any:
        def _wake() -> None:
            time.sleep(0.02)
            ctrl._query_response_event.set()

        threading.Thread(target=_wake, daemon=True).start()
        return True

    ctrl._send_frame = delayed_response

    start = time.perf_counter()
    result = ctrl.query(timeout=0.2)
    elapsed = time.perf_counter() - start

    assert result == 123456
    assert elapsed < ControlParams.QUERY_TIMEOUT / 2


def test_chassis_send_control_uses_single_atomic_lock_scope() -> None:
    ctrl = object.__new__(ChassisController)
    ctrl._lock = CountingRLock()
    ctrl._alive_counter = 0
    ctrl.simulation = True
    ctrl._sim_target_gear = Gear.N
    ctrl._sim_target_speed = 0.0
    ctrl._sim_target_steering = 0.0
    ctrl._sim_target_brake = 0
    ctrl._last_state = {}
    ctrl._send_frame = lambda *_args, **_kwargs: True

    ctrl.send_control(Gear.D, 0.5, steering_angle=3.0, brake=1)

    assert ctrl._lock.enter_count == 1
    assert ctrl._sim_target_gear == Gear.D
    assert ctrl._sim_target_speed == 0.5
    assert ctrl._sim_target_steering == 3.0
    assert ctrl._sim_target_brake == 1
    assert ctrl._last_state["gear"] == Gear.D


def test_chassis_parse_updates_are_lock_protected() -> None:
    ctrl = object.__new__(ChassisController)
    ctrl._lock = CountingRLock()
    ctrl.battery = {}
    ctrl.wheels = {}

    ctrl._parse_battery_info(bytes([0x10, 0x27, 0x34, 0x12, 0x20, 0x03, 0, 0]))
    assert ctrl._lock.enter_count == 1

    ctrl._parse_wheel(bytes([0x01, 0x20, 0x03, 0x04, 0, 0, 0, 0]), "FL")
    assert ctrl._lock.enter_count == 2


def test_damiao_stop_calls_set_pos_vel_while_lock_is_held() -> None:
    ctrl = object.__new__(MotorController)
    ctrl._lock = CountingRLock()
    ctrl._enabled = True
    motor = Motor(DM_Motor_Type.DM10010L, Control_Mode.POS_VEL_MODE, 0x001, 0x701)
    motor.pos = 1.23
    ctrl.motors = {0x001: motor, 0x701: motor}
    calls = []

    def fake_set_pos_vel(motor_id: Any, position: int, velocity: float) -> Any:
        calls.append((motor_id, position, velocity, ctrl._lock.held_count))
        return True

    ctrl.set_pos_vel = fake_set_pos_vel

    assert ctrl.stop() is True
    assert calls == [(0x001, 1.23, 0, 1)]


def test_orchestrator_stopped_uses_event() -> None:
    orch = Orchestrator()

    assert hasattr(orch._stopped, "is_set")
    assert orch._stopped.is_set() is False

    orch.stop()

    assert orch._stopped.is_set() is True


def test_orchestrator_gimbal_positioning_tolerates_missing_feedback_until_recovered(monkeypatch: pytest.MonkeyPatch) -> None:
    orch = Orchestrator(
        logger=SimpleNamespace(
            info=lambda *_args, **_kwargs: None,
            warning=lambda *_args, **_kwargs: None,
            error=lambda *_args, **_kwargs: None,
        )
    )
    point = Point(0.0, 0.0, "forward", 0.0, 0.0, 10.0, 0.0, 0.0)
    target = {"yaw": 0.0, "pitch": 10.0, "roll": 0.0}
    readings = iter(
        [
            {"yaw": None, "pitch": None, "roll": None},
            {"yaw": 0.0, "pitch": None, "roll": 0.0},
            target,
            target,
        ]
    )
    commands = []
    clock = {"value": 100.0}

    monkeypatch.setattr(
        "orchestrator.core.motors.get_all_pos",
        lambda: next(readings, target),
    )
    monkeypatch.setattr(
        "orchestrator.core.motors.set_pos",
        lambda axis, degrees, velocity=20.0: commands.append(
            (axis, degrees, velocity)
        )
        or True,
    )
    monkeypatch.setattr("orchestrator.core.time.time", lambda: clock["value"])
    monkeypatch.setattr(
        "orchestrator.core.time.sleep",
        lambda seconds: clock.__setitem__("value", clock["value"] + seconds),
    )

    assert orch._move_gimbal_to_target(
        point,
        {"yaw": None, "pitch": None, "roll": None},
        timeout=0.2,
    ) is True
    assert commands


def test_orchestrator_gimbal_positioning_times_out_cleanly_on_missing_feedback(monkeypatch: pytest.MonkeyPatch) -> None:
    orch = Orchestrator(
        logger=SimpleNamespace(
            info=lambda *_args, **_kwargs: None,
            warning=lambda *_args, **_kwargs: None,
            error=lambda *_args, **_kwargs: None,
        )
    )
    point = Point(0.0, 0.0, "forward", 0.0, 0.0, 10.0, 0.0, 0.0)
    commands = []
    clock = {"value": 200.0}

    monkeypatch.setattr(
        "orchestrator.core.motors.get_all_pos",
        lambda: {"yaw": None, "pitch": None, "roll": None},
    )
    monkeypatch.setattr(
        "orchestrator.core.motors.set_pos",
        lambda axis, degrees, velocity=20.0: commands.append(
            (axis, degrees, velocity)
        )
        or True,
    )
    monkeypatch.setattr("orchestrator.core.time.time", lambda: clock["value"])
    monkeypatch.setattr(
        "orchestrator.core.time.sleep",
        lambda seconds: clock.__setitem__("value", clock["value"] + seconds),
    )

    assert orch._move_gimbal_to_target(
        point,
        {"yaw": None, "pitch": None, "roll": None},
        timeout=0.15,
    ) is False
    assert commands


def test_hardware_mode_policy_defaults_by_platform(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("SIMPLECAR_HARDWARE_MODE", raising=False)

    monkeypatch.setattr("web_backend.app.core.hardware_mode.platform.system", lambda: "Windows")
    policy = resolve_hardware_mode_policy()
    assert policy.mode == "simulation"
    assert policy.force_simulation is True
    assert policy.auto_sim_fallback is True

    monkeypatch.setattr("web_backend.app.core.hardware_mode.platform.system", lambda: "Darwin")
    policy = resolve_hardware_mode_policy()
    assert policy.mode == "simulation"
    assert policy.force_simulation is True
    assert policy.auto_sim_fallback is True

    monkeypatch.setattr("web_backend.app.core.hardware_mode.platform.system", lambda: "Linux")
    policy = resolve_hardware_mode_policy()
    assert policy.mode == "auto"
    assert policy.force_simulation is False
    assert policy.auto_sim_fallback is True


def test_hardware_singleton_defaults_to_simulation_on_macos(monkeypatch: pytest.MonkeyPatch) -> None:
    class DemoSingleton(HardwareSingleton):
        _instance = None
        _lock = threading.Lock()
        created_with = []

        @classmethod
        def _create_controller(cls, simulation: bool) -> Any:
            cls.created_with.append(simulation)
            return SimpleNamespace(close=lambda: None)

    monkeypatch.setattr("base.platform.system", lambda: "Darwin")

    try:
        DemoSingleton._get_instance()
        assert DemoSingleton.created_with == [True]
    finally:
        DemoSingleton.close()


def test_hardware_mode_policy_real_strict_and_invalid(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SIMPLECAR_HARDWARE_MODE", "real-strict")
    policy = resolve_hardware_mode_policy()
    assert policy.mode == "real-strict"
    assert policy.force_simulation is False
    assert policy.auto_sim_fallback is False

    monkeypatch.setenv("SIMPLECAR_HARDWARE_MODE", "bad-mode")
    with pytest.raises(ValueError, match="Invalid SIMPLECAR_HARDWARE_MODE"):
        resolve_hardware_mode_policy()


def test_real_strict_mode_requires_auth_token(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SIMPLECAR_HARDWARE_MODE", "real-strict")
    monkeypatch.delenv("SIMPLECAR_AUTH_TOKEN", raising=False)

    assert is_auth_required() is True
    assert is_token_valid(None) is False

    with pytest.raises(RuntimeError, match="SIMPLECAR_AUTH_TOKEN must be set"):
        ensure_auth_configuration()


def test_lift_close_defaults_to_safe_no_disable(monkeypatch: pytest.MonkeyPatch) -> None:
    ctrl = object.__new__(LiftController)
    ctrl.simulation = True
    ctrl.log = SimpleNamespace(info=lambda *_args, **_kwargs: None)
    ctrl._running = threading.Event()
    ctrl._running.set()
    ctrl._sim_thread = SimpleNamespace(join=lambda timeout=None: None)
    disabled = []
    ctrl.stop = lambda: True
    ctrl.disable = lambda: disabled.append(True)

    ctrl.close()

    assert disabled == []


def test_lift_sim_loop_clamps_position_limits() -> None:
    ctrl = object.__new__(LiftController)
    ctrl._lock = threading.RLock()
    ctrl._running = threading.Event()
    ctrl._running.set()
    ctrl._position = 9_999_999
    ctrl._target_position = 10_000_000
    ctrl._speed = 10_000_000
    ctrl.log = SimpleNamespace(info=lambda *_args, **_kwargs: None, state=lambda **_kwargs: None)

    worker = threading.Thread(target=ctrl._sim_loop, daemon=True)
    worker.start()
    time.sleep(0.03)
    ctrl._running.clear()
    worker.join(timeout=1.0)

    assert ctrl._position <= 10_000_000


@patch("subprocess.run")
def test_chassis_can_init_can_fail_without_silent_simulation(mock_subprocess_run: Any) -> None:
    mock_subprocess_run.return_value = Mock(returncode=1, stdout="")

    with pytest.raises(RuntimeError, match="CAN initialization failed"):
        ChassisController(simulation=False, auto_sim_fallback=False)


@patch("lift.controller.platform.system", return_value="Linux")
@patch("subprocess.run")
def test_lift_can_init_can_fail_without_silent_simulation(mock_subprocess_run: Any, _mock_platform: Any) -> None:
    mock_subprocess_run.return_value = Mock(returncode=1, stdout="")

    with pytest.raises(RuntimeError, match="CAN initialization failed"):
        LiftController(auto_sim_fallback=False)


@patch("subprocess.run")
def test_damiao_can_init_can_fail_without_silent_simulation(mock_subprocess_run: Any) -> None:
    mock_subprocess_run.return_value = Mock(returncode=1, stdout="")
    motor_cfg = [SimpleNamespace(motor_type=DM_Motor_Type.DM10010L, mode=Control_Mode.POS_VEL_MODE, can_id=0x001, mst_id=0x701)]

    with pytest.raises(RuntimeError, match="CAN initialization failed"):
        MotorController(motor_configs=motor_cfg, simulation=False, auto_sim_fallback=False)