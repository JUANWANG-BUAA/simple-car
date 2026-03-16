"""
FastAPI主应用
"""
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware

from .core.hardware import get_hardware_manager
from .api import websocket, http


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    print("Initializing hardware manager...")
    hardware = get_hardware_manager()
    hardware.setup_logging()
    await hardware.initialize()
    print("Hardware manager ready")
    
    yield
    
    print("Shutting down hardware manager...")
    await hardware.shutdown()
    print("Hardware manager closed")


# 创建应用
app = FastAPI(
    title="SimpleCar Control System",
    description="Industrial control system for SimpleCar",
    version="1.0.0",
    lifespan=lifespan
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API路由
app.include_router(http.router)
app.include_router(websocket.router)

# 静态文件 - 放在最后作为fallback
static_path = Path(__file__).parent / "static"

@app.get("/")
async def root():
    return FileResponse(static_path / "index.html")

@app.get("/assets/{file:path}")
async def assets(file: str):
    return FileResponse(static_path / "assets" / file)
