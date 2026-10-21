from __future__ import annotations
"""Tests for live log buffering and paginated history replay."""

import asyncio
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from web_backend.app.core.log_stream import (  # noqa: E402
    LogStreamBroadcaster,
    WebSocketLogHandler,
)


def _fresh_broadcaster() -> LogStreamBroadcaster:
    broadcaster = LogStreamBroadcaster()
    broadcaster.clear_history()
    with broadcaster._subscribers_lock:
        broadcaster._subscribers.clear()
    broadcaster.enable()
    return broadcaster


def test_get_recent_logs_returns_newest_first_page() -> None:
    broadcaster = _fresh_broadcaster()
    try:
        for i in range(5):
            broadcaster.broadcast(f"line {i}")

        payload = broadcaster.get_recent_logs(limit=2, offset=1)

        assert payload["content"] == ["line 3", "line 2"]
        assert payload["offset"] == 1
        assert payload["limit"] == 2
        assert payload["total"] == 5
        assert payload["has_more"] is True
    finally:
        broadcaster.clear_history()
        broadcaster.disable()


def test_get_recent_logs_limit_zero_returns_empty_history() -> None:
    broadcaster = _fresh_broadcaster()
    try:
        for i in range(3):
            broadcaster.broadcast(f"line {i}")

        payload = broadcaster.get_recent_logs(limit=0)

        assert payload["content"] == []
        assert payload["limit"] == 0
        assert payload["total"] == 3
    finally:
        broadcaster.clear_history()
        broadcaster.disable()


def test_subscribe_skips_history_by_default_but_receives_live_logs() -> None:
    broadcaster = _fresh_broadcaster()
    received = []
    callback = received.append
    try:
        broadcaster.broadcast("history 1")
        broadcaster.broadcast("history 2")

        broadcaster.subscribe(callback)

        assert received == []

        broadcaster.broadcast("live 1")
        assert received == ["live 1"]
    finally:
        broadcaster.unsubscribe(callback)
        broadcaster.clear_history()
        broadcaster.disable()


def test_subscribe_can_replay_tail_history_with_offset() -> None:
    broadcaster = _fresh_broadcaster()
    received = []
    callback = received.append
    try:
        for i in range(5):
            broadcaster.broadcast(f"line {i}")

        broadcaster.subscribe(callback, history_limit=2, history_offset=1)

        assert received == ["line 2", "line 3"]
    finally:
        broadcaster.unsubscribe(callback)
        broadcaster.clear_history()
        broadcaster.disable()


async def _drain_queue(queue: asyncio.Queue) -> list[str]:
    items = []
    while not queue.empty():
        items.append(queue.get_nowait())
    return items


def test_websocket_log_handler_queue_drops_oldest_when_full() -> None:
    async def _run() -> None:
        handler = WebSocketLogHandler(
            websocket=None,
            broadcaster=_fresh_broadcaster(),
            queue_size=10,
        )
        handler._running = True
        for index in range(11):
            handler._enqueue_message(f"line {index}")
        assert handler._message_queue.qsize() == 10
        assert await _drain_queue(handler._message_queue) == [
            *(f"line {index}" for index in range(1, 11))
        ]

    asyncio.run(_run())


# ============================================================
# 追加覆盖：broadcast 死订阅者清理 / handler 启停 / 发送循环
# ============================================================


def test_broadcast_drops_dead_subscriber_and_keeps_others() -> None:
    broadcaster = _fresh_broadcaster()
    received = []
    try:
        def dead(_message: str) -> None:
            raise RuntimeError("gone")

        def alive(message: str) -> None:
            received.append(message)

        broadcaster.subscribe(dead)
        broadcaster.subscribe(alive)
        broadcaster.broadcast("hello")

        assert received == ["hello"]
        assert dead not in broadcaster._subscribers
        assert alive in broadcaster._subscribers
    finally:
        broadcaster.clear_history()
        broadcaster.disable()


def test_subscribe_history_callback_exception_is_swallowed() -> None:
    broadcaster = _fresh_broadcaster()
    try:
        broadcaster.broadcast("history 1")

        def raise_cb(_message: str) -> None:
            raise RuntimeError("no")

        broadcaster.subscribe(raise_cb, history_limit=1)  # 回放抛异常必须被吞掉
        assert raise_cb in broadcaster._subscribers
    finally:
        broadcaster.unsubscribe(raise_cb)
        broadcaster.clear_history()
        broadcaster.disable()


async def test_handler_start_subscribes_and_forwards() -> None:
    from unittest.mock import AsyncMock, MagicMock

    ws = MagicMock()
    ws.send_text = AsyncMock()
    broadcaster = _fresh_broadcaster()
    handler = WebSocketLogHandler(websocket=ws, broadcaster=broadcaster, history_limit=0)
    try:
        await handler.start()
        assert handler._running
        assert handler._callback in broadcaster._subscribers

        handler._callback("live-1")
        for _ in range(100):
            if ws.send_text.called:
                break
            await asyncio.sleep(0.01)
        ws.send_text.assert_awaited_with("live-1")
    finally:
        handler.stop()
        if handler._sender_task and not handler._sender_task.done():
            await asyncio.gather(handler._sender_task, return_exceptions=True)
        broadcaster.clear_history()
        broadcaster.disable()


async def test_handler_enqueue_when_stopped_is_noop() -> None:
    from unittest.mock import MagicMock

    handler = WebSocketLogHandler(
        websocket=MagicMock(),
        broadcaster=_fresh_broadcaster(),
    )
    handler._running = False
    handler._enqueue_message("x")
    assert handler._message_queue.empty()
    handler.broadcaster.disable()


async def test_handler_enqueue_survives_hostile_queue() -> None:
    """full()==True 且 get_nowait/put_nowait 同时抛异常时，入队必须静默。"""
    from unittest.mock import MagicMock

    class _HostileQueue:
        def full(self) -> bool:
            return True

        def get_nowait(self) -> Any:
            raise asyncio.QueueEmpty

        def put_nowait(self, _message: str) -> None:
            raise asyncio.QueueFull

    handler = WebSocketLogHandler(
        websocket=MagicMock(),
        broadcaster=_fresh_broadcaster(),
    )
    handler._running = True
    handler._message_queue = _HostileQueue()  # type: ignore[assignment]
    handler._enqueue_message("x")  # must not raise
    handler.broadcaster.disable()


async def test_handler_sender_loop_breaks_on_inner_exception() -> None:
    from unittest.mock import MagicMock

    class _RaisingQueue:
        async def get(self) -> Any:
            raise RuntimeError("queue broken")

        def full(self) -> bool:
            return True

        def get_nowait(self) -> Any:
            raise asyncio.QueueEmpty

        def put_nowait(self, _message: str) -> None:
            raise asyncio.QueueFull

    handler = WebSocketLogHandler(
        websocket=MagicMock(),
        broadcaster=_fresh_broadcaster(),
    )
    handler._running = True
    handler._message_queue = _RaisingQueue()  # type: ignore[assignment]
    task = asyncio.create_task(handler._sender_loop())
    await asyncio.wait_for(task, timeout=2.0)  # 内部异常 → break → 正常结束
    assert task.done()
    handler.broadcaster.disable()


async def test_handler_sender_loop_times_out_and_continues() -> None:
    from unittest.mock import MagicMock

    handler = WebSocketLogHandler(
        websocket=MagicMock(),
        broadcaster=_fresh_broadcaster(),
    )
    handler._running = True
    task = asyncio.create_task(handler._sender_loop())
    await asyncio.sleep(0.55)  # 首个 0.5s wait_for 超时后 continue 继续循环
    assert not task.done()
    handler.stop()  # 置位后循环自然退出
    await asyncio.wait_for(task, timeout=2.0)
    assert task.done()
    handler.broadcaster.disable()


async def test_handler_send_failure_stops_running() -> None:
    from unittest.mock import AsyncMock, MagicMock

    ws = MagicMock()
    ws.send_text = AsyncMock(side_effect=RuntimeError("ws closed"))
    broadcaster = _fresh_broadcaster()
    handler = WebSocketLogHandler(websocket=ws, broadcaster=broadcaster)
    try:
        await handler.start()
        handler._enqueue_message("boom")
        for _ in range(100):
            if not handler._running:
                break
            await asyncio.sleep(0.01)
        assert handler._running is False
    finally:
        handler.stop()
        if handler._sender_task and not handler._sender_task.done():
            await asyncio.gather(handler._sender_task, return_exceptions=True)
        broadcaster.clear_history()
        broadcaster.disable()


async def test_handler_stop_unsubscribes_and_cancels() -> None:
    from unittest.mock import MagicMock

    broadcaster = _fresh_broadcaster()
    handler = WebSocketLogHandler(websocket=MagicMock(), broadcaster=broadcaster)
    await handler.start()
    callback = handler._callback
    assert callback in broadcaster._subscribers

    handler.stop()
    assert handler._callback is None
    assert callback not in broadcaster._subscribers
    if handler._sender_task and not handler._sender_task.done():
        await asyncio.gather(handler._sender_task, return_exceptions=True)

    handler.stop()  # 幂等：callback 已清空 → 跳过 unsubscribe
    broadcaster.clear_history()
    broadcaster.disable()


async def test_handler_callback_loop_failure_swallowed() -> None:
    """call_soon_threadsafe 抛异常 → 回调内部吞掉（158-159 防御分支）。"""
    from unittest.mock import MagicMock

    loop = asyncio.get_running_loop()
    broadcaster = _fresh_broadcaster()
    handler = WebSocketLogHandler(websocket=MagicMock(), broadcaster=broadcaster)
    patched = False
    try:
        await handler.start()

        def _raising_schedule(*_args: Any, **_kwargs: Any) -> None:
            raise RuntimeError("loop closed")

        # 回调闭包捕获的是 start() 时的真实事件循环；给该循环挂上会抛错的
        # call_soon_threadsafe 实例属性，才能真正命中回调内的 except 分支
        loop.call_soon_threadsafe = _raising_schedule  # type: ignore[method-assign]
        patched = True
        handler._callback("x")  # must not raise
        assert handler._message_queue.empty()
    finally:
        if patched:
            del loop.call_soon_threadsafe  # 恢复类方法，避免污染事件循环
        handler.stop()
        if handler._sender_task and not handler._sender_task.done():
            await asyncio.gather(handler._sender_task, return_exceptions=True)
        broadcaster.clear_history()
        broadcaster.disable()