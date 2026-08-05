from __future__ import annotations
"""Tests for CallbackBroadcastService base class."""
from typing import Any

import asyncio
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from web_backend.app.services._broadcast_base import CallbackBroadcastService  # noqa: E402


@pytest.mark.asyncio
async def test_no_ops_when_no_callbacks() -> None:
    svc = CallbackBroadcastService[int](
        interval=0.01, callback_error_message="cb_err",
        loop_error_message="loop_err", error_backoff=0.05)

    async def producer() -> Any:
        return 42

    svc.start(producer)
    await asyncio.sleep(0.03)
    await svc.stop()


@pytest.mark.asyncio
async def test_calls_registered_callback() -> None:
    svc = CallbackBroadcastService[int](
        interval=0.01, callback_error_message="cb_err",
        loop_error_message="loop_err", error_backoff=0.05)
    received = []

    def cb(value: Any) -> None:
        received.append(value)

    svc.register_callback(cb)

    async def producer() -> Any:
        return 42

    svc.start(producer)
    await asyncio.sleep(0.03)
    await svc.stop()

    assert len(received) >= 1
    assert received[0] == 42


@pytest.mark.asyncio
async def test_multiple_callbacks_all_called() -> None:
    svc = CallbackBroadcastService[int](
        interval=0.01, callback_error_message="cb_err",
        loop_error_message="loop_err", error_backoff=0.05)
    results = []

    for i in range(3):
        def make_cb(idx: Any) -> Any:
            def cb(value: Any) -> None:
                results.append((idx, value))
            return cb
        svc.register_callback(make_cb(i))

    async def producer() -> Any:
        return 42

    svc.start(producer)
    await asyncio.sleep(0.03)
    await svc.stop()

    assert len(results) >= 3
    for _, val in results:
        assert val == 42


@pytest.mark.asyncio
async def test_unregister_callback() -> None:
    svc = CallbackBroadcastService[int](
        interval=0.01, callback_error_message="cb_err",
        loop_error_message="loop_err", error_backoff=0.05)
    received = []

    def cb1(value: Any) -> None:
        received.append(("cb1", value))

    def cb2(value: Any) -> None:
        received.append(("cb2", value))

    svc.register_callback(cb1)
    svc.register_callback(cb2)
    svc.unregister_callback(cb1)

    async def producer() -> Any:
        return 42

    svc.start(producer)
    await asyncio.sleep(0.03)
    await svc.stop()

    assert all(name == "cb2" for name, _ in received)


@pytest.mark.asyncio
async def test_error_isolation() -> None:
    """A callback that raises should not prevent other callbacks from running."""
    svc = CallbackBroadcastService[int](
        interval=0.01, callback_error_message="cb_err",
        loop_error_message="loop_err", error_backoff=0.05)
    ok_called = []

    def bad_cb(value: Any) -> None:
        raise RuntimeError("callback error")

    def ok_cb(value: Any) -> None:
        ok_called.append(value)

    svc.register_callback(bad_cb)
    svc.register_callback(ok_cb)

    async def producer() -> Any:
        return 42

    svc.start(producer)
    await asyncio.sleep(0.03)
    await svc.stop()

    assert len(ok_called) >= 1


@pytest.mark.asyncio
async def test_start_cancels_previous_task() -> None:
    svc = CallbackBroadcastService[int](
        interval=0.02, callback_error_message="cb_err",
        loop_error_message="loop_err", error_backoff=0.05)

    async def producer() -> Any:
        return 1

    t1 = svc.start(producer)
    t2 = svc.start(producer)
    assert t1 is not t2
    await svc.stop()


@pytest.mark.asyncio
async def test_stop_idempotent() -> None:
    svc = CallbackBroadcastService[int](
        interval=0.05, callback_error_message="cb_err",
        loop_error_message="loop_err", error_backoff=0.05)

    async def producer() -> Any:
        return 42

    svc.start(producer)
    await svc.stop()
    await svc.stop()  # Should be a no-op


@pytest.mark.asyncio
async def test_async_callback_support() -> None:
    """Test that async callbacks are properly awaited."""
    svc = CallbackBroadcastService[int](
        interval=0.01, callback_error_message="cb_err",
        loop_error_message="loop_err", error_backoff=0.05)
    results = []

    async def async_cb(value: Any) -> None:
        results.append(value)

    svc.register_callback(async_cb)

    async def producer() -> Any:
        return 99

    svc.start(producer)
    await asyncio.sleep(0.03)
    await svc.stop()

    assert len(results) >= 1
    assert results[0] == 99


@pytest.mark.asyncio
async def test_stop_then_restart_resumes_broadcasting() -> None:
    """stop() 后重新 start() 必须恢复回调投递（stop 只清任务句柄，不清回调）。"""
    svc = CallbackBroadcastService[int](
        interval=0.01, callback_error_message="cb_err",
        loop_error_message="loop_err", error_backoff=0.05)
    received = []

    def cb(value: Any) -> None:
        received.append(value)

    svc.register_callback(cb)

    async def producer() -> Any:
        return 42

    svc.start(producer)
    await asyncio.sleep(0.03)
    await svc.stop()

    svc.start(producer)
    await asyncio.sleep(0.03)
    await svc.stop()

    assert len(received) >= 2


@pytest.mark.asyncio
async def test_loop_error_backoff_and_recovery() -> None:
    """producer 抛异常后进入退避重试，恢复后继续投递。"""
    from types import SimpleNamespace

    svc = CallbackBroadcastService[int](
        interval=0.01, callback_error_message="cb_err",
        loop_error_message="loop_err", error_backoff=0.02)
    logger_errors = []
    calls = {"n": 0}
    received = []

    async def producer() -> int:
        calls["n"] += 1
        if calls["n"] == 1:
            raise RuntimeError("producer boom")
        return 42

    svc.register_callback(received.append)
    svc.start(producer, logger=SimpleNamespace(error=logger_errors.append))
    await asyncio.sleep(0.08)
    await svc.stop()

    assert any("loop_err" in e and "producer boom" in e for e in logger_errors)
    assert 42 in received


@pytest.mark.asyncio
async def test_sync_callback_error_logged() -> None:
    """同步回调抛异常被记录，不影响广播循环。"""
    from types import SimpleNamespace

    svc = CallbackBroadcastService[int](
        interval=0.01, callback_error_message="cb_err",
        loop_error_message="loop_err", error_backoff=0.02)
    logger_errors = []

    def bad_cb(_value: int) -> None:
        raise RuntimeError("sync cb boom")

    svc.register_callback(bad_cb)

    async def producer() -> int:
        return 42

    svc.start(producer, logger=SimpleNamespace(error=logger_errors.append))
    await asyncio.sleep(0.03)
    await svc.stop()

    assert any("cb_err" in e and "sync cb boom" in e for e in logger_errors)


@pytest.mark.asyncio
async def test_async_callback_error_logged() -> None:
    """异步回调抛异常经 gather 捕获后记录。"""
    from types import SimpleNamespace

    svc = CallbackBroadcastService[int](
        interval=0.01, callback_error_message="cb_err",
        loop_error_message="loop_err", error_backoff=0.02)
    logger_errors = []

    async def bad_cb(_value: int) -> None:
        raise RuntimeError("async cb boom")

    svc.register_callback(bad_cb)

    async def producer() -> int:
        return 42

    svc.start(producer, logger=SimpleNamespace(error=logger_errors.append))
    await asyncio.sleep(0.03)
    await svc.stop()

    assert any("cb_err" in e and "async cb boom" in e for e in logger_errors)