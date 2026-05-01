"""
WebSocket路由 - 处理前端命令和日志流
"""

from typing import Awaitable, Callable, Dict

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from ..core.auth import (
    extract_bearer_token,
    is_auth_required,
    is_token_valid,
)
from ..core.hardware import get_hardware_manager
from ..core.log_stream import WebSocketLogHandler, get_log_broadcaster
from ..services.sequence_validation import normalize_sequence_filename
from ..services.websocket import get_connection_manager

router = APIRouter()
manager = get_connection_manager()
hardware = get_hardware_manager()
log_broadcaster = get_log_broadcaster()


def _extract_websocket_token(websocket: WebSocket):
    query_token = websocket.query_params.get("token")
    if query_token:
        return query_token.strip() or None
    return extract_bearer_token(websocket.headers.get("Authorization"))


def get_backend_logger():
    """延迟导入避免循环导入"""
    from ..main import get_backend_logger as _get_logger

    return _get_logger()


def broadcast_ws_log(message: str, msg_type: str = "INFO"):
    """广播 WebSocket 日志到实时日志流（带颜色）"""
    import time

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


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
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
        return

    try:
        while True:
            message = await websocket.receive_json()
            cmd_type = message.get("type")

            if auth_required and cmd_type == "auth":
                try:
                    data = _ensure_data_dict(message.get("data") or {})
                    authenticated = await _authenticate_socket(
                        websocket,
                        _require_string(data, "token"),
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

            if cmd_type and not cmd_type.endswith(".result"):
                broadcast_ws_log(f"Command from {client_host}: {cmd_type}", "CMD")
            if logger:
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
async def log_stream_endpoint(websocket: WebSocket):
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

    log_handler = WebSocketLogHandler(websocket)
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


CommandHandler = Callable[[WebSocket, dict], Awaitable[None]]
COMMAND_REGISTRY: Dict[str, CommandHandler] = {}


def register_command(cmd_type: str):
    def decorator(handler: CommandHandler) -> CommandHandler:
        COMMAND_REGISTRY[cmd_type] = handler
        return handler

    return decorator


async def _send_message(websocket: WebSocket, msg_type: str, data: dict):
    await manager.send_personal(websocket, {"type": msg_type, "data": data})


async def _send_success_result(websocket: WebSocket, cmd_type: str, success: bool = True):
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


class PayloadValidationError(ValueError):
    """Raised when a websocket command payload is invalid."""


def _ensure_data_dict(data: object) -> dict:
    if not isinstance(data, dict):
        raise PayloadValidationError("data must be an object")
    return data


def _require_string(data: dict, field: str) -> str:
    value = data.get(field)
    if not isinstance(value, str) or not value.strip():
        raise PayloadValidationError(f"{field} must be a non-empty string")
    return value


def _require_number(data: dict, field: str) -> float:
    value = data.get(field)
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        raise PayloadValidationError(f"{field} must be a number")
    return float(value)


def _optional_number(data: dict, field: str):
    value = data.get(field)
    if value is None:
        return None
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        raise PayloadValidationError(f"{field} must be a number")
    return float(value)


def _optional_bool(data: dict, field: str, default: bool = False) -> bool:
    value = data.get(field, default)
    if not isinstance(value, bool):
        raise PayloadValidationError(f"{field} must be a boolean")
    return value


def _require_dict(data: dict, field: str) -> dict:
    value = data.get(field)
    if not isinstance(value, dict):
        raise PayloadValidationError(f"{field} must be an object")
    return value


def _validate_gimbal_set_pos(data: dict) -> dict:
    axis = _require_string(data, "axis")
    if axis not in {"yaw", "pitch", "roll"}:
        raise PayloadValidationError("axis must be one of: yaw, pitch, roll")
    return {
        "axis": axis,
        "degrees": _require_number(data, "degrees"),
        "velocity": _optional_number(data, "velocity"),
    }


def _validate_gimbal_set_multi(data: dict) -> dict:
    positions = _require_dict(data, "positions")
    if not positions:
        raise PayloadValidationError("positions must not be empty")
    normalized = {}
    for axis, value in positions.items():
        if axis not in {"yaw", "pitch", "roll"}:
            raise PayloadValidationError("positions keys must be yaw, pitch, or roll")
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            raise PayloadValidationError(f"positions.{axis} must be a number")
        normalized[axis] = float(value)
    return {
        "positions": normalized,
        "velocity": _optional_number(data, "velocity"),
    }


def _validate_lift_move_to(data: dict) -> dict:
    speed = data.get("speed")
    if speed is not None and (not isinstance(speed, int) or isinstance(speed, bool)):
        raise PayloadValidationError("speed must be an integer")
    return {
        "position_mm": _require_number(data, "position_mm"),
        "speed": speed,
    }


def _validate_chassis_move(data: dict) -> dict:
    direction = _require_string(data, "direction")
    if direction not in {"forward", "backward", "stop"}:
        raise PayloadValidationError("direction must be one of: forward, backward, stop")
    return {
        "direction": direction,
        "speed": _require_number(data, "speed"),
        "steering": _optional_number(data, "steering") if "steering" in data else 0.0,
    }


def _validate_sequence_run(data: dict) -> dict:
    file_name = _require_string(data, "file")
    try:
        normalized = normalize_sequence_filename(file_name)
    except ValueError as e:
        raise PayloadValidationError(str(e))
    return {"file": normalized}


def _validate_sensor_replay(data: dict) -> dict:
    bag_file = data.get("bag_file")
    if bag_file is not None and not isinstance(bag_file, str):
        raise PayloadValidationError("bag_file must be a string")
    return {
        "bag_file": bag_file,
        "loop": _optional_bool(data, "loop", False),
    }


@register_command("gimbal.set_pos")
async def _handle_gimbal_set_pos(websocket: WebSocket, data: dict):
    data = _validate_gimbal_set_pos(data)
    result = await hardware.gimbal_set_pos(
        axis=data["axis"],
        degrees=data["degrees"],
        velocity=data.get("velocity"),
    )
    await _send_success_result(websocket, "gimbal.set_pos", result)


@register_command("gimbal.set_multi")
async def _handle_gimbal_set_multi(websocket: WebSocket, data: dict):
    data = _validate_gimbal_set_multi(data)
    result = await hardware.gimbal_set_multi(
        positions=data["positions"],
        velocity=data.get("velocity"),
    )
    await _send_success_result(websocket, "gimbal.set_multi", result)


@register_command("gimbal.home")
async def _handle_gimbal_home(websocket: WebSocket, _data: dict):
    await hardware.gimbal_home()
    await _send_success_result(websocket, "gimbal.home")


@register_command("gimbal.stop")
async def _handle_gimbal_stop(websocket: WebSocket, _data: dict):
    await hardware.gimbal_stop()
    await _send_success_result(websocket, "gimbal.stop")


@register_command("gimbal.enable")
async def _handle_gimbal_enable(websocket: WebSocket, _data: dict):
    await hardware.gimbal_enable()
    await _send_success_result(websocket, "gimbal.enable")


@register_command("gimbal.disable")
async def _handle_gimbal_disable(websocket: WebSocket, _data: dict):
    await hardware.gimbal_disable()
    await _send_success_result(websocket, "gimbal.disable")


@register_command("lift.move_to")
async def _handle_lift_move_to(websocket: WebSocket, data: dict):
    data = _validate_lift_move_to(data)
    result = await hardware.lift_move_to(
        position_mm=data["position_mm"],
        speed=data.get("speed"),
    )
    await _send_success_result(websocket, "lift.move_to", result)


@register_command("lift.home")
async def _handle_lift_home(websocket: WebSocket, _data: dict):
    await hardware.lift_home()
    await _send_success_result(websocket, "lift.home")


@register_command("lift.stop")
async def _handle_lift_stop(websocket: WebSocket, _data: dict):
    await hardware.lift_stop()
    await _send_success_result(websocket, "lift.stop")


@register_command("lift.enable")
async def _handle_lift_enable(websocket: WebSocket, _data: dict):
    await hardware.lift_enable()
    await _send_success_result(websocket, "lift.enable")


@register_command("lift.disable")
async def _handle_lift_disable(websocket: WebSocket, _data: dict):
    await hardware.lift_disable()
    await _send_success_result(websocket, "lift.disable")


@register_command("chassis.move")
async def _handle_chassis_move(websocket: WebSocket, data: dict):
    data = _validate_chassis_move(data)
    await hardware.chassis_move(
        direction=data["direction"],
        speed=data["speed"],
        steering=data.get("steering", 0.0),
    )
    await _send_success_result(websocket, "chassis.move")


@register_command("chassis.stop")
async def _handle_chassis_stop(websocket: WebSocket, _data: dict):
    await hardware.chassis_stop()
    await _send_success_result(websocket, "chassis.stop")


@register_command("chassis.reset_odometry")
async def _handle_chassis_reset_odometry(websocket: WebSocket, _data: dict):
    await hardware.chassis_reset_odometry()
    await _send_success_result(websocket, "chassis.reset_odometry")


@register_command("emergency_stop")
async def _handle_emergency_stop(_websocket: WebSocket, _data: dict):
    await hardware.emergency_stop()
    await manager.broadcast(
        {"type": "emergency_stop", "data": {"triggered": True, "by": "user"}}
    )


@register_command("sequence.run")
async def _handle_sequence_run(websocket: WebSocket, data: dict):
    data = _validate_sequence_run(data)

    async def status_callback(update: dict):
        await manager.broadcast({
            "type": "sequence.update",
            "data": update,
        })

    started = await hardware.start_sequence(
        data.get("file"),
        status_callback=status_callback,
    )
    if not started:
        await _send_message(
            websocket,
            "sequence.run.result",
            {"success": False, "error": "Sequence already running"},
        )
        return
    await _send_message(websocket, "sequence.run.result", {"success": True, "started": True})


@register_command("sequence.status")
async def _handle_sequence_status(websocket: WebSocket, _data: dict):
    await _send_message(
        websocket,
        "sequence.status.result",
        {"running": hardware.is_sequence_running()},
    )


@register_command("sequence.stop")
async def _handle_sequence_stop(websocket: WebSocket, _data: dict):
    await hardware.stop_sequence()
    await _send_success_result(websocket, "sequence.stop")


@register_command("enable_all")
async def _handle_enable_all(websocket: WebSocket, _data: dict):
    result = await hardware.enable_all()
    await _send_message(websocket, "enable_all.result", result)


@register_command("disable_all")
async def _handle_disable_all(websocket: WebSocket, _data: dict):
    result = await hardware.disable_all()
    await _send_message(websocket, "disable_all.result", result)


@register_command("get_enabled_status")
async def _handle_get_enabled_status(websocket: WebSocket, _data: dict):
    status = await hardware.get_enabled_status()
    await _send_message(websocket, "enabled_status", status)


@register_command("get_state")
async def _handle_get_state(websocket: WebSocket, _data: dict):
    state = await hardware.get_state()
    payload = state.to_dict()
    payload["hardware_mode"] = hardware.get_hardware_runtime()
    await _send_message(websocket, "state", payload)


@register_command("sensor.start")
async def _handle_sensor_start(websocket: WebSocket, _data: dict):
    result = await hardware.sensor_start()
    await _send_success_result(websocket, "sensor.start", result)


@register_command("sensor.stop")
async def _handle_sensor_stop(websocket: WebSocket, _data: dict):
    result = await hardware.sensor_stop()
    await _send_success_result(websocket, "sensor.stop", result)


@register_command("sensor.record")
async def _handle_sensor_record(websocket: WebSocket, _data: dict):
    result = await hardware.sensor_record()
    await _send_success_result(websocket, "sensor.record", result)


@register_command("sensor.stop_record")
async def _handle_sensor_stop_record(websocket: WebSocket, _data: dict):
    result = await hardware.sensor_stop_record()
    await _send_success_result(websocket, "sensor.stop_record", result)


@register_command("sensor.replay")
async def _handle_sensor_replay(websocket: WebSocket, data: dict):
    data = _validate_sensor_replay(data)
    result = await hardware.sensor_replay(
        bag_file=data.get("bag_file"),
        loop=data.get("loop", False),
    )
    await _send_success_result(websocket, "sensor.replay", result)


@register_command("sensor.stop_replay")
async def _handle_sensor_stop_replay(websocket: WebSocket, _data: dict):
    result = await hardware.sensor_stop_replay()
    await _send_success_result(websocket, "sensor.stop_replay", result)


@register_command("sensor.kill_all")
async def _handle_sensor_kill_all(websocket: WebSocket, _data: dict):
    result = await hardware.sensor_kill_all()
    await _send_success_result(websocket, "sensor.kill_all", result)


@register_command("sensor.status")
async def _handle_sensor_status(websocket: WebSocket, _data: dict):
    status = await hardware.sensor_status()
    await _send_message(websocket, "sensor.status", status)


@register_command("sensor.subscribe")
async def _handle_sensor_subscribe(websocket: WebSocket, _data: dict):
    if not manager.has_sensor_subscription(websocket):

        async def sensor_callback(status_data):
            await manager.send_personal(
                websocket,
                {"type": "sensor.status.update", "data": status_data},
            )

        manager.register_sensor_subscription(websocket, sensor_callback)

    await _send_success_result(websocket, "sensor.subscribe")


async def handle_command(websocket: WebSocket, message: dict):
    """处理前端命令"""
    cmd_type = message.get("type")
    data = _ensure_data_dict(message.get("data") or {})
    handler = COMMAND_REGISTRY.get(cmd_type)

    if handler is None:
        await _send_message(websocket, "error", {"message": f"Unknown command: {cmd_type}"})
        return

    try:
        await handler(websocket, data)
    except PayloadValidationError as e:
        await _send_message(websocket, "error", {"message": f"Invalid payload: {e}"})
    except Exception as e:
        logger = get_backend_logger()
        if logger:
            logger.error(f"Command error ({cmd_type}): {e}")
        await _send_message(websocket, "error", {"message": str(e)})


async def run_sequence_task(sequence_file: str):
    """兼容旧测试/旧调用路径的序列后台任务包装。"""

    async def status_callback(update: dict):
        await manager.broadcast({
            "type": "sequence.update",
            "data": update,
        })

    try:
        await hardware.run_sequence(sequence_file, status_callback=status_callback)
    except Exception as e:
        await manager.broadcast({
            "type": "sequence.update",
            "data": {
                "status": "error",
                "error": str(e),
                "running": False,
                "file": sequence_file,
            },
        })
