"""
WebSocket service for connection and message lifecycle management.
"""

import asyncio
from typing import Callable, Dict, Set

from fastapi import WebSocket

from ..core.hardware import get_hardware_manager


class ConnectionManager:
    """Track websocket connections plus their broadcast subscriptions."""

    def __init__(self):
        self.active_connections: Set[WebSocket] = set()
        self._broadcast_connections: Set[WebSocket] = set()
        self._state_callbacks: Dict[WebSocket, Callable] = {}
        self._sensor_callbacks: Dict[WebSocket, Callable] = {}
        self._hardware = get_hardware_manager()

    async def connect(self, websocket: WebSocket, subscribe_state: bool = True):
        await websocket.accept()
        self.active_connections.add(websocket)

        if subscribe_state:
            await self.register_state_subscription(websocket)

    def has_state_subscription(self, websocket: WebSocket) -> bool:
        return websocket in self._state_callbacks

    async def register_state_subscription(self, websocket: WebSocket) -> bool:
        if websocket in self._state_callbacks:
            return False

        if not hasattr(self, "_broadcast_connections"):
            self._broadcast_connections = set()

        async def send_status(data: dict):
            try:
                await websocket.send_json({"type": "status", "data": data})
            except Exception:
                pass

        self._state_callbacks[websocket] = send_status
        self._broadcast_connections.add(websocket)
        self._hardware.register_callback(send_status)

        try:
            state = await self._hardware.get_state()
            await websocket.send_json({"type": "status", "data": state.to_dict()})
        except Exception:
            self._cleanup_state_callback(websocket)
            await self.disconnect(websocket)
            raise
        return True

    async def disconnect(self, websocket: WebSocket):
        self._cleanup_sensor_callback(websocket)
        self._cleanup_state_callback(websocket)
        self.active_connections.discard(websocket)

    def has_sensor_subscription(self, websocket: WebSocket) -> bool:
        return websocket in self._sensor_callbacks

    def register_sensor_subscription(self, websocket: WebSocket, callback: Callable) -> bool:
        if websocket in self._sensor_callbacks:
            return False
        self._sensor_callbacks[websocket] = callback
        self._hardware.register_sensor_callback(callback)
        return True

    def unregister_sensor_subscription(self, websocket: WebSocket):
        self._cleanup_sensor_callback(websocket)

    async def send_personal(self, websocket: WebSocket, message: dict):
        try:
            await websocket.send_json(message)
        except Exception:
            pass

    async def broadcast(self, message: dict):
        if not hasattr(self, "_broadcast_connections"):
            self._broadcast_connections = set(self.active_connections)

        async def _send(conn: WebSocket):
            try:
                await conn.send_json(message)
                return None
            except Exception:
                return conn

        disconnected = {
            conn
            for conn in await asyncio.gather(
                *(_send(conn) for conn in list(self._broadcast_connections))
            )
            if conn is not None
        }

        for conn in disconnected:
            await self.disconnect(conn)

    def _cleanup_state_callback(self, websocket: WebSocket):
        callback = self._state_callbacks.pop(websocket, None)
        if hasattr(self, "_broadcast_connections"):
            self._broadcast_connections.discard(websocket)
        if callback is not None:
            self._hardware.unregister_callback(callback)

    def _cleanup_sensor_callback(self, websocket: WebSocket):
        callback = self._sensor_callbacks.pop(websocket, None)
        if callback is not None:
            self._hardware.unregister_sensor_callback(callback)


_connection_manager: ConnectionManager = None


def get_connection_manager() -> ConnectionManager:
    global _connection_manager
    if _connection_manager is None:
        _connection_manager = ConnectionManager()
    return _connection_manager
