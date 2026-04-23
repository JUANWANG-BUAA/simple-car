import asyncio
import threading
import time
from types import SimpleNamespace
import sys
from pathlib import Path

import pytest
from fastapi import HTTPException

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from lift.config import ControlParams
from lift.controller import LiftController
from web_backend.app.core import cleanup
from web_backend.app.core.hardware import HardwareManager
from web_backend.app.main import _get_allowed_origins, _resolve_static_asset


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
async def test_exec_async_times_out_blocking_call():
    manager = _build_manager()

    def slow_call():
        time.sleep(0.2)

    with pytest.raises(TimeoutError):
        await manager._exec_async(slow_call, timeout=0.01, op_name="slow_call")


@pytest.mark.asyncio
async def test_emergency_stop_bypasses_operation_lock():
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


def test_request_shutdown_is_single_owner():
    manager = _build_manager()

    assert manager.request_shutdown() is True
    assert manager.request_shutdown() is False


def test_signal_handler_only_requests_shutdown(monkeypatch):
    called = []
    monkeypatch.setattr(cleanup, "_cleanup_func", lambda: called.append("requested"))
    cleanup._shutdown_requested.clear()

    with pytest.raises(KeyboardInterrupt):
        cleanup._signal_handler(cleanup.signal.SIGINT, None)

    assert cleanup.shutdown_requested() is True
    assert called == ["requested"]
    cleanup._shutdown_requested.clear()


def test_resolve_static_asset_rejects_path_traversal(monkeypatch):
    monkeypatch.setattr("web_backend.app.main.static_path", Path(__file__).resolve().parents[1] / "web_backend" / "app" / "static")

    with pytest.raises(HTTPException) as exc_info:
        _resolve_static_asset("../secret.txt")

    assert exc_info.value.status_code == 403


def test_get_allowed_origins_defaults_and_env(monkeypatch):
    monkeypatch.delenv("SIMPLECAR_ALLOWED_ORIGINS", raising=False)
    defaults = _get_allowed_origins()
    assert "http://localhost:5173" in defaults

    monkeypatch.setenv("SIMPLECAR_ALLOWED_ORIGINS", "http://a.test, http://b.test ")
    assert _get_allowed_origins() == ["http://a.test", "http://b.test"]


def test_lift_query_returns_on_response_event_without_fixed_sleep():
    ctrl = object.__new__(LiftController)
    ctrl.simulation = False
    ctrl._lock = threading.RLock()
    ctrl._running = threading.Event()
    ctrl._running.set()
    ctrl._position = 123456
    ctrl._query_response_event = threading.Event()

    def delayed_response(*_args, **_kwargs):
        def _wake():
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
