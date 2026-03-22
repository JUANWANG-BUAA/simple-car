"""
FastAPI主应用
"""
from contextlib import asynccontextmanager
from pathlib import Path
import time
import sys

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware

from .core.hardware import get_hardware_manager
from .core.log_stream import get_log_broadcaster
from .api import websocket, http

# 后端 logger 引用
_backend_logger = None

def get_backend_logger():
    global _backend_logger
    return _backend_logger


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    global _backend_logger
    
    # 先启用日志流广播（这样后面的日志都能被捕获）
    broadcaster = get_log_broadcaster()
    broadcaster.enable()
    sys._log_broadcaster = broadcaster
    
    hardware = get_hardware_manager()
    hardware.setup_logging()
    
    # 使用 HardwareManager 的 logger 记录后端日志
    _backend_logger = hardware._logger.module('backend') if hardware._logger else None
    
    if _backend_logger:
        _backend_logger.info("Backend starting...")
        _backend_logger.info("Log stream broadcaster enabled")
    
    await hardware.initialize()
    
    if _backend_logger:
        _backend_logger.info("Backend ready")
    
    yield
    
    if _backend_logger:
        _backend_logger.info("Backend shutting down...")
    
    # 禁用日志流广播
    broadcaster.disable()
    
    await hardware.shutdown()
    
    if _backend_logger:
        _backend_logger.info("Backend closed")


# 创建应用
app = FastAPI(
    title="SimpleCar Control System",
    description="Industrial control system for SimpleCar",
    version="1.0.0",
    lifespan=lifespan
)

# CORS - 允许所有来源（包括 Tailscale）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"]
)

# HTTP 请求日志中间件
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = (time.time() - start_time) * 1000
    
    logger = get_backend_logger()
    if logger:
        client_host = request.client.host if request.client else "unknown"
        logger.info(f"HTTP {request.method} {request.url.path} - {response.status_code} - {process_time:.2f}ms - {client_host}")
    
    return response

# WebSocket路由 - 必须放在静态文件之前
app.include_router(websocket.router)

# HTTP API路由
app.include_router(http.router)

# 静态文件 - 放在最后
static_path = Path(__file__).parent / "static"

@app.get("/")
async def root():
    return FileResponse(static_path / "index.html")

@app.get("/assets/{file:path}")
async def assets(file: str):
    return FileResponse(static_path / "assets" / file)

# 前端路由处理 - 所有非 API/WebSocket 路由都返回 index.html
@app.get("/{path:path}")
async def spa_catch_all(path: str):
    # 排除 API 和 WebSocket 路径
    if path.startswith("api/") or path.startswith("ws"):
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Not found")
    # 返回前端入口文件
    return FileResponse(static_path / "index.html")
