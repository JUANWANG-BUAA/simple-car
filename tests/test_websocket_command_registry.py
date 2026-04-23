#!/usr/bin/env python3
"""Regression tests for websocket command registry and subscription lifecycle."""

import asyncio
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from web_backend.app.api import websocket as ws_api
from web_backend.app.services.websocket import ConnectionManager


def run_async(coro):
    return asyncio.run(coro)


class FakeManager:
    def __init__(self):
        self.personal_messages = []
        self.broadcast_messages = []
        self.sensor_callbacks = {}
        self.sensor_register_count = 0

    async def send_personal(self, websocket, message):
        self.personal_messages.append((websocket, message))

    async def broadcast(self, message):
        self.broadcast_messages.append(message)

    def has_sensor_subscription(self, websocket):
        return websocket in self.sensor_callbacks

    def register_sensor_subscription(self, websocket, callback):
        if websocket in self.sensor_callbacks:
            return False
        self.sensor_callbacks[websocket] = callback
        self.sensor_register_count += 1
        return True


class FakeState:
    def to_dict(self):
        return {"ok": True}


class FakeHardwareForService:
    def __init__(self):
        self.state_registered = []
        self.state_unregistered = []
        self.sensor_registered = []
        self.sensor_unregistered = []

    async def get_state(self):
        return FakeState()

    def register_callback(self, callback):
        self.state_registered.append(callback)

    def unregister_callback(self, callback):
        self.state_unregistered.append(callback)

    def register_sensor_callback(self, callback):
        self.sensor_registered.append(callback)

    def unregister_sensor_callback(self, callback):
        self.sensor_unregistered.append(callback)


class FakeWebSocket:
    def __init__(self):
        self.accepted = False
        self.sent = []

    async def accept(self):
        self.accepted = True

    async def send_json(self, payload):
        self.sent.append(payload)


def test_command_registry_dispatches_gimbal_home():
    manager = FakeManager()
    hardware = SimpleNamespace(gimbal_home=AsyncMock())
    websocket = object()

    old_manager = ws_api.manager
    old_hardware = ws_api.hardware
    try:
        ws_api.manager = manager
        ws_api.hardware = hardware

        run_async(ws_api.handle_command(websocket, {"type": "gimbal.home", "data": {}}))

        assert hardware.gimbal_home.await_count == 1
        assert manager.personal_messages == [
            (websocket, {"type": "gimbal.home.result", "data": {"success": True}})
        ]
        assert "gimbal.home" in ws_api.COMMAND_REGISTRY
    finally:
        ws_api.manager = old_manager
        ws_api.hardware = old_hardware


def test_handle_command_returns_unknown_command_error():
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


def test_sensor_subscribe_is_deduplicated_per_connection():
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


def test_connection_manager_disconnect_unsubscribes_sensor_callback():
    fake_hardware = FakeHardwareForService()
    manager = object.__new__(ConnectionManager)
    manager.active_connections = set()
    manager._state_callbacks = {}
    manager._sensor_callbacks = {}
    manager._hardware = fake_hardware

    websocket = FakeWebSocket()
    run_async(manager.connect(websocket))

    async def sensor_callback(_status):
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
