"""
WebSocket服务 - 管理连接和消息处理
"""
import asyncio
from typing import Set, Dict, Callable, Any
from fastapi import WebSocket

from ..core.hardware import get_hardware_manager


class ConnectionManager:
    """WebSocket连接管理器"""
    
    def __init__(self):
        self.active_connections: Set[WebSocket] = set()
        self._callbacks: Dict[WebSocket, Callable] = {}
        self._hardware = get_hardware_manager()
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.add(websocket)
        
        # 创建状态回调
        async def send_status(data: dict):
            try:
                await websocket.send_json({'type': 'status', 'data': data})
            except Exception:
                # WebSocket 可能已关闭，忽略发送错误
                pass
        
        self._callbacks[websocket] = send_status
        self._hardware.register_callback(send_status)
        
        # 发送初始状态
        state = await self._hardware.get_state()
        await websocket.send_json({'type': 'status', 'data': state.to_dict()})
    
    async def disconnect(self, websocket: WebSocket):
        if websocket in self._callbacks:
            self._hardware.unregister_callback(self._callbacks[websocket])
            del self._callbacks[websocket]
        self.active_connections.discard(websocket)
    
    async def send_personal(self, websocket: WebSocket, message: dict):
        try:
            await websocket.send_json(message)
        except Exception:
            # WebSocket 可能已关闭，忽略发送错误
            pass
    
    async def broadcast(self, message: dict):
        disconnected = set()
        for conn in self.active_connections:
            try:
                await conn.send_json(message)
            except Exception:
                # 连接已断开，标记为待移除
                disconnected.add(conn)
        
        for conn in disconnected:
            await self.disconnect(conn)


# 全局连接管理器
_connection_manager: ConnectionManager = None


def get_connection_manager() -> ConnectionManager:
    global _connection_manager
    if _connection_manager is None:
        _connection_manager = ConnectionManager()
    return _connection_manager
