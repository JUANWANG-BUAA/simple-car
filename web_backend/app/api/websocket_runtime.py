"""Runtime helpers shared by websocket API endpoints."""

from __future__ import annotations

import time
from typing import Any

from fastapi import WebSocket

from ..core.auth import extract_bearer_token
from ..core.log_stream import LogStreamBroadcaster


def extract_websocket_token(websocket: WebSocket) -> str | None:
    query_token = websocket.query_params.get("token")
    if query_token:
        return query_token.strip() or None
    return extract_bearer_token(websocket.headers.get("Authorization"))


def get_backend_logger() -> Any | None:
    """Delay import to avoid circular imports with app.main."""
    from ..main import get_backend_logger as _get_logger

    return _get_logger()


def broadcast_ws_log(log_broadcaster: LogStreamBroadcaster, message: str, msg_type: str = "INFO") -> None:
    """Broadcast a colored websocket log line to the realtime log stream."""
    time_str = time.strftime("%H:%M:%S")
    reset = "\x1b[0m"
    dim = "\x1b[2m"
    bold = "\x1b[1m"

    type_colors = {
        "CONNECT": "\x1b[32m",
        "DISCONNECT": "\x1b[31m",
        "ERROR": "\x1b[31m",
        "CMD": "\x1b[36m",
        "INFO": "\x1b[33m",
    }
    type_color = type_colors.get(msg_type, "\x1b[33m")

    formatted = (
        f"{dim}[{time_str}]{reset} "
        f"{bold}\x1b[35m[WebSocket]{reset} "
        f"{type_color}{msg_type:10}{reset} "
        f"{message}"
    )

    log_broadcaster.broadcast(formatted + "\n")
