from __future__ import annotations

from contextlib import asynccontextmanager
import asyncio
import os
from pathlib import Path
import time
from typing import AsyncGenerator, Awaitable, Callable

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from starlette.responses import Response

from .core.auth import (
    ensure_auth_configuration,
    install_token_log_redaction,
    require_http_auth,
)
from .core.hardware import get_hardware_manager
from .core.log_stream import get_log_broadcaster
from .core.cleanup import register_cleanup
from .core.runtime_log import get_backend_logger, set_backend_logger
from .api import websocket, http

# 兜底安装 uvicorn 访问日志 token 脱敏：入口脚本会调用一次，这里再挂一次
# 保证绕过入口脚本直接加载本模块时（如 reload worker / 外部 uvicorn.run），
# 访问日志里的 ?token= 也不会明文落盘。install_* 对同一 logger 幂等。
install_token_log_redaction()


def _request_shutdown() -> None:
    hardware = get_hardware_manager()
    hardware.request_shutdown()


def _get_allowed_origins() -> list[str]:
    env_value = os.getenv("SIMPLECAR_ALLOWED_ORIGINS", "").strip()
    if env_value:
        return [origin.strip() for origin in env_value.split(",") if origin.strip()]
    return [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
    ]


def _resolve_static_asset(file: str) -> Path:
    asset_root = (static_path / "assets").resolve()
    asset_path = (asset_root / file).resolve()

    try:
        asset_path.relative_to(asset_root)
    except ValueError as exc:
        raise HTTPException(status_code=403, detail="Access denied") from exc

    if not asset_path.exists() or not asset_path.is_file():
        raise HTTPException(status_code=404, detail="Asset not found")

    return asset_path


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    ensure_auth_configuration()

    register_cleanup(_request_shutdown)

    broadcaster = get_log_broadcaster()
    broadcaster.enable()

    hardware = get_hardware_manager()
    hardware.setup_logging()

    hw_logger = hardware.get_logger()
    backend_logger = hw_logger.module('backend') if hw_logger else None
    set_backend_logger(backend_logger)

    if backend_logger:
        backend_logger.info("Backend starting...")

    await hardware.initialize()

    if backend_logger:
        backend_logger.info("Backend ready")

    yield

    if backend_logger:
        backend_logger.info("Backend shutting down...")

    broadcaster.disable()
    try:
        await asyncio.wait_for(hardware.shutdown(), timeout=5.0)
    except (asyncio.TimeoutError, TimeoutError):
        # Python 3.10 中 asyncio.TimeoutError 与内置 TimeoutError 是不同类，
        # hardware.shutdown() 内部抛的是内置 TimeoutError，两者都要捕获
        if backend_logger:
            backend_logger.warning("Hardware shutdown timed out, forcing exit")

    if backend_logger:
        backend_logger.info("Backend closed")


app = FastAPI(
    title="SimpleCar Control System",
    description="Industrial control system for SimpleCar",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=_get_allowed_origins(),
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["*"]
)


@app.middleware("http")
async def log_requests(request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
    start_time = time.time()

    if request.url.path.startswith("/api") and request.url.path != "/api/auth/status":
        try:
            require_http_auth(request)
        except HTTPException as exc:
            response = JSONResponse(
                status_code=exc.status_code,
                content={"detail": exc.detail},
                headers=exc.headers,
            )
            process_time = (time.time() - start_time) * 1000

            logger = get_backend_logger()
            if logger:
                client_host = request.client.host if request.client else "unknown"
                logger.info(
                    f"HTTP {request.method} {request.url.path} - "
                    f"{response.status_code} - {process_time:.2f}ms - {client_host}"
                )
            return response

    try:
        response = await call_next(request)
    except Exception as exc:
        process_time = (time.time() - start_time) * 1000
        logger = get_backend_logger()
        if logger:
            client_host = request.client.host if request.client else "unknown"
            logger.error(
                f"HTTP {request.method} {request.url.path} - ERROR - "
                f"{process_time:.2f}ms - {client_host} - "
                f"{type(exc).__name__}: {exc}"
            )
        raise

    process_time = (time.time() - start_time) * 1000

    logger = get_backend_logger()
    if logger:
        client_host = request.client.host if request.client else "unknown"
        logger.info(
            f"HTTP {request.method} {request.url.path} - "
            f"{response.status_code} - {process_time:.2f}ms - {client_host}"
        )

    return response


app.include_router(websocket.router)
app.include_router(http.router)

static_path: Path = Path(__file__).parent / "static"


@app.get("/")
async def root() -> FileResponse:
    return FileResponse(static_path / "index.html")


@app.get("/assets/{file:path}")
async def assets(file: str) -> FileResponse:
    return FileResponse(_resolve_static_asset(file))


@app.get("/{path:path}")
async def spa_catch_all(path: str) -> FileResponse:
    if path.startswith("api") or path.startswith("ws"):
        raise HTTPException(status_code=404, detail="Not found")
    return FileResponse(static_path / "index.html")
