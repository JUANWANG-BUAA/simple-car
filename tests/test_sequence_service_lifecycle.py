#!/usr/bin/env python3
from __future__ import annotations
"""Lifecycle tests for SequenceService run/stop semantics."""
from typing import Any

import asyncio
import sys
import time
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from web_backend.app.services.sequence import SequenceService


class _StoppableOrchestrator:
    def __init__(self, _sequence_file: str) -> None:
        self._stopped = False

    def load(self, _sequence_file: str) -> Any:
        return None

    def start(self) -> None:
        return True

    def stop(self) -> None:
        self._stopped = True

    def run(self) -> None:
        while not self._stopped:
            time.sleep(0.01)
        return {"status": "stopped", "message": "Sequence stopped"}


class _NonStoppingOrchestrator:
    def __init__(self, _sequence_file: str) -> None:
        self._stopped = False

    def load(self, _sequence_file: str) -> Any:
        return None

    def start(self) -> None:
        return True

    def stop(self) -> None:
        # Ignore stop to simulate a stuck backend task.
        self._stopped = True

    def run(self) -> None:
        time.sleep(1.0)
        return {"status": "completed", "message": "done"}


class _FastOrchestrator:
    def __init__(self, _sequence_file: str) -> None:
        pass

    def load(self, _sequence_file: str) -> Any:
        return None

    def start(self) -> None:
        return True

    def stop(self) -> None:
        pass

    def run(self) -> None:
        return {"status": "completed", "message": "done"}


class _ListLogger:
    def __init__(self) -> None:
        self.errors = []

    def error(self, message: Any) -> None:
        self.errors.append(message)


@pytest.mark.asyncio
async def test_sequence_service_stop_waits_until_task_done(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        "web_backend.app.services.sequence.Orchestrator",
        _StoppableOrchestrator,
    )
    service = SequenceService()
    started = await service.start_background("seq_demo.json", auto_enable=False)
    assert started is True

    await asyncio.sleep(0.05)
    assert service.is_running() is True

    await service.stop()
    assert service.is_running() is False

    # run/stop/run should be accepted after previous task is actually finished.
    started_again = await service.start_background("seq_demo.json", auto_enable=False)
    assert started_again is True
    await service.stop()


@pytest.mark.asyncio
async def test_sequence_service_stop_raises_timeout_when_task_stuck(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        "web_backend.app.services.sequence.Orchestrator",
        _NonStoppingOrchestrator,
    )
    service = SequenceService()
    service._stop_timeout = 0.05
    started = await service.start_background("seq_demo.json", auto_enable=False)
    assert started is True

    await asyncio.sleep(0.01)

    with pytest.raises(TimeoutError, match="timed out"):
        await service.stop()

    # Cleanup test task to avoid leaking pending tasks in test process.
    if service._task and not service._task.done():
        service._task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await service._task


@pytest.mark.asyncio
async def test_sequence_status_callback_failure_is_logged_not_fatal(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        "web_backend.app.services.sequence.Orchestrator",
        _FastOrchestrator,
    )
    service = SequenceService()
    logger = _ListLogger()
    service.set_logger(logger)

    def failing_callback(_payload: Any) -> None:
        raise RuntimeError("callback boom")

    await service.run("seq_demo.json", auto_enable=False, status_callback=failing_callback)

    assert service.is_running() is False
    assert logger.errors
    assert "Sequence status callback failed: callback boom" in logger.errors[0]


@pytest.mark.asyncio
async def test_sequence_async_status_callback_failure_is_logged_not_fatal(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        "web_backend.app.services.sequence.Orchestrator",
        _FastOrchestrator,
    )
    service = SequenceService()
    logger = _ListLogger()
    service.set_logger(logger)

    async def failing_callback(_payload: Any) -> None:
        raise RuntimeError("async callback boom")

    await service.run("seq_demo.json", auto_enable=False, status_callback=failing_callback)

    assert service.is_running() is False
    assert any("async callback boom" in message for message in logger.errors)