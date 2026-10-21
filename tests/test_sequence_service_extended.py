from __future__ import annotations
"""Extended tests for SequenceService — edge cases and error paths."""
from typing import Any

import asyncio
import sys
from pathlib import Path
from unittest.mock import MagicMock

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from web_backend.app.services.sequence import SequenceService  # noqa: E402


class _FakeOrchestrator:
    def __init__(self, sequence_file: str) -> None:
        self.file = sequence_file
        self.started = False
        self.stopped = False

    def load(self, sequence_file: str) -> None:
        self.file = sequence_file

    def start(self) -> None:
        self.started = True
        return True

    def stop(self) -> None:
        self.stopped = True

    def run(self) -> None:
        return {"status": "completed", "message": "Sequence completed successfully"}


@pytest.fixture
def service() -> Any:
    return SequenceService()


@pytest.mark.asyncio
async def test_is_running_initially_false(service: SequenceService) -> None:
    assert service.is_running() is False


@pytest.mark.asyncio
async def test_set_logger(service: SequenceService) -> None:
    logger = MagicMock()
    service.set_logger(logger)
    assert service._logger is logger


@pytest.mark.asyncio
async def test_start_background_with_auto_enable(monkeypatch: pytest.MonkeyPatch, service: SequenceService) -> None:
    monkeypatch.setattr(
        "web_backend.app.services.sequence.Orchestrator",
        _FakeOrchestrator,
    )
    started = await service.start_background("seq_test.json", auto_enable=True)
    assert started is True
    await asyncio.sleep(0.15)
    assert service.is_running() is False


@pytest.mark.asyncio
async def test_start_background_prevents_duplicate(monkeypatch: pytest.MonkeyPatch, service: SequenceService) -> None:
    monkeypatch.setattr(
        "web_backend.app.services.sequence.Orchestrator",
        _FakeOrchestrator,
    )
    started1 = await service.start_background("seq_test.json", auto_enable=False)
    assert started1 is True
    started2 = await service.start_background("seq_test.json", auto_enable=False)
    assert started2 is False  # Already running
    await asyncio.sleep(0.15)


@pytest.mark.asyncio
async def test_start_background_with_sync_callback(monkeypatch: pytest.MonkeyPatch, service: SequenceService) -> None:
    monkeypatch.setattr(
        "web_backend.app.services.sequence.Orchestrator",
        _FakeOrchestrator,
    )
    results = []

    def sync_cb(payload: Any) -> None:
        results.append(payload)

    started = await service.start_background("seq_test.json", auto_enable=False, status_callback=sync_cb)
    assert started is True
    await asyncio.sleep(0.15)
    assert [item["status"] for item in results] == ["running", "completed"]
    assert results[0]["running"] is True
    assert results[1]["running"] is False


@pytest.mark.asyncio
async def test_start_background_with_async_callback(monkeypatch: pytest.MonkeyPatch, service: SequenceService) -> None:
    monkeypatch.setattr(
        "web_backend.app.services.sequence.Orchestrator",
        _FakeOrchestrator,
    )
    results = []

    async def async_cb(payload: Any) -> None:
        results.append(payload)

    started = await service.start_background("seq_test.json", auto_enable=False, status_callback=async_cb)
    assert started is True
    await asyncio.sleep(0.15)
    assert [item["status"] for item in results] == ["running", "completed"]
    assert results[0]["running"] is True
    assert results[1]["running"] is False


@pytest.mark.asyncio
async def test_stop_before_start_is_noop(service: SequenceService) -> None:
    await service.stop()
    assert service.is_running() is False


@pytest.mark.asyncio
async def test_on_task_done_handles_exception(service: SequenceService) -> None:
    logger = MagicMock()
    service.set_logger(logger)

    async def failing_task() -> None:
        raise ValueError("test failure")

    task = asyncio.create_task(failing_task())
    service._task = task
    await asyncio.sleep(0.1)

    service._on_task_done(task)
    assert service._task is None
    logger.error.assert_called_once()


@pytest.mark.asyncio
async def test_on_task_done_handles_cancelled(service: SequenceService) -> None:
    async def cancelled_task() -> None:
        raise asyncio.CancelledError()

    task = asyncio.create_task(cancelled_task())
    service._task = task
    await asyncio.sleep(0.1)

    service._on_task_done(task)
    assert service._task is None

@pytest.mark.asyncio
async def test_idle_stop_does_not_cancel_next_run(monkeypatch: pytest.MonkeyPatch, service: SequenceService) -> None:
    monkeypatch.setattr("web_backend.app.services.sequence.Orchestrator", _FakeOrchestrator)
    await service.stop()
    updates: list[dict[str, Any]] = []
    assert await service.start_background("seq_test.json", auto_enable=False, status_callback=updates.append)
    task = service._task
    assert task is not None
    await task
    assert [update["status"] for update in updates] == ["running", "completed"]
