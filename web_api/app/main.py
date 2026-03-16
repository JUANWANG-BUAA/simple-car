"""
FastAPI 主应用 - 工控系统后端
"""
import asyncio
import json
from contextlib import asynccontextmanager
from typing import Optional, Set, Dict, Any
from pathlib import Path

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware

from .hardware_manager import hardware, SystemState


# ==================== 生命周期管理 ====================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期 - 关键：确保单例正确初始化和关闭"""
    # 启动
    print("🚀 Initializing hardware manager...")
    hardware.setup_logging()
    await hardware.initialize()
    print("✅ Hardware manager ready")
    
    yield
    
    # 关闭
    print("🛑 Shutting down hardware manager...")
    await hardware.shutdown()
    print("✅ Hardware manager closed")


# ==================== FastAPI 应用 ====================

app = FastAPI(
    title="SimpleCar Control System",
    description="工控系统API - 管理云台、升降、底盘三个电机系统",
    version="1.0.0",
    lifespan=lifespan
)

# CORS - 允许前端访问
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 静态文件
app.mount("/static", StaticFiles(directory="web_api/app/static"), name="static")


# ==================== WebSocket 管理 ====================

class ConnectionManager:
    """WebSocket连接管理"""
    
    def __init__(self):
        self.active_connections: Set[WebSocket] = set()
        self._callbacks: Dict[WebSocket, Any] = {}
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.add(websocket)
        
        # 注册状态回调
        async def send_status(data: dict):
            try:
                await websocket.send_json({'type': 'status', 'data': data})
            except:
                pass
        
        self._callbacks[websocket] = send_status
        hardware.register_callback(send_status)
        
        # 发送初始状态
        state = await hardware.get_state()
        await websocket.send_json({'type': 'status', 'data': state.to_dict()})
    
    async def disconnect(self, websocket: WebSocket):
        # 注销回调
        if websocket in self._callbacks:
            hardware.unregister_callback(self._callbacks[websocket])
            del self._callbacks[websocket]
        
        self.active_connections.discard(websocket)
    
    async def send_personal(self, websocket: WebSocket, message: dict):
        try:
            await websocket.send_json(message)
        except:
            pass
    
    async def broadcast(self, message: dict):
        """广播给所有连接"""
        disconnected = set()
        for conn in self.active_connections:
            try:
                await conn.send_json(message)
            except:
                disconnected.add(conn)
        
        for conn in disconnected:
            await self.disconnect(conn)


manager = ConnectionManager()


# ==================== WebSocket 路由 ====================

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket 实时通信端点"""
    await manager.connect(websocket)
    
    try:
        while True:
            # 接收命令
            message = await websocket.receive_json()
            await handle_command(websocket, message)
    
    except WebSocketDisconnect:
        await manager.disconnect(websocket)
    except Exception as e:
        print(f"WebSocket error: {e}")
        await manager.disconnect(websocket)


async def handle_command(websocket: WebSocket, message: dict):
    """处理前端命令"""
    cmd_type = message.get('type')
    data = message.get('data', {})
    
    try:
        # ==================== 云台控制 ====================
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
        
        # ==================== 升降控制 ====================
        elif cmd_type == 'lift.move_to':
            result = await hardware.lift_move_to(
                position_mm=data['position_mm'],
                speed=data.get('speed')
            )
            await manager.send_personal(websocket, {
                'type': 'lift.move_to.result',
                'data': {'success': result}
            })
        
        elif cmd_type == 'lift.move_relative':
            result = await hardware.lift_move_relative(
                delta_mm=data['delta_mm'],
                speed=data.get('speed')
            )
            await manager.send_personal(websocket, {
                'type': 'lift.move_relative.result',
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
        
        # ==================== 底盘控制 ====================
        elif cmd_type == 'chassis.move':
            await hardware.chassis_move(
                direction=data['direction'],
                speed=data['speed'],
                steering=data.get('steering', 0.0),
                duration=data.get('duration')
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
        
        # ==================== 紧急停止 ====================
        elif cmd_type == 'emergency_stop':
            await hardware.emergency_stop()
            await manager.broadcast({
                'type': 'emergency_stop',
                'data': {'triggered': True, 'by': 'user'}
            })
        
        # ==================== 序列执行 ====================
        elif cmd_type == 'sequence.run':
            if hardware.is_sequence_running():
                await manager.send_personal(websocket, {
                    'type': 'sequence.run.result',
                    'data': {'success': False, 'error': 'Sequence already running'}
                })
            else:
                # 在后台运行序列
                asyncio.create_task(run_sequence_task(websocket, data.get('file')))
                await manager.send_personal(websocket, {
                    'type': 'sequence.run.result',
                    'data': {'success': True, 'started': True}
                })
        
        elif cmd_type == 'sequence.status':
            await manager.send_personal(websocket, {
                'type': 'sequence.status.result',
                'data': {'running': hardware.is_sequence_running()}
            })
        
        # ==================== 状态查询 ====================
        elif cmd_type == 'get_state':
            state = await hardware.get_state()
            await manager.send_personal(websocket, {
                'type': 'state',
                'data': state.to_dict()
            })
        
        else:
            await manager.send_personal(websocket, {
                'type': 'error',
                'data': {'message': f'Unknown command: {cmd_type}'}
            })
    
    except Exception as e:
        print(f"Command error: {e}")
        await manager.send_personal(websocket, {
            'type': 'error',
            'data': {'message': str(e)}
        })


async def run_sequence_task(websocket: WebSocket, sequence_file: str):
    """后台运行序列任务"""
    async def progress_callback(update: dict):
        await manager.broadcast({
            'type': 'sequence.update',
            'data': update
        })
    
    try:
        await hardware.run_sequence(sequence_file, progress_callback)
    except Exception as e:
        await manager.broadcast({
            'type': 'sequence.update',
            'data': {'status': 'error', 'error': str(e)}
        })


# ==================== HTTP API ====================

@app.get("/api/state")
async def get_state():
    """获取当前状态"""
    state = await hardware.get_state()
    return state.to_dict()


@app.post("/api/emergency_stop")
async def emergency_stop():
    """紧急停止"""
    await hardware.emergency_stop()
    return {"success": True}


@app.get("/api/logs")
async def get_logs():
    """获取日志文件列表"""
    return hardware.get_log_files()


@app.get("/api/logs/{path:path}")
async def read_log(path: str, lines: int = 100):
    """读取日志文件"""
    content = hardware.read_log_file(path, lines)
    return {"content": content}


@app.get("/api/sequences")
async def get_sequences():
    """获取可用序列文件列表"""
    base_path = Path(".")
    sequences = []
    for file in base_path.glob("*.json"):
        if "seq" in file.name.lower():
            sequences.append({
                'name': file.stem,
                'file': str(file),
                'size': file.stat().st_size
            })
    return sequences


# ==================== 页面路由 ====================

@app.get("/", response_class=HTMLResponse)
async def get_index():
    """主页面"""
    return FileResponse("web_api/app/templates/index.html")
