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
import tempfile
import threading
import time
from pathlib import Path
from unittest.mock import patch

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
    cancelled = threading.Event()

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

    def module(self, _name: str) -> Any:
        return self

    def error(self, message: Any) -> None:
        self.errors.append(message)

    def warning(self, message: Any) -> None:
        self.warnings.append(message)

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
        def __init__(self, _: Any="") -> None:
            pass
        def load(self, _: Any) -> Any:
            return None
        def start(self) -> None:
            return True
        def stop(self) -> None:
            pass
        def run(self) -> None:
            time.sleep(5.0)
            return {"status": "completed"}

    with patch("web_backend.app.services.sequence.Orchestrator", _BlockingOrchestrator):
        service = SequenceService()
        service._stop_timeout = 0.2

        await service.start_background("seq_test.json", auto_enable=False)
        assert service.is_running()

        with pytest.raises(TimeoutError, match="timed out"):
            await service.stop()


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
# Run config
# ============================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])