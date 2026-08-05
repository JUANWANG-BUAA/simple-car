#!/usr/bin/env python3
from __future__ import annotations
"""Lifecycle tests for SequenceService run/stop semantics."""
from typing import Any

import asyncio
import sys
import threading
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
        self._release = threading.Event()

    def load(self, _sequence_file: str) -> Any:
        return None

    def start(self) -> None:
        return True

    def stop(self) -> None:
        # Ignore stop to simulate a stuck backend task.
        self._stopped = True

    def run(self) -> None:
        # 阻塞等待测试清理时释放，避免 executor 线程拖住 pytest 退出
        self._release.wait(timeout=2.0)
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
    # 释放卡死的 run()，让 executor 线程立即退出（否则 pytest 退出时阻塞 ~1s）
    orch = service._orchestrator
    if orch is not None and getattr(orch, "_release", None) is not None:
        orch._release.set()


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


class _RecordingOrchestrator:
    """记录 load 调用，供 run() 复用编排器分支测试。"""

    instances = 0

    def __init__(self, _sequence_file: str) -> None:
        type(self).instances += 1
        self.loaded: list[str] = []

    def load(self, sequence_file: str) -> None:
        self.loaded.append(sequence_file)

    def start(self) -> bool:
        return True

    def stop(self) -> None:
        pass

    def run(self) -> dict[str, Any]:
        return {"status": "completed", "message": "done"}


class _ExplodingOrchestrator:
    def __init__(self, _sequence_file: str) -> None:
        pass

    def load(self, _sequence_file: str) -> None:
        pass

    def start(self) -> bool:
        return True

    def stop(self) -> None:
        pass

    def run(self) -> None:
        raise RuntimeError("orchestrator boom")


class _CooperativeOrchestrator:
    """run 循环直到 stop() 被调用，用于 stop fallback 正常退出路径。"""

    def __init__(self, _sequence_file: str) -> None:
        self._stopped = False

    def load(self, _sequence_file: str) -> None:
        pass

    def start(self) -> bool:
        return True

    def stop(self) -> None:
        self._stopped = True

    def run(self) -> dict[str, Any]:
        while not self._stopped:
            time.sleep(0.01)
        return {"status": "stopped", "message": "Sequence stopped"}


@pytest.mark.asyncio
async def test_current_file_tracks_lifecycle(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        "web_backend.app.services.sequence.Orchestrator",
        _FastOrchestrator,
    )
    service = SequenceService()
    assert service.current_file() is None
    await service.start_background("seq_demo.json", auto_enable=False)
    assert service.current_file() == "seq_demo.json"
    await asyncio.sleep(0.05)
    assert service.current_file() is None


@pytest.mark.asyncio
async def test_run_rejects_when_already_running(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        "web_backend.app.services.sequence.Orchestrator",
        _FastOrchestrator,
    )
    service = SequenceService()
    service._running = True
    with pytest.raises(RuntimeError, match="already running"):
        await service.run("seq_demo.json", auto_enable=False)


@pytest.mark.asyncio
async def test_sync_callback_returning_coroutine_is_awaited(monkeypatch: pytest.MonkeyPatch) -> None:
    """普通函数返回协程的回调同样被 await（_notify_status 双路径）。"""
    monkeypatch.setattr(
        "web_backend.app.services.sequence.Orchestrator",
        _FastOrchestrator,
    )
    service = SequenceService()
    results: list[dict[str, Any]] = []

    async def coro(payload: dict[str, Any]) -> None:
        results.append(payload)

    def callback(payload: dict[str, Any]) -> Any:
        return coro(payload)

    await service.run("seq_demo.json", auto_enable=False, status_callback=callback)

    assert any(item.get("status") == "running" for item in results)
    assert any(item.get("status") == "completed" for item in results)


@pytest.mark.asyncio
async def test_run_reuses_orchestrator_via_load(monkeypatch: pytest.MonkeyPatch) -> None:
    """第二次 run() 复用编排器实例并走 load() 分支。"""
    _RecordingOrchestrator.instances = 0
    monkeypatch.setattr(
        "web_backend.app.services.sequence.Orchestrator",
        _RecordingOrchestrator,
    )
    service = SequenceService()
    await service.run("seq_a.json", auto_enable=False)
    await service.run("seq_b.json", auto_enable=False)

    assert _RecordingOrchestrator.instances == 1
    assert service._orchestrator is not None
    assert service._orchestrator.loaded == ["seq_b.json"]


@pytest.mark.asyncio
async def test_run_exception_notifies_error_status_and_raises(monkeypatch: pytest.MonkeyPatch) -> None:
    """run() 内编排器异常：通知 error 状态后重新抛出。"""
    monkeypatch.setattr(
        "web_backend.app.services.sequence.Orchestrator",
        _ExplodingOrchestrator,
    )
    service = SequenceService()
    results: list[dict[str, Any]] = []

    with pytest.raises(RuntimeError, match="orchestrator boom"):
        await service.run("seq_demo.json", auto_enable=False, status_callback=results.append)

    assert results[-1]["status"] == "error"
    assert "orchestrator boom" in results[-1]["error"]
    assert service.is_running() is False
    assert service.current_file() is None


@pytest.mark.asyncio
async def test_stop_timeout_logs_error_with_logger(monkeypatch: pytest.MonkeyPatch) -> None:
    """stop() 超时路径在配置 logger 时记录错误。"""
    monkeypatch.setattr(
        "web_backend.app.services.sequence.Orchestrator",
        _NonStoppingOrchestrator,
    )
    service = SequenceService()
    service._stop_timeout = 0.05
    logger = _ListLogger()
    service.set_logger(logger)

    started = await service.start_background("seq_demo.json", auto_enable=False)
    assert started is True
    await asyncio.sleep(0.01)

    with pytest.raises(TimeoutError, match="timed out"):
        await service.stop()
    assert any("timed out" in message for message in logger.errors)

    # 与既有超时测试一致的清理逻辑
    if service._task and not service._task.done():
        service._task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await service._task
    orch = service._orchestrator
    if orch is not None and getattr(orch, "_release", None) is not None:
        orch._release.set()


@pytest.mark.asyncio
async def test_stop_fallback_path_without_task_times_out(monkeypatch: pytest.MonkeyPatch) -> None:
    """直接 run()（无 _task）时 stop() 走 fallback 轮询并在超时后抛错。"""
    monkeypatch.setattr(
        "web_backend.app.services.sequence.Orchestrator",
        _NonStoppingOrchestrator,
    )
    service = SequenceService()
    service._stop_timeout = 0.05
    logger = _ListLogger()
    service.set_logger(logger)

    run_task = asyncio.create_task(service.run("seq_demo.json", auto_enable=False))
    await asyncio.sleep(0.01)

    with pytest.raises(TimeoutError, match="timed out"):
        await service.stop()
    assert any("timed out" in message for message in logger.errors)

    orch = service._orchestrator
    if orch is not None and getattr(orch, "_release", None) is not None:
        orch._release.set()
    await run_task


@pytest.mark.asyncio
async def test_stop_fallback_path_waits_for_completion(monkeypatch: pytest.MonkeyPatch) -> None:
    """直接 run() 场景下 stop() 后任务正常结束，fallback 轮询正常退出不抛错。"""
    monkeypatch.setattr(
        "web_backend.app.services.sequence.Orchestrator",
        _CooperativeOrchestrator,
    )
    service = SequenceService()

    run_task = asyncio.create_task(service.run("seq_demo.json", auto_enable=False))
    await asyncio.sleep(0.01)
    await service.stop()
    await run_task

    assert service.is_running() is False