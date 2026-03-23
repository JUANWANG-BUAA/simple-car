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
from .core.cleanup import register_cleanup
from .api import websocket, http

_backend_logger = None


def get_backend_logger():
    global _backend_logger
    return _backend_logger


def _cleanup():
    """清理函数 - 由信号处理调用"""
    print("\n[Main] Cleaning up...")
    
    hardware = get_hardware_manager()
    
    # 停止广播
    hardware._running = False
    
    # 直接调用同步关闭（信号处理中不能使用async）
    hardware._do_shutdown()
    
    # 关闭 logger（会打印 Session Closed 信息）
    if hardware._logger:
        hardware._logger.close()
    
    print("[Main] Cleanup done")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    global _backend_logger
    
    # 注册清理函数
    register_cleanup(_cleanup)
    
    # 启用日志流广播
    broadcaster = get_log_broadcaster()
    broadcaster.enable()
    
    hardware = get_hardware_manager()
    hardware.setup_logging()
    
    _backend_logger = hardware._logger.module('backend') if hardware._logger else None
    
    if _backend_logger:
        _backend_logger.info("Backend starting...")
    
    await hardware.initialize()
    
    if _backend_logger:
        _backend_logger.info("Backend ready")
    
    yield
    
    if _backend_logger:
        _backend_logger.info("Backend shutting down...")
    
    broadcaster.disable()
    await hardware.shutdown()
    
    if _backend_logger:
        _backend_logger.info("Backend closed")


app = FastAPI(
    title="SimpleCar Control System",
    description="Industrial control system for SimpleCar",
    version="1.0.0",
    lifespan=lifespan
)

# CORS 配置 - 生产环境应限制为实际域名
ALLOWED_ORIGINS = [
    "http://localhost:5173",  # Vite 开发服务器
    "http://localhost:8000",  # 生产环境
    "http://127.0.0.1:5173",
    "http://127.0.0.1:8000",
    # 添加实际部署域名，例如:
    # "http://192.168.1.100:8000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["*"]
)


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


app.include_router(websocket.router)
app.include_router(http.router)

static_path = Path(__file__).parent / "static"


@app.get("/")
async def root():
    return FileResponse(static_path / "index.html")


@app.get("/assets/{file:path}")
async def assets(file: str):
    return FileResponse(static_path / "assets" / file)


@app.get("/{path:path}")
async def spa_catch_all(path: str):
    if path.startswith("api/") or path.startswith("ws"):
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Not found")
    return FileResponse(static_path / "index.html")
