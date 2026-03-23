"""
WebSocket路由 - 处理前端命令和日志流
"""
import asyncio
from typing import Dict, Callable, Any
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from ..services.websocket import get_connection_manager
from ..core.hardware import get_hardware_manager
from ..core.log_stream import WebSocketLogHandler, get_log_broadcaster

router = APIRouter()
manager = get_connection_manager()
hardware = get_hardware_manager()
log_broadcaster = get_log_broadcaster()

# 存储每个 WebSocket 连接的传感器回调函数
# key: websocket id, value: callback function
_sensor_callbacks: Dict[int, Callable[[dict], None]] = {}


def get_backend_logger():
    """延迟导入避免循环导入"""
    from ..main import get_backend_logger as _get_logger
    return _get_logger()


def _create_sensor_callback(websocket: WebSocket) -> Callable[[dict], None]:
    """创建传感器状态回调函数并存储引用
    
    使用 websocket id 作为 key 存储回调函数，确保可以正确注销
    """
    ws_id = id(websocket)
    
    async def sensor_callback(status_data: dict):
        try:
            await manager.send_personal(websocket, {
                'type': 'sensor.status.update',
                'data': status_data
            })
        except Exception:
            # WebSocket 可能已关闭，注销回调
            _remove_sensor_callback(ws_id)
    
    # 存储回调函数
    _sensor_callbacks[ws_id] = sensor_callback
    return sensor_callback


def _remove_sensor_callback(ws_id: int):
    """移除传感器状态回调函数"""
    if ws_id in _sensor_callbacks:
        callback = _sensor_callbacks.pop(ws_id)
        try:
            hardware.unregister_sensor_callback(callback)
        except Exception:
            # 回调可能未注册或已被移除，忽略错误
            pass


def broadcast_ws_log(message: str, msg_type: str = "INFO"):
    """广播 WebSocket 日志到实时日志流（带颜色）"""
    import time
    
    time_str = time.strftime("%H:%M:%S")
    reset = "\x1b[0m"
    dim = "\x1b[2m"
    bold = "\x1b[1m"
    
    # 根据消息类型选择颜色
    type_colors = {
        "CONNECT": "\x1b[32m",   # 绿色
        "DISCONNECT": "\x1b[31m", # 红色
        "ERROR": "\x1b[31m",      # 红色
        "CMD": "\x1b[36m",        # 青色
        "INFO": "\x1b[33m",       # 黄色
    }
    type_color = type_colors.get(msg_type, "\x1b[33m")
    
    # 格式化消息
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
    
    # 广播 WebSocket 连接日志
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
    
    try:
        while True:
            message = await websocket.receive_json()
            cmd_type = message.get('type')
            # 广播收到的命令（可选，避免日志过多）
            if cmd_type and not cmd_type.endswith('.result'):
                broadcast_ws_log(f"Command from {client_host}: {cmd_type}", "CMD")
            if logger:
                logger.info(f"WebSocket recv: {cmd_type} from {client_host}")
            await handle_command(websocket, message)
    except WebSocketDisconnect:
        broadcast_ws_log(f"Client disconnected: {client_host}", "DISCONNECT")
        if logger:
            logger.info(f"WebSocket disconnected: {client_host}")
        # 清理传感器回调
        _remove_sensor_callback(id(websocket))
        await manager.disconnect(websocket)
    except Exception as e:
        broadcast_ws_log(f"Error from {client_host}: {e}", "ERROR")
        if logger:
            logger.error(f"WebSocket error: {e}")
        # 清理传感器回调
        _remove_sensor_callback(id(websocket))
        await manager.disconnect(websocket)


@router.websocket("/ws/logs")
async def log_stream_endpoint(websocket: WebSocket):
    """日志流 WebSocket 端点 - 实时推送后端日志"""
    await websocket.accept()
    
    logger = get_backend_logger()
    client_host = websocket.client.host if websocket.client else "unknown"
    
    # 广播日志流连接事件
    broadcast_ws_log(f"Log stream connected: {client_host}", "CONNECT")
    if logger:
        logger.info("Log stream WebSocket connected")
    
    # 创建日志处理器
    log_handler = WebSocketLogHandler(websocket)
    await log_handler.start()
    
    try:
        # 保持连接打开，等待客户端断开
        while True:
            # 接收心跳或断开信号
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


async def handle_command(websocket: WebSocket, message: dict):
    """处理前端命令"""
    cmd_type = message.get('type')
    data = message.get('data', {})
    
    try:
        # 云台控制
        if cmd_type == 'gimbal.set_pos':
            result = await hardware.gimbal_set_pos(
                axis=data['axis'],
                degrees=data['degrees'],
                velocity=data.get('velocity')
            )
            await manager.send_personal(websocket, {
                'type': 'gimbal.set_pos.result',
                'data': {'success': result}
            })
        
        elif cmd_type == 'gimbal.set_multi':
            result = await hardware.gimbal_set_multi(
                positions=data['positions'],
                velocity=data.get('velocity')
            )
            await manager.send_personal(websocket, {
                'type': 'gimbal.set_multi.result',
                'data': {'success': result}
            })
        
        elif cmd_type == 'gimbal.home':
            await hardware.gimbal_home()
            await manager.send_personal(websocket, {
                'type': 'gimbal.home.result',
                'data': {'success': True}
            })
        
        elif cmd_type == 'gimbal.stop':
            await hardware.gimbal_stop()
            await manager.send_personal(websocket, {
                'type': 'gimbal.stop.result',
                'data': {'success': True}
            })
        
        elif cmd_type == 'gimbal.enable':
            await hardware.gimbal_enable()
            await manager.send_personal(websocket, {
                'type': 'gimbal.enable.result',
                'data': {'success': True}
            })
        
        elif cmd_type == 'gimbal.disable':
            await hardware.gimbal_disable()
            await manager.send_personal(websocket, {
                'type': 'gimbal.disable.result',
                'data': {'success': True}
            })
        
        # 升降控制
        elif cmd_type == 'lift.move_to':
            result = await hardware.lift_move_to(
                position_mm=data['position_mm'],
                speed=data.get('speed')
            )
            await manager.send_personal(websocket, {
                'type': 'lift.move_to.result',
                'data': {'success': result}
            })
        
        elif cmd_type == 'lift.home':
            await hardware.lift_home()
            await manager.send_personal(websocket, {
                'type': 'lift.home.result',
                'data': {'success': True}
            })
        
        elif cmd_type == 'lift.stop':
            await hardware.lift_stop()
            await manager.send_personal(websocket, {
                'type': 'lift.stop.result',
                'data': {'success': True}
            })
        
        elif cmd_type == 'lift.enable':
            await hardware.lift_enable()
            await manager.send_personal(websocket, {
                'type': 'lift.enable.result',
                'data': {'success': True}
            })
        
        elif cmd_type == 'lift.disable':
            await hardware.lift_disable()
            await manager.send_personal(websocket, {
                'type': 'lift.disable.result',
                'data': {'success': True}
            })
        
        # 底盘控制
        elif cmd_type == 'chassis.move':
            await hardware.chassis_move(
                direction=data['direction'],
                speed=data['speed'],
                steering=data.get('steering', 0.0)
            )
            await manager.send_personal(websocket, {
                'type': 'chassis.move.result',
                'data': {'success': True}
            })
        
        elif cmd_type == 'chassis.stop':
            await hardware.chassis_stop()
            await manager.send_personal(websocket, {
                'type': 'chassis.stop.result',
                'data': {'success': True}
            })
        
        elif cmd_type == 'chassis.reset_odometry':
            await hardware.chassis_reset_odometry()
            await manager.send_personal(websocket, {
                'type': 'chassis.reset_odometry.result',
                'data': {'success': True}
            })
        
        # 紧急停止
        elif cmd_type == 'emergency_stop':
            await hardware.emergency_stop()
            await manager.broadcast({
                'type': 'emergency_stop',
                'data': {'triggered': True, 'by': 'user'}
            })
        
        # 序列执行
        elif cmd_type == 'sequence.run':
            if hardware.is_sequence_running():
                await manager.send_personal(websocket, {
                    'type': 'sequence.run.result',
                    'data': {'success': False, 'error': 'Sequence already running'}
                })
            else:
                asyncio.create_task(run_sequence_task(data.get('file')))
                await manager.send_personal(websocket, {
                    'type': 'sequence.run.result',
                    'data': {'success': True, 'started': True}
                })
        
        elif cmd_type == 'sequence.status':
            await manager.send_personal(websocket, {
                'type': 'sequence.status.result',
                'data': {'running': hardware.is_sequence_running()}
            })

        elif cmd_type == 'sequence.stop':
            await hardware.stop_sequence()
            await manager.send_personal(websocket, {
                'type': 'sequence.stop.result',
                'data': {'success': True}
            })

        # 统一使能管理
        elif cmd_type == 'enable_all':
            result = await hardware.enable_all()
            await manager.send_personal(websocket, {
                'type': 'enable_all.result',
                'data': result
            })

        elif cmd_type == 'disable_all':
            result = await hardware.disable_all()
            await manager.send_personal(websocket, {
                'type': 'disable_all.result',
                'data': result
            })

        elif cmd_type == 'get_enabled_status':
            status = await hardware.get_enabled_status()
            await manager.send_personal(websocket, {
                'type': 'enabled_status',
                'data': status
            })

        # 状态查询
        elif cmd_type == 'get_state':
            state = await hardware.get_state()
            await manager.send_personal(websocket, {
                'type': 'state',
                'data': state.to_dict()
            })
        
        # ==================== 传感器管理命令 ====================
        elif cmd_type == 'sensor.start':
            result = await hardware.sensor_start()
            await manager.send_personal(websocket, {
                'type': 'sensor.start.result',
                'data': {'success': result}
            })
        
        elif cmd_type == 'sensor.stop':
            result = await hardware.sensor_stop()
            await manager.send_personal(websocket, {
                'type': 'sensor.stop.result',
                'data': {'success': result}
            })
        
        elif cmd_type == 'sensor.record':
            result = await hardware.sensor_record()
            await manager.send_personal(websocket, {
                'type': 'sensor.record.result',
                'data': {'success': result}
            })
        
        elif cmd_type == 'sensor.stop_record':
            result = await hardware.sensor_stop_record()
            await manager.send_personal(websocket, {
                'type': 'sensor.stop_record.result',
                'data': {'success': result}
            })
        
        elif cmd_type == 'sensor.replay':
            result = await hardware.sensor_replay(
                bag_file=data.get('bag_file'),
                loop=data.get('loop', False)
            )
            await manager.send_personal(websocket, {
                'type': 'sensor.replay.result',
                'data': {'success': result}
            })
        
        elif cmd_type == 'sensor.stop_replay':
            result = await hardware.sensor_stop_replay()
            await manager.send_personal(websocket, {
                'type': 'sensor.stop_replay.result',
                'data': {'success': result}
            })
        
        elif cmd_type == 'sensor.kill_all':
            result = await hardware.sensor_kill_all()
            await manager.send_personal(websocket, {
                'type': 'sensor.kill_all.result',
                'data': {'success': result}
            })
        
        elif cmd_type == 'sensor.status':
            status = await hardware.sensor_status()
            await manager.send_personal(websocket, {
                'type': 'sensor.status',
                'data': status
            })
        
        elif cmd_type == 'sensor.subscribe':
            # 注册传感器状态广播回调
            callback = _create_sensor_callback(websocket)
            hardware.register_sensor_callback(callback)
            await manager.send_personal(websocket, {
                'type': 'sensor.subscribe.result',
                'data': {'success': True}
            })
        
        else:
            await manager.send_personal(websocket, {
                'type': 'error',
                'data': {'message': f'Unknown command: {cmd_type}'}
            })
    
    except Exception as e:
        logger = get_backend_logger()
        if logger:
            logger.error(f"Command error ({cmd_type}): {e}")
        await manager.send_personal(websocket, {
            'type': 'error',
            'data': {'message': str(e)}
        })


async def run_sequence_task(sequence_file: str):
    """后台运行序列"""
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
