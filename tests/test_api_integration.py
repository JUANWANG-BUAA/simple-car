from __future__ import annotations
"""FastAPI integration tests — HTTP endpoints, WebSocket lifecycle, auth."""
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch
from typing import Any

import pytest

from fastapi import FastAPI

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

    # 传感器管理 + 录制文件浏览端点依赖的异步方法
    hw.sensor_status = AsyncMock(return_value={"mode": "simulation"})
    hw.sensor_start = AsyncMock(return_value=True)
    hw.sensor_stop = AsyncMock(return_value=True)
    hw.sensor_record = AsyncMock(return_value=True)
    hw.sensor_stop_record = AsyncMock(return_value=True)
    hw.sensor_replay = AsyncMock(return_value=True)
    hw.sensor_stop_replay = AsyncMock(return_value=True)
    hw.sensor_kill_all = AsyncMock(return_value=True)
    hw.get_recording_folders = AsyncMock(return_value=[{"name": "rec1", "path": "rec1"}])
    hw.get_folder_contents = AsyncMock(
        return_value={"folder": "rec1", "files": [], "info": "ok"}
    )

    return hw


@pytest.fixture(scope="module")
def test_app(mock_hardware: MagicMock) -> Any:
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
    try:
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
    finally:
        # 清理写入项目根的测试产物，避免污染版本库
        (Path(__file__).resolve().parents[1] / "seq_test_save.json").unlink(missing_ok=True)


@pytest.mark.asyncio
async def test_save_sequence_then_retrieve(test_app: FastAPI) -> None:
    """Save a sequence and then GET it back."""
    import httpx

    t = httpx.ASGITransport(app=test_app)
    try:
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
    finally:
        # 清理写入项目根的测试产物，避免污染版本库
        (Path(__file__).resolve().parents[1] / "seq_test_roundtrip.json").unlink(missing_ok=True)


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
def _fresh_ws_connection_manager(hw: MagicMock) -> Any:
    """Build an isolated ConnectionManager wired to the given mock hardware."""
    from web_backend.app.services.websocket import ConnectionManager

    cm = ConnectionManager.__new__(ConnectionManager)
    cm.active_connections = set()
    cm._broadcast_connections = set()
    cm._state_callbacks = {}
    cm._sensor_callbacks = {}
    cm._hardware = hw
    return cm


def test_websocket_connect_and_disconnect(test_app: FastAPI, monkeypatch: pytest.MonkeyPatch) -> None:
    """/ws 端点接受连接、推送订阅状态，客户端断开后正常收尾。"""
    from fastapi.testclient import TestClient

    from web_backend.app.api import websocket as ws_api

    hw = MagicMock()
    hw.get_state = AsyncMock(
        return_value=SimpleNamespace(to_dict=lambda: {"gimbal": {}, "lift": {}, "chassis": {}})
    )
    hw.register_callback = MagicMock()
    hw.unregister_callback = MagicMock()
    hw.register_sensor_callback = MagicMock()
    hw.unregister_sensor_callback = MagicMock()
    monkeypatch.setattr(ws_api, "manager", _fresh_ws_connection_manager(hw))

    with TestClient(test_app) as client:
        with client.websocket_connect("/ws") as ws:
            msg = ws.receive_json()
            assert msg["type"] == "status"


def test_websocket_connection_refused_on_hw_error(test_app: FastAPI, monkeypatch: pytest.MonkeyPatch) -> None:
    """硬件状态查询失败时，/ws 连接在握手后即被关闭并清理连接表。"""
    from fastapi.testclient import TestClient

    from web_backend.app.api import websocket as ws_api

    hw = MagicMock()
    hw.get_state = AsyncMock(side_effect=RuntimeError("not ready"))
    hw.register_callback = MagicMock()
    hw.unregister_callback = MagicMock()
    hw.register_sensor_callback = MagicMock()
    hw.unregister_sensor_callback = MagicMock()
    cm = _fresh_ws_connection_manager(hw)
    monkeypatch.setattr(ws_api, "manager", cm)

    # 端点在 get_state 失败后直接返回、不发 close 帧，
    # 客户端侧不做阻塞 receive，改为断言服务端完成连接清理
    with TestClient(test_app) as client:
        with client.websocket_connect("/ws") as _ws:
            pass

    assert cm.active_connections == set()
    hw.unregister_callback.assert_called()


# ---------------------------------------------------------------------------
# main.py real-app tests — lifespan / middleware / static asset routes
# ---------------------------------------------------------------------------


class _BackendRecorder:
    """Captures backend-logger messages emitted during app lifespan/middleware."""

    def __init__(self) -> None:
        self.messages: list[tuple[str, str]] = []

    def info(self, message: Any) -> None:
        self.messages.append(("info", str(message)))

    def warning(self, message: Any) -> None:
        self.messages.append(("warning", str(message)))

    def error(self, message: Any) -> None:
        self.messages.append(("error", str(message)))


def _build_main_app_hardware() -> tuple[MagicMock, _BackendRecorder]:
    """Fake HardwareManager for the real FastAPI app lifecycle."""
    hw = MagicMock()
    state = SimpleNamespace(to_dict=lambda: {"gimbal": {}, "lift": {}, "chassis": {}})
    hw.get_state = AsyncMock(return_value=state)
    hw.emergency_stop = AsyncMock()
    hw.get_log_files = MagicMock(return_value=[])
    hw.read_log_file = MagicMock(return_value=["line1"])
    hw.get_hardware_runtime = MagicMock(
        return_value={"mode": "simulation", "degraded": False, "degraded_subsystems": []}
    )
    hw.register_callback = MagicMock()
    hw.unregister_callback = MagicMock()
    hw.register_sensor_callback = MagicMock()
    hw.unregister_sensor_callback = MagicMock()
    hw.request_shutdown = MagicMock()
    hw.sensor_status = AsyncMock(return_value={})
    hw.initialize = AsyncMock()
    hw.shutdown = AsyncMock()
    hw.setup_logging = MagicMock()

    recorder = _BackendRecorder()
    hw.get_logger = MagicMock(return_value=SimpleNamespace(module=lambda _name: recorder))
    return hw, recorder


def _patch_main_app_hardware(monkeypatch: pytest.MonkeyPatch, hw: MagicMock) -> None:
    """Route main lifespan + routers to the fake hardware manager."""
    from web_backend.app import main as main_app

    monkeypatch.setattr(main_app, "get_hardware_manager", lambda: hw)
    monkeypatch.setattr("web_backend.app.api.http.get_hardware_manager", lambda: hw)
    monkeypatch.setattr("web_backend.app.api.websocket.get_hardware_manager", lambda: hw)
    monkeypatch.setattr("web_backend.app.services.websocket.get_hardware_manager", lambda: hw)


def test_main_app_lifespan_clean_and_middleware_success(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Any
) -> None:
    """真实 app：lifespan 正常启停 + 中间件成功路径 + 静态/SPA 路由。"""
    from fastapi.testclient import TestClient

    from web_backend.app import main as main_app

    hw, recorder = _build_main_app_hardware()

    index = tmp_path / "index.html"
    index.write_text("<html>index</html>", encoding="utf-8")
    assets = tmp_path / "assets"
    assets.mkdir()
    (assets / "app.js").write_text("console.log(1)", encoding="utf-8")
    monkeypatch.setattr(main_app, "static_path", tmp_path)

    monkeypatch.setenv("SIMPLECAR_HARDWARE_MODE", "simulation")
    monkeypatch.delenv("SIMPLECAR_AUTH_TOKEN", raising=False)
    _patch_main_app_hardware(monkeypatch, hw)

    with TestClient(main_app.app) as client:
        hw.initialize.assert_awaited_once()
        hw.setup_logging.assert_called_once()

        assert client.get("/api/auth/status").status_code == 200
        assert client.get("/api/state").status_code == 200
        assert client.get("/").status_code == 200
        assert client.get("/assets/app.js").status_code == 200
        assert client.get("/assets/missing.js").status_code == 404
        assert client.get("/some/client/route").status_code == 200
        assert client.get("/api/nonexistent_route_xyz").status_code == 404
        assert client.get("/wsx").status_code == 404

    hw.shutdown.assert_awaited_once()
    assert ("info", "Backend starting...") in recorder.messages
    assert ("info", "Backend ready") in recorder.messages
    assert ("info", "Backend shutting down...") in recorder.messages
    assert ("info", "Backend closed") in recorder.messages


def test_main_app_lifespan_shutdown_timeout_logs_warning(monkeypatch: pytest.MonkeyPatch) -> None:
    """关闭超时分支：wait_for 捕获 TimeoutError 后记告警并继续收尾。"""
    from fastapi.testclient import TestClient

    from web_backend.app import main as main_app

    hw, recorder = _build_main_app_hardware()
    hw.shutdown = AsyncMock(side_effect=TimeoutError("slow shutdown"))

    monkeypatch.setenv("SIMPLECAR_HARDWARE_MODE", "simulation")
    monkeypatch.delenv("SIMPLECAR_AUTH_TOKEN", raising=False)
    _patch_main_app_hardware(monkeypatch, hw)

    with TestClient(main_app.app) as client:
        assert client.get("/api/state").status_code == 200

    assert ("warning", "Hardware shutdown timed out, forcing exit") in recorder.messages


def test_main_app_middleware_requires_token(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """启用 token 后：缺失/错误 token → 401（带 WWW-Authenticate），正确 token 放行。"""
    from fastapi.testclient import TestClient

    from web_backend.app import main as main_app

    (tmp_path / "index.html").write_text("<html></html>", encoding="utf-8")
    monkeypatch.setattr(main_app, "static_path", tmp_path)
    hw, _ = _build_main_app_hardware()
    monkeypatch.setenv("SIMPLECAR_HARDWARE_MODE", "simulation")
    monkeypatch.setenv("SIMPLECAR_AUTH_TOKEN", "sekret")
    _patch_main_app_hardware(monkeypatch, hw)

    with TestClient(main_app.app) as client:
        r = client.get("/api/state")
        assert r.status_code == 401
        assert r.json()["detail"] == "Unauthorized"
        assert r.headers.get("WWW-Authenticate") == "Bearer"

        assert (
            client.get("/api/state", headers={"Authorization": "Bearer wrong"}).status_code
            == 401
        )
        assert (
            client.get("/api/state", headers={"Authorization": "Bearer sekret"}).status_code
            == 200
        )
        # 非 /api 路径不受鉴权中间件约束
        assert client.get("/some/page").status_code == 200


def test_main_request_shutdown_delegates_to_hardware(monkeypatch: pytest.MonkeyPatch) -> None:
    from web_backend.app import main as main_app

    hw = MagicMock()
    monkeypatch.setattr(main_app, "get_hardware_manager", lambda: hw)
    main_app._request_shutdown()
    hw.request_shutdown.assert_called_once_with()


# ---------------------------------------------------------------------------
# 覆盖率攻坚：HTTP 端点错误/鉴权/传感器分支
# ---------------------------------------------------------------------------
@pytest.mark.asyncio
async def test_sensor_status_endpoint(test_app: FastAPI) -> None:
    import httpx

    t = httpx.ASGITransport(app=test_app)
    async with httpx.AsyncClient(transport=t, base_url="http://test") as c:
        r = await c.get("/api/sensors/status")
        assert r.status_code == 200
        assert r.json() == {"mode": "simulation"}


@pytest.mark.asyncio
async def test_sensor_start_stop_endpoints(test_app: FastAPI) -> None:
    import httpx

    t = httpx.ASGITransport(app=test_app)
    async with httpx.AsyncClient(transport=t, base_url="http://test") as c:
        r = await c.post("/api/sensors/start")
        assert r.status_code == 200
        assert r.json() == {"success": True}
        r = await c.post("/api/sensors/stop")
        assert r.status_code == 200
        assert r.json() == {"success": True}


@pytest.mark.asyncio
async def test_sensor_record_and_stop_record_endpoints(test_app: FastAPI) -> None:
    import httpx

    t = httpx.ASGITransport(app=test_app)
    async with httpx.AsyncClient(transport=t, base_url="http://test") as c:
        r = await c.post("/api/sensors/record")
        assert r.status_code == 200
        assert r.json() == {"success": True}
        r = await c.post("/api/sensors/stop_record")
        assert r.status_code == 200
        assert r.json() == {"success": True}


@pytest.mark.asyncio
async def test_sensor_replay_endpoint_passes_query_params(
    test_app: FastAPI, mock_hardware: MagicMock
) -> None:
    import httpx

    mock_hardware.sensor_replay.reset_mock()
    t = httpx.ASGITransport(app=test_app)
    async with httpx.AsyncClient(transport=t, base_url="http://test") as c:
        r = await c.post("/api/sensors/replay?bag_file=demo.bag&loop=true")
        assert r.status_code == 200
        assert r.json() == {"success": True}
    mock_hardware.sensor_replay.assert_awaited_once_with("demo.bag", True)


@pytest.mark.asyncio
async def test_sensor_stop_replay_and_kill_all_endpoints(test_app: FastAPI) -> None:
    import httpx

    t = httpx.ASGITransport(app=test_app)
    async with httpx.AsyncClient(transport=t, base_url="http://test") as c:
        r = await c.post("/api/sensors/stop_replay")
        assert r.status_code == 200
        assert r.json() == {"success": True}
        r = await c.post("/api/sensors/kill_all")
        assert r.status_code == 200
        assert r.json() == {"success": True}


@pytest.mark.asyncio
async def test_recording_folders_endpoint(test_app: FastAPI) -> None:
    import httpx

    t = httpx.ASGITransport(app=test_app)
    async with httpx.AsyncClient(transport=t, base_url="http://test") as c:
        r = await c.get("/api/recordings/folders")
        assert r.status_code == 200
        assert r.json() == {"folders": [{"name": "rec1", "path": "rec1"}]}


@pytest.mark.asyncio
async def test_folder_contents_endpoint(test_app: FastAPI) -> None:
    import httpx

    t = httpx.ASGITransport(app=test_app)
    async with httpx.AsyncClient(transport=t, base_url="http://test") as c:
        r = await c.get("/api/recordings/folder/rec1")
        assert r.status_code == 200
        assert r.json() == {"folder": "rec1", "files": [], "info": "ok"}


@pytest.mark.asyncio
async def test_folder_contents_not_found(test_app: FastAPI, mock_hardware: MagicMock) -> None:
    import httpx

    old_return = mock_hardware.get_folder_contents.return_value
    try:
        mock_hardware.get_folder_contents.return_value = None
        t = httpx.ASGITransport(app=test_app)
        async with httpx.AsyncClient(transport=t, base_url="http://test") as c:
            r = await c.get("/api/recordings/folder/missing")
            assert r.status_code == 404
    finally:
        mock_hardware.get_folder_contents.return_value = old_return


@pytest.mark.asyncio
async def test_network_info_endpoint(test_app: FastAPI) -> None:
    """真实 psutil 环境下 /api/network 返回主网卡信息。"""
    import httpx

    t = httpx.ASGITransport(app=test_app)
    async with httpx.AsyncClient(transport=t, base_url="http://test") as c:
        r = await c.get("/api/network")
        assert r.status_code == 200
        data = r.json()
        assert data["primary_ip"]
        assert isinstance(data["all_interfaces"], list)


@pytest.mark.asyncio
async def test_network_info_tailscale_detection(
    test_app: FastAPI, monkeypatch: pytest.MonkeyPatch
) -> None:
    """含 Tailscale (100.x) 地址时，has_tailscale 应为 True。"""
    import socket

    import httpx

    fake_addrs = {
        "tail0": [SimpleNamespace(family=socket.AF_INET, address="100.64.0.1")],
        "lo0": [SimpleNamespace(family=socket.AF_INET, address="127.0.0.1")],
        "en0": [SimpleNamespace(family=socket.AF_INET, address="192.168.1.50")],
    }
    monkeypatch.setattr("psutil.net_if_addrs", lambda: fake_addrs)

    t = httpx.ASGITransport(app=test_app)
    async with httpx.AsyncClient(transport=t, base_url="http://test") as c:
        r = await c.get("/api/network")
        data = r.json()
    assert data["has_tailscale"] is True
    assert data["tailscale_ip"] == "100.64.0.1"
    assert data["primary_ip"] == "192.168.1.50"
    assert len(data["all_interfaces"]) == 3


@pytest.mark.asyncio
async def test_network_info_error_path(
    test_app: FastAPI, monkeypatch: pytest.MonkeyPatch
) -> None:
    """psutil 查询失败时返回降级结构并带 error 字段。"""
    import httpx

    def _boom() -> Any:
        raise RuntimeError("no network")

    monkeypatch.setattr("psutil.net_if_addrs", _boom)

    t = httpx.ASGITransport(app=test_app)
    async with httpx.AsyncClient(transport=t, base_url="http://test") as c:
        r = await c.get("/api/network")
        data = r.json()
    assert data["primary_ip"] == "127.0.0.1"
    assert data["tailscale_ip"] is None
    assert data["has_tailscale"] is False
    assert data["error"] == "Failed to query network interfaces"


@pytest.mark.asyncio
async def test_get_sequence_invalid_json_returns_400(test_app: FastAPI) -> None:
    """JSON 解析失败返回 400 而非 500。"""
    import httpx

    bad_file = Path(__file__).resolve().parents[1] / "seq_bad_json.json"
    bad_file.write_text("{not valid json", encoding="utf-8")
    try:
        t = httpx.ASGITransport(app=test_app)
        async with httpx.AsyncClient(transport=t, base_url="http://test") as c:
            r = await c.get("/api/sequence?file=seq_bad_json.json")
            assert r.status_code == 400
    finally:
        bad_file.unlink(missing_ok=True)


@pytest.mark.asyncio
async def test_get_sequence_validation_failure_returns_400(test_app: FastAPI) -> None:
    """数据校验失败（空 timeline）返回 400。"""
    import httpx

    bad_file = Path(__file__).resolve().parents[1] / "seq_empty_timeline.json"
    bad_file.write_text('{"name": "x", "timeline": []}', encoding="utf-8")
    try:
        t = httpx.ASGITransport(app=test_app)
        async with httpx.AsyncClient(transport=t, base_url="http://test") as c:
            r = await c.get("/api/sequence?file=seq_empty_timeline.json")
            assert r.status_code == 400
    finally:
        bad_file.unlink(missing_ok=True)


@pytest.mark.asyncio
async def test_get_sequence_internal_error_returns_500(test_app: FastAPI) -> None:
    """读取/校验阶段的非预期异常返回 500，内部细节只记日志。"""
    import httpx

    from web_backend.app.api import http as http_api

    seq_file = Path(__file__).resolve().parents[1] / "seq_internal_error.json"
    seq_file.write_text('{"name": "x", "timeline": []}', encoding="utf-8")
    old_validate = http_api.validate_and_normalize_sequence_data
    try:
        http_api.validate_and_normalize_sequence_data = MagicMock(
            side_effect=RuntimeError("boom")
        )
        t = httpx.ASGITransport(app=test_app)
        async with httpx.AsyncClient(transport=t, base_url="http://test") as c:
            r = await c.get("/api/sequence?file=seq_internal_error.json")
            assert r.status_code == 500
    finally:
        http_api.validate_and_normalize_sequence_data = old_validate
        seq_file.unlink(missing_ok=True)


@pytest.mark.asyncio
async def test_save_sequence_invalid_data_returns_400(test_app: FastAPI) -> None:
    """file 合法但 data 校验失败时返回 400，不落盘。"""
    import httpx

    t = httpx.ASGITransport(app=test_app)
    async with httpx.AsyncClient(transport=t, base_url="http://test") as c:
        payload = {"file": "seq_save_invalid.json", "data": {"name": "x"}}
        r = await c.post("/api/sequences/save", json=payload)
        assert r.status_code == 400
    assert not (Path(__file__).resolve().parents[1] / "seq_save_invalid.json").exists()


@pytest.mark.asyncio
async def test_save_sequence_write_failure_returns_500(test_app: FastAPI) -> None:
    """目标路径为目录导致写入失败时返回 500。"""
    import httpx

    root = Path(__file__).resolve().parents[1]
    dir_path = root / "seq_save_fail.json"
    dir_path.mkdir(exist_ok=True)
    try:
        t = httpx.ASGITransport(app=test_app)
        async with httpx.AsyncClient(transport=t, base_url="http://test") as c:
            payload = {
                "file": "seq_save_fail.json",
                "data": {
                    "name": "x",
                    "timeline": [{
                        "time": 0,
                        "car": {"speed": 0, "direction": "forward", "steering": 0},
                        "gimbal": {"yaw": 0, "pitch": 0, "roll": 0},
                        "lift": {"height": 0},
                    }],
                },
            }
            r = await c.post("/api/sequences/save", json=payload)
            assert r.status_code == 500
    finally:
        dir_path.rmdir()


def test_resolve_sequence_path_rejects_traversal() -> None:
    """序列路径解析拒绝越出项目根目录的路径。"""
    from fastapi import HTTPException

    from web_backend.app.api.http import _resolve_sequence_path, get_project_root

    root = get_project_root()
    assert _resolve_sequence_path(root, "seq_demo.json") == root / "seq_demo.json"
    with pytest.raises(HTTPException) as exc_info:
        _resolve_sequence_path(root, "../seq_escape.json")
    assert exc_info.value.status_code == 403


# ---------------------------------------------------------------------------
# 覆盖率攻坚：LogService（web_backend/app/services/logs.py）单测
# ---------------------------------------------------------------------------
class TestLogService:
    def test_get_log_base(self, tmp_path: Path) -> None:
        from web_backend.app.services.logs import LogService

        svc = LogService(tmp_path)
        assert svc.get_log_base() == tmp_path / "log_file"

    def test_get_log_files_empty_when_log_dir_missing(self, tmp_path: Path) -> None:
        from web_backend.app.services.logs import LogService

        svc = LogService(tmp_path)
        assert svc.get_log_files() == []

    def test_get_log_files_lists_nested_files(self, tmp_path: Path) -> None:
        from web_backend.app.services.logs import LogService

        log_base = tmp_path / "log_file"
        (log_base / "sess_a" / "chassis").mkdir(parents=True)
        (log_base / "sess_a" / "chassis" / "app.log").write_text("x", encoding="utf-8")
        (log_base / "sess_b" / "lift").mkdir(parents=True)
        (log_base / "sess_b" / "lift" / "lift.log").write_text("yy", encoding="utf-8")
        (log_base / "flat.log").write_text("z", encoding="utf-8")

        svc = LogService(tmp_path)
        files = svc.get_log_files()

        # 深度不足 2 层的 flat.log 被跳过；按 session 倒序排列
        assert [f["session"] for f in files] == ["sess_b", "sess_a"]
        assert files[0]["module"] == "lift"
        assert files[0]["file"] == "lift.log"
        assert files[0]["path"] == "sess_b/lift/lift.log"
        assert files[0]["size"] == 2

    def test_get_log_files_skips_stat_failure(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        from web_backend.app.services.logs import LogService

        log_base = tmp_path / "log_file"
        (log_base / "sess_a" / "chassis").mkdir(parents=True)
        (log_base / "sess_a" / "chassis" / "app.log").write_text("x", encoding="utf-8")

        real_stat = Path.stat

        def _raise_oserror(self: Any, *_args: Any, **_kwargs: Any) -> Any:
            if self.name == "app.log":
                raise OSError("rotated")
            return real_stat(self, *_args, **_kwargs)

        monkeypatch.setattr(Path, "stat", _raise_oserror)
        svc = LogService(tmp_path)
        assert svc.get_log_files() == []

    def test_read_log_file_rejects_traversal(self, tmp_path: Path) -> None:
        from web_backend.app.services.logs import LogService

        svc = LogService(tmp_path)
        result = svc.read_log_file("../etc/passwd")
        assert "directory traversal" in result[0]

    def test_read_log_file_rejects_absolute_paths(self, tmp_path: Path) -> None:
        from web_backend.app.services.logs import LogService

        svc = LogService(tmp_path)
        # POSIX 绝对路径先命中 directory traversal 拦截
        posix = svc.read_log_file("/etc/passwd")
        # Windows 风格绝对路径命中 PureWindowsPath 绝对路径检查
        windows = svc.read_log_file("C:\\windows\\x.log")
        assert "directory traversal" in posix[0]
        assert "Absolute paths are not allowed" in windows[0]

    def test_read_log_file_denies_path_outside_log_dir(self, tmp_path: Path) -> None:
        from web_backend.app.services.logs import LogService

        log_base = tmp_path / "log_file"
        log_base.mkdir()
        outside = tmp_path / "outside.txt"
        outside.write_text("secret", encoding="utf-8")
        (log_base / "link").symlink_to(outside)

        svc = LogService(tmp_path)
        result = svc.read_log_file("link")
        assert "Access denied" in result[0]

    def test_read_log_file_not_found(self, tmp_path: Path) -> None:
        from web_backend.app.services.logs import LogService

        (tmp_path / "log_file").mkdir()
        svc = LogService(tmp_path)
        result = svc.read_log_file("nope.log")
        assert "File not found" in result[0]

    def test_read_log_file_rejects_directory(self, tmp_path: Path) -> None:
        from web_backend.app.services.logs import LogService

        log_base = tmp_path / "log_file"
        (log_base / "somedir").mkdir(parents=True)
        svc = LogService(tmp_path)
        result = svc.read_log_file("somedir")
        assert "Not a file" in result[0]

    def test_read_log_file_tail(self, tmp_path: Path) -> None:
        from web_backend.app.services.logs import LogService

        log_file = tmp_path / "log_file" / "session" / "module.log"
        log_file.parent.mkdir(parents=True)
        log_file.write_text("".join(f"line{i}\n" for i in range(1, 11)), encoding="utf-8")

        svc = LogService(tmp_path)
        result = svc.read_log_file("session/module.log", lines=3)
        assert result == ["line8", "line9", "line10"]

    def test_read_log_file_window_with_offset(self, tmp_path: Path) -> None:
        from web_backend.app.services.logs import LogService

        log_file = tmp_path / "log_file" / "session" / "module.log"
        log_file.parent.mkdir(parents=True)
        log_file.write_text("".join(f"line{i}\n" for i in range(1, 11)), encoding="utf-8")

        svc = LogService(tmp_path)
        # offset_from_tail=5 表示跳过最后 5 行，再取 2 行
        result = svc.read_log_file("session/module.log", lines=2, offset_from_tail=5)
        assert result == ["line4", "line5"]

    def test_read_log_file_clamps_params(self, tmp_path: Path) -> None:
        from web_backend.app.services.logs import LogService

        log_file = tmp_path / "log_file" / "session" / "module.log"
        log_file.parent.mkdir(parents=True)
        log_file.write_text("".join(f"line{i}\n" for i in range(1, 11)), encoding="utf-8")

        svc = LogService(tmp_path)
        # lines<=0 收敛到 1
        assert svc.read_log_file("session/module.log", lines=0) == ["line10"]
        # offset 为负收敛到 0
        assert svc.read_log_file("session/module.log", lines=1, offset_from_tail=-3) == ["line10"]
        # 超大 offset 收敛到 100000；offset 超过文件长度时窗口退化为空
        assert svc.read_log_file("session/module.log", lines=1, offset_from_tail=999999) == []

    def test_read_log_file_invalid_lines_param(self, tmp_path: Path) -> None:
        from web_backend.app.services.logs import LogService

        log_file = tmp_path / "log_file" / "session" / "module.log"
        log_file.parent.mkdir(parents=True)
        log_file.write_text("line1\n", encoding="utf-8")

        svc = LogService(tmp_path)
        result = svc.read_log_file("session/module.log", lines="abc")
        assert result[0].startswith("Error reading log:")