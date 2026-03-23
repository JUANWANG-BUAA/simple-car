"""
WebSocket routes - Simplified with command registry.

This version uses a command registry pattern to eliminate repetitive
if/elif chains and response formatting code.
"""

import asyncio
import time
from typing import Dict, Callable, Any, Optional
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from ..services.websocket import get_connection_manager
from ..core.hardware import get_hardware_manager
from ..core.log_stream import get_log_broadcaster, WebSocketLogHandler

router = APIRouter()
manager = get_connection_manager()
hardware = get_hardware_manager()
log_broadcaster = get_log_broadcaster()


def get_backend_logger():
    """Get backend logger (lazy import to avoid circular imports)."""
    from ..main import get_backend_logger as _get_logger
    return _get_logger()


def broadcast_ws_log(message: str, msg_type: str = "INFO"):
    """Broadcast WebSocket log with colors.
    
    Args:
        message: Log message
        msg_type: Message type (CONNECT, DISCONNECT, ERROR, CMD, INFO)
    """
    time_str = time.strftime("%H:%M:%S")
    reset = "\x1b[0m"
    dim = "\x1b[2m"
    bold = "\x1b[1m"
    
    # Color map
    type_colors = {
        "CONNECT": "\x1b[32m",    # Green
        "DISCONNECT": "\x1b[31m", # Red
        "ERROR": "\x1b[31m",      # Red
        "CMD": "\x1b[36m",        # Cyan
        "INFO": "\x1b[33m",       # Yellow
    }
    type_color = type_colors.get(msg_type, "\x1b[33m")
    
    # Format: [time] [WebSocket] TYPE message
    formatted = (
        f"{dim}[{time_str}]{reset} "
        f"{bold}\x1b[35m[WebSocket]{reset} "
        f"{type_color}{msg_type:10}{reset} "
        f"{message}"
    )
    
    log_broadcaster.broadcast(formatted + "\n")

# Command registry: maps command type to (handler, response_type)
CommandHandler = Callable[..., Any]
CommandRegistry = Dict[str, tuple[CommandHandler, str]]


# ==================== Command Handlers ====================

async def handle_gimbal_set_pos(data: dict) -> bool:
    return await hardware.gimbal_set_pos(
        axis=data['axis'],
        degrees=data['degrees'],
        velocity=data.get('velocity')
    )


async def handle_gimbal_set_multi(data: dict) -> bool:
    return await hardware.gimbal_set_multi(
        positions=data['positions'],
        velocity=data.get('velocity')
    )


async def handle_gimbal_home(data: dict) -> bool:
    await hardware.gimbal_home()
    return True


async def handle_gimbal_stop(data: dict) -> bool:
    await hardware.gimbal_stop()
    return True


async def handle_gimbal_enable(data: dict) -> bool:
    await hardware.gimbal_enable()
    return True


async def handle_gimbal_disable(data: dict) -> bool:
    await hardware.gimbal_disable()
    return True


async def handle_lift_move_to(data: dict) -> bool:
    return await hardware.lift_move_to(
        position_mm=data['position_mm'],
        speed=data.get('speed')
    )


async def handle_lift_home(data: dict) -> bool:
    await hardware.lift_home()
    return True


async def handle_lift_stop(data: dict) -> bool:
    await hardware.lift_stop()
    return True


async def handle_lift_enable(data: dict) -> bool:
    await hardware.lift_enable()
    return True


async def handle_lift_disable(data: dict) -> bool:
    await hardware.lift_disable()
    return True


async def handle_chassis_move(data: dict) -> bool:
    return await hardware.chassis_move(
        direction=data['direction'],
        speed=data['speed'],
        steering=data.get('steering', 0)
    )


async def handle_chassis_stop(data: dict) -> bool:
    await hardware.chassis_stop()
    return True


async def handle_chassis_reset_odometry(data: dict) -> bool:
    await hardware.chassis_reset_odometry()
    return True


async def handle_sequence_run(data: dict) -> bool:
    sequence_file = data.get('file', 'SequenceExample.json')
    # Run in background task
    asyncio.create_task(run_sequence_task(sequence_file))
    return True


async def handle_sequence_stop(data: dict) -> bool:
    await hardware.stop_sequence()
    return True


async def handle_enable_all(data: dict) -> bool:
    return await hardware.enable_all()


async def handle_disable_all(data: dict) -> bool:
    return await hardware.disable_all()


async def handle_emergency_stop(data: dict) -> bool:
    await hardware.emergency_stop()
    # Broadcast emergency stop to ALL clients
    await manager.broadcast({
        'type': 'emergency_stop',
        'data': {'triggered': True, 'by': 'user'}
    })
    return True


async def handle_sensor_start(data: dict) -> bool:
    return await hardware.sensor_start()


async def handle_sensor_stop(data: dict) -> bool:
    return await hardware.sensor_stop()


async def handle_sensor_record(data: dict) -> bool:
    return await hardware.sensor_record()


async def handle_sensor_stop_record(data: dict) -> bool:
    return await hardware.sensor_stop_record()


async def handle_sensor_replay(data: dict) -> bool:
    return await hardware.sensor_replay(
        bag_file=data.get('bag_file'),
        loop=data.get('loop', False)
    )


async def handle_sensor_stop_replay(data: dict) -> bool:
    return await hardware.sensor_stop_replay()


async def handle_sensor_kill_all(data: dict) -> bool:
    return await hardware.sensor_kill_all()


async def handle_sensor_status(data: dict) -> dict:
    return await hardware.sensor_status()


async def handle_sensor_subscribe(data: dict) -> bool:
    # Handled separately in websocket_endpoint
    return True


async def handle_sequence_status(data: dict) -> dict:
    """Get sequence execution status."""
    return {
        'running': hardware.is_sequence_running(),
        'status': 'running' if hardware.is_sequence_running() else 'idle'
    }


async def handle_get_enabled_status(data: dict) -> dict:
    """Get hardware enabled status."""
    return await hardware.get_enabled_status()


async def handle_get_state(data: dict) -> dict:
    """Get full system state."""
    state = await hardware.get_state()
    return state.to_dict()


# ==================== Command Registry ====================

# Maps command type to handler function
COMMAND_HANDLERS: CommandRegistry = {
    # Gimbal
    'gimbal.set_pos': (handle_gimbal_set_pos, 'gimbal.set_pos.result'),
    'gimbal.set_multi': (handle_gimbal_set_multi, 'gimbal.set_multi.result'),
    'gimbal.home': (handle_gimbal_home, 'gimbal.home.result'),
    'gimbal.stop': (handle_gimbal_stop, 'gimbal.stop.result'),
    'gimbal.enable': (handle_gimbal_enable, 'gimbal.enable.result'),
    'gimbal.disable': (handle_gimbal_disable, 'gimbal.disable.result'),
    
    # Lift
    'lift.move_to': (handle_lift_move_to, 'lift.move_to.result'),
    'lift.home': (handle_lift_home, 'lift.home.result'),
    'lift.stop': (handle_lift_stop, 'lift.stop.result'),
    'lift.enable': (handle_lift_enable, 'lift.enable.result'),
    'lift.disable': (handle_lift_disable, 'lift.disable.result'),
    
    # Chassis
    'chassis.move': (handle_chassis_move, 'chassis.move.result'),
    'chassis.stop': (handle_chassis_stop, 'chassis.stop.result'),
    'chassis.reset_odometry': (handle_chassis_reset_odometry, 'chassis.reset_odometry.result'),
    
    # Sequence
    'sequence.run': (handle_sequence_run, 'sequence.run.result'),
    'sequence.stop': (handle_sequence_stop, 'sequence.stop.result'),
    'sequence.status': (handle_sequence_status, 'sequence.status'),
    
    # System
    'enable_all': (handle_enable_all, 'enable_all.result'),
    'disable_all': (handle_disable_all, 'disable_all.result'),
    'emergency_stop': (handle_emergency_stop, 'emergency_stop.result'),
    'get_enabled_status': (handle_get_enabled_status, 'get_enabled_status.result'),
    'get_state': (handle_get_state, 'state.update'),
    
    # Sensors
    'sensor.start': (handle_sensor_start, 'sensor.start.result'),
    'sensor.stop': (handle_sensor_stop, 'sensor.stop.result'),
    'sensor.record': (handle_sensor_record, 'sensor.record.result'),
    'sensor.stop_record': (handle_sensor_stop_record, 'sensor.stop_record.result'),
    'sensor.replay': (handle_sensor_replay, 'sensor.replay.result'),
    'sensor.stop_replay': (handle_sensor_stop_replay, 'sensor.stop_replay.result'),
    'sensor.kill_all': (handle_sensor_kill_all, 'sensor.kill_all.result'),
    'sensor.status': (handle_sensor_status, 'sensor.status'),
    'sensor.subscribe': (handle_sensor_subscribe, 'sensor.subscribe.result'),
}


# ==================== WebSocket Endpoints ====================

@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """Main WebSocket endpoint for command handling."""
    client_host = websocket.client.host if websocket.client else "unknown"
    
    logger = get_backend_logger()
    broadcast_ws_log(f"Client connected: {client_host}", "CONNECT")
    
    try:
        await manager.connect(websocket)
        if logger:
            logger.info(f"WebSocket connected: {client_host}")
    except Exception as e:
        broadcast_ws_log(f"Connection error from {client_host}: {e}", "ERROR")
        if logger:
            logger.error(f"WebSocket connection error: {e}")
        return
    
    # Setup sensor callback if needed
    sensor_callback = None
    
    try:
        while True:
            message = await websocket.receive_json()
            cmd_type = message.get('type')
            
            # Log command (optional, avoid flooding)
            if cmd_type and not cmd_type.endswith('.result'):
                broadcast_ws_log(f"Command from {client_host}: {cmd_type}", "CMD")
            if logger:
                logger.info(f"WebSocket recv: {cmd_type} from {client_host}")
            
            await handle_message(websocket, message)
            
    except WebSocketDisconnect:
        broadcast_ws_log(f"Client disconnected: {client_host}", "DISCONNECT")
        if logger:
            logger.info(f"WebSocket disconnected: {client_host}")
        if sensor_callback:
            hardware.unregister_sensor_callback(sensor_callback)
        await manager.disconnect(websocket)
    except Exception as e:
        broadcast_ws_log(f"Error from {client_host}: {e}", "ERROR")
        if logger:
            logger.error(f"WebSocket error: {e}")
        if sensor_callback:
            hardware.unregister_sensor_callback(sensor_callback)
        await manager.disconnect(websocket)


async def handle_message(websocket: WebSocket, message: dict):
    """Handle a single message using command registry."""
    cmd_type = message.get('type')
    data = message.get('data', {})
    
    # Special handling for sensor.subscribe
    if cmd_type == 'sensor.subscribe':
        callback = create_sensor_callback(websocket)
        hardware.register_sensor_callback(callback)
        await manager.send_personal(websocket, {
            'type': 'sensor.subscribe.result',
            'data': {'success': True}
        })
        return
    
    # Look up handler in registry
    handler_info = COMMAND_HANDLERS.get(cmd_type)
    if not handler_info:
        await manager.send_personal(websocket, {
            'type': 'error',
            'data': {'message': f'Unknown command: {cmd_type}'}
        })
        return
    
    handler, response_type = handler_info
    
    try:
        result = await handler(data)
        
        # Format response
        if isinstance(result, dict):
            response_data = result
        elif isinstance(result, bool):
            response_data = {'success': result}
        else:
            response_data = {'success': True, 'data': result}
        
        await manager.send_personal(websocket, {
            'type': response_type,
            'data': response_data
        })
        
    except Exception as e:
        await manager.send_personal(websocket, {
            'type': 'error',
            'data': {'message': str(e)}
        })


def create_sensor_callback(websocket: WebSocket) -> Callable:
    """Create callback for sensor status updates."""
    async def callback(status_data: dict):
        try:
            await manager.send_personal(websocket, {
                'type': 'sensor.status.update',
                'data': status_data
            })
        except Exception:
            # WebSocket closed, will be cleaned up
            pass
    return callback


async def run_sequence_task(sequence_file: str):
    """Run sequence in background task."""
    async def status_callback(update: dict):
        await manager.broadcast({
            'type': 'sequence.update',
            'data': update
        })
    
    try:
        await hardware.run_sequence(sequence_file, status_callback=status_callback)
    except Exception as e:
        await manager.broadcast({
            'type': 'sequence.update',
            'data': {'status': 'error', 'error': str(e)}
        })


@router.websocket("/ws/logs")
async def log_stream_endpoint(websocket: WebSocket):
    """Log streaming WebSocket endpoint."""
    await websocket.accept()
    
    logger = get_backend_logger()
    client_host = websocket.client.host if websocket.client else "unknown"
    
    broadcast_ws_log(f"Log stream connected: {client_host}", "CONNECT")
    if logger:
        logger.info("Log stream WebSocket connected")
    
    handler = WebSocketLogHandler(websocket)
    await handler.start()
    
    try:
        while True:
            # Keep connection alive
            await asyncio.sleep(1)
    except WebSocketDisconnect:
        handler.stop()
    except Exception:
        handler.stop()


