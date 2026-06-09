"""Log stream broadcaster for live backend log fan-out."""

from __future__ import annotations

import asyncio
import threading
from collections import deque
from typing import Any, Callable

from fastapi import WebSocket


class LogStreamBroadcaster:
    """Singleton broadcaster that buffers recent log lines for new clients."""

    _instance: LogStreamBroadcaster | None = None
    _lock = threading.Lock()

    def __new__(cls) -> LogStreamBroadcaster:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialized = False
        return cls._instance

    def __init__(self, max_buffer_size: int = 10000) -> None:
        if self._initialized:
            return

        self._subscribers: set[Callable[[str], None]] = set()
        self._subscribers_lock = threading.Lock()
        self._buffer: deque[str] = deque(maxlen=max_buffer_size)
        self._buffer_lock = threading.Lock()
        self._original_handlers: dict[str, Any] = {}
        self._initialized = True
        self._enabled = False

    def enable(self) -> None:
        self._enabled = True
        import sys

        sys._log_broadcaster = self

    def disable(self) -> None:
        self._enabled = False

    def get_recent_logs(self, limit: int = 200, offset: int = 0) -> dict[str, Any]:
        """Return buffered history in newest-first order."""
        safe_limit = max(1, min(int(limit), 1000))
        safe_offset = max(0, int(offset))
        with self._buffer_lock:
            items = list(self._buffer)

        total = len(items)
        end = max(0, total - safe_offset)
        start = max(0, end - safe_limit)
        chunk = items[start:end]
        return {
            "content": list(reversed(chunk)),
            "limit": safe_limit,
            "offset": safe_offset,
            "total": total,
            "has_more": start > 0,
        }

    def clear_history(self) -> None:
        with self._buffer_lock:
            self._buffer.clear()

    def subscribe(
        self,
        callback: Callable[[str], None],
        *,
        history_limit: int = 0,
        history_offset: int = 0,
    ) -> None:
        with self._subscribers_lock:
            self._subscribers.add(callback)

        if history_limit <= 0:
            return

        safe_limit = max(1, min(int(history_limit), 1000))
        safe_offset = max(0, int(history_offset))
        with self._buffer_lock:
            history = list(self._buffer)

        end = max(0, len(history) - safe_offset)
        start = max(0, end - safe_limit)
        for line in history[start:end]:
            try:
                callback(line)
            except Exception:
                pass

    def unsubscribe(self, callback: Callable[[str], None]) -> None:
        with self._subscribers_lock:
            self._subscribers.discard(callback)

    def broadcast(self, message: str) -> None:
        if not self._enabled:
            return

        with self._buffer_lock:
            self._buffer.append(message)

        with self._subscribers_lock:
            dead_subscribers = set()
            for callback in self._subscribers:
                try:
                    callback(message)
                except Exception:
                    dead_subscribers.add(callback)
            self._subscribers -= dead_subscribers


_broadcaster: LogStreamBroadcaster | None = None


def get_log_broadcaster() -> LogStreamBroadcaster:
    global _broadcaster
    if _broadcaster is None:
        _broadcaster = LogStreamBroadcaster()
    return _broadcaster


class WebSocketLogHandler:
    """Forward buffered and live log messages to a WebSocket client."""

    def __init__(
        self,
        websocket: WebSocket,
        broadcaster: LogStreamBroadcaster | None = None,
        *,
        history_limit: int = 0,
        history_offset: int = 0,
        queue_size: int = 2000,
    ) -> None:
        self.websocket = websocket
        self.broadcaster = broadcaster or get_log_broadcaster()
        self.history_limit = history_limit
        self.history_offset = history_offset
        self._callback: Callable[[str], None] | None = None
        self._message_queue: asyncio.Queue[str] = asyncio.Queue(maxsize=max(10, int(queue_size)))
        self._running: bool = False
        self._sender_task: asyncio.Task[Any] | None = None
        self._loop: asyncio.AbstractEventLoop | None = None

    async def start(self) -> None:
        self._running = True
        self._sender_task = asyncio.create_task(self._sender_loop())
        self._loop = asyncio.get_event_loop()

        def callback(message: str) -> None:
            try:
                self._loop.call_soon_threadsafe(self._enqueue_message, message)
            except Exception:
                pass

        self._callback = callback
        self.broadcaster.subscribe(
            callback,
            history_limit=self.history_limit,
            history_offset=self.history_offset,
        )

    def _enqueue_message(self, message: str) -> None:
        if not self._running:
            return

        if self._message_queue.full():
            try:
                self._message_queue.get_nowait()
            except asyncio.QueueEmpty:
                pass

        try:
            self._message_queue.put_nowait(message)
        except asyncio.QueueFull:
            pass

    async def _sender_loop(self) -> None:
        while self._running:
            try:
                message = await asyncio.wait_for(self._message_queue.get(), timeout=0.5)
                await self._send_safe(message)
            except asyncio.TimeoutError:
                continue
            except Exception:
                break

    async def _send_safe(self, message: str) -> None:
        try:
            await self.websocket.send_text(message)
        except Exception:
            self._running = False

    def stop(self) -> None:
        self._running = False
        if self._sender_task:
            self._sender_task.cancel()
        if self._callback:
            self.broadcaster.unsubscribe(self._callback)
            self._callback = None


class StreamCapture:
    """Mirror stdout/stderr to the broadcaster."""

    def __init__(self, stream: Any, broadcaster: LogStreamBroadcaster | None = None) -> None:
        self.stream = stream
        self.broadcaster = broadcaster or get_log_broadcaster()
        self._line_buffer = ""

    def write(self, data: str) -> None:
        self.stream.write(data)
        self.stream.flush()
        if data:
            self.broadcaster.broadcast(data)

    def flush(self) -> None:
        self.stream.flush()

    def isatty(self) -> bool:
        return self.stream.isatty()


def install_stream_capture() -> None:
    """Install stdout/stderr wrappers that also broadcast output."""
    import sys

    broadcaster = get_log_broadcaster()
    broadcaster.enable()

    if not hasattr(sys, "_original_stdout"):
        sys._original_stdout = sys.stdout
    if not hasattr(sys, "_original_stderr"):
        sys._original_stderr = sys.stderr

    sys.stdout = StreamCapture(sys._original_stdout, broadcaster)
    sys.stderr = StreamCapture(sys._original_stderr, broadcaster)


def uninstall_stream_capture() -> None:
    """Restore original stdout/stderr streams."""
    import sys

    if hasattr(sys, "_original_stdout"):
        sys.stdout = sys._original_stdout
    if hasattr(sys, "_original_stderr"):
        sys.stderr = sys._original_stderr

    broadcaster = get_log_broadcaster()
    broadcaster.disable()
