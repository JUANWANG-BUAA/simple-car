"""
WebSocket路由 - 处理前端命令和日志流
"""

from __future__ import annotations

from typing import Any, Awaitable, Callable

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from ..core.auth import (
    is_auth_required,
    is_token_valid,
)
from ..core.hardware import get_hardware_manager
from ..core.log_stream import WebSocketLogHandler, get_log_broadcaster
from ..services.websocket import get_connection_manager
from .websocket_commands import register_default_commands
from .websocket_payloads import (
    PayloadValidationError,
    ensure_data_dict,
    require_string,
)
from .websocket_runtime import (
    broadcast_ws_log as _broadcast_ws_log,
    extract_websocket_token as _extract_websocket_token,
    get_backend_logger as _get_backend_logger,
)

router = APIRouter()
manager = get_connection_manager()
hardware = get_hardware_manager()
log_broadcaster = get_log_broadcaster()

# 高频 keep-alive 命令：不写命令日志/日志流，否则按住方向键期间每 250ms 刷一行
QUIET_COMMANDS: frozenset[str] = frozenset({"chassis.heartbeat"})


get_backend_logger = _get_backend_logger


def broadcast_ws_log(message: str, msg_type: str = "INFO") -> None:
    _broadcast_ws_log(log_broadcaster, message, msg_type)


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket) -> None:
    client_host = websocket.client.host if websocket.client else "unknown"
    logger = get_backend_logger()
    auth_required = is_auth_required()
    authenticated = not auth_required

    broadcast_ws_log(f"Client connected: {client_host}", "CONNECT")

    try:
        if auth_required:
            await manager.connect(websocket, subscribe_state=False)
            shortcut_token = _extract_websocket_token(websocket)
            if shortcut_token:
                authenticated = await _authenticate_socket(
                    websocket,
                    shortcut_token,
                    send_result=False,
                )
            if not authenticated:
                await _send_message(websocket, "auth.required", {"required": True})
        else:
            await manager.connect(websocket)
        if logger:
            logger.info(f"WebSocket connected: {client_host}")
    except Exception as e:
        broadcast_ws_log(f"Connection error from {client_host}: {e}", "ERROR")
        if logger:
            logger.error(f"WebSocket connection error: {e}")
        # connect 成功后 setup 失败也必须释放连接表项，避免泄漏
        await manager.disconnect(websocket)
        return

    try:
        while True:
            message = await websocket.receive_json()
            cmd_type = message.get("type")

            if auth_required and cmd_type == "auth":
                try:
                    data = ensure_data_dict(message.get("data") or {})
                    authenticated = await _authenticate_socket(
                        websocket,
                        require_string(data, "token"),
                    )
                except PayloadValidationError as e:
                    await _send_message(
                        websocket,
                        "auth.result",
                        {"success": False, "error": f"Invalid payload: {e}"},
                    )
                continue

            if auth_required and not authenticated:
                await _send_message(
                    websocket,
                    "auth.result",
                    {"success": False, "error": "Authentication required"},
                )
                continue

            is_quiet = isinstance(cmd_type, str) and cmd_type in QUIET_COMMANDS
            if (
                isinstance(cmd_type, str)
                and cmd_type
                and not cmd_type.endswith(".result")
                and not is_quiet
            ):
                broadcast_ws_log(f"Command from {client_host}: {cmd_type}", "CMD")
            if logger and not is_quiet:
                logger.info(f"WebSocket recv: {cmd_type} from {client_host}")
            await handle_command(websocket, message)
    except WebSocketDisconnect:
        broadcast_ws_log(f"Client disconnected: {client_host}", "DISCONNECT")
        if logger:
            logger.info(f"WebSocket disconnected: {client_host}")
        await manager.disconnect(websocket)
    except Exception as e:
        broadcast_ws_log(f"Error from {client_host}: {e}", "ERROR")
        if logger:
            logger.error(f"WebSocket error: {e}")
        await manager.disconnect(websocket)


@router.websocket("/ws/logs")
async def log_stream_endpoint(websocket: WebSocket) -> None:
    """日志流 WebSocket 端点 - 实时推送后端日志"""
    if is_auth_required() and not is_token_valid(_extract_websocket_token(websocket)):
        await websocket.accept()
        await websocket.close(code=1008, reason="Unauthorized")
        return

    await websocket.accept()

    logger = get_backend_logger()
    client_host = websocket.client.host if websocket.client else "unknown"

    broadcast_ws_log(f"Log stream connected: {client_host}", "CONNECT")
    if logger:
        logger.info("Log stream WebSocket connected")

    try:
        history_limit = int(websocket.query_params.get("history_limit", "0"))
    except (TypeError, ValueError):
        history_limit = 0
    try:
        history_offset = int(websocket.query_params.get("history_offset", "0"))
    except (TypeError, ValueError):
        history_offset = 0

    log_handler = WebSocketLogHandler(
        websocket,
        history_limit=history_limit,
        history_offset=history_offset,
    )
    await log_handler.start()

    try:
        while True:
            data = await websocket.receive_text()
            if data == "ping":
                await websocket.send_text("pong")
            elif data == "close":
                break
    except WebSocketDisconnect:
        pass
    except Exception as e:
        if logger:
            logger.error(f"Log stream error: {e}")
    finally:
        log_handler.stop()
        broadcast_ws_log(f"Log stream disconnected: {client_host}", "DISCONNECT")
        if logger:
            logger.info("Log stream WebSocket disconnected")


CommandHandler = Callable[[WebSocket, dict[str, Any]], Awaitable[None]]
COMMAND_REGISTRY: dict[str, CommandHandler] = {}


def register_command(cmd_type: str) -> Callable[[CommandHandler], CommandHandler]:
    def decorator(handler: CommandHandler) -> CommandHandler:
        COMMAND_REGISTRY[cmd_type] = handler
        return handler

    return decorator


async def _send_message(websocket: WebSocket, msg_type: str, data: dict[str, Any]) -> None:
    await manager.send_personal(websocket, {"type": msg_type, "data": data})


async def _send_success_result(websocket: WebSocket, cmd_type: str, success: bool = True) -> None:
    await _send_message(websocket, f"{cmd_type}.result", {"success": success})


async def _authenticate_socket(
    websocket: WebSocket,
    token: str | None,
    *,
    send_result: bool = True,
) -> bool:
    if not is_token_valid(token):
        if send_result:
            await _send_message(
                websocket,
                "auth.result",
                {"success": False, "error": "Invalid token"},
            )
        return False

    await manager.register_state_subscription(websocket)
    if send_result:
        await _send_message(websocket, "auth.result", {"success": True})
    return True


register_default_commands(
    register_command=register_command,
    hardware_getter=lambda: hardware,
    manager_getter=lambda: manager,
    send_message=_send_message,
    send_success_result=_send_success_result,
)


async def handle_command(websocket: WebSocket, message: dict[str, Any]) -> None:
    """处理前端命令"""
    cmd_type = message.get("type")
    handler = COMMAND_REGISTRY.get(cmd_type or "")

    if handler is None:
        await _send_message(websocket, "error", {"message": f"Unknown command: {cmd_type}"})
        return

    try:
        data = ensure_data_dict(message.get("data") or {})
        await handler(websocket, data)
    except PayloadValidationError as e:
        await _send_message(websocket, "error", {"message": f"Invalid payload: {e}"})
    except TimeoutError as e:
        # 超时文案由后端生成（操作名+时长），可安全回传，便于前端提示
        logger = get_backend_logger()
        if logger:
            logger.error(f"Command timed out ({cmd_type}): {e}")
        await _send_message(websocket, "error", {"message": str(e)})
    except Exception as e:
        logger = get_backend_logger()
        if logger:
            logger.error(f"Command error ({cmd_type}): {type(e).__name__}: {e}")
        await _send_message(websocket, "error", {"message": "Command failed"})
