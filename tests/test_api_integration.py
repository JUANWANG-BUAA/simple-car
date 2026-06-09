from __future__ import annotations
"""FastAPI integration tests — HTTP endpoints, WebSocket lifecycle, auth."""
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch
from typing import Any

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


# ---------------------------------------------------------------------------
# Build a test app that re-uses the real routers but avoids hardware init
# ---------------------------------------------------------------------------
@pytest.fixture(scope="module")
def mock_hardware() -> Any:
    hw = MagicMock()
    hw.get_state = AsyncMock()
    hw.emergency_stop = AsyncMock()
    hw.get_log_files = MagicMock(return_value=[])
    hw.read_log_file = MagicMock(return_value=["line1", "line2"])
    hw.get_hardware_runtime = MagicMock(return_value="simulation")
    hw.get_log_service = MagicMock()
    hw.register_callback = MagicMock()
    hw.unregister_callback = MagicMock()
    hw.request_shutdown = MagicMock()

    state = MagicMock()
    state.to_dict.return_value = {"gimbal": {}, "lift": {}, "chassis": {}}
    hw.get_state.return_value = state

    return hw


@pytest.fixture(scope="module")
def test_app(mock_hardware: MagicMock) -> None:
    with patch(
        "web_backend.app.api.http.get_hardware_manager",
        return_value=mock_hardware,
    ), patch(
        "web_backend.app.api.websocket.get_hardware_manager",
        return_value=mock_hardware,
    ), patch(
        "web_backend.app.services.websocket.get_hardware_manager",
        return_value=mock_hardware,
    ):
        from fastapi import FastAPI

        app = FastAPI()

        from fastapi.middleware.cors import CORSMiddleware

        app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_methods=["*"],
            allow_headers=["*"],
        )

        from web_backend.app.api.http import router as http_router  # noqa: E402
        from web_backend.app.api.websocket import router as ws_router  # noqa: E402

        app.include_router(http_router)
        app.include_router(ws_router)
        yield app


# ---------------------------------------------------------------------------
# HTTP endpoint tests using httpx.AsyncClient
# ---------------------------------------------------------------------------
@pytest.mark.asyncio
async def test_get_auth_status_returns_required_flag(test_app: FastAPI) -> None:
    import httpx

    t = httpx.ASGITransport(app=test_app)
    async with httpx.AsyncClient(transport=t, base_url="http://test") as c:
        r = await c.get("/api/auth/status")
        assert r.status_code == 200
        assert "required" in r.json()


@pytest.mark.asyncio
async def test_get_state_returns_200(test_app: FastAPI) -> None:
    import httpx

    t = httpx.ASGITransport(app=test_app)
    async with httpx.AsyncClient(transport=t, base_url="http://test") as c:
        r = await c.get("/api/state")
        assert r.status_code == 200


@pytest.mark.asyncio
async def test_get_state_has_hardware_mode(test_app: FastAPI) -> None:
    import httpx

    t = httpx.ASGITransport(app=test_app)
    async with httpx.AsyncClient(transport=t, base_url="http://test") as c:
        r = await c.get("/api/state")
        data = r.json()
        assert "hardware_mode" in data


@pytest.mark.asyncio
async def test_get_state_has_subsystems(test_app: FastAPI) -> None:
    import httpx

    t = httpx.ASGITransport(app=test_app)
    async with httpx.AsyncClient(transport=t, base_url="http://test") as c:
        r = await c.get("/api/state")
        data = r.json()
        assert "gimbal" in data
        assert "lift" in data
        assert "chassis" in data


@pytest.mark.asyncio
async def test_emergency_stop_returns_success(test_app: FastAPI) -> None:
    import httpx

    t = httpx.ASGITransport(app=test_app)
    async with httpx.AsyncClient(transport=t, base_url="http://test") as c:
        r = await c.post("/api/emergency_stop")
        assert r.status_code == 200
        assert r.json()["success"] is True


@pytest.mark.asyncio
async def test_get_logs_returns_list(test_app: FastAPI) -> None:
    import httpx

    t = httpx.ASGITransport(app=test_app)
    async with httpx.AsyncClient(transport=t, base_url="http://test") as c:
        r = await c.get("/api/logs")
        assert r.status_code == 200
        assert isinstance(r.json(), list)


@pytest.mark.asyncio
async def test_read_log_returns_content(test_app: FastAPI) -> None:
    import httpx

    t = httpx.ASGITransport(app=test_app)
    async with httpx.AsyncClient(transport=t, base_url="http://test") as c:
        r = await c.get("/api/logs/chassis/app.log?lines=5")
        assert r.status_code == 200
        assert "content" in r.json()


@pytest.mark.asyncio
async def test_read_log_default_lines(test_app: FastAPI) -> None:
    import httpx

    t = httpx.ASGITransport(app=test_app)
    async with httpx.AsyncClient(transport=t, base_url="http://test") as c:
        r = await c.get("/api/logs/test.log")
        assert r.status_code == 200


@pytest.mark.asyncio
async def test_get_log_stream_returns_recent_history(test_app: FastAPI) -> None:
    import httpx
    from web_backend.app.api import http as http_api

    class FakeBroadcaster:
        def get_recent_logs(self, lines: Any, offset: Any) -> Any:
            return {
                "content": ["latest", "older"],
                "limit": lines,
                "offset": offset,
                "total": 2,
                "has_more": False,
            }

    old_get_broadcaster = http_api.get_log_broadcaster
    try:
        http_api.get_log_broadcaster = lambda: FakeBroadcaster()

        t = httpx.ASGITransport(app=test_app)
        async with httpx.AsyncClient(transport=t, base_url="http://test") as c:
            r = await c.get("/api/log-stream?lines=2&offset=1")
            assert r.status_code == 200
            payload = r.json()
            assert payload["content"] == ["latest", "older"]
            assert payload["limit"] == 2
            assert payload["offset"] == 1
    finally:
        http_api.get_log_broadcaster = old_get_broadcaster


@pytest.mark.asyncio
async def test_get_sequences_returns_list(test_app: FastAPI) -> None:
    import httpx

    t = httpx.ASGITransport(app=test_app)
    async with httpx.AsyncClient(transport=t, base_url="http://test") as c:
        r = await c.get("/api/sequences")
        assert r.status_code == 200
        assert isinstance(r.json(), list)


@pytest.mark.asyncio
async def test_get_sequences_logs_invalid_metadata_and_falls_back(test_app: FastAPI, caplog: pytest.LogCaptureFixture) -> None:
    import httpx

    bad_file = Path(__file__).resolve().parents[1] / "seq_bad_metadata.json"
    bad_file.write_text("{bad json", encoding="utf-8")

    try:
        t = httpx.ASGITransport(app=test_app)
        with caplog.at_level("WARNING", logger="web_backend.app.api.http"):
            async with httpx.AsyncClient(transport=t, base_url="http://test") as c:
                r = await c.get("/api/sequences")
        assert r.status_code == 200
        item = next(entry for entry in r.json() if entry["file"] == "seq_bad_metadata.json")
        assert item["name"] == "seq_bad_metadata"
        assert item["steps"] == 0
        assert "Failed to read sequence metadata from seq_bad_metadata.json" in caplog.text
    finally:
        bad_file.unlink(missing_ok=True)


@pytest.mark.asyncio
async def test_get_sequence_missing_file(test_app: FastAPI) -> None:
    import httpx

    t = httpx.ASGITransport(app=test_app)
    async with httpx.AsyncClient(transport=t, base_url="http://test") as c:
        r = await c.get("/api/sequence?file=nonexistent.json")
        assert r.status_code in (400, 404)


@pytest.mark.asyncio
async def test_get_sequence_invalid_name(test_app: FastAPI) -> None:
    import httpx

    t = httpx.ASGITransport(app=test_app)
    async with httpx.AsyncClient(transport=t, base_url="http://test") as c:
        r = await c.get("/api/sequence?file=/etc/passwd")
        assert r.status_code in (400, 403, 404)


@pytest.mark.asyncio
async def test_get_sequence_no_file_param(test_app: FastAPI) -> None:
    import httpx

    t = httpx.ASGITransport(app=test_app)
    async with httpx.AsyncClient(transport=t, base_url="http://test") as c:
        r = await c.get("/api/sequence")
        assert r.status_code == 422


@pytest.mark.asyncio
async def test_save_sequence_missing_body(test_app: FastAPI) -> None:
    import httpx

    t = httpx.ASGITransport(app=test_app)
    async with httpx.AsyncClient(transport=t, base_url="http://test") as c:
        r = await c.post("/api/sequences/save")
        assert r.status_code == 422


@pytest.mark.asyncio
async def test_save_sequence_valid(test_app: FastAPI) -> None:
    import httpx

    t = httpx.ASGITransport(app=test_app)
    async with httpx.AsyncClient(transport=t, base_url="http://test") as c:
        payload = {
            "file": "seq_test_save.json",
            "data": {
                "name": "test",
                "timeline": [{
                    "time": 0,
                    "car": {"speed": 0, "direction": "forward", "steering": 0},
                    "gimbal": {"yaw": 0, "pitch": 0, "roll": 0},
                    "lift": {"height": 0},
                }],
            },
        }
        r = await c.post("/api/sequences/save", json=payload)
        assert r.status_code == 200
        data = r.json()
        assert data.get("success") is True


@pytest.mark.asyncio
async def test_save_sequence_then_retrieve(test_app: FastAPI) -> None:
    """Save a sequence and then GET it back."""
    import httpx

    t = httpx.ASGITransport(app=test_app)
    async with httpx.AsyncClient(transport=t, base_url="http://test") as c:
        pt = {
            "time": 0,
            "car": {"speed": 0, "direction": "forward", "steering": 0},
            "gimbal": {"yaw": 0, "pitch": 0, "roll": 0},
            "lift": {"height": 0},
        }
        pt2 = {**pt, "time": 5}  # type: ignore
        payload = {
            "file": "seq_test_roundtrip.json",
            "data": {"name": "roundtrip", "timeline": [pt, pt2]},
        }
        r = await c.post("/api/sequences/save", json=payload)
        assert r.status_code == 200

        r2 = await c.get("/api/sequence?file=seq_test_roundtrip.json")
        assert r2.status_code == 200
        data = r2.json()
        assert data["name"] == "roundtrip"
        assert len(data["timeline"]) == 2


@pytest.mark.asyncio
async def test_save_sequence_path_traversal(test_app: FastAPI) -> None:
    import httpx

    t = httpx.ASGITransport(app=test_app)
    async with httpx.AsyncClient(transport=t, base_url="http://test") as c:
        payload = {"file": "../seq_escape.json", "data": {}}
        r = await c.post("/api/sequences/save", json=payload)
        assert r.status_code == 400


@pytest.mark.asyncio
async def test_cors_preflight(test_app: FastAPI) -> None:
    import httpx

    t = httpx.ASGITransport(app=test_app)
    async with httpx.AsyncClient(transport=t, base_url="http://test") as c:
        r = await c.options(
            "/api/state",
            headers={
                "Origin": "http://localhost:5173",
                "Access-Control-Request-Method": "GET",
            },
        )
        assert r.status_code == 200


@pytest.mark.asyncio
async def test_unknown_route_returns_404(test_app: FastAPI) -> None:
    import httpx

    t = httpx.ASGITransport(app=test_app)
    async with httpx.AsyncClient(transport=t, base_url="http://test") as c:
        r = await c.get("/api/nonexistent_route_xyz")
        assert r.status_code == 404


@pytest.mark.asyncio
async def test_http_middleware_logs_unhandled_request_exception(monkeypatch: pytest.MonkeyPatch) -> None:
    from web_backend.app import main as main_app

    logger = MagicMock()
    request = SimpleNamespace(
        method="GET",
        url=SimpleNamespace(path="/fault"),
        client=SimpleNamespace(host="127.0.0.1"),
    )

    async def failing_call_next(_request: Any) -> None:
        raise RuntimeError("route boom")

    monkeypatch.setattr(main_app, "get_backend_logger", lambda: logger)

    with pytest.raises(RuntimeError, match="route boom"):
        await main_app.log_requests(request, failing_call_next)

    logger.error.assert_called_once()
    message = logger.error.call_args.args[0]
    assert "HTTP GET /fault - ERROR" in message
    assert "RuntimeError: route boom" in message


# ---------------------------------------------------------------------------
# WebSocket integration tests
# ---------------------------------------------------------------------------
@pytest.mark.asyncio
async def test_websocket_connect_and_disconnect(test_app: FastAPI) -> None:
    import httpx

    t = httpx.ASGITransport(app=test_app)
    async with httpx.AsyncClient(transport=t, base_url="http://test") as c:
        async with c.stream("GET", "/ws"):
            pass


@pytest.mark.asyncio
async def test_websocket_connection_refused_on_hw_error(test_app: FastAPI, mock_hardware: MagicMock) -> None:
    import httpx

    mock_hardware.get_state = AsyncMock(side_effect=Exception("not ready"))

    t = httpx.ASGITransport(app=test_app)
    async with httpx.AsyncClient(transport=t, base_url="http://test") as c:
        async with c.stream("GET", "/ws"):
            pass