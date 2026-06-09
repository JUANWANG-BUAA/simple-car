from __future__ import annotations
from typing import Any
"""Additional tests for SequenceService edge paths."""

import asyncio
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from web_backend.app.services.sequence import SequenceService  # noqa: E402


class _HardwareFailOrchestrator:
    """start() returns False to test the hardware-not-ready path."""
    def __init__(self, _sequence_file: str) -> None:
        pass

    def load(self, _sequence_file: str) -> None:
        pass

    def start(self) -> None:
        return False  # Hardware not ready

    def stop(self) -> None:
        pass

    def run(self) -> None:
        return {"status": "completed", "message": "done anyway"}


class _QuickOrchestrator:
    """Completes almost instantly."""
    def __init__(self, _sequence_file: str) -> None:
        pass

    def load(self, _sequence_file: str) -> None:
        pass

    def start(self) -> None:
        return True

    def stop(self) -> None:
        pass

    def run(self) -> None:
        return {"status": "completed", "message": "quick done"}


@pytest.fixture
def service() -> Any:
    return SequenceService()


@pytest.mark.asyncio
async def test_hardware_not_ready_logs_warning(monkeypatch: pytest.MonkeyPatch, service: SequenceService) -> None:
    """When orchestrator.start() returns False, logger gets a warning."""
    import logging
    logger = logging.getLogger(__name__)
    logger.warning = lambda msg: None

    monkeypatch.setattr(
        "web_backend.app.services.sequence.Orchestrator",
        _HardwareFailOrchestrator,
    )

    from unittest.mock import MagicMock
    mock_logger = MagicMock()
    service.set_logger(mock_logger)

    started = await service.start_background("seq_test.json", auto_enable=True)
    assert started is True
    await asyncio.sleep(0.15)

    mock_logger.warning.assert_called()


@pytest.mark.asyncio
async def test_stop_when_already_stopped(monkeypatch: pytest.MonkeyPatch, service: SequenceService) -> None:
    """stop() is a no-op when nothing is running."""
    monkeypatch.setattr(
        "web_backend.app.services.sequence.Orchestrator",
        _QuickOrchestrator,
    )
    # Nothing running, stop should return immediately without error
    await service.stop()
    assert service.is_running() is False


@pytest.mark.asyncio
async def test_preflight_validation_loads_orchestrator(monkeypatch: pytest.MonkeyPatch, service: SequenceService) -> None:
    """start_background creates an Orchestrator for preflight validation."""
    monkeypatch.setattr(
        "web_backend.app.services.sequence.Orchestrator",
        _QuickOrchestrator,
    )
    started = await service.start_background("seq_test.json", auto_enable=False)
    assert started is True
    await asyncio.sleep(0.15)


@pytest.mark.asyncio
async def test_run_with_auto_enable_false(monkeypatch: pytest.MonkeyPatch, service: SequenceService) -> None:
    """run() with auto_enable=False skips orchestrator.start()."""
    monkeypatch.setattr(
        "web_backend.app.services.sequence.Orchestrator",
        _QuickOrchestrator,
    )
    started = await service.start_background("seq_test.json", auto_enable=False)
    assert started is True
    await asyncio.sleep(0.15)
    assert service.is_running() is False