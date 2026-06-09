from __future__ import annotations
from typing import Any
"""Tests for live log buffering and paginated history replay."""

import asyncio
import sys
from pathlib import Path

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