#!/usr/bin/env python3
from __future__ import annotations
"""Comprehensive shutdown and cleanup tests for SimpleCar.

Covers:
- HardwareManager.shutdown() clean path and edge cases
- Broadcast service stop idempotency and cancellation
- Sequence service stop during active execution
- Operation lock timeout during shutdown
- Lifespan shutdown timeout protection
- Sensor updater thread join timeouts
- Cleanup module signal handler registration
"""
from typing import Any

import asyncio
import sys
import threading
import time
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from web_backend.app.core.cleanup import (  # noqa: E402
    register_cleanup,
    shutdown_requested,
    setup,
    _shutdown_requested,
    _registered,
)
from web_backend.app.services._broadcast_base import CallbackBroadcastService  # noqa: E402
from web_backend.app.services.sequence import SequenceService  # noqa: E402
from web_backend.app.core.hardware import HardwareManager  # noqa: E402


# ============================================================
# CallbackBroadcastService shutdown tests
# ============================================================


@pytest.mark.asyncio
async def test_broadcast_service_double_stop_is_safe() -> None:
    """Stopping an already-stopped service should be a no-op."""
    svc = CallbackBroadcastService[int](
        interval=0.05,
        callback_error_message="cb_err",
        loop_error_message="loop_err",
        error_backoff=0.1,
    )

    async def producer() -> Any:
        return 42

    svc.start(producer)
    await svc.stop()
    await svc.stop()  # second stop must not raise
    assert svc._task is None


@pytest.mark.asyncio
async def test_broadcast_service_stop_cancels_running_task() -> None:
    """stop() should cancel the broadcast loop task and await its completion."""
    svc = CallbackBroadcastService[int](
        interval=0.01,
        callback_error_message="cb_err",
        loop_error_message="loop_err",
        error_backoff=0.1,
    )
    started = threading.Event()

    async def slow_producer() -> Any:
        started.set()
        await asyncio.sleep(60)  # would block forever if not cancelled
        return 42

    svc.start(slow_producer)
    started.wait(timeout=2)

    assert svc._task is not None
    assert not svc._task.done()

    await svc.stop()
    assert svc._task is None or svc._task.done()


@pytest.mark.asyncio
async def test_broadcast_service_stop_clears_task_reference() -> None:
    """After stop(), _task must be None."""
    svc = CallbackBroadcastService[int](
        interval=0.01,
        callback_error_message="cb_err",
        loop_error_message="loop_err",
        error_backoff=0.1,
    )

    async def producer() -> Any:
        return 1

    svc.start(producer)
    await asyncio.sleep(0.03)
    await svc.stop()
    assert svc._task is None


@pytest.mark.asyncio
async def test_broadcast_service_callback_timeout_does_not_block_loop() -> None:
    svc = CallbackBroadcastService[int](
        interval=0.01,
        callback_error_message="cb_err",
        loop_error_message="loop_err",
        error_backoff=0.1,
        callback_timeout=0.02,
    )

    class Logger:
        def __init__(self) -> None:
            self.errors = []

        def error(self, message: Any) -> None:
            self.errors.append(message)

    logger = Logger()

    async def slow_callback(_payload: Any) -> None:
        await asyncio.sleep(0.2)

    svc.register_callback(slow_callback)

    started = time.monotonic()
    await svc._notify_callbacks(1, logger)
    elapsed = time.monotonic() - started

    assert elapsed < 0.1
    assert any("cb_err" in message for message in logger.errors)


# ============================================================
# HardwareManager shutdown tests
# ============================================================


class _FakeChassis:
    simulation = True

    def stop(self) -> None:
        pass

    def close(self) -> None:
        pass


class _FakeMotors:
    simulation = True

    def stop(self) -> None:
        pass

    def close(self) -> None:
        pass


class _FakeLift:
    simulation = True

    def stop(self) -> None:
        pass

    def close(self) -> None:
        pass


class _FakeSensorService:
    mode = "simulation"

    def close(self) -> None:
        pass


class _ModuleLogger:
    def __init__(self) -> None:
        self.errors = []
        self.warnings = []
        self.infos = []

    def module(self, _name: str) -> Any:
        return self

    def error(self, message: Any) -> None:
        self.errors.append(message)

    def warning(self, message: Any) -> None:
        self.warnings.append(message)

    def info(self, message: Any) -> None:
        self.infos.append(message)

    def close(self) -> None:
        pass


def _make_minimal_hardware_manager() -> Any:
    """Build a HardwareManager with minimal mock hardware for fast shutdown tests."""
    mgr = object.__new__(HardwareManager)
    mgr._initialized = True
    mgr._running = True
    mgr._shutdown_started = False
    mgr._shutdown_completed = False
    mgr._shutdown_state_lock = threading.Lock()
    mgr._operation_lock = asyncio.Lock()
    mgr._operation_lock_loop = None
    mgr._exec_timeout = 1.0
    mgr._emergency_timeout = 0.5
    mgr._logger = None
    mgr._project_root = Path(__file__).resolve().parents[1]
    mgr._hardware_mode = "unknown"
    mgr._hardware_degraded = False
    mgr._hardware_degraded_subsystems = []

    # Broadcast services
    mgr._broadcast_service = CallbackBroadcastService[dict](
        interval=0.01,
        callback_error_message="bc_err",
        loop_error_message="bc_loop_err",
        error_backoff=0.1,
    )
    mgr._sensor_broadcast_service = CallbackBroadcastService[dict](
        interval=0.01,
        callback_error_message="sensor_bc_err",
        loop_error_message="sensor_bc_loop_err",
        error_backoff=0.1,
    )

    # Fake hardware
    mgr._chassis = _FakeChassis()
    mgr._motors = _FakeMotors()
    mgr._lift = _FakeLift()
    mgr._sensor_service = _FakeSensorService()

    # Sequence service (not started)
    from web_backend.app.services.sequence import SequenceService

    mgr._sequence_service = SequenceService()

    # Passthrough services mocked for accessor coverage
    mgr._log_service = MagicMock()
    mgr._state_service = MagicMock()
    sensor_control = MagicMock()
    for name in (
        "start", "stop", "record", "stop_record", "replay",
        "stop_replay", "kill_all", "status",
        "get_recording_folders", "get_folder_contents",
    ):
        setattr(sensor_control, name, AsyncMock(return_value=True))
    mgr._sensor_control_service = sensor_control

    return mgr


@pytest.mark.asyncio
async def test_hardware_shutdown_clean_path() -> None:
    """Shutdown with no active connections should complete without error."""
    mgr = _make_minimal_hardware_manager()

    # Start broadcast services so they need stopping
    async def state_producer() -> Any:
        return {"connected": True}

    mgr._broadcast_service.start(state_producer)
    mgr._sensor_broadcast_service.start(state_producer)
    await asyncio.sleep(0.03)

    await mgr.shutdown()

    assert mgr._shutdown_started
    assert not mgr._running


@pytest.mark.asyncio
async def test_hardware_shutdown_idempotent() -> None:
    """Second call to shutdown() must return immediately without re-executing."""
    mgr = _make_minimal_hardware_manager()

    await mgr.shutdown()
    # Second call — should be a no-op
    await mgr.shutdown()

    assert mgr._shutdown_started


@pytest.mark.asyncio
async def test_hardware_shutdown_with_timeout_on_lock() -> None:
    """When operation lock is held, shutdown should proceed after timeout."""
    mgr = _make_minimal_hardware_manager()
    mgr._emergency_timeout = 0.1

    # Hold the operation lock to simulate an in-progress operation
    lock = mgr._get_operation_lock()
    await lock.acquire()

    try:
        await mgr.shutdown()
        # Should complete (lock was released by us or timeout was hit)
    finally:
        try:
            lock.release()
        except RuntimeError:
            pass

    assert mgr._shutdown_started
    # 锁超时分支仍须完成整个关闭流程（_shutdown_completed 在 shutdown 末尾置位）
    assert mgr._shutdown_completed


@pytest.mark.asyncio
async def test_hardware_shutdown_stops_broadcast_services() -> None:
    """After shutdown, broadcast tasks must be stopped."""
    mgr = _make_minimal_hardware_manager()

    async def producer() -> Any:
        return {"test": True}

    mgr._broadcast_service.start(producer)
    mgr._sensor_broadcast_service.start(producer)
    await asyncio.sleep(0.03)

    await mgr.shutdown()

    assert mgr._broadcast_service._task is None
    assert mgr._sensor_broadcast_service._task is None


@pytest.mark.asyncio
async def test_run_blocking_logs_operation_exception() -> None:
    """Blocking operation failures should include operation context in logs."""
    mgr = _make_minimal_hardware_manager()
    logger = _ModuleLogger()
    mgr._logger = logger

    def fail() -> None:
        raise RuntimeError("hardware boom")

    with pytest.raises(RuntimeError, match="hardware boom"):
        await mgr._run_blocking(fail, timeout=1.0, op_name="gimbal_enable")

    assert logger.errors == [
        "gimbal_enable failed: RuntimeError: hardware boom"
    ]


# ============================================================
# SequenceService shutdown during active execution
# ============================================================


class _FastOrchestrator:
    """Orchestrator that finishes immediately."""

    def __init__(self, _sequence_file: str = "") -> None:
        pass

    def load(self, _sequence_file: str) -> Any:
        return None

    def start(self) -> None:
        return True

    def stop(self) -> None:
        pass

    def run(self) -> None:
        return {"status": "completed", "message": "done"}


@pytest.mark.asyncio
async def test_sequence_service_run_and_stop_cleanly() -> None:
    """Run a fast sequence — it should complete without error."""
    service = SequenceService()
    service._orchestrator = _FastOrchestrator()
    service._stop_timeout = 1.0

    await service.run("seq_test.json", auto_enable=False)
    assert not service.is_running()


@pytest.mark.asyncio
async def test_sequence_service_stop_when_not_running_is_safe() -> None:
    """Calling stop() on an idle service must be a no-op."""
    service = SequenceService()
    service._stop_timeout = 1.0

    await service.stop()  # should not raise


@pytest.mark.asyncio
async def test_sequence_service_start_background_then_stop() -> None:
    """start_background + stop must cancel the task cleanly."""
    with patch("web_backend.app.services.sequence.Orchestrator", _FastOrchestrator):
        service = SequenceService()
        service._stop_timeout = 1.0

        started = await service.start_background("seq_test.json", auto_enable=False)
        assert started
        assert service.is_running()

        # Wait briefly for the executor-backed task to complete
        await asyncio.sleep(0.15)

        # Should not raise — task already completed
        await service.stop()
        assert not service.is_running()


@pytest.mark.asyncio
async def test_sequence_service_double_start_is_rejected() -> None:
    """Second start_background while first is running must return False."""
    with patch("web_backend.app.services.sequence.Orchestrator", _FastOrchestrator):
        service = SequenceService()
        service._stop_timeout = 2.0

        result1 = await service.start_background("seq_test.json", auto_enable=False)
        assert result1 is True

        result2 = await service.start_background("seq_test.json", auto_enable=False)
        assert result2 is False


@pytest.mark.asyncio
async def test_sequence_service_stop_timeout_on_stuck_run() -> None:
    """When run() blocks for too long, stop() should raise TimeoutError."""
    class _BlockingOrchestrator:
        def __init__(self, _: Any = "") -> None:
            self._release = threading.Event()
        def load(self, _: Any) -> Any:
            return None
        def start(self) -> None:
            return True
        def stop(self) -> None:
            pass
        def run(self) -> None:
            # 阻塞等待测试释放；若不释放，executor 线程会拖住 pytest 退出 ~5s
            self._release.wait(timeout=5.0)
            return {"status": "completed"}

    with patch("web_backend.app.services.sequence.Orchestrator", _BlockingOrchestrator):
        service = SequenceService()
        service._stop_timeout = 0.2

        await service.start_background("seq_test.json", auto_enable=False)
        assert service.is_running()
        # 让任务越过启动期的 _stop_requested 检查并进入阻塞 run()，
        # 否则 stop() 走新增的竞态窗口快速退出路径，不会触发超时分支
        await asyncio.sleep(0.1)

        orch = service._orchestrator
        try:
            with pytest.raises(TimeoutError, match="timed out"):
                await service.stop()
        finally:
            # 释放卡死的 run() 并等任务收尾，避免 pending task 告警与线程残留
            assert orch is not None
            orch._release.set()
            if service._task and not service._task.done():
                await asyncio.wait_for(asyncio.shield(service._task), timeout=2.0)


# ============================================================
# Sensor updater shutdown (thread join timeout)
# ============================================================


@pytest.mark.asyncio
async def test_sensor_updater_close_stops_threads() -> None:
    """Updater.close() should stop both status and auto-update threads."""
    from sensor.updater import SensorUpdater

    class _FakeOwner:
        def is_closing_or_closed(self) -> Any:
            return False

        def status(self) -> Any:
            class Status:
                def to_dict(self) -> Any:
                    return {"running": True}
            return Status()

        _mode = "simulation"
        _roscore = None
        _ros_query = None
        _sim_state = {"roscore": False, "nodes": {}}

        def _sim_get_topics(self, name: str) -> Any:
            return []

    owner = _FakeOwner()
    updater = SensorUpdater(owner)
    # Override graph lock for test
    updater._graph_lock = threading.RLock()

    updater.start_status_broadcast(interval=0.05)
    updater.start_auto_update()
    updater._auto_update_interval = 0.05

    time.sleep(0.15)

    updater.close()

    # Threads should be None (joined) after close
    assert updater._status_thread is None
    assert updater._auto_update_thread is None
    assert not updater._running
    assert not updater._auto_update_running


def test_sensor_updater_close_idempotent() -> None:
    """Calling close() twice must not raise."""
    from sensor.updater import SensorUpdater

    class _FakeOwner:
        def is_closing_or_closed(self) -> Any:
            return False
        def status(self) -> Any:
            class S:
                def to_dict(self) -> Any:
                    return {}
            return S()
        _mode = "simulation"
        _roscore = None
        _ros_query = None
        _sim_state = {"roscore": False, "nodes": {}}
        def _sim_get_topics(self, n: Any) -> Any:
            return []

    updater = SensorUpdater(_FakeOwner())
    updater._graph_lock = threading.RLock()
    updater.close()
    updater.close()  # must not raise


# ============================================================
# Cleanup module tests
# ============================================================


def test_cleanup_registers_callback() -> None:
    """register_cleanup stores the function for later signal dispatch."""
    _shutdown_requested.clear()
    called = []

    def my_cleanup() -> None:
        called.append(True)

    register_cleanup(my_cleanup)
    assert called == []  # not called yet, only registered


def test_cleanup_shutdown_requested_flag() -> None:
    """shutdown_requested() reflects the event state."""
    _shutdown_requested.clear()
    assert not shutdown_requested()

    _shutdown_requested.set()
    assert shutdown_requested()

    _shutdown_requested.clear()
    assert not shutdown_requested()


def test_cleanup_setup_is_idempotent() -> None:
    """Calling setup() multiple times must not re-register handlers."""
    setup()  # already called at module import
    setup()  # second call — no-op
    assert _registered


# ============================================================
# Lifespan async timeout protection
# ============================================================


@pytest.mark.asyncio
async def test_shutdown_respects_wait_for_timeout() -> None:
    """Simulate lifespan shutdown with a timeout wrapper."""
    shutdown_completed = False

    async def slow_shutdown() -> None:
        nonlocal shutdown_completed
        await asyncio.sleep(2.0)
        shutdown_completed = True

    with pytest.raises(asyncio.TimeoutError):
        await asyncio.wait_for(slow_shutdown(), timeout=0.1)

    assert not shutdown_completed  # Was cancelled before completing


@pytest.mark.asyncio
async def test_shutdown_completes_within_timeout() -> None:
    """When shutdown is fast, wait_for should succeed."""
    shutdown_completed = False

    async def fast_shutdown() -> None:
        nonlocal shutdown_completed
        await asyncio.sleep(0.01)
        shutdown_completed = True

    await asyncio.wait_for(fast_shutdown(), timeout=2.0)
    assert shutdown_completed


# ============================================================
# Request shutdown duplicate-call safety
# ============================================================


@pytest.mark.asyncio
async def test_hardware_request_shutdown_returns_true_once() -> None:
    """request_shutdown() returns True on first call, False on subsequent calls."""
    mgr = _make_minimal_hardware_manager()

    result1 = mgr.request_shutdown()
    result2 = mgr.request_shutdown()
    result3 = mgr.request_shutdown()

    assert result1 is True
    assert result2 is False
    assert result3 is False


# ============================================================
# Double-checked locking in sensor close
# ============================================================


def test_sensor_manager_close_is_thread_safe() -> None:
    """Concurrent close() calls must not cause race conditions."""
    from sensor.core import SensorManagerV2

    manager = object.__new__(SensorManagerV2)
    manager._lock = threading.RLock()
    manager._close_lock = threading.Lock()
    manager._closing = False
    manager._closed = False
    manager._cmd_locks = {"stop": threading.Lock()}
    manager._updater = type("Fake", (), {"close": lambda: None})()

    def close_runtime() -> None:
        pass
    manager._close_runtime = close_runtime

    errors = []

    def do_close() -> None:
        try:
            manager.close()
        except Exception as e:
            errors.append(e)

    threads = [threading.Thread(target=do_close) for _ in range(10)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=2)

    assert len(errors) == 0
    assert manager._closed is True


# ============================================================
# Emergency stop lock bypass
# ============================================================


@pytest.mark.asyncio
async def test_emergency_stop_bypasses_operation_lock() -> None:
    """Emergency stop uses use_lock=False, so it must work even when lock is held."""
    mgr = _make_minimal_hardware_manager()

    # Hold the operation lock
    lock = mgr._get_operation_lock()
    await lock.acquire()

    try:
        # Emergency stop should still work (use_lock=False)
        await mgr.emergency_stop()
    finally:
        lock.release()


# ============================================================
# HardwareManager initialize / accessor / sensor-wrapper coverage
# ============================================================


class _NoopBroadcast:
    """Broadcast service stub whose loop is never started."""

    def start(self, *_args: Any, **_kwargs: Any) -> None:
        return None

    async def stop(self) -> None:
        pass


def test_hardware_init_skips_when_already_initialized() -> None:
    """__init__ 对已初始化实例直接返回（单例二次构造路径）。"""
    mgr = object.__new__(HardwareManager)
    mgr._initialized = True
    HardwareManager.__init__(mgr)  # must not raise / must return early
    assert mgr._initialized is True


@pytest.mark.asyncio
async def test_hardware_sensor_executor_paths() -> None:
    """传感器专用执行器/锁懒加载与 _exec_sensor_async 的锁/无锁路径。"""
    mgr = _make_minimal_hardware_manager()

    executor = mgr._get_sensor_executor()
    assert executor is mgr._get_sensor_executor()  # 缓存命中

    lock = mgr._get_sensor_operation_lock()
    assert lock is mgr._get_sensor_operation_lock()

    def named_op() -> str:
        return "ok"

    # use_lock=True 且未给 op_name → 取 func.__name__
    assert await mgr._exec_sensor_async(named_op, use_lock=True) == "ok"
    # 显式 op_name 与无锁路径
    assert await mgr._exec_sensor_async(named_op, use_lock=True, op_name="custom") == "ok"
    assert await mgr._exec_sensor_async(named_op, use_lock=False) == "ok"


def test_hardware_get_logger_returns_none_before_setup() -> None:
    mgr = _make_minimal_hardware_manager()
    assert mgr.get_logger() is None


def test_hardware_setup_logging(tmp_path: Any) -> None:
    """setup_logging 配置真实 Logger 并接线各模块日志（set_* 打桩避免全局污染）。"""
    mgr = _make_minimal_hardware_manager()
    try:
        with (
            patch("web_backend.app.core.hardware.set_damiao_logger"),
            patch("web_backend.app.core.hardware.set_lift_logger"),
            patch("web_backend.app.core.hardware.set_chassis_logger"),
            patch("web_backend.app.core.hardware.set_orchestrator_logger"),
            patch("web_backend.app.core.hardware.set_sensor_logger"),
        ):
            mgr.setup_logging(log_dir=str(tmp_path))
        assert mgr._logger is not None
        assert mgr._sequence_service is not None
    finally:
        if mgr._logger is not None:
            mgr._logger.close()

    # log_dir=None → 默认 project_root/log_file/web（project_root 打桩到临时目录）
    mgr2 = _make_minimal_hardware_manager()
    mgr2._project_root = tmp_path
    try:
        with (
            patch("web_backend.app.core.hardware.set_damiao_logger"),
            patch("web_backend.app.core.hardware.set_lift_logger"),
            patch("web_backend.app.core.hardware.set_chassis_logger"),
            patch("web_backend.app.core.hardware.set_orchestrator_logger"),
            patch("web_backend.app.core.hardware.set_sensor_logger"),
        ):
            mgr2.setup_logging()
        assert mgr2._logger is not None
    finally:
        if mgr2._logger is not None:
            mgr2._logger.close()


@pytest.mark.asyncio
async def test_hardware_initialize_auto_mode_marks_degraded() -> None:
    """auto 模式下全部子系统回退仿真 → degraded=True + 告警日志。"""
    from web_backend.app.core.hardware_mode import HardwareModePolicy

    mgr = _make_minimal_hardware_manager()
    logger = _ModuleLogger()
    mgr._logger = logger
    mgr._broadcast_service = _NoopBroadcast()
    mgr._sensor_broadcast_service = _NoopBroadcast()

    policy = HardwareModePolicy(mode="auto", force_simulation=False, auto_sim_fallback=True)
    sim = SimpleNamespace(simulation=True)

    def _set_mode_raises(_mode: Any) -> None:
        raise RuntimeError("instance already created")

    fake_lift = SimpleNamespace(set_mode=_set_mode_raises, _get_instance=lambda: sim)
    fake_motors = SimpleNamespace(_get_instance=lambda: sim)
    fake_chassis = SimpleNamespace(_get_instance=lambda: sim)
    fake_sensor = SimpleNamespace(
        mode="simulation", profile="dummy", workspace="/w", ros_path="/r"
    )

    with (
        patch("web_backend.app.core.hardware.resolve_hardware_mode_policy", return_value=policy),
        patch("web_backend.app.core.hardware.configure_chassis_runtime"),
        patch("web_backend.app.core.hardware.configure_damiao_runtime"),
        patch("web_backend.app.core.hardware.configure_lift_runtime"),
        patch("web_backend.app.core.hardware.lift", fake_lift),
        patch("web_backend.app.core.hardware.motors", fake_motors),
        patch("web_backend.app.core.hardware.chassis", fake_chassis),
        patch("web_backend.app.core.hardware.get_sensor_service", return_value=fake_sensor),
    ):
        await mgr.initialize()

    assert mgr._running is True
    assert mgr._hardware_degraded is True
    assert set(mgr._hardware_degraded_subsystems) == {"chassis", "gimbal", "lift"}
    assert any("degraded=True" in w for w in logger.warnings)
    assert any("All singletons initialized" in i for i in logger.infos)


@pytest.mark.asyncio
async def test_hardware_initialize_simulation_mode_not_degraded() -> None:
    """simulation 模式（非退化）→ info 日志分支。"""
    from web_backend.app.core.hardware_mode import HardwareModePolicy

    mgr = _make_minimal_hardware_manager()
    logger = _ModuleLogger()
    mgr._logger = logger
    mgr._broadcast_service = _NoopBroadcast()
    mgr._sensor_broadcast_service = _NoopBroadcast()

    policy = HardwareModePolicy(mode="simulation", force_simulation=True, auto_sim_fallback=True)
    sim = SimpleNamespace(simulation=False)
    fake_lift = SimpleNamespace(set_mode=lambda _mode: None, _get_instance=lambda: sim)
    fake_motors = SimpleNamespace(_get_instance=lambda: sim)
    fake_chassis = SimpleNamespace(_get_instance=lambda: sim)
    fake_sensor = SimpleNamespace(
        mode="simulation", profile="dummy", workspace="/w", ros_path="/r"
    )

    with (
        patch("web_backend.app.core.hardware.resolve_hardware_mode_policy", return_value=policy),
        patch("web_backend.app.core.hardware.configure_chassis_runtime"),
        patch("web_backend.app.core.hardware.configure_damiao_runtime"),
        patch("web_backend.app.core.hardware.configure_lift_runtime"),
        patch("web_backend.app.core.hardware.lift", fake_lift),
        patch("web_backend.app.core.hardware.motors", fake_motors),
        patch("web_backend.app.core.hardware.chassis", fake_chassis),
        patch("web_backend.app.core.hardware.get_sensor_service", return_value=fake_sensor),
    ):
        await mgr.initialize()

    assert mgr._hardware_degraded is False
    assert any("degraded=False" in i for i in logger.infos)


@pytest.mark.asyncio
async def test_hardware_shutdown_logs_sequence_stop_failure() -> None:
    """关闭时序列 stop 抛异常 → 记错误但不阻断硬件关闭。"""
    mgr = _make_minimal_hardware_manager()
    logger = _ModuleLogger()
    mgr._logger = logger

    class _BadSequence:
        async def stop(self) -> None:
            raise RuntimeError("sequence stuck")

    mgr._sequence_service = _BadSequence()  # type: ignore[assignment]

    await mgr.shutdown()

    assert any("Failed to stop sequence during shutdown" in e for e in logger.errors)
    assert mgr._shutdown_completed
    assert any("All hardware closed" in i for i in logger.infos)


@pytest.mark.asyncio
async def test_hardware_shutdown_lock_timeout_logs_warning() -> None:
    """操作锁持有超时 → 告警后继续关闭流程。"""
    mgr = _make_minimal_hardware_manager()
    logger = _ModuleLogger()
    mgr._logger = logger
    mgr._emergency_timeout = 0.05

    lock = mgr._get_operation_lock()
    await lock.acquire()
    try:
        await mgr.shutdown()
    finally:
        try:
            lock.release()
        except RuntimeError:
            pass

    assert any("failed to acquire operation lock" in w for w in logger.warnings)
    assert mgr._shutdown_completed


@pytest.mark.asyncio
async def test_hardware_sequence_and_state_accessors() -> None:
    mgr = _make_minimal_hardware_manager()
    seq = MagicMock()
    seq.is_running.return_value = True
    seq.current_file.return_value = "seq_x.json"
    seq.stop = AsyncMock()
    seq.start_background = AsyncMock(return_value=True)
    mgr._sequence_service = seq  # type: ignore[assignment]

    callback = MagicMock()
    assert await mgr.start_sequence("seq.json", auto_enable=False, status_callback=callback) is True
    seq.start_background.assert_awaited_once_with("seq.json", False, callback)

    await mgr.stop_sequence()
    seq.stop.assert_awaited_once_with()
    assert mgr.is_sequence_running() is True
    assert mgr.get_current_sequence_file() == "seq_x.json"

    await mgr.get_state()
    mgr._state_service.build_state.assert_called_once()
    assert mgr._do_get_state() is not None

    runtime = mgr.get_hardware_runtime()
    assert runtime["mode"] == "unknown"
    assert runtime["degraded"] is False


def test_hardware_callback_registration() -> None:
    mgr = _make_minimal_hardware_manager()

    def callback(_payload: Any) -> None:
        return None

    mgr.register_callback(callback)
    mgr.unregister_callback(callback)
    mgr.register_sensor_callback(callback)
    mgr.unregister_sensor_callback(callback)

    assert mgr._broadcast_service._callbacks == []
    assert mgr._sensor_broadcast_service._callbacks == []


def test_hardware_log_accessors() -> None:
    mgr = _make_minimal_hardware_manager()
    mgr._log_service.get_log_files.return_value = ["a.log"]
    mgr._log_service.read_log_file.return_value = ["line1"]

    assert mgr.get_log_files() == ["a.log"]
    assert mgr.read_log_file("chassis/app.log", 5, 1) == ["line1"]
    mgr._log_service.read_log_file.assert_called_once_with("chassis/app.log", 5, 1)


@pytest.mark.asyncio
async def test_hardware_sensor_wrapper_methods() -> None:
    mgr = _make_minimal_hardware_manager()
    sensor_control = mgr._sensor_control_service

    assert await mgr.sensor_start() is True
    assert await mgr.sensor_stop() is True
    assert await mgr.sensor_record() is True
    assert await mgr.sensor_stop_record() is True
    assert await mgr.sensor_replay("bag.bag", loop=True) is True
    assert await mgr.sensor_stop_replay() is True
    assert await mgr.sensor_kill_all() is True
    assert await mgr.sensor_status() is True
    assert await mgr.get_recording_folders() is True
    assert await mgr.get_folder_contents("folder") is True

    sensor_control.replay.assert_awaited_once_with("bag.bag", True)


def test_get_hardware_manager_creates_and_caches() -> None:
    import web_backend.app.core.hardware as hardware_mod

    prior = hardware_mod._hardware_manager
    hardware_mod._hardware_manager = None
    try:
        with patch.object(hardware_mod, "HardwareManager", return_value="fake_mgr"):
            assert hardware_mod.get_hardware_manager() == "fake_mgr"
            assert hardware_mod.get_hardware_manager() == "fake_mgr"  # 第二次走缓存
            assert hardware_mod._hardware_manager == "fake_mgr"
    finally:
        hardware_mod._hardware_manager = prior


# ============================================================
# Run config
# ============================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])