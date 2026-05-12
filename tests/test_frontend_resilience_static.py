#!/usr/bin/env python3
"""Static regression checks for frontend runtime resilience guards."""

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_websocket_emit_isolates_handler_exceptions():
    source = (ROOT / "web_frontend" / "src" / "utils" / "websocket.ts").read_text(encoding="utf-8")

    assert "handlers.slice().forEach" in source
    assert "try {" in source
    assert "handler(data)" in source
    assert "WebSocket handler failed" in source


def test_vue_app_has_global_error_boundaries():
    source = (ROOT / "web_frontend" / "src" / "main.ts").read_text(encoding="utf-8")

    assert "app.config.errorHandler" in source
    assert "window.addEventListener('error'" in source
    assert "window.addEventListener('unhandledrejection'" in source


def test_log_stream_view_uses_paged_history_and_incremental_websocket():
    source = (ROOT / "web_frontend" / "src" / "views" / "LogStreamView.vue").read_text(encoding="utf-8")

    assert "/api/log-stream?lines=" in source
    assert "history_limit" in source
    assert "logStore.replaceLogs" in source
    assert "logStore.appendOlderLogs" in source
