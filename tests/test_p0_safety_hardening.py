from __future__ import annotations
import asyncio
import threading
import time
from types import SimpleNamespace
import sys
from pathlib import Path
from unittest.mock import MagicMock, Mock, patch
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

    # SIGBREAK 仅 Windows 存在；其他平台用 SIGTERM 验证同一 handler 逻辑
    signum = getattr(cleanup.signal, "SIGBREAK", cleanup.signal.SIGTERM)
    cleanup._sigbreak_handler(signum, None)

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


# ============================================================
# MotionFacadeMixin coverage — all wrapper methods + failure paths
# ============================================================


def _build_motion_manager() -> Any:
    """Minimal manager whose subsystems are MagicMocks for wrapper tests."""
    manager = _build_manager()
    manager._exec_timeout = 2.0
    manager._motors = MagicMock()
    manager._lift = MagicMock()
    manager._chassis = MagicMock()
    return manager


@pytest.mark.asyncio
async def test_motion_gimbal_wrappers_pass_arguments() -> None:
    mgr = _build_motion_manager()
    mgr._motors.set_pos = MagicMock(return_value=True)
    mgr._motors.set_multi = MagicMock(return_value=True)

    assert await mgr.gimbal_set_pos("yaw", 10.5, velocity=2.0) is True
    mgr._motors.set_pos.assert_called_once_with("yaw", 10.5, 2.0)

    assert await mgr.gimbal_set_pos("pitch", -5.0, velocity=None) is True
    mgr._motors.set_pos.assert_called_with("pitch", -5.0, None)

    assert await mgr.gimbal_set_multi({"yaw": 1.0, "pitch": 2.0}, velocity=3.0) is True
    mgr._motors.set_multi.assert_called_once_with({"yaw": 1.0, "pitch": 2.0}, 3.0)

    await mgr.gimbal_home()
    mgr._motors.home.assert_called_once_with()
    await mgr.gimbal_stop()
    mgr._motors.stop.assert_called_once_with()
    await mgr.gimbal_enable()
    mgr._motors.enable.assert_called_once_with()
    await mgr.gimbal_disable()
    mgr._motors.disable.assert_called_once_with()


@pytest.mark.asyncio
async def test_motion_gimbal_recover_levels() -> None:
    mgr = _build_motion_manager()
    mgr._motors.recover_driver = MagicMock(return_value={"success": True})
    mgr._motors.recover_bus = MagicMock(return_value={"success": True})

    assert await mgr.gimbal_recover("driver") == {"success": True}
    mgr._motors.recover_driver.assert_called_once_with()

    assert await mgr.gimbal_recover("bus") == {"success": True}
    mgr._motors.recover_bus.assert_called_once_with()

    with pytest.raises(ValueError, match="level must be one of"):
        await mgr.gimbal_recover("nope")


@pytest.mark.asyncio
async def test_motion_lift_wrappers_clamp_and_convert() -> None:
    mgr = _build_motion_manager()
    mgr._lift.move_to = MagicMock(return_value=True)

    assert await mgr.lift_move_to(500, speed=600) is True
    mgr._lift.move_to.assert_called_once_with(5_000_000, 600)

    await mgr.lift_move_to(2000, speed=5000)  # clamp to 1000mm / 1200
    mgr._lift.move_to.assert_called_with(10_000_000, 1200)

    await mgr.lift_move_to(-600, speed=-3)  # clamp to -500mm / 1
    mgr._lift.move_to.assert_called_with(-5_000_000, 1)

    await mgr.lift_move_to(100, speed=None)
    mgr._lift.move_to.assert_called_with(1_000_000, None)

    await mgr.lift_home()
    mgr._lift.move_to.assert_called_with(0, None)

    await mgr.lift_stop()
    mgr._lift.stop.assert_called_once_with()
    await mgr.lift_enable()
    mgr._lift.enable.assert_called_once_with()
    await mgr.lift_disable()
    mgr._lift.disable.assert_called_once_with()


@pytest.mark.asyncio
async def test_motion_lift_recover_levels() -> None:
    mgr = _build_motion_manager()
    mgr._lift.recover_driver = MagicMock(return_value={"success": True})
    mgr._lift.recover_bus = MagicMock(return_value={"success": True})

    assert await mgr.lift_recover("driver") == {"success": True}
    assert await mgr.lift_recover("bus") == {"success": True}
    with pytest.raises(ValueError):
        await mgr.lift_recover("bad")


@pytest.mark.asyncio
async def test_motion_chassis_wrappers() -> None:
    mgr = _build_motion_manager()
    mgr._chassis.stop = MagicMock()
    mgr._chassis.move = MagicMock(return_value=True)
    mgr._chassis.reset_odometry = MagicMock()

    await mgr.chassis_move("stop", 0)
    mgr._chassis.stop.assert_called_once_with()

    await mgr.chassis_move("forward", 0.5, steering=3.0)
    # manual=True：Web 手动运动纳入 dead-man 租约（心跳超时看门狗自动停车）
    mgr._chassis.move.assert_called_once_with(Gear.D, 0.5, 3.0, manual=True)

    await mgr.chassis_move("backward", 1.2)
    mgr._chassis.move.assert_called_with(Gear.R, 1.2, 0.0, manual=True)

    await mgr.chassis_stop()
    assert mgr._chassis.stop.call_count == 2

    mgr._chassis.heartbeat = MagicMock(return_value=True)
    assert await mgr.chassis_heartbeat() is True
    mgr._chassis.heartbeat.assert_called_once_with()

    await mgr.chassis_reset_odometry()
    mgr._chassis.reset_odometry.assert_called_once_with()


@pytest.mark.asyncio
async def test_motion_emergency_stop_reports_partial_delivery() -> None:
    mgr = _build_motion_manager()
    errors: list[str] = []
    mgr._logger = SimpleNamespace(
        module=lambda _name: SimpleNamespace(error=lambda msg: errors.append(msg))
    )
    mgr._chassis.stop = MagicMock(return_value=False)  # 帧未完全送达
    mgr._motors.stop = MagicMock(return_value=True)
    mgr._lift.stop = MagicMock(side_effect=RuntimeError("lift busy"))

    with pytest.raises(RuntimeError) as exc_info:
        await mgr.emergency_stop()

    message = str(exc_info.value)
    assert "chassis: stop frames not fully delivered" in message
    assert "lift: lift busy" in message
    assert errors and "Emergency stop incomplete" in errors[0]


@pytest.mark.asyncio
async def test_motion_emergency_stop_skips_missing_subsystems() -> None:
    mgr = _build_manager()
    mgr._motors = SimpleNamespace(stop=lambda: True)
    mgr._lift = SimpleNamespace(stop=lambda: True)
    # 不设置 _chassis：getattr 返回 None → continue 分支
    await mgr.emergency_stop()  # must not raise


@pytest.mark.asyncio
async def test_motion_enable_all_and_disable_all() -> None:
    mgr = _build_motion_manager()
    assert await mgr.enable_all() == {"gimbal": True, "lift": True}
    assert await mgr.disable_all() == {"gimbal": True, "lift": True}
    mgr._motors.enable.assert_called_once_with()
    mgr._motors.disable.assert_called_once_with()
    mgr._lift.enable.assert_called_once_with()
    mgr._lift.disable.assert_called_once_with()


@pytest.mark.asyncio
async def test_motion_enable_all_partial_failure_logs() -> None:
    mgr = _build_motion_manager()
    errors: list[str] = []
    mgr._logger = SimpleNamespace(
        module=lambda _name: SimpleNamespace(error=lambda msg: errors.append(msg))
    )
    mgr._motors.enable = MagicMock(side_effect=RuntimeError("enable failed"))
    mgr._lift.enable = MagicMock()

    results = await mgr.enable_all()

    assert results == {"gimbal": False, "lift": True}
    assert any("Gimbal enable failed" in e for e in errors)


@pytest.mark.asyncio
async def test_motion_enable_all_lift_failure_logs() -> None:
    mgr = _build_motion_manager()
    errors: list[str] = []
    mgr._logger = SimpleNamespace(
        module=lambda _name: SimpleNamespace(error=lambda msg: errors.append(msg))
    )
    mgr._motors.enable = MagicMock()
    mgr._lift.enable = MagicMock(side_effect=RuntimeError("lift enable failed"))

    results = await mgr.enable_all()

    assert results == {"gimbal": True, "lift": False}
    assert any("Lift enable failed" in e for e in errors)


@pytest.mark.asyncio
async def test_motion_disable_all_failure_without_logger() -> None:
    mgr = _build_motion_manager()
    mgr._motors.disable = MagicMock(side_effect=RuntimeError("x"))
    mgr._lift.disable = MagicMock(side_effect=RuntimeError("y"))

    results = await mgr.disable_all()

    assert results == {"gimbal": False, "lift": False}


@pytest.mark.asyncio
async def test_motion_get_enabled_status() -> None:
    mgr = _build_motion_manager()
    mgr._motors.is_enabled = MagicMock(return_value=True)
    mgr._lift.is_enabled = MagicMock(return_value=False)

    assert await mgr.get_enabled_status() == {"gimbal": True, "lift": False}


# ============================================================
# AsyncExecutor direct coverage — timeout/late-result/serialize paths
# ============================================================


class _ExecLogger:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def module(self, _name: str) -> Any:
        return self

    def error(self, message: Any) -> None:
        self.errors.append(str(message))

    def warning(self, message: Any) -> None:
        self.warnings.append(str(message))


def _build_executor(
    logger: Any, *, serialize: bool = False, serial_lock_getter: Any = None
) -> Any:
    from web_backend.app.core.execution import AsyncExecutor

    lock = asyncio.Lock()

    return AsyncExecutor(
        lock_getter=lambda: lock,
        logger_getter=lambda: logger,
        timeout_getter=lambda: 1.0,
        lock_acquire_timeout_getter=lambda: 0.01,
        serialize=serialize,
        serial_lock_getter=serial_lock_getter,
    )


@pytest.mark.asyncio
async def test_executor_lock_acquire_timeout_logs_and_raises() -> None:
    logger = _ExecLogger()
    executor = _build_executor(logger)
    lock = executor._lock_getter()
    await lock.acquire()
    try:
        with pytest.raises(TimeoutError, match="op lock acquire timed out"):
            await executor.run(lambda: 1, op_name="op")
    finally:
        lock.release()
    assert any("op lock acquire timed out" in e for e in logger.errors)


@pytest.mark.asyncio
async def test_executor_serialize_default_uses_executor_config() -> None:
    class _SerialLock:
        def __init__(self) -> None:
            self.entered = 0

        def __enter__(self) -> Any:
            self.entered += 1
            return self

        def __exit__(self, *_args: Any) -> None:
            return None

    serial_lock = _SerialLock()
    executor = _build_executor(None, serialize=True, serial_lock_getter=lambda: serial_lock)

    assert await executor.run_blocking(lambda: "ok") == "ok"
    assert serial_lock.entered == 1  # serialize=None → 取执行器默认 True

    assert await executor.run_blocking(lambda: "ok2", serialize=False) == "ok2"
    assert serial_lock.entered == 1  # 显式 False 跳过串行锁


@pytest.mark.asyncio
async def test_executor_logs_late_success_after_timeout() -> None:
    logger = _ExecLogger()
    executor = _build_executor(logger)

    def slow() -> str:
        time.sleep(0.12)
        return "done"

    with pytest.raises(TimeoutError, match="slow timed out"):
        await executor.run_blocking(slow, timeout=0.01, op_name="slow")

    await asyncio.sleep(0.2)  # 等迟到结果完成回调触发
    assert any("slow completed after timeout" in w for w in logger.warnings)


@pytest.mark.asyncio
async def test_executor_logs_late_failure_after_timeout() -> None:
    logger = _ExecLogger()
    executor = _build_executor(logger)

    def slow_fail() -> None:
        time.sleep(0.12)
        raise ValueError("boom")

    with pytest.raises(TimeoutError):
        await executor.run_blocking(slow_fail, timeout=0.01, op_name="slow_fail")

    await asyncio.sleep(0.2)
    assert any("slow_fail failed after timeout: ValueError: boom" in e for e in logger.errors)


@pytest.mark.asyncio
async def test_executor_logs_cancelled_late_result() -> None:
    import concurrent.futures

    logger = _ExecLogger()
    executor = _build_executor(logger)

    busy = concurrent.futures.ThreadPoolExecutor(max_workers=1)
    busy.submit(time.sleep, 0.15)  # 占住唯一 worker，让慢调用停留在排队状态
    captured: dict[str, Any] = {}
    loop = asyncio.get_running_loop()
    orig = loop.run_in_executor

    def spy_run_in_executor(ex: Any, fn: Any, *args: Any) -> Any:
        fut = orig(busy, fn, *args)
        captured["future"] = fut
        return fut

    loop.run_in_executor = spy_run_in_executor  # type: ignore[method-assign]
    try:
        with pytest.raises(TimeoutError):
            await executor.run_blocking(time.sleep, 0.5, timeout=0.01, op_name="slow")
        await asyncio.sleep(0.02)
        future = captured["future"]
        assert future.cancel() is True
        await asyncio.sleep(0.05)
    finally:
        loop.run_in_executor = orig  # type: ignore[method-assign]
        busy.shutdown(wait=True)

    assert any("was cancelled after timeout before it started" in w for w in logger.warnings)


# ============================================================
# Auth coverage — token extraction / 401 / redaction filter
# ============================================================


def test_extract_bearer_token_variants() -> None:
    from web_backend.app.core.auth import extract_bearer_token

    assert extract_bearer_token(None) is None
    assert extract_bearer_token("Basic abc") is None
    assert extract_bearer_token("Bearer   ") is None
    assert extract_bearer_token("Bearer mytoken") == "mytoken"


def test_require_http_auth_options_and_disabled_skip(monkeypatch: pytest.MonkeyPatch) -> None:
    from web_backend.app.core.auth import require_http_auth

    monkeypatch.setenv("SIMPLECAR_AUTH_TOKEN", "secret")
    req = SimpleNamespace(method="OPTIONS", headers={})
    require_http_auth(req)  # OPTIONS 直接放行

    monkeypatch.delenv("SIMPLECAR_AUTH_TOKEN")
    req2 = SimpleNamespace(method="GET", headers={})
    require_http_auth(req2)  # 未启用鉴权直接放行


def test_require_http_auth_valid_token_passes(monkeypatch: pytest.MonkeyPatch) -> None:
    from web_backend.app.core.auth import require_http_auth

    monkeypatch.setenv("SIMPLECAR_AUTH_TOKEN", "secret")
    req = SimpleNamespace(method="GET", headers={"Authorization": "Bearer secret"})
    require_http_auth(req)  # must not raise


def test_require_http_auth_missing_and_wrong_token_401(monkeypatch: pytest.MonkeyPatch) -> None:
    from web_backend.app.core.auth import require_http_auth

    monkeypatch.setenv("SIMPLECAR_AUTH_TOKEN", "secret")

    for headers in ({}, {"Authorization": "Bearer wrong"}, {"Authorization": "Basic x"}):
        req = SimpleNamespace(method="GET", headers=headers)
        with pytest.raises(HTTPException) as exc_info:
            require_http_auth(req)
        assert exc_info.value.status_code == 401


def test_is_token_valid_wrong_and_correct(monkeypatch: pytest.MonkeyPatch) -> None:
    from web_backend.app.core.auth import is_token_valid

    monkeypatch.setenv("SIMPLECAR_AUTH_TOKEN", "secret")
    assert is_token_valid("wrong") is False
    assert is_token_valid("secret") is True


def test_token_redaction_filter_and_install_idempotent() -> None:
    import logging

    from web_backend.app.core.auth import _TokenRedactionFilter, install_token_log_redaction

    filter_ = _TokenRedactionFilter()
    record = logging.LogRecord(
        "uvicorn.access", logging.INFO, "f", 1, "GET /ws?token=abc123", (), None
    )
    assert filter_.filter(record) is True
    assert "abc123" not in record.getMessage()
    assert "***" in record.getMessage()

    record2 = logging.LogRecord(
        "uvicorn.access", logging.INFO, "f", 1, "GET /x?a=1&token=XYZ&b=2", (), None
    )
    filter_.filter(record2)
    assert "XYZ" not in record2.getMessage()

    class _BrokenStr:
        def __str__(self) -> str:
            raise RuntimeError("broken str")

    record3 = logging.LogRecord("uvicorn.access", logging.INFO, "f", 1, "%s", (_BrokenStr(),), None)
    assert filter_.filter(record3) is True  # getMessage 抛异常 → 放行

    install_token_log_redaction()
    install_token_log_redaction()  # 幂等：重复安装不重复添加
    for name in ("uvicorn", "uvicorn.error", "uvicorn.access"):
        target = logging.getLogger(name)
        assert any(isinstance(f, _TokenRedactionFilter) for f in target.filters)


# ============================================================
# Cleanup module extra branches
# ============================================================


def test_signal_handler_ignores_second_signal() -> None:
    cleanup._shutdown_requested.set()
    try:
        cleanup._sigbreak_handler(getattr(cleanup.signal, "SIGBREAK", cleanup.signal.SIGTERM), None)
        assert cleanup.shutdown_requested() is True
    finally:
        cleanup._shutdown_requested.clear()


def test_signal_handler_cleanup_exception_printed(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    import os as _os

    def raise_cleanup() -> None:
        raise RuntimeError("cleanup failed")

    monkeypatch.setattr(cleanup, "_cleanup_func", raise_cleanup)
    monkeypatch.setattr(_os, "_exit", lambda code: None)
    cleanup._shutdown_requested.clear()
    try:
        cleanup._sigbreak_handler(getattr(cleanup.signal, "SIGBREAK", cleanup.signal.SIGTERM), None)
    finally:
        cleanup._shutdown_requested.clear()
    assert "Error during cleanup: cleanup failed" in capsys.readouterr().out


def test_cleanup_setup_registers_sigbreak_on_windows(monkeypatch: pytest.MonkeyPatch) -> None:
    sigbreak = getattr(cleanup.signal, "SIGBREAK", cleanup.signal.SIGTERM)
    recorded: dict[Any, Any] = {}
    fake_signal = SimpleNamespace(
        SIGBREAK=sigbreak,
        SIGTERM=cleanup.signal.SIGTERM,
        signal=lambda sig, handler: recorded.__setitem__(sig, handler),
    )
    monkeypatch.setattr(cleanup, "_registered", False)
    monkeypatch.setattr(cleanup.sys, "platform", "win32")
    monkeypatch.setattr(cleanup, "signal", fake_signal)
    try:
        cleanup.setup()
    finally:
        cleanup._registered = True
    assert sigbreak in recorded


# ============================================================
# main.py helpers — static asset 404 branch
# ============================================================


def test_resolve_static_asset_missing_file_returns_404(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Any
) -> None:
    monkeypatch.setattr("web_backend.app.main.static_path", tmp_path)
    with pytest.raises(HTTPException) as exc_info:
        _resolve_static_asset("missing.js")
    assert exc_info.value.status_code == 404


@pytest.mark.asyncio
@pytest.mark.parametrize("enabled", [True, False])
async def test_enable_all_propagates_false_delivery(enabled: bool) -> None:
    mgr = _build_motion_manager()
    action = "enable" if enabled else "disable"
    setattr(mgr._motors, action, MagicMock(return_value=False))
    setattr(mgr._lift, action, MagicMock(return_value=False))
    result = await (mgr.enable_all() if enabled else mgr.disable_all())
    assert result == {"gimbal": False, "lift": False}


@pytest.mark.asyncio
@pytest.mark.parametrize("operation", [
    "gimbal_home", "gimbal_stop", "gimbal_enable", "gimbal_disable",
    "lift_home", "lift_stop", "lift_enable", "lift_disable", "chassis_stop",
])
async def test_motion_facade_preserves_delivery_failure(operation: str) -> None:
    mgr = _build_motion_manager()
    target, action = operation.split("_", 1)
    subsystem = {"gimbal": mgr._motors, "lift": mgr._lift, "chassis": mgr._chassis}[target]
    if operation == "lift_home":
        action = "move_to"
    setattr(subsystem, action, MagicMock(return_value=False))
    assert await getattr(mgr, operation)() is False


@pytest.mark.asyncio
async def test_emergency_stop_also_stops_sequence() -> None:
    from unittest.mock import AsyncMock

    mgr = _build_motion_manager()
    mgr._sequence_service = SimpleNamespace(stop=AsyncMock())
    await mgr.emergency_stop()
    mgr._sequence_service.stop.assert_awaited_once()
    mgr._chassis.stop.assert_called_once()


@pytest.mark.asyncio
async def test_emergency_stop_attempts_hardware_when_sequence_stop_fails() -> None:
    from unittest.mock import AsyncMock

    mgr = _build_motion_manager()
    mgr._sequence_service = SimpleNamespace(stop=AsyncMock(side_effect=TimeoutError("sequence busy")))
    with pytest.raises(RuntimeError, match="sequence busy"):
        await mgr.emergency_stop()
    mgr._chassis.stop.assert_called_once()
    mgr._motors.stop.assert_called_once()
    mgr._lift.stop.assert_called_once()
