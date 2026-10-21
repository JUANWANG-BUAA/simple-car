"""
HTTP API路由
"""
from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

from anyio import to_thread
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from ..core.auth import get_auth_status_payload
from ..core.hardware import HardwareManager, get_hardware_manager
from ..core.log_stream import get_log_broadcaster
from ..services.sequence_validation import (
    normalize_sequence_filename,
    validate_and_normalize_sequence_data,
)
from ..services.state import build_state_payload

router = APIRouter()
logger = logging.getLogger(__name__)


class SequenceData(BaseModel):
    file: str
    data: dict[str, Any]


def get_hw() -> HardwareManager:
    """获取硬件管理器实例"""
    return get_hardware_manager()


@router.get("/api/auth/status")
async def get_auth_status() -> dict[str, bool]:
    """Expose whether API/WebSocket token auth is enabled."""
    return get_auth_status_payload()


@router.get("/api/state")
async def get_state() -> dict[str, Any]:
    """获取当前状态"""
    return await build_state_payload(get_hw())


@router.post("/api/emergency_stop")
async def emergency_stop() -> dict[str, bool]:
    """紧急停止"""
    await get_hw().emergency_stop()
    return {"success": True}


@router.get("/api/logs")
async def get_logs() -> list[dict[str, Any]]:
    """获取日志文件列表"""
    return get_hw().get_log_files()


@router.get("/api/log-stream")
async def get_log_stream(lines: int = 200, offset: int = 0) -> dict[str, Any]:
    """Return recent in-memory live logs for the realtime stream page."""
    return get_log_broadcaster().get_recent_logs(lines, offset)


@router.get("/api/logs/{path:path}")
async def read_log(
    path: str, lines: int = 100, offset_from_tail: int = 0
) -> dict[str, Any]:
    """读取日志文件"""
    # 文件 IO 为同步阻塞调用，卸载到线程池避免阻塞事件循环
    content = await to_thread.run_sync(
        get_hw().read_log_file, path, lines, offset_from_tail
    )
    return {
        "content": content,
        "lines": lines,
        "offset_from_tail": offset_from_tail,
    }


def get_project_root() -> Path:
    """获取项目根目录"""
    return Path(__file__).parent.parent.parent.parent


def _resolve_sequence_path(project_root: Path, file_name: str) -> Path:
    """Resolve a sequence path, rejecting anything outside the project root."""
    file_path = project_root / file_name
    try:
        file_path.resolve().relative_to(project_root.resolve())
    except ValueError:
        raise HTTPException(status_code=403, detail="Access denied")
    return file_path


@router.get("/api/sequences")
async def get_sequences() -> list[dict[str, Any]]:
    """获取可用序列文件列表"""
    project_root = get_project_root()
    sequences: list[dict[str, Any]] = []
    for file in project_root.glob("*.json"):
        if "seq" in file.name.lower():
            # 返回相对于项目根目录的路径
            rel_path = file.relative_to(project_root)

            # 读取序列文件获取详细信息
            steps = 0
            duration = 0
            description = ""
            name = file.stem
            try:
                with open(file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    timeline = data.get("timeline", [])
                    steps = len(timeline)
                    if timeline:
                        duration = timeline[-1].get("time", 0)
                    description = data.get("description", "")
                    name = data.get("name", file.stem)
            except Exception as e:
                logger.warning("Failed to read sequence metadata from %s: %s", file.name, e)

            try:
                size = file.stat().st_size
            except OSError:
                # 文件可能在遍历期间被删除/轮转：跳过该文件，避免整个接口 500
                continue

            sequences.append(
                {
                    "name": name,
                    "file": str(rel_path).replace("\\", "/"),
                    "size": size,
                    "steps": steps,
                    "duration": duration,
                    "description": description,
                }
            )
    return sequences


@router.get("/api/sequence")
async def get_sequence(file: str) -> dict[str, Any]:
    """获取单个序列文件内容

    Args:
        file: 序列文件名（如 'seq_landing.json'）
    """
    project_root = get_project_root()

    try:
        file_name = normalize_sequence_filename(file)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    # 安全检查：确保文件在项目根目录内
    file_path = _resolve_sequence_path(project_root, file_name)

    if not file_path.exists() or not file_path.is_file():
        raise HTTPException(status_code=404, detail="Sequence file not found")

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        validate_and_normalize_sequence_data(data)
        return data
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid JSON file")
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        # 内部错误细节只记日志，不回传客户端
        logger.error("Failed to read sequence %s: %s", file_name, e)
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/api/sequences/save")
async def save_sequence(sequence: SequenceData) -> dict[str, Any]:
    """保存序列文件"""
    project_root = get_project_root()

    try:
        file_name = normalize_sequence_filename(
            sequence.file,
            allow_auto_json_suffix=True,
            enforce_seq_prefix=True,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    file_path = _resolve_sequence_path(project_root, file_name)

    try:
        validate_and_normalize_sequence_data(sequence.data)
    except ValueError as e:
        # 校验失败与 get_sequence 一致返回 400（前端按 !res.ok 处理，契约兼容）
        raise HTTPException(status_code=400, detail=str(e))

    try:
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(sequence.data, f, ensure_ascii=False, indent=2)
        return {"success": True, "file": file_name}
    except Exception as e:
        logger.error("Failed to save sequence %s: %s", file_name, e)
        raise HTTPException(status_code=500, detail="Failed to save sequence")


# ==================== 网络信息 API ====================


@router.get("/api/network")
async def get_network_info() -> dict[str, Any]:
    """获取网络接口信息"""
    import socket
    import psutil

    try:
        # 获取所有网络接口
        interfaces: list[dict[str, Any]] = []
        stats = psutil.net_if_addrs()

        for name, addrs in stats.items():
            for addr in addrs:
                if addr.family == socket.AF_INET:  # IPv4
                    interfaces.append(
                        {
                            "name": name,
                            "ip": addr.address,
                            "is_up": True,  # 简化处理
                        }
                    )

        # 查找 Tailscale IP (通常以 100. 开头)
        tailscale_ip = None
        primary_ip = None

        for iface in interfaces:
            if iface["ip"].startswith("100."):
                tailscale_ip = iface["ip"]
            elif not iface["ip"].startswith("127."):
                primary_ip = iface["ip"]

        return {
            "primary_ip": primary_ip or "127.0.0.1",
            "tailscale_ip": tailscale_ip,
            "all_interfaces": interfaces,
            "has_tailscale": tailscale_ip is not None,
        }
    except Exception as e:
        logger.error("Failed to query network interfaces: %s", e)
        return {
            "primary_ip": "127.0.0.1",
            "tailscale_ip": None,
            "all_interfaces": [],
            "has_tailscale": False,
            "error": "Failed to query network interfaces",
        }


# ==================== 传感器管理 API ====================


@router.get("/api/sensors/status")
async def get_sensor_status() -> dict[str, Any]:
    """获取传感器状态"""
    status = await get_hw().sensor_status()
    return status


@router.post("/api/sensors/start")
async def start_sensors() -> dict[str, bool]:
    """启动传感器"""
    result = await get_hw().sensor_start()
    return {"success": result}


@router.post("/api/sensors/stop")
async def stop_sensors() -> dict[str, bool]:
    """停止传感器"""
    result = await get_hw().sensor_stop()
    return {"success": result}


@router.post("/api/sensors/record")
async def start_recording() -> dict[str, bool]:
    """开始录制"""
    result = await get_hw().sensor_record()
    return {"success": result}


@router.post("/api/sensors/stop_record")
async def stop_recording() -> dict[str, bool]:
    """停止录制"""
    result = await get_hw().sensor_stop_record()
    return {"success": result}


@router.post("/api/sensors/replay")
async def start_replay(bag_file: str | None = None, loop: bool = False) -> dict[str, bool]:
    """开始回放"""
    result = await get_hw().sensor_replay(bag_file, loop)
    return {"success": result}


@router.post("/api/sensors/stop_replay")
async def stop_replay() -> dict[str, bool]:
    """停止回放"""
    result = await get_hw().sensor_stop_replay()
    return {"success": result}


@router.post("/api/sensors/kill_all")
async def kill_all_sensors() -> dict[str, bool]:
    """强制停止所有传感器"""
    result = await get_hw().sensor_kill_all()
    return {"success": result}


# ==================== 录制文件浏览 API ====================


@router.get("/api/recordings/folders")
async def get_recording_folders() -> dict[str, list[dict[str, Any]]]:
    """获取所有录制文件夹列表"""
    folders = await get_hw().get_recording_folders()
    return {"folders": folders}


@router.get("/api/recordings/folder/{folder_name}")
async def get_folder_contents(folder_name: str) -> dict[str, Any]:
    """获取指定文件夹的详细内容"""
    contents = await get_hw().get_folder_contents(folder_name)
    if contents is None:
        raise HTTPException(status_code=404, detail="Folder not found")
    return contents
