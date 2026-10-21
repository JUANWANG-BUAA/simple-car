#!/usr/bin/env python3
from __future__ import annotations
"""Regression tests for websocket command registry and subscription lifecycle."""
from typing import Any

import asyncio
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock
import pytest
from fastapi import WebSocketDisconnect

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from web_backend.app.api import websocket as ws_api
from web_backend.app.api import websocket_commands as ws_commands
from web_backend.app.services.broadcast import StateBroadcastService
from web_backend.app.services.websocket import ConnectionManager


def run_async(coro: Any) -> Any:
    return asyncio.run(coro)


class FakeManager:
    def __init__(self) -> None:
        self.personal_messages = []
        self.broadcast_messages = []
        self.sensor_callbacks = {}
        self.sensor_register_count = 0
        self.chassis_motion_owner: Any = None
        self.motion_owner_events: list[tuple[str, Any]] = []

    async def send_personal(self, websocket: Any, message: Any) -> None:
        self.personal_messages.append((websocket, message))

    async def broadcast(self, message: Any) -> None:
        self.broadcast_messages.append(message)

    def has_sensor_subscription(self, websocket: Any) -> Any:
        return websocket in self.sensor_callbacks

    def register_sensor_subscription(self, websocket: Any, callback: Any) -> Any:
        if websocket in self.sensor_callbacks:
            return False
        self.sensor_callbacks[websocket] = callback
        self.sensor_register_count += 1
        return True

    def claim_chassis_motion(self, websocket: Any) -> None:
        self.chassis_motion_owner = websocket
        self.motion_owner_events.append(("claim", websocket))

    def release_chassis_motion(self, websocket: Any) -> None:
        if self.chassis_motion_owner is websocket:
            self.chassis_motion_owner = None
        self.motion_owner_events.append(("release", websocket))

    def clear_chassis_motion(self) -> None:
        self.chassis_motion_owner = None
        self.motion_owner_events.append(("clear", None))

    def owns_chassis_motion(self, websocket: Any) -> bool:
        return self.chassis_motion_owner is websocket


class FakeState:
    def to_dict(self) -> Any:
        return {"ok": True}


class FakeHardwareForService:
    def __init__(self) -> None:
        self.state_registered = []
        self.state_unregistered = []
        self.sensor_registered = []
        self.sensor_unregistered = []

    async def get_state(self) -> Any:
        return FakeState()

    def register_callback(self, callback: Any) -> None:
        self.state_registered.append(callback)

    def unregister_callback(self, callback: Any) -> None:
        self.state_unregistered.append(callback)

    def register_sensor_callback(self, callback: Any) -> None:
        self.sensor_registered.append(callback)

    def unregister_sensor_callback(self, callback: Any) -> None:
        self.sensor_unregistered.append(callback)


class FakeWebSocket:
    def __init__(self) -> None:
        self.accepted = False
        self.sent = []

    async def accept(self) -> None:
        self.accepted = True

    async def send_json(self, payload: Any) -> None:
        self.sent.append(payload)


class FailingWebSocket(FakeWebSocket):
    async def send_json(self, payload: Any) -> None:
        raise RuntimeError("send failed")


class FakeEndpointManager:
    def __init__(self) -> None:
        self.connected = []
        self.disconnected = []

    async def connect(self, websocket: Any) -> None:
        self.connected.append(websocket)

    async def disconnect(self, websocket: Any) -> None:
        self.disconnected.append(websocket)


class EndpointWebSocket:
    def __init__(self, messages: Any=None, terminal_error: Any=None) -> None:
        self.client = SimpleNamespace(host="127.0.0.1")
        self._messages = list(messages or [])
        self._terminal_error = terminal_error or WebSocketDisconnect()

    async def receive_json(self) -> Any:
        if self._messages:
            return self._messages.pop(0)
        raise self._terminal_error


class AuthEndpointWebSocket(EndpointWebSocket):
    def __init__(self, *, json_messages: Any=None, text_messages: Any=None, query_params: Any=None, headers: Any=None, terminal_error: Any=None) -> None:
        super().__init__(messages=json_messages, terminal_error=terminal_error)
        self.query_params = query_params or {}
        self.headers = headers or {}
        self.sent_json = []
        self.sent_text = []
        self.accepted = False
        self.closed = None
        self._text_messages = list(text_messages or [])

    async def accept(self) -> None:
        self.accepted = True

    async def send_json(self, payload: Any) -> None:
        self.sent_json.append(payload)

    async def close(self, code: int=1000, reason: str="") -> None:
        self.closed = {"code": code, "reason": reason}

    async def receive_text(self) -> Any:
        if self._text_messages:
            return self._text_messages.pop(0)
        raise self._terminal_error

    async def send_text(self, text: Any) -> None:
        self.sent_text.append(text)


class FakeAuthEndpointManager:
    def __init__(self) -> None:
        self.connected = []
        self.disconnected = []
        self.personal_messages = []
        self.state_subscriptions = []

    async def connect(self, websocket: Any, subscribe_state: Any=True) -> None:
        self.connected.append((websocket, subscribe_state))

    async def disconnect(self, websocket: Any) -> None:
        self.disconnected.append(websocket)

    async def send_personal(self, websocket: Any, message: Any) -> None:
        self.personal_messages.append((websocket, message))
        await websocket.send_json(message)

    async def register_state_subscription(self, websocket: Any) -> Any:
        self.state_subscriptions.append(websocket)
        await websocket.send_json({"type": "status", "data": {"ok": True}})
        return True


@pytest.mark.parametrize(
    "cmd_type,data,method_name,result_type,method_return,expected_data",
    [
        ("gimbal.home", {}, "gimbal_home", "gimbal.home.result", None, {"success": True}),
        ("lift.stop", {}, "lift_stop", "lift.stop.result", None, {"success": True}),
        ("chassis.stop", {}, "chassis_stop", "chassis.stop.result", None, {"success": True}),
        ("sequence.stop", {}, "stop_sequence", "sequence.stop.result", None, {"success": True}),
        ("sensor.start", {}, "sensor_start", "sensor.start.result", True, {"success": True, "status": {"mode": "simulation"}}),
    ],
)
def test_core_commands_dispatch_through_registry(cmd_type: Any, data: Any, method_name: Any, result_type: Any, method_return: Any, expected_data: Any) -> None:
    manager = FakeManager()
    method = AsyncMock(return_value=method_return)
    hardware = SimpleNamespace(**{method_name: method})
    if method_name.startswith("sensor_"):
        # HardwareManager 契约保证有 sensor_status，mock 也需补齐
        hardware.sensor_status = AsyncMock(return_value={"mode": "simulation"})
    websocket = object()

    old_manager = ws_api.manager
    old_hardware = ws_api.hardware
    try:
        ws_api.manager = manager
        ws_api.hardware = hardware

        run_async(ws_api.handle_command(websocket, {"type": cmd_type, "data": data}))

        assert method.await_count == 1
        assert manager.personal_messages == [
            (websocket, {"type": result_type, "data": expected_data})
        ]
        assert cmd_type in ws_api.COMMAND_REGISTRY
    finally:
        ws_api.manager = old_manager
        ws_api.hardware = old_hardware


def test_command_registry_dispatches_payload_commands() -> None:
    manager = FakeManager()
    hardware = SimpleNamespace(
        gimbal_set_pos=AsyncMock(return_value=True),
        lift_move_to=AsyncMock(return_value=True),
        chassis_move=AsyncMock(return_value=None),
    )
    websocket = object()

    old_manager = ws_api.manager
    old_hardware = ws_api.hardware
    try:
        ws_api.manager = manager
        ws_api.hardware = hardware

        run_async(
            ws_api.handle_command(
                websocket,
                {
                    "type": "gimbal.set_pos",
                    "data": {"axis": "yaw", "degrees": 15, "velocity": 3},
                },
            )
        )
        run_async(
            ws_api.handle_command(
                websocket,
                {
                    "type": "lift.move_to",
                    "data": {"position_mm": 120, "speed": 300},
                },
            )
        )
        run_async(
            ws_api.handle_command(
                websocket,
                {
                    "type": "chassis.move",
                    "data": {"direction": "forward", "speed": 0.4, "steering": 1.5},
                },
            )
        )

        hardware.gimbal_set_pos.assert_awaited_once_with(
            axis="yaw",
            degrees=15,
            velocity=3,
        )
        hardware.lift_move_to.assert_awaited_once_with(position_mm=120, speed=300)
        hardware.chassis_move.assert_awaited_once_with(
            direction="forward",
            speed=0.4,
            steering=1.5,
        )
    finally:
        ws_api.manager = old_manager
        ws_api.hardware = old_hardware


def test_lift_stop_logs_reason_and_dispatches() -> None:
    manager = FakeManager()
    hardware = SimpleNamespace(lift_stop=AsyncMock(return_value=None))
    websocket = object()
    logged = []

    old_manager = ws_api.manager
    old_hardware = ws_api.hardware
    old_get_logger = ws_commands.get_backend_logger
    try:
        ws_api.manager = manager
        ws_api.hardware = hardware
        ws_commands.get_backend_logger = lambda: SimpleNamespace(info=logged.append)

        run_async(
            ws_api.handle_command(
                websocket,
                {"type": "lift.stop", "data": {"reason": "manual-jog-end"}},
            )
        )

        hardware.lift_stop.assert_awaited_once_with()
        assert logged == ["[WS] lift.stop reason=manual-jog-end"]
        assert manager.personal_messages == [
            (websocket, {"type": "lift.stop.result", "data": {"success": True}})
        ]
    finally:
        ws_api.manager = old_manager
        ws_api.hardware = old_hardware
        ws_commands.get_backend_logger = old_get_logger


def test_recover_commands_dispatch_with_level_and_return_result_payload() -> None:
    manager = FakeManager()
    hardware = SimpleNamespace(
        gimbal_recover=AsyncMock(return_value={"success": True, "level": "driver"}),
        lift_recover=AsyncMock(return_value={"success": True, "level": "bus"}),
    )
    websocket = object()

    old_manager = ws_api.manager
    old_hardware = ws_api.hardware
    try:
        ws_api.manager = manager
        ws_api.hardware = hardware

        run_async(
            ws_api.handle_command(
                websocket,
                {"type": "gimbal.recover", "data": {"level": "driver"}},
            )
        )
        run_async(
            ws_api.handle_command(
                websocket,
                {"type": "lift.recover", "data": {"level": "bus"}},
            )
        )

        hardware.gimbal_recover.assert_awaited_once_with(level="driver")
        hardware.lift_recover.assert_awaited_once_with(level="bus")
        assert manager.personal_messages == [
            (websocket, {"type": "gimbal.recover.result", "data": {"success": True, "level": "driver"}}),
            (websocket, {"type": "lift.recover.result", "data": {"success": True, "level": "bus"}}),
        ]
        assert "gimbal.recover" in ws_api.COMMAND_REGISTRY
        assert "lift.recover" in ws_api.COMMAND_REGISTRY
    finally:
        ws_api.manager = old_manager
        ws_api.hardware = old_hardware


def test_recover_command_rejects_invalid_level() -> None:
    manager = FakeManager()
    hardware = SimpleNamespace(gimbal_recover=AsyncMock())
    websocket = object()

    old_manager = ws_api.manager
    old_hardware = ws_api.hardware
    try:
        ws_api.manager = manager
        ws_api.hardware = hardware

        run_async(
            ws_api.handle_command(
                websocket,
                {"type": "gimbal.recover", "data": {"level": "power"}},
            )
        )

        hardware.gimbal_recover.assert_not_awaited()
        assert manager.personal_messages == [
            (
                websocket,
                {"type": "error", "data": {"message": "Invalid payload: level must be one of: driver, bus"}},
            )
        ]
    finally:
        ws_api.manager = old_manager
        ws_api.hardware = old_hardware


def test_sensor_replay_logs_request_context() -> None:
    manager = FakeManager()
    hardware = SimpleNamespace(
        sensor_replay=AsyncMock(return_value=True),
        sensor_status=AsyncMock(return_value={"mode": "simulation"}),
    )
    websocket = object()
    logged = []

    old_manager = ws_api.manager
    old_hardware = ws_api.hardware
    old_get_logger = ws_commands.get_backend_logger
    try:
        ws_api.manager = manager
        ws_api.hardware = hardware
        ws_commands.get_backend_logger = lambda: SimpleNamespace(info=logged.append)

        run_async(
            ws_api.handle_command(
                websocket,
                {"type": "sensor.replay", "data": {"bag_file": "demo.bag", "loop": True}},
            )
        )

        hardware.sensor_replay.assert_awaited_once_with(bag_file="demo.bag", loop=True)
        assert logged == ["[WS] sensor.replay bag_file=demo.bag loop=True"]
        assert manager.personal_messages == [
            (websocket, {"type": "sensor.replay.result", "data": {"success": True, "status": {"mode": "simulation"}}})
        ]
    finally:
        ws_api.manager = old_manager
        ws_api.hardware = old_hardware
        ws_commands.get_backend_logger = old_get_logger


def test_websocket_endpoint_requires_auth_before_commands(monkeypatch: pytest.MonkeyPatch) -> None:
    websocket = AuthEndpointWebSocket(
        json_messages=[{"type": "chassis.stop", "data": {}}],
    )
    manager = FakeAuthEndpointManager()

    old_manager = ws_api.manager
    old_logger = ws_api.get_backend_logger
    old_broadcast = ws_api.broadcast_ws_log
    try:
        monkeypatch.setenv("SIMPLECAR_AUTH_TOKEN", "secret-token")
        ws_api.manager = manager
        ws_api.get_backend_logger = lambda: None
        ws_api.broadcast_ws_log = lambda *args, **kwargs: None

        run_async(ws_api.websocket_endpoint(websocket))

        assert manager.connected == [(websocket, False)]
        assert websocket.sent_json == [
            {"type": "auth.required", "data": {"required": True}},
            {
                "type": "auth.result",
                "data": {"success": False, "error": "Authentication required"},
            },
        ]
        assert manager.disconnected == [websocket]
    finally:
        ws_api.manager = old_manager
        ws_api.get_backend_logger = old_logger
        ws_api.broadcast_ws_log = old_broadcast


def test_websocket_endpoint_auth_flow_rejects_invalid_then_accepts_valid(monkeypatch: pytest.MonkeyPatch) -> None:
    websocket = AuthEndpointWebSocket(
        json_messages=[
            {"type": "auth", "data": {"token": "wrong-token"}},
            {"type": "auth", "data": {"token": "secret-token"}},
        ],
    )
    manager = FakeAuthEndpointManager()

    old_manager = ws_api.manager
    old_logger = ws_api.get_backend_logger
    old_broadcast = ws_api.broadcast_ws_log
    try:
        monkeypatch.setenv("SIMPLECAR_AUTH_TOKEN", "secret-token")
        ws_api.manager = manager
        ws_api.get_backend_logger = lambda: None
        ws_api.broadcast_ws_log = lambda *args, **kwargs: None

        run_async(ws_api.websocket_endpoint(websocket))

        assert manager.state_subscriptions == [websocket]
        assert websocket.sent_json == [
            {"type": "auth.required", "data": {"required": True}},
            {
                "type": "auth.result",
                "data": {"success": False, "error": "Invalid token"},
            },
            {"type": "status", "data": {"ok": True}},
            {"type": "auth.result", "data": {"success": True}},
        ]
    finally:
        ws_api.manager = old_manager
        ws_api.get_backend_logger = old_logger
        ws_api.broadcast_ws_log = old_broadcast


def test_websocket_endpoint_shortcut_query_token_skips_auth_prompt(monkeypatch: pytest.MonkeyPatch) -> None:
    websocket = AuthEndpointWebSocket(query_params={"token": "secret-token"})
    manager = FakeAuthEndpointManager()

    old_manager = ws_api.manager
    old_logger = ws_api.get_backend_logger
    old_broadcast = ws_api.broadcast_ws_log
    try:
        monkeypatch.setenv("SIMPLECAR_AUTH_TOKEN", "secret-token")
        ws_api.manager = manager
        ws_api.get_backend_logger = lambda: None
        ws_api.broadcast_ws_log = lambda *args, **kwargs: None

        run_async(ws_api.websocket_endpoint(websocket))

        assert manager.connected == [(websocket, False)]
        assert manager.state_subscriptions == [websocket]
        assert websocket.sent_json == [{"type": "status", "data": {"ok": True}}]
    finally:
        ws_api.manager = old_manager
        ws_api.get_backend_logger = old_logger
        ws_api.broadcast_ws_log = old_broadcast


def test_log_stream_endpoint_rejects_missing_token(monkeypatch: pytest.MonkeyPatch) -> None:
    websocket = AuthEndpointWebSocket()

    old_logger = ws_api.get_backend_logger
    old_broadcast = ws_api.broadcast_ws_log
    try:
        monkeypatch.setenv("SIMPLECAR_AUTH_TOKEN", "secret-token")
        ws_api.get_backend_logger = lambda: None
        ws_api.broadcast_ws_log = lambda *args, **kwargs: None

        run_async(ws_api.log_stream_endpoint(websocket))

        assert websocket.accepted is True
        assert websocket.closed == {"code": 1008, "reason": "Unauthorized"}
    finally:
        ws_api.get_backend_logger = old_logger
        ws_api.broadcast_ws_log = old_broadcast


def test_log_stream_endpoint_accepts_query_token_and_replies_to_ping(monkeypatch: pytest.MonkeyPatch) -> None:
    websocket = AuthEndpointWebSocket(
        query_params={"token": "secret-token"},
        text_messages=["ping", "close"],
    )
    handler_events = []

    class FakeLogHandler:
        def __init__(self, _websocket: Any, history_limit: Any=0, history_offset: Any=0) -> None:
            handler_events.append(("init", history_limit, history_offset))

        async def start(self) -> None:
            handler_events.append("start")

        def stop(self) -> None:
            handler_events.append("stop")

    old_logger = ws_api.get_backend_logger
    old_broadcast = ws_api.broadcast_ws_log
    old_handler = ws_api.WebSocketLogHandler
    try:
        monkeypatch.setenv("SIMPLECAR_AUTH_TOKEN", "secret-token")
        ws_api.get_backend_logger = lambda: None
        ws_api.broadcast_ws_log = lambda *args, **kwargs: None
        ws_api.WebSocketLogHandler = FakeLogHandler

        run_async(ws_api.log_stream_endpoint(websocket))

        assert websocket.accepted is True
        assert websocket.sent_text == ["pong"]
        assert handler_events == [("init", 0, 0), "start", "stop"]
    finally:
        ws_api.get_backend_logger = old_logger
        ws_api.broadcast_ws_log = old_broadcast
        ws_api.WebSocketLogHandler = old_handler


def test_log_stream_endpoint_passes_history_query_params(monkeypatch: pytest.MonkeyPatch) -> None:
    websocket = AuthEndpointWebSocket(
        query_params={
            "token": "secret-token",
            "history_limit": "25",
            "history_offset": "50",
        },
        text_messages=["close"],
    )
    handler_events = []

    class FakeLogHandler:
        def __init__(self, _websocket: Any, history_limit: Any=0, history_offset: Any=0) -> None:
            handler_events.append((history_limit, history_offset))

        async def start(self) -> None:
            pass

        def stop(self) -> None:
            pass

    old_logger = ws_api.get_backend_logger
    old_broadcast = ws_api.broadcast_ws_log
    old_handler = ws_api.WebSocketLogHandler
    try:
        monkeypatch.setenv("SIMPLECAR_AUTH_TOKEN", "secret-token")
        ws_api.get_backend_logger = lambda: None
        ws_api.broadcast_ws_log = lambda *args, **kwargs: None
        ws_api.WebSocketLogHandler = FakeLogHandler

        run_async(ws_api.log_stream_endpoint(websocket))

        assert handler_events == [(25, 50)]
    finally:
        ws_api.get_backend_logger = old_logger
        ws_api.broadcast_ws_log = old_broadcast
        ws_api.WebSocketLogHandler = old_handler


def test_handle_command_returns_unknown_command_error() -> None:
    manager = FakeManager()
    websocket = object()

    old_manager = ws_api.manager
    old_hardware = ws_api.hardware
    try:
        ws_api.manager = manager
        ws_api.hardware = SimpleNamespace()

        run_async(ws_api.handle_command(websocket, {"type": "not.exists", "data": {}}))

        assert manager.personal_messages == [
            (
                websocket,
                {"type": "error", "data": {"message": "Unknown command: not.exists"}},
            )
        ]
    finally:
        ws_api.manager = old_manager
        ws_api.hardware = old_hardware


def test_handle_command_returns_standard_error_payload_on_exception() -> None:
    manager = FakeManager()
    websocket = object()
    hardware = SimpleNamespace(gimbal_home=AsyncMock(side_effect=RuntimeError("boom")))

    old_manager = ws_api.manager
    old_hardware = ws_api.hardware
    old_get_logger = ws_api.get_backend_logger
    try:
        ws_api.manager = manager
        ws_api.hardware = hardware
        ws_api.get_backend_logger = lambda: None

        run_async(ws_api.handle_command(websocket, {"type": "gimbal.home", "data": {}}))

        # 内部异常详情不外泄：统一返回通用错误文案，细节只记后端日志
        assert manager.personal_messages == [
            (websocket, {"type": "error", "data": {"message": "Command failed"}})
        ]
    finally:
        ws_api.manager = old_manager
        ws_api.hardware = old_hardware
        ws_api.get_backend_logger = old_get_logger


def test_sequence_run_returns_already_running_payload() -> None:
    manager = FakeManager()
    websocket = object()
    hardware = SimpleNamespace(start_sequence=AsyncMock(return_value=False))

    old_manager = ws_api.manager
    old_hardware = ws_api.hardware
    try:
        ws_api.manager = manager
        ws_api.hardware = hardware

        run_async(
            ws_api.handle_command(
                websocket,
                {"type": "sequence.run", "data": {"file": "seq_demo.json"}},
            )
        )

        assert manager.personal_messages == [
            (
                websocket,
                {
                    "type": "sequence.run.result",
                    "data": {"success": False, "error": "Sequence already running"},
                },
            )
        ]
        hardware.start_sequence.assert_awaited_once()
    finally:
        ws_api.manager = old_manager
        ws_api.hardware = old_hardware


def test_sequence_run_starts_via_atomic_service_entry() -> None:
    manager = FakeManager()
    websocket = object()
    hardware = SimpleNamespace(start_sequence=AsyncMock(return_value=True))

    old_manager = ws_api.manager
    old_hardware = ws_api.hardware
    try:
        ws_api.manager = manager
        ws_api.hardware = hardware

        run_async(
            ws_api.handle_command(
                websocket,
                {"type": "sequence.run", "data": {"file": "seq_demo.json"}},
            )
        )

        hardware.start_sequence.assert_awaited_once()
        assert hardware.start_sequence.await_args.args[0] == "seq_demo.json"
        assert callable(hardware.start_sequence.await_args.kwargs["status_callback"])
        assert manager.personal_messages == [
            (
                websocket,
                {"type": "sequence.run.result", "data": {"success": True, "started": True}},
            )
        ]
    finally:
        ws_api.manager = old_manager
        ws_api.hardware = old_hardware


def test_sequence_status_and_sensor_status_payload_shape() -> None:
    manager = FakeManager()
    websocket = object()
    hardware = SimpleNamespace(
        is_sequence_running=lambda: True,
        sensor_status=AsyncMock(return_value={"mode": "simulation", "available": True}),
    )

    old_manager = ws_api.manager
    old_hardware = ws_api.hardware
    try:
        ws_api.manager = manager
        ws_api.hardware = hardware

        run_async(ws_api.handle_command(websocket, {"type": "sequence.status", "data": {}}))
        run_async(ws_api.handle_command(websocket, {"type": "sensor.status", "data": {}}))

        assert manager.personal_messages[0][1] == {
            "type": "sequence.status.result",
            "data": {"running": True},
        }
        assert manager.personal_messages[1][1] == {
            "type": "sensor.status",
            "data": {"mode": "simulation", "available": True},
        }
    finally:
        ws_api.manager = old_manager
        ws_api.hardware = old_hardware


def test_sensor_command_result_includes_fresh_status_when_available() -> None:
    manager = FakeManager()
    websocket = object()
    hardware = SimpleNamespace(
        sensor_record=AsyncMock(return_value=True),
        sensor_status=AsyncMock(return_value={"record_status": "recording"}),
    )

    old_manager = ws_api.manager
    old_hardware = ws_api.hardware
    try:
        ws_api.manager = manager
        ws_api.hardware = hardware

        run_async(ws_api.handle_command(websocket, {"type": "sensor.record", "data": {}}))

        assert manager.personal_messages == [
            (
                websocket,
                {
                    "type": "sensor.record.result",
                    "data": {
                        "success": True,
                        "status": {"record_status": "recording"},
                    },
                },
            )
        ]
    finally:
        ws_api.manager = old_manager
        ws_api.hardware = old_hardware


def test_get_state_payload_includes_hardware_mode() -> None:
    manager = FakeManager()
    websocket = object()
    hardware = SimpleNamespace(
        get_state=AsyncMock(return_value=FakeState()),
        get_hardware_runtime=lambda: {"mode": "auto", "degraded": False, "degraded_subsystems": []},
    )

    old_manager = ws_api.manager
    old_hardware = ws_api.hardware
    try:
        ws_api.manager = manager
        ws_api.hardware = hardware

        run_async(ws_api.handle_command(websocket, {"type": "get_state", "data": {}}))

        assert manager.personal_messages == [
            (
                websocket,
                {
                    "type": "state",
                    "data": {"ok": True, "hardware_mode": {"mode": "auto", "degraded": False, "degraded_subsystems": []}},
                },
            )
        ]
    finally:
        ws_api.manager = old_manager
        ws_api.hardware = old_hardware


@pytest.mark.parametrize(
    "cmd_type,data,expected_message",
    [
        ("sequence.run", {}, "Invalid payload: file must be a non-empty string"),
        ("sequence.run", {"file": "../seq_demo.json"}, "Invalid payload: file must be a plain filename without path separators"),
        ("sequence.run", {"file": "seq_demo"}, "Invalid payload: file must end with .json"),
        ("gimbal.set_pos", {"axis": "bad", "degrees": 1}, "Invalid payload: axis must be one of: yaw, pitch, roll"),
        ("lift.move_to", {"position_mm": "bad"}, "Invalid payload: position_mm must be a number"),
        ("lift.stop", {"reason": ""}, "Invalid payload: reason must be a non-empty string"),
        ("chassis.move", {"direction": "forward", "speed": "fast"}, "Invalid payload: speed must be a number"),
        ("sensor.replay", {"bag_file": 123}, "Invalid payload: bag_file must be a string"),
        ("gimbal.set_multi", {"positions": {}}, "Invalid payload: positions must not be empty"),
        ("gimbal.set_multi", {"positions": "yaw"}, "Invalid payload: positions must be an object"),
        ("gimbal.set_multi", {"positions": {"bad": 1}}, "Invalid payload: positions keys must be yaw, pitch, or roll"),
        ("gimbal.set_multi", {"positions": {"yaw": "x"}}, "Invalid payload: positions.yaw must be a number"),
        ("chassis.move", {"direction": "sideways", "speed": 1}, "Invalid payload: direction must be one of: forward, backward, stop"),
        ("chassis.move", {"direction": "forward", "speed": 1, "steering": "wide"}, "Invalid payload: steering must be a number"),
        ("gimbal.set_pos", {"axis": "yaw", "degrees": float("nan")}, "Invalid payload: degrees must be a finite number"),
        ("lift.move_to", {"position_mm": float("inf")}, "Invalid payload: position_mm must be a finite number"),
        ("gimbal.set_multi", {"positions": {"yaw": float("nan")}}, "Invalid payload: positions.yaw must be a finite number"),
        ("lift.move_to", {"position_mm": 100, "speed": 2.5}, "Invalid payload: speed must be an integer"),
        ("sensor.replay", {"bag_file": "x.bag", "loop": "yes"}, "Invalid payload: loop must be a boolean"),
        ("chassis.stop", 5, "Invalid payload: data must be an object"),
    ],
)
def test_handle_command_rejects_invalid_payloads(cmd_type: Any, data: Any, expected_message: Any) -> None:
    manager = FakeManager()
    websocket = object()

    old_manager = ws_api.manager
    old_hardware = ws_api.hardware
    try:
        ws_api.manager = manager
        ws_api.hardware = SimpleNamespace()

        run_async(ws_api.handle_command(websocket, {"type": cmd_type, "data": data}))

        assert manager.personal_messages == [
            (websocket, {"type": "error", "data": {"message": expected_message}})
        ]
    finally:
        ws_api.manager = old_manager
        ws_api.hardware = old_hardware


def test_sensor_subscribe_is_deduplicated_per_connection() -> None:
    manager = FakeManager()
    websocket = object()

    old_manager = ws_api.manager
    old_hardware = ws_api.hardware
    try:
        ws_api.manager = manager
        ws_api.hardware = SimpleNamespace()

        run_async(ws_api.handle_command(websocket, {"type": "sensor.subscribe", "data": {}}))
        run_async(ws_api.handle_command(websocket, {"type": "sensor.subscribe", "data": {}}))

        assert manager.sensor_register_count == 1

        callback = manager.sensor_callbacks[websocket]
        run_async(callback({"alive": True}))

        message_types = [payload["type"] for _, payload in manager.personal_messages]
        assert message_types.count("sensor.subscribe.result") == 2
        assert "sensor.status.update" in message_types
    finally:
        ws_api.manager = old_manager
        ws_api.hardware = old_hardware


def test_sensor_subscribe_pushes_current_status_immediately() -> None:
    manager = FakeManager()
    websocket = object()
    hardware = SimpleNamespace(
        sensor_status=AsyncMock(return_value={"mode": "real", "record_status": "recording"}),
    )

    old_manager = ws_api.manager
    old_hardware = ws_api.hardware
    try:
        ws_api.manager = manager
        ws_api.hardware = hardware

        run_async(ws_api.handle_command(websocket, {"type": "sensor.subscribe", "data": {}}))

        assert manager.personal_messages == [
            (
                websocket,
                {
                    "type": "sensor.status.update",
                    "data": {"mode": "real", "record_status": "recording"},
                },
            ),
            (
                websocket,
                {"type": "sensor.subscribe.result", "data": {"success": True}},
            ),
        ]
    finally:
        ws_api.manager = old_manager
        ws_api.hardware = old_hardware


def test_connection_manager_disconnect_unsubscribes_sensor_callback() -> None:
    fake_hardware = FakeHardwareForService()
    manager = object.__new__(ConnectionManager)
    manager.active_connections = set()
    manager._state_callbacks = {}
    manager._sensor_callbacks = {}
    manager._hardware = fake_hardware

    websocket = FakeWebSocket()
    run_async(manager.connect(websocket))

    async def sensor_callback(_status: Any) -> Any:
        return None

    assert manager.register_sensor_subscription(websocket, sensor_callback) is True
    assert manager.register_sensor_subscription(websocket, sensor_callback) is False

    run_async(manager.disconnect(websocket))

    assert websocket.accepted is True
    assert len(fake_hardware.state_registered) == 1
    assert len(fake_hardware.state_unregistered) == 1
    assert fake_hardware.sensor_registered == [sensor_callback]
    assert fake_hardware.sensor_unregistered == [sensor_callback]
    assert websocket not in manager.active_connections


def test_connection_manager_broadcast_disconnects_failed_connections() -> None:
    fake_hardware = FakeHardwareForService()
    manager = object.__new__(ConnectionManager)
    ok_websocket = FakeWebSocket()
    bad_websocket = FailingWebSocket()
    manager.active_connections = {ok_websocket, bad_websocket}
    manager._state_callbacks = {}
    manager._sensor_callbacks = {}
    manager._hardware = fake_hardware

    run_async(manager.broadcast({"type": "status", "data": {"ok": True}}))

    assert ok_websocket.sent == [{"type": "status", "data": {"ok": True}}]
    assert bad_websocket not in manager.active_connections


def test_state_broadcast_service_notifies_sync_and_async_callbacks() -> None:
    service = StateBroadcastService(interval=0.001)
    sync_payloads = []
    async_payloads = []

    def sync_callback(data: Any) -> None:
        sync_payloads.append(data)

    async def async_callback(data: Any) -> None:
        async_payloads.append(data)

    logger_errors = []
    service.register_callback(sync_callback)
    service.register_callback(async_callback)

    async def run_once() -> Any:
        task = service.start(lambda: asyncio.sleep(0, result=SimpleNamespace(to_dict=lambda: {"ok": True})), logger=SimpleNamespace(error=logger_errors.append))
        await asyncio.sleep(0.02)
        await service.stop()
        return task

    run_async(run_once())

    assert sync_payloads
    assert async_payloads
    assert logger_errors == []


def test_websocket_endpoint_disconnect_path_triggers_cleanup() -> None:
    endpoint_manager = FakeEndpointManager()
    websocket = EndpointWebSocket(
        messages=[{"type": "sensor.status", "data": {}}],
        terminal_error=WebSocketDisconnect(),
    )
    handle_command = AsyncMock()

    old_manager = ws_api.manager
    old_handle_command = ws_api.handle_command
    old_get_logger = ws_api.get_backend_logger
    old_ws_log = ws_api.broadcast_ws_log
    try:
        ws_api.manager = endpoint_manager
        ws_api.handle_command = handle_command
        ws_api.get_backend_logger = lambda: None
        ws_api.broadcast_ws_log = lambda *_args, **_kwargs: None

        run_async(ws_api.websocket_endpoint(websocket))

        assert endpoint_manager.connected == [websocket]
        assert endpoint_manager.disconnected == [websocket]
        assert handle_command.await_count == 1
    finally:
        ws_api.manager = old_manager
        ws_api.handle_command = old_handle_command
        ws_api.get_backend_logger = old_get_logger
        ws_api.broadcast_ws_log = old_ws_log


def test_websocket_endpoint_exception_path_triggers_cleanup() -> None:
    endpoint_manager = FakeEndpointManager()
    websocket = EndpointWebSocket(messages=[], terminal_error=RuntimeError("broken receive"))
    handle_command = AsyncMock()

    old_manager = ws_api.manager
    old_handle_command = ws_api.handle_command
    old_get_logger = ws_api.get_backend_logger
    old_ws_log = ws_api.broadcast_ws_log
    try:
        ws_api.manager = endpoint_manager
        ws_api.handle_command = handle_command
        ws_api.get_backend_logger = lambda: None
        ws_api.broadcast_ws_log = lambda *_args, **_kwargs: None

        run_async(ws_api.websocket_endpoint(websocket))

        assert endpoint_manager.connected == [websocket]
        assert endpoint_manager.disconnected == [websocket]
        assert handle_command.await_count == 0
    finally:
        ws_api.manager = old_manager
        ws_api.handle_command = old_handle_command
        ws_api.get_backend_logger = old_get_logger
        ws_api.broadcast_ws_log = old_ws_log


# ---------------------------------------------------------------------------
# 覆盖率攻坚：剩余命令处理器 + 失败/日志分支
# ---------------------------------------------------------------------------
class _RecordingLogger:
    def __init__(self) -> None:
        self.infos: list[str] = []
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def info(self, message: Any) -> None:
        self.infos.append(str(message))

    def error(self, message: Any) -> None:
        self.errors.append(str(message))

    def warning(self, message: Any) -> None:
        self.warnings.append(str(message))


def _swap_command_context(manager: Any, hardware: Any) -> Any:
    """Swap ws_api globals, returning a restore callable."""
    old_manager = ws_api.manager
    old_hardware = ws_api.hardware
    ws_api.manager = manager
    ws_api.hardware = hardware
    return lambda: (setattr(ws_api, "manager", old_manager), setattr(ws_api, "hardware", old_hardware))


def test_gimbal_set_multi_dispatch_normalizes_positions() -> None:
    manager = FakeManager()
    hardware = SimpleNamespace(gimbal_set_multi=AsyncMock(return_value=True))
    websocket = object()
    restore = _swap_command_context(manager, hardware)
    try:
        run_async(
            ws_api.handle_command(
                websocket,
                {"type": "gimbal.set_multi", "data": {"positions": {"yaw": 5, "pitch": -3}}},
            )
        )
        hardware.gimbal_set_multi.assert_awaited_once_with(
            positions={"yaw": 5.0, "pitch": -3.0}, velocity=None
        )
        assert manager.personal_messages == [
            (websocket, {"type": "gimbal.set_multi.result", "data": {"success": True}})
        ]
    finally:
        restore()


def test_gimbal_set_pos_without_velocity_passes_none() -> None:
    manager = FakeManager()
    hardware = SimpleNamespace(gimbal_set_pos=AsyncMock(return_value=True))
    websocket = object()
    restore = _swap_command_context(manager, hardware)
    try:
        run_async(
            ws_api.handle_command(
                websocket,
                {"type": "gimbal.set_pos", "data": {"axis": "roll", "degrees": 10}},
            )
        )
        hardware.gimbal_set_pos.assert_awaited_once_with(axis="roll", degrees=10, velocity=None)
    finally:
        restore()


def test_gimbal_stop_enable_disable_dispatch() -> None:
    manager = FakeManager()
    hardware = SimpleNamespace(
        gimbal_stop=AsyncMock(return_value=None),
        gimbal_enable=AsyncMock(return_value=None),
        gimbal_disable=AsyncMock(return_value=None),
    )
    websocket = object()
    restore = _swap_command_context(manager, hardware)
    try:
        for cmd in ("gimbal.stop", "gimbal.enable", "gimbal.disable"):
            run_async(ws_api.handle_command(websocket, {"type": cmd, "data": {}}))
        hardware.gimbal_stop.assert_awaited_once_with()
        hardware.gimbal_enable.assert_awaited_once_with()
        hardware.gimbal_disable.assert_awaited_once_with()
        assert [m[1]["type"] for m in manager.personal_messages] == [
            "gimbal.stop.result",
            "gimbal.enable.result",
            "gimbal.disable.result",
        ]
    finally:
        restore()


def test_lift_home_enable_disable_dispatch() -> None:
    manager = FakeManager()
    hardware = SimpleNamespace(
        lift_home=AsyncMock(return_value=None),
        lift_enable=AsyncMock(return_value=None),
        lift_disable=AsyncMock(return_value=None),
    )
    websocket = object()
    restore = _swap_command_context(manager, hardware)
    try:
        for cmd in ("lift.home", "lift.enable", "lift.disable"):
            run_async(ws_api.handle_command(websocket, {"type": cmd, "data": {}}))
        hardware.lift_home.assert_awaited_once_with()
        hardware.lift_enable.assert_awaited_once_with()
        hardware.lift_disable.assert_awaited_once_with()
    finally:
        restore()


def test_chassis_reset_odometry_dispatch() -> None:
    manager = FakeManager()
    hardware = SimpleNamespace(chassis_reset_odometry=AsyncMock(return_value=None))
    websocket = object()
    restore = _swap_command_context(manager, hardware)
    try:
        run_async(ws_api.handle_command(websocket, {"type": "chassis.reset_odometry", "data": {}}))
        hardware.chassis_reset_odometry.assert_awaited_once_with()
        assert manager.personal_messages == [
            (websocket, {"type": "chassis.reset_odometry.result", "data": {"success": True}})
        ]
    finally:
        restore()


def test_emergency_stop_broadcasts_and_logs_warning() -> None:
    manager = FakeManager()
    hardware = SimpleNamespace(emergency_stop=AsyncMock(return_value=None))
    websocket = object()
    logger = _RecordingLogger()
    restore = _swap_command_context(manager, hardware)
    old_get_logger = ws_commands.get_backend_logger
    try:
        ws_commands.get_backend_logger = lambda: logger
        run_async(ws_api.handle_command(websocket, {"type": "emergency_stop", "data": {}}))
        hardware.emergency_stop.assert_awaited_once_with()
        assert manager.broadcast_messages == [
            {"type": "emergency_stop", "data": {"triggered": True, "by": "user"}}
        ]
        assert logger.warnings == ["[WS] EMERGENCY STOP triggered by user"]
    finally:
        restore()
        ws_commands.get_backend_logger = old_get_logger


def test_enable_all_disable_all_enabled_status_dispatch() -> None:
    manager = FakeManager()
    hardware = SimpleNamespace(
        enable_all=AsyncMock(return_value={"chassis": True, "gimbal": True}),
        disable_all=AsyncMock(return_value={"chassis": False, "gimbal": False}),
        get_enabled_status=AsyncMock(return_value={"chassis": True, "gimbal": True}),
    )
    websocket = object()
    restore = _swap_command_context(manager, hardware)
    try:
        for cmd in ("enable_all", "disable_all", "get_enabled_status"):
            run_async(ws_api.handle_command(websocket, {"type": cmd, "data": {}}))
        assert manager.personal_messages == [
            (websocket, {"type": "enable_all.result", "data": {"chassis": True, "gimbal": True}}),
            (websocket, {"type": "disable_all.result", "data": {"chassis": False, "gimbal": False}}),
            (websocket, {"type": "enabled_status", "data": {"chassis": True, "gimbal": True}}),
        ]
    finally:
        restore()


def test_sensor_stop_stop_record_stop_replay_kill_all_dispatch() -> None:
    manager = FakeManager()
    hardware = SimpleNamespace(
        sensor_stop=AsyncMock(return_value=True),
        sensor_stop_record=AsyncMock(return_value=True),
        sensor_stop_replay=AsyncMock(return_value=True),
        sensor_kill_all=AsyncMock(return_value=True),
        sensor_status=AsyncMock(return_value={"mode": "simulation"}),
    )
    websocket = object()
    restore = _swap_command_context(manager, hardware)
    try:
        for cmd in ("sensor.stop", "sensor.stop_record", "sensor.stop_replay", "sensor.kill_all"):
            run_async(ws_api.handle_command(websocket, {"type": cmd, "data": {}}))
        hardware.sensor_stop.assert_awaited_once_with()
        hardware.sensor_stop_record.assert_awaited_once_with()
        hardware.sensor_stop_replay.assert_awaited_once_with()
        hardware.sensor_kill_all.assert_awaited_once_with()
        assert [m[1]["type"] for m in manager.personal_messages] == [
            "sensor.stop.result",
            "sensor.stop_record.result",
            "sensor.stop_replay.result",
            "sensor.kill_all.result",
        ]
        assert all(m[1]["data"]["success"] is True for m in manager.personal_messages)
    finally:
        restore()


def test_send_sensor_result_includes_status_error_on_failure() -> None:
    manager = FakeManager()
    hardware = SimpleNamespace(
        sensor_record=AsyncMock(return_value=True),
        sensor_status=AsyncMock(side_effect=RuntimeError("sensor down")),
    )
    websocket = object()
    restore = _swap_command_context(manager, hardware)
    try:
        run_async(ws_api.handle_command(websocket, {"type": "sensor.record", "data": {}}))
        assert manager.personal_messages == [
            (
                websocket,
                {
                    "type": "sensor.record.result",
                    "data": {"success": True, "status_error": "sensor down"},
                },
            )
        ]
    finally:
        restore()


def test_sequence_run_status_callback_broadcasts_updates() -> None:
    manager = FakeManager()
    hardware = SimpleNamespace(start_sequence=AsyncMock(return_value=True))
    websocket = object()
    restore = _swap_command_context(manager, hardware)
    try:
        run_async(
            ws_api.handle_command(
                websocket,
                {"type": "sequence.run", "data": {"file": "seq_demo.json"}},
            )
        )
        status_cb = hardware.start_sequence.await_args.kwargs["status_callback"]
        run_async(status_cb({"status": "running", "running": True}))
        assert manager.broadcast_messages == [
            {"type": "sequence.update", "data": {"status": "running", "running": True}}
        ]
    finally:
        restore()


# ---------------------------------------------------------------------------
# 覆盖率攻坚：websocket 端点 logger / 参数解析 / 超时分支
# ---------------------------------------------------------------------------
def test_websocket_endpoint_logs_connect_recv_disconnect() -> None:
    endpoint_manager = FakeEndpointManager()
    websocket = EndpointWebSocket(
        messages=[{"type": "sensor.status", "data": {}}],
        terminal_error=WebSocketDisconnect(),
    )
    handle_command = AsyncMock()
    logger = _RecordingLogger()

    old_manager = ws_api.manager
    old_handle_command = ws_api.handle_command
    old_get_logger = ws_api.get_backend_logger
    old_ws_log = ws_api.broadcast_ws_log
    try:
        ws_api.manager = endpoint_manager
        ws_api.handle_command = handle_command
        ws_api.get_backend_logger = lambda: logger
        ws_api.broadcast_ws_log = lambda *_args, **_kwargs: None

        run_async(ws_api.websocket_endpoint(websocket))

        assert "WebSocket connected: 127.0.0.1" in logger.infos
        assert "WebSocket recv: sensor.status from 127.0.0.1" in logger.infos
        assert "WebSocket disconnected: 127.0.0.1" in logger.infos
    finally:
        ws_api.manager = old_manager
        ws_api.handle_command = old_handle_command
        ws_api.get_backend_logger = old_get_logger
        ws_api.broadcast_ws_log = old_ws_log


def test_websocket_endpoint_exception_logged_with_logger() -> None:
    endpoint_manager = FakeEndpointManager()
    websocket = EndpointWebSocket(messages=[], terminal_error=RuntimeError("broken receive"))
    handle_command = AsyncMock()
    logger = _RecordingLogger()

    old_manager = ws_api.manager
    old_handle_command = ws_api.handle_command
    old_get_logger = ws_api.get_backend_logger
    old_ws_log = ws_api.broadcast_ws_log
    try:
        ws_api.manager = endpoint_manager
        ws_api.handle_command = handle_command
        ws_api.get_backend_logger = lambda: logger
        ws_api.broadcast_ws_log = lambda *_args, **_kwargs: None

        run_async(ws_api.websocket_endpoint(websocket))

        assert any("WebSocket error: broken receive" in e for e in logger.errors)
    finally:
        ws_api.manager = old_manager
        ws_api.handle_command = old_handle_command
        ws_api.get_backend_logger = old_get_logger
        ws_api.broadcast_ws_log = old_ws_log


def test_websocket_endpoint_connection_error_logged() -> None:
    class _RaisingConnectManager:
        def __init__(self) -> None:
            self.disconnected: list[Any] = []

        async def connect(self, _websocket: Any) -> None:
            raise RuntimeError("connect boom")

        async def disconnect(self, websocket: Any) -> None:
            self.disconnected.append(websocket)

    manager = _RaisingConnectManager()
    websocket = EndpointWebSocket()
    logger = _RecordingLogger()

    old_manager = ws_api.manager
    old_handle_command = ws_api.handle_command
    old_get_logger = ws_api.get_backend_logger
    old_ws_log = ws_api.broadcast_ws_log
    try:
        ws_api.manager = manager
        ws_api.handle_command = AsyncMock()
        ws_api.get_backend_logger = lambda: logger
        ws_api.broadcast_ws_log = lambda *_args, **_kwargs: None

        run_async(ws_api.websocket_endpoint(websocket))

        assert any("WebSocket connection error: connect boom" in e for e in logger.errors)
        assert manager.disconnected == [websocket]
    finally:
        ws_api.manager = old_manager
        ws_api.handle_command = old_handle_command
        ws_api.get_backend_logger = old_get_logger
        ws_api.broadcast_ws_log = old_ws_log


def test_websocket_endpoint_auth_invalid_payload(monkeypatch: pytest.MonkeyPatch) -> None:
    websocket = AuthEndpointWebSocket(json_messages=[{"type": "auth", "data": {}}])
    manager = FakeAuthEndpointManager()

    old_manager = ws_api.manager
    old_logger = ws_api.get_backend_logger
    old_broadcast = ws_api.broadcast_ws_log
    try:
        monkeypatch.setenv("SIMPLECAR_AUTH_TOKEN", "secret-token")
        ws_api.manager = manager
        ws_api.get_backend_logger = lambda: None
        ws_api.broadcast_ws_log = lambda *args, **kwargs: None

        run_async(ws_api.websocket_endpoint(websocket))

        assert websocket.sent_json == [
            {"type": "auth.required", "data": {"required": True}},
            {
                "type": "auth.result",
                "data": {"success": False, "error": "Invalid payload: token must be a non-empty string"},
            },
        ]
    finally:
        ws_api.manager = old_manager
        ws_api.get_backend_logger = old_logger
        ws_api.broadcast_ws_log = old_broadcast


def test_log_stream_endpoint_invalid_history_params(monkeypatch: pytest.MonkeyPatch) -> None:
    websocket = AuthEndpointWebSocket(
        query_params={
            "token": "secret-token",
            "history_limit": "abc",
            "history_offset": "def",
        },
        text_messages=["close"],
    )
    handler_events = []

    class FakeLogHandler:
        def __init__(self, _websocket: Any, history_limit: Any = 0, history_offset: Any = 0) -> None:
            handler_events.append((history_limit, history_offset))

        async def start(self) -> None:
            pass

        def stop(self) -> None:
            pass

    old_logger = ws_api.get_backend_logger
    old_broadcast = ws_api.broadcast_ws_log
    old_handler = ws_api.WebSocketLogHandler
    try:
        monkeypatch.setenv("SIMPLECAR_AUTH_TOKEN", "secret-token")
        ws_api.get_backend_logger = lambda: None
        ws_api.broadcast_ws_log = lambda *args, **kwargs: None
        ws_api.WebSocketLogHandler = FakeLogHandler

        run_async(ws_api.log_stream_endpoint(websocket))

        assert handler_events == [(0, 0)]
    finally:
        ws_api.get_backend_logger = old_logger
        ws_api.broadcast_ws_log = old_broadcast
        ws_api.WebSocketLogHandler = old_handler


def test_log_stream_endpoint_logs_connect_and_disconnect(monkeypatch: pytest.MonkeyPatch) -> None:
    websocket = AuthEndpointWebSocket(
        query_params={"token": "secret-token"},
        text_messages=["close"],
    )
    logger = _RecordingLogger()

    class FakeLogHandler:
        def __init__(self, _websocket: Any, history_limit: Any = 0, history_offset: Any = 0) -> None:
            pass

        async def start(self) -> None:
            pass

        def stop(self) -> None:
            pass

    old_logger = ws_api.get_backend_logger
    old_broadcast = ws_api.broadcast_ws_log
    old_handler = ws_api.WebSocketLogHandler
    try:
        monkeypatch.setenv("SIMPLECAR_AUTH_TOKEN", "secret-token")
        ws_api.get_backend_logger = lambda: logger
        ws_api.broadcast_ws_log = lambda *args, **kwargs: None
        ws_api.WebSocketLogHandler = FakeLogHandler

        run_async(ws_api.log_stream_endpoint(websocket))

        assert "Log stream WebSocket connected" in logger.infos
        assert "Log stream WebSocket disconnected" in logger.infos
    finally:
        ws_api.get_backend_logger = old_logger
        ws_api.broadcast_ws_log = old_broadcast
        ws_api.WebSocketLogHandler = old_handler


def test_log_stream_endpoint_disconnect_and_error_paths(monkeypatch: pytest.MonkeyPatch) -> None:
    class FakeLogHandler:
        def __init__(self, _websocket: Any, history_limit: Any = 0, history_offset: Any = 0) -> None:
            pass

        async def start(self) -> None:
            pass

        def stop(self) -> None:
            pass

    old_logger = ws_api.get_backend_logger
    old_broadcast = ws_api.broadcast_ws_log
    old_handler = ws_api.WebSocketLogHandler
    try:
        monkeypatch.setenv("SIMPLECAR_AUTH_TOKEN", "secret-token")

        # WebSocketDisconnect 静默收尾
        ws_disconnect = AuthEndpointWebSocket(
            query_params={"token": "secret-token"},
            terminal_error=WebSocketDisconnect(),
        )
        ws_api.get_backend_logger = lambda: None
        ws_api.broadcast_ws_log = lambda *args, **kwargs: None
        ws_api.WebSocketLogHandler = FakeLogHandler
        run_async(ws_api.log_stream_endpoint(ws_disconnect))
        assert ws_disconnect.accepted is True

        # 通用异常记录到后端日志
        ws_error = AuthEndpointWebSocket(
            query_params={"token": "secret-token"},
            terminal_error=RuntimeError("stream boom"),
        )
        logger = _RecordingLogger()
        ws_api.get_backend_logger = lambda: logger
        run_async(ws_api.log_stream_endpoint(ws_error))
        assert any("Log stream error: stream boom" in e for e in logger.errors)
    finally:
        ws_api.get_backend_logger = old_logger
        ws_api.broadcast_ws_log = old_broadcast
        ws_api.WebSocketLogHandler = old_handler


def test_handle_command_timeout_error_returns_operation_message() -> None:
    manager = FakeManager()
    websocket = object()
    hardware = SimpleNamespace(
        gimbal_home=AsyncMock(side_effect=TimeoutError("gimbal.home timed out after 5.0s"))
    )
    logger = _RecordingLogger()
    restore = _swap_command_context(manager, hardware)
    old_get_logger = ws_api.get_backend_logger
    try:
        ws_api.get_backend_logger = lambda: logger
        run_async(ws_api.handle_command(websocket, {"type": "gimbal.home", "data": {}}))
        assert manager.personal_messages == [
            (
                websocket,
                {"type": "error", "data": {"message": "gimbal.home timed out after 5.0s"}},
            )
        ]
        assert any("Command timed out (gimbal.home)" in e for e in logger.errors)
    finally:
        restore()
        ws_api.get_backend_logger = old_get_logger


def test_handle_command_exception_logs_detail_with_logger() -> None:
    manager = FakeManager()
    websocket = object()
    hardware = SimpleNamespace(gimbal_home=AsyncMock(side_effect=RuntimeError("boom")))
    logger = _RecordingLogger()
    restore = _swap_command_context(manager, hardware)
    old_get_logger = ws_api.get_backend_logger
    try:
        ws_api.get_backend_logger = lambda: logger
        run_async(ws_api.handle_command(websocket, {"type": "gimbal.home", "data": {}}))
        assert manager.personal_messages == [
            (websocket, {"type": "error", "data": {"message": "Command failed"}})
        ]
        assert any("Command error (gimbal.home): RuntimeError: boom" in e for e in logger.errors)
    finally:
        restore()
        ws_api.get_backend_logger = old_get_logger


# ---------------------------------------------------------------------------
# 底盘 dead-man：心跳命令与手动运动持有者跟踪
# ---------------------------------------------------------------------------

def test_chassis_heartbeat_command_dispatches_and_reports_refreshed() -> None:
    manager = FakeManager()
    websocket = object()
    hardware = SimpleNamespace(chassis_heartbeat=AsyncMock(return_value=True))
    manager.claim_chassis_motion(websocket)
    restore = _swap_command_context(manager, hardware)
    try:
        run_async(ws_api.handle_command(websocket, {"type": "chassis.heartbeat", "data": {}}))
        hardware.chassis_heartbeat.assert_awaited_once_with()
        assert manager.personal_messages == [
            (
                websocket,
                {"type": "chassis.heartbeat.result", "data": {"success": True, "refreshed": True}},
            )
        ]
    finally:
        restore()


def test_chassis_heartbeat_on_idle_chassis_is_not_an_error() -> None:
    """底盘空闲时心跳没有租约可续：success 仍为 True，refreshed=False。"""
    manager = FakeManager()
    websocket = object()
    hardware = SimpleNamespace(chassis_heartbeat=AsyncMock(return_value=False))
    restore = _swap_command_context(manager, hardware)
    try:
        run_async(ws_api.handle_command(websocket, {"type": "chassis.heartbeat", "data": {}}))
        assert manager.personal_messages == [
            (
                websocket,
                {"type": "chassis.heartbeat.result", "data": {"success": True, "refreshed": False}},
            )
        ]
    finally:
        restore()


def test_chassis_move_claims_motion_owner_and_stop_releases() -> None:
    manager = FakeManager()
    websocket = object()
    hardware = SimpleNamespace(chassis_move=AsyncMock(return_value=None))
    restore = _swap_command_context(manager, hardware)
    try:
        run_async(
            ws_api.handle_command(
                websocket,
                {"type": "chassis.move", "data": {"direction": "forward", "speed": 0.4, "steering": 0}},
            )
        )
        assert manager.chassis_motion_owner is websocket

        run_async(
            ws_api.handle_command(
                websocket,
                {"type": "chassis.move", "data": {"direction": "stop", "speed": 0}},
            )
        )
        assert manager.chassis_motion_owner is None
        assert ("claim", websocket) in manager.motion_owner_events
        assert ("clear", None) in manager.motion_owner_events
    finally:
        restore()


def test_chassis_stop_command_releases_motion_owner() -> None:
    manager = FakeManager()
    websocket = object()
    hardware = SimpleNamespace(chassis_stop=AsyncMock(return_value=None))
    restore = _swap_command_context(manager, hardware)
    try:
        manager.claim_chassis_motion(websocket)
        run_async(ws_api.handle_command(websocket, {"type": "chassis.stop", "data": {}}))
        assert manager.chassis_motion_owner is None
    finally:
        restore()


def test_emergency_stop_clears_motion_owner() -> None:
    manager = FakeManager()
    websocket = object()
    hardware = SimpleNamespace(emergency_stop=AsyncMock(return_value=None))
    restore = _swap_command_context(manager, hardware)
    try:
        manager.claim_chassis_motion(websocket)
        run_async(ws_api.handle_command(websocket, {"type": "emergency_stop", "data": {}}))
        assert manager.chassis_motion_owner is None
        assert ("clear", None) in manager.motion_owner_events
    finally:
        restore()


def test_sequence_run_clears_motion_owner_when_started() -> None:
    """序列接管车辆运动：其前建立的手动持有关系必须清除，避免断连误停序列。"""
    manager = FakeManager()
    websocket = object()
    hardware = SimpleNamespace(start_sequence=AsyncMock(return_value=True))
    restore = _swap_command_context(manager, hardware)
    try:
        manager.claim_chassis_motion(websocket)
        run_async(
            ws_api.handle_command(websocket, {"type": "sequence.run", "data": {"file": "seq_demo.json"}})
        )
        assert manager.chassis_motion_owner is None
    finally:
        restore()


def test_sequence_run_already_running_keeps_motion_owner() -> None:
    manager = FakeManager()
    websocket = object()
    hardware = SimpleNamespace(start_sequence=AsyncMock(return_value=False))
    restore = _swap_command_context(manager, hardware)
    try:
        manager.claim_chassis_motion(websocket)
        run_async(
            ws_api.handle_command(websocket, {"type": "sequence.run", "data": {"file": "seq_demo.json"}})
        )
        assert manager.chassis_motion_owner is websocket
    finally:
        restore()


def test_websocket_endpoint_heartbeat_is_quiet_in_logs() -> None:
    """高频 chassis.heartbeat 不写命令日志与日志流，避免按住方向键期间刷屏。"""
    endpoint_manager = FakeEndpointManager()
    websocket = EndpointWebSocket(
        messages=[{"type": "chassis.heartbeat", "data": {}}],
        terminal_error=WebSocketDisconnect(),
    )
    handle_command = AsyncMock()
    logger = _RecordingLogger()
    ws_log_messages = []

    old_manager = ws_api.manager
    old_handle_command = ws_api.handle_command
    old_get_logger = ws_api.get_backend_logger
    old_ws_log = ws_api.broadcast_ws_log
    try:
        ws_api.manager = endpoint_manager
        ws_api.handle_command = handle_command
        ws_api.get_backend_logger = lambda: logger
        ws_api.broadcast_ws_log = lambda msg, *_a, **_k: ws_log_messages.append(msg)

        run_async(ws_api.websocket_endpoint(websocket))

        assert handle_command.await_count == 1
        assert handle_command.await_args.args[1]["type"] == "chassis.heartbeat"
        assert not any("chassis.heartbeat" in i for i in logger.infos)
        assert not any("chassis.heartbeat" in m for m in ws_log_messages)
    finally:
        ws_api.manager = old_manager
        ws_api.handle_command = old_handle_command
        ws_api.get_backend_logger = old_get_logger
        ws_api.broadcast_ws_log = old_ws_log


def test_websocket_endpoint_non_quiet_command_still_logged() -> None:
    """普通命令的日志行为不受 QUIET_COMMANDS 影响（回归保护）。"""
    endpoint_manager = FakeEndpointManager()
    websocket = EndpointWebSocket(
        messages=[{"type": "sensor.status", "data": {}}],
        terminal_error=WebSocketDisconnect(),
    )
    handle_command = AsyncMock()
    logger = _RecordingLogger()
    ws_log_messages = []

    old_manager = ws_api.manager
    old_handle_command = ws_api.handle_command
    old_get_logger = ws_api.get_backend_logger
    old_ws_log = ws_api.broadcast_ws_log
    try:
        ws_api.manager = endpoint_manager
        ws_api.handle_command = handle_command
        ws_api.get_backend_logger = lambda: logger
        ws_api.broadcast_ws_log = lambda msg, *_a, **_k: ws_log_messages.append(msg)

        run_async(ws_api.websocket_endpoint(websocket))

        assert any("WebSocket recv: sensor.status" in i for i in logger.infos)
        assert any("Command from 127.0.0.1: sensor.status" in m for m in ws_log_messages)
    finally:
        ws_api.manager = old_manager
        ws_api.handle_command = old_handle_command
        ws_api.get_backend_logger = old_get_logger
        ws_api.broadcast_ws_log = old_ws_log


@pytest.mark.parametrize("cmd", [
    "gimbal.home", "gimbal.stop", "gimbal.enable", "gimbal.disable",
    "lift.home", "lift.stop", "lift.enable", "lift.disable", "chassis.stop",
])
def test_motion_delivery_failure_is_reported(cmd: str) -> None:
    manager = FakeManager()
    websocket = object()
    manager.claim_chassis_motion(websocket)
    hardware = SimpleNamespace(**{cmd.replace(".", "_"): AsyncMock(return_value=False)})
    restore = _swap_command_context(manager, hardware)
    try:
        run_async(ws_api.handle_command(websocket, {"type": cmd, "data": {}}))
        assert manager.personal_messages[-1][1] == {
            "type": f"{cmd}.result", "data": {"success": False}
        }
        assert manager.chassis_motion_owner is websocket
    finally:
        restore()


def test_failed_move_does_not_transfer_owner() -> None:
    manager = FakeManager()
    owner, observer = object(), object()
    manager.claim_chassis_motion(owner)
    hardware = SimpleNamespace(chassis_move=AsyncMock(return_value=False))
    restore = _swap_command_context(manager, hardware)
    try:
        run_async(ws_api.handle_command(observer, {
            "type": "chassis.move", "data": {"direction": "forward", "speed": 0.4}
        }))
        assert manager.chassis_motion_owner is owner
        assert manager.personal_messages[-1][1]["data"]["success"] is False
    finally:
        restore()


def test_observer_heartbeat_cannot_renew_owners_motion() -> None:
    manager = FakeManager()
    owner, observer = object(), object()
    manager.claim_chassis_motion(owner)
    hardware = SimpleNamespace(chassis_heartbeat=AsyncMock(return_value=True))
    restore = _swap_command_context(manager, hardware)
    try:
        run_async(ws_api.handle_command(observer, {"type": "chassis.heartbeat", "data": {}}))
        hardware.chassis_heartbeat.assert_not_awaited()
        assert manager.personal_messages[-1][1]["data"]["refreshed"] is False
    finally:
        restore()
