#!/usr/bin/env python3
from __future__ import annotations
"""Software-only runtime stress tests.

These tests intentionally avoid real CAN, ROS, and device startup. They stress
the backend control plane, state plane, callback isolation, and executor locks
with bounded loops that are safe for normal pytest runs.
"""
from typing import Any

import asyncio
import sys
import threading
import time
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from web_backend.app.api import websocket as ws_api  # noqa: E402
from web_backend.app.core.hardware import HardwareManager  # noqa: E402
from web_backend.app.services._broadcast_base import CallbackBroadcastService  # noqa: E402
from web_backend.app.services.sequence import SequenceService  # noqa: E402


class _FakeState:
    def to_dict(self) -> Any:
        return {"gimbal": {}, "lift": {}, "chassis": {}}


class _FakeCommandManager:
    def __init__(self) -> None:
        self.personal_messages = []

    async def send_personal(self, websocket: Any, message: Any) -> None:
        self.personal_messages.append((websocket, message))


class _Logger:
    def __init__(self) -> None:
        self.errors = []
        self.warnings = []

    def error(self, message: Any) -> None:
        self.errors.append(message)

    def warning(self, message: Any) -> None:
        self.warnings.append(message)


class _ModuleLogger:
    def __init__(self) -> None:
        self.hardware = _Logger()

    def module(self, _name: str) -> Any:
        return self.hardware


class _StoppableOrchestrator:
    def __init__(self, _sequence_file: str) -> None:
        self._stopped = threading.Event()

    def load(self, _sequence_file: str) -> Any:
        return None

    def start(self) -> None:
        return True

    def stop(self) -> None:
        self._stopped.set()

    def run(self) -> None:
        while not self._stopped.wait(timeout=0.001):
            pass
        return {"status": "stopped", "message": "Sequence stopped"}


def _make_executor_only_hardware_manager() -> HardwareManager:
    manager = object.__new__(HardwareManager)
    manager._operation_lock = None
    manager._operation_lock_loop = None
    manager._exec_timeout = 1.0
    manager._logger = None
    return manager


@pytest.mark.asyncio
async def test_repeated_api_state_requests_stay_stable(monkeypatch: pytest.MonkeyPatch) -> None:
    """Repeated state polling should not require real hardware or leak failures."""
    import httpx
    from fastapi import FastAPI
    from web_backend.app.api import http as http_api

    hardware = MagicMock()
    hardware.get_state = AsyncMock(return_value=_FakeState())
    hardware.get_hardware_runtime.return_value = {
        "mode": "simulation",
        "degraded": False,
        "degraded_subsystems": [],
    }
    monkeypatch.setattr(http_api, "get_hardware_manager", lambda: hardware)

    app = FastAPI()
    app.include_router(http_api.router)

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        for _ in range(75):
            response = await client.get("/api/state")
            assert response.status_code == 200
            payload = response.json()
            assert payload["hardware_mode"]["mode"] == "simulation"

    assert hardware.get_state.await_count == 75


@pytest.mark.asyncio
async def test_websocket_command_error_path_survives_repeated_failures(monkeypatch: pytest.MonkeyPatch) -> None:
    """Command failures should return errors repeatedly without breaking dispatch."""
    manager = _FakeCommandManager()
    logger = _Logger()
    hardware = SimpleNamespace(gimbal_home=AsyncMock(side_effect=RuntimeError("boom")))
    websocket = object()

    old_manager = ws_api.manager
    old_hardware = ws_api.hardware
    try:
        ws_api.manager = manager
        ws_api.hardware = hardware
        monkeypatch.setattr(ws_api, "get_backend_logger", lambda: logger)

        for _ in range(40):
            await ws_api.handle_command(websocket, {"type": "gimbal.home", "data": {}})

        assert hardware.gimbal_home.await_count == 40
        assert len(manager.personal_messages) == 40
        assert all(
            # 内部异常详情不外泄，统一返回通用错误文案
            message == {"type": "error", "data": {"message": "Command failed"}}
            for _, message in manager.personal_messages
        )
        assert len(logger.errors) == 40
    finally:
        ws_api.manager = old_manager
        ws_api.hardware = old_hardware


@pytest.mark.asyncio
async def test_sequence_service_survives_repeated_start_stop_cycles(monkeypatch: pytest.MonkeyPatch) -> None:
    """Rapid sequence start/stop cycles should leave the service reusable."""
    monkeypatch.setattr(
        "web_backend.app.services.sequence.Orchestrator",
        _StoppableOrchestrator,
    )
    service = SequenceService()

    for index in range(20):
        started = await service.start_background(f"seq_stress_{index}.json", auto_enable=False)
        assert started is True
        await asyncio.sleep(0.005)
        await service.stop()
        assert service.is_running() is False
        assert service.current_file() is None


@pytest.mark.asyncio
async def test_hardware_executor_serializes_concurrent_commands() -> None:
    """The shared operation lock should serialize normal hardware commands."""
    manager = _make_executor_only_hardware_manager()
    state = {"active": 0, "max_active": 0, "calls": 0}
    state_lock = threading.Lock()

    def blocking_command() -> Any:
        with state_lock:
            state["active"] += 1
            state["calls"] += 1
            state["max_active"] = max(state["max_active"], state["active"])
        time.sleep(0.002)
        with state_lock:
            state["active"] -= 1
        return True

    results = await asyncio.gather(
        *[
            manager._exec_async(blocking_command, op_name=f"stress_command_{index}")
            for index in range(30)
        ]
    )

    assert results == [True] * 30
    assert state["calls"] == 30
    assert state["max_active"] == 1


@pytest.mark.asyncio
async def test_hardware_executor_logs_late_completion_after_timeout() -> None:
    """Timeouts must be visible, including delayed completion of the worker thread."""
    manager = _make_executor_only_hardware_manager()
    logger = _ModuleLogger()
    manager._logger = logger
    completed = threading.Event()

    def slow_operation() -> Any:
        time.sleep(0.05)
        completed.set()
        return "late"

    with pytest.raises(TimeoutError, match="slow_op timed out"):
        await manager._run_blocking(slow_operation, timeout=0.01, op_name="slow_op")

    assert logger.hardware.errors == ["slow_op timed out after 0.0s"]
    assert completed.wait(timeout=1.0)

    for _ in range(20):
        if logger.hardware.warnings:
            break
        await asyncio.sleep(0.01)

    assert logger.hardware.warnings == ["slow_op completed after timeout"]


@pytest.mark.asyncio
async def test_broadcast_loop_keeps_running_through_repeated_callback_errors() -> None:
    """Bad subscribers must not prevent good subscribers from receiving updates."""
    service = CallbackBroadcastService[int](
        interval=0.001,
        callback_error_message="callback failed",
        loop_error_message="loop failed",
        error_backoff=0.001,
    )
    logger = _Logger()
    received = []
    counter = {"value": 0}

    def bad_callback(_payload: Any) -> None:
        raise RuntimeError("subscriber boom")

    def good_callback(payload: Any) -> None:
        received.append(payload)

    async def producer() -> Any:
        counter["value"] += 1
        return counter["value"]

    service.register_callback(bad_callback)
    service.register_callback(good_callback)
    service.start(producer, logger=logger)
    deadline = asyncio.get_running_loop().time() + 0.5
    while len(received) < 10 and asyncio.get_running_loop().time() < deadline:
        await asyncio.sleep(0.005)
    await service.stop()

    assert len(received) >= 10
    assert len(logger.errors) >= 10
    assert all("callback failed" in message for message in logger.errors)