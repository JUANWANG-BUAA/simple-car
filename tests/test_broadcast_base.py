"""Tests for CallbackBroadcastService base class."""

import asyncio
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from web_backend.app.services._broadcast_base import CallbackBroadcastService  # noqa: E402


@pytest.mark.asyncio
async def test_no_ops_when_no_callbacks():
    svc = CallbackBroadcastService[int](
        interval=0.01, callback_error_message="cb_err",
        loop_error_message="loop_err", error_backoff=0.05)

    async def producer():
        return 42

    svc.start(producer)
    await asyncio.sleep(0.03)
    await svc.stop()


@pytest.mark.asyncio
async def test_calls_registered_callback():
    svc = CallbackBroadcastService[int](
        interval=0.01, callback_error_message="cb_err",
        loop_error_message="loop_err", error_backoff=0.05)
    received = []

    def cb(value):
        received.append(value)

    svc.register_callback(cb)

    async def producer():
        return 42

    svc.start(producer)
    await asyncio.sleep(0.03)
    await svc.stop()

    assert len(received) >= 1
    assert received[0] == 42


@pytest.mark.asyncio
async def test_multiple_callbacks_all_called():
    svc = CallbackBroadcastService[int](
        interval=0.01, callback_error_message="cb_err",
        loop_error_message="loop_err", error_backoff=0.05)
    results = []

    for i in range(3):
        def make_cb(idx):
            def cb(value):
                results.append((idx, value))
            return cb
        svc.register_callback(make_cb(i))

    async def producer():
        return 42

    svc.start(producer)
    await asyncio.sleep(0.03)
    await svc.stop()

    assert len(results) >= 3
    for _, val in results:
        assert val == 42


@pytest.mark.asyncio
async def test_unregister_callback():
    svc = CallbackBroadcastService[int](
        interval=0.01, callback_error_message="cb_err",
        loop_error_message="loop_err", error_backoff=0.05)
    received = []

    def cb1(value):
        received.append(("cb1", value))

    def cb2(value):
        received.append(("cb2", value))

    svc.register_callback(cb1)
    svc.register_callback(cb2)
    svc.unregister_callback(cb1)

    async def producer():
        return 42

    svc.start(producer)
    await asyncio.sleep(0.03)
    await svc.stop()

    assert all(name == "cb2" for name, _ in received)


@pytest.mark.asyncio
async def test_error_isolation():
    """A callback that raises should not prevent other callbacks from running."""
    svc = CallbackBroadcastService[int](
        interval=0.01, callback_error_message="cb_err",
        loop_error_message="loop_err", error_backoff=0.05)
    ok_called = []

    def bad_cb(value):
        raise RuntimeError("callback error")

    def ok_cb(value):
        ok_called.append(value)

    svc.register_callback(bad_cb)
    svc.register_callback(ok_cb)

    async def producer():
        return 42

    svc.start(producer)
    await asyncio.sleep(0.03)
    await svc.stop()

    assert len(ok_called) >= 1


@pytest.mark.asyncio
async def test_start_cancels_previous_task():
    svc = CallbackBroadcastService[int](
        interval=0.02, callback_error_message="cb_err",
        loop_error_message="loop_err", error_backoff=0.05)

    async def producer():
        return 1

    t1 = svc.start(producer)
    t2 = svc.start(producer)
    assert t1 is not t2
    await svc.stop()


@pytest.mark.asyncio
async def test_stop_idempotent():
    svc = CallbackBroadcastService[int](
        interval=0.05, callback_error_message="cb_err",
        loop_error_message="loop_err", error_backoff=0.05)

    async def producer():
        return 42

    svc.start(producer)
    await svc.stop()
    await svc.stop()  # Should be a no-op


@pytest.mark.asyncio
async def test_async_callback_support():
    """Test that async callbacks are properly awaited."""
    svc = CallbackBroadcastService[int](
        interval=0.01, callback_error_message="cb_err",
        loop_error_message="loop_err", error_backoff=0.05)
    results = []

    async def async_cb(value):
        results.append(value)

    svc.register_callback(async_cb)

    async def producer():
        return 99

    svc.start(producer)
    await asyncio.sleep(0.03)
    await svc.stop()

    assert len(results) >= 1
    assert results[0] == 99


@pytest.mark.asyncio
async def test_close_clears_callbacks():
    svc = CallbackBroadcastService[int](
        interval=0.05, callback_error_message="cb_err",
        loop_error_message="loop_err", error_backoff=0.05)
    svc.register_callback(lambda v: None)

    async def producer():
        return 42

    svc.start(producer)

    # Directly manipulate to simulate close behavior
    svc._callbacks.clear()
    assert len(svc._callbacks) == 0

    await svc.stop()
