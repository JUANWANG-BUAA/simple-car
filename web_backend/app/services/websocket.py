"""
WebSocket service for connection and message lifecycle management.
"""

from __future__ import annotations

import asyncio
from typing import Any, Callable

from fastapi import WebSocket

from ..core.hardware import HardwareManager, get_hardware_manager
from ..core.runtime_log import get_backend_logger


class ConnectionManager:
    """Track websocket connections plus their broadcast subscriptions."""

    def __init__(self) -> None:
        self.active_connections: set[WebSocket] = set()
        self._broadcast_connections: set[WebSocket] = set()
        self._state_callbacks: dict[WebSocket, Callable[[dict[str, Any]], Any]] = {}
        self._sensor_callbacks: dict[WebSocket, Callable[[dict[str, Any]], Any]] = {}
        # 最近一次下达手动底盘运动指令的连接：其断连意味着操作端失联，必须立即停车
        self._chassis_motion_owner: WebSocket | None = None
        self._hardware: HardwareManager = get_hardware_manager()

    async def connect(self, websocket: WebSocket, subscribe_state: bool = True) -> None:
        await websocket.accept()
        self.active_connections.add(websocket)

        if subscribe_state:
            await self.register_state_subscription(websocket)

    def has_state_subscription(self, websocket: WebSocket) -> bool:
        return websocket in self._state_callbacks

    async def register_state_subscription(self, websocket: WebSocket) -> bool:
        if websocket in self._state_callbacks:
            return False

        # 防御部分初始化实例（测试经 object.__new__ 构造时无该属性）
        if not hasattr(self, "_broadcast_connections"):
            self._broadcast_connections = set()

        async def send_status(data: dict[str, Any]) -> None:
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

    async def disconnect(self, websocket: WebSocket) -> None:
        # 防御部分初始化实例（测试经 object.__new__ 构造时无该属性）
        was_motion_owner = getattr(self, "_chassis_motion_owner", None) is websocket
        if was_motion_owner:
            self._chassis_motion_owner = None
        self._cleanup_sensor_callback(websocket)
        self._cleanup_state_callback(websocket)
        self.active_connections.discard(websocket)
        if was_motion_owner:
            await self._stop_chassis_after_owner_loss()

    def claim_chassis_motion(self, websocket: WebSocket) -> None:
        """Record ``websocket`` as the owner of latched manual chassis motion."""
        self._chassis_motion_owner = websocket

    def release_chassis_motion(self, websocket: WebSocket) -> None:
        """Drop ownership if ``websocket`` currently holds it (no-op otherwise)."""
        if getattr(self, "_chassis_motion_owner", None) is websocket:
            self._chassis_motion_owner = None

    def clear_chassis_motion(self) -> None:
        """Drop manual motion ownership regardless of holder (emergency stop, sequence start)."""
        self._chassis_motion_owner = None

    def has_chassis_motion_owner(self) -> bool:
        return getattr(self, "_chassis_motion_owner", None) is not None

    def owns_chassis_motion(self, websocket: WebSocket) -> bool:
        """Allow only the current operator connection to renew manual motion."""
        return getattr(self, "_chassis_motion_owner", None) is websocket

    async def _stop_chassis_after_owner_loss(self) -> None:
        # 第一层防线：操作端断连即刻停车；控制器 dead-man 租约是断连未被感知时的兜底
        logger = get_backend_logger()
        try:
            await self._hardware.chassis_stop()
            if logger:
                logger.warning(
                    "[WS] Manual motion owner disconnected — chassis stopped"
                )
        except Exception as exc:
            if logger:
                logger.error(
                    f"[WS] Chassis stop after owner disconnect failed: {exc}"
                    " (dead-man watchdog remains as fallback)"
                )

    def has_sensor_subscription(self, websocket: WebSocket) -> bool:
        return websocket in self._sensor_callbacks

    def register_sensor_subscription(
        self, websocket: WebSocket, callback: Callable[[dict[str, Any]], Any]
    ) -> bool:
        if websocket in self._sensor_callbacks:
            return False
        self._sensor_callbacks[websocket] = callback
        self._hardware.register_sensor_callback(callback)
        return True

    def unregister_sensor_subscription(self, websocket: WebSocket) -> None:
        self._cleanup_sensor_callback(websocket)

    async def send_personal(self, websocket: WebSocket, message: dict[str, Any]) -> None:
        try:
            await websocket.send_json(message)
        except Exception:
            pass

    async def broadcast(self, message: dict[str, Any]) -> None:
        # 防御部分初始化实例（测试经 object.__new__ 构造时无该属性）
        if not hasattr(self, "_broadcast_connections"):
            self._broadcast_connections = set(self.active_connections)

        async def _send(conn: WebSocket) -> WebSocket | None:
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

    def _cleanup_state_callback(self, websocket: WebSocket) -> None:
        callback = self._state_callbacks.pop(websocket, None)
        if hasattr(self, "_broadcast_connections"):
            self._broadcast_connections.discard(websocket)
        if callback is not None:
            self._hardware.unregister_callback(callback)

    def _cleanup_sensor_callback(self, websocket: WebSocket) -> None:
        callback = self._sensor_callbacks.pop(websocket, None)
        if callback is not None:
            self._hardware.unregister_sensor_callback(callback)


_connection_manager: ConnectionManager | None = None


def get_connection_manager() -> ConnectionManager:
    global _connection_manager
    if _connection_manager is None:
        _connection_manager = ConnectionManager()
    return _connection_manager
