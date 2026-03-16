"""
HTTP API路由
"""
from pathlib import Path
from fastapi import APIRouter

from ..core.hardware import get_hardware_manager

router = APIRouter()


def get_hw():
    """获取硬件管理器实例"""
    return get_hardware_manager()


@router.get("/api/state")
async def get_state():
    """获取当前状态"""
    state = await get_hw().get_state()
    return state.to_dict()


@router.post("/api/emergency_stop")
async def emergency_stop():
    """紧急停止"""
    await get_hw().emergency_stop()
    return {"success": True}


@router.get("/api/logs")
async def get_logs():
    """获取日志文件列表"""
    return get_hw().get_log_files()


@router.get("/api/logs/{path:path}")
async def read_log(path: str, lines: int = 100):
    """读取日志文件"""
    content = get_hw().read_log_file(path, lines)
    return {"content": content}


@router.get("/api/sequences")
async def get_sequences():
    """获取可用序列文件列表"""
    # 获取项目根目录（web_backend的父目录）
    project_root = Path(__file__).parent.parent.parent.parent
    sequences = []
    for file in project_root.glob("*.json"):
        if "seq" in file.name.lower():
            # 返回相对于项目根目录的路径
            rel_path = file.relative_to(project_root)
            sequences.append({
                'name': file.stem,
                'file': str(rel_path).replace('\\', '/'),
                'size': file.stat().st_size
            })
    return sequences
