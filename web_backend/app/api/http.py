"""
HTTP API路由
"""
import json
from pathlib import Path
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from ..core.hardware import get_hardware_manager

router = APIRouter()


class SequenceData(BaseModel):
    file: str
    data: dict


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


def get_project_root():
    """获取项目根目录"""
    return Path(__file__).parent.parent.parent.parent


@router.get("/api/sequences")
async def get_sequences():
    """获取可用序列文件列表"""
    project_root = get_project_root()
    sequences = []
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
                with open(file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    timeline = data.get('timeline', [])
                    steps = len(timeline)
                    if timeline:
                        duration = timeline[-1].get('time', 0)
                    description = data.get('description', '')
                    name = data.get('name', file.stem)
            except Exception:
                pass
            
            sequences.append({
                'name': name,
                'file': str(rel_path).replace('\\', '/'),
                'size': file.stat().st_size,
                'steps': steps,
                'duration': duration,
                'description': description
            })
    return sequences


@router.get("/api/sequence")
async def get_sequence(file: str):
    """获取单个序列文件内容
    
    Args:
        file: 序列文件名（如 'seq_landing.json'）
    """
    import re
    
    project_root = get_project_root()
    
    # 安全检查：文件名不能包含路径遍历字符
    if '..' in file or '/' in file or '\\' in file or '%' in file:
        raise HTTPException(status_code=403, detail="Invalid file name")
    
    # 安全检查：文件名只能包含合法字符
    if not re.match(r'^[\w\-\.]+$', file):
        raise HTTPException(status_code=403, detail="Invalid file name format")
    
    # 安全检查：文件名必须是 .json 后缀
    if not file.endswith('.json'):
        raise HTTPException(status_code=400, detail="File must be a JSON file")
    
    file_path = project_root / file
    
    # 安全检查：确保文件在项目根目录内（解析后再次验证）
    try:
        resolved_path = file_path.resolve()
        resolved_root = project_root.resolve()
        resolved_path.relative_to(resolved_root)
        # 额外检查：确保是文件而不是目录
        if not resolved_path.is_file():
            raise HTTPException(status_code=404, detail="Not a file")
    except ValueError:
        raise HTTPException(status_code=403, detail="Access denied")
    
    if not file_path.exists() or not file_path.is_file():
        raise HTTPException(status_code=404, detail="Sequence file not found")
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return data
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid JSON file")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/api/sequences/save")
async def save_sequence(sequence: SequenceData):
    """保存序列文件"""
    import re
    
    project_root = get_project_root()
    file_name = sequence.file
    
    # 安全检查：文件名不能包含路径遍历字符
    if '..' in file_name or '/' in file_name or '\\' in file_name or '%' in file_name:
        raise HTTPException(status_code=403, detail="Invalid file name")
    
    # 安全检查：文件名只能包含合法字符
    if not re.match(r'^[\w\-\.]+$', file_name):
        raise HTTPException(status_code=403, detail="Invalid file name format")
    
    # 确保 .json 后缀
    if not file_name.endswith('.json'):
        file_name += '.json'
    
    # 确保文件名包含 seq
    if 'seq' not in file_name.lower():
        file_name = 'seq_' + file_name
    
    file_path = project_root / file_name
    
    # 安全检查：确保文件在项目根目录内（解析后再次验证）
    try:
        resolved_path = file_path.resolve()
        resolved_root = project_root.resolve()
        resolved_path.relative_to(resolved_root)
    except ValueError:
        raise HTTPException(status_code=403, detail="Access denied")
    
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(sequence.data, f, ensure_ascii=False, indent=2)
        return {"success": True, "file": file_name}
    except Exception as e:
        return {"success": False, "message": str(e)}


# ==================== 网络信息 API ====================

@router.get("/api/network")
async def get_network_info():
    """获取网络接口信息"""
    import socket
    import psutil
    
    try:
        # 获取所有网络接口
        interfaces = []
        stats = psutil.net_if_addrs()
        
        for name, addrs in stats.items():
            for addr in addrs:
                if addr.family == socket.AF_INET:  # IPv4
                    interfaces.append({
                        'name': name,
                        'ip': addr.address,
                        'is_up': True  # 简化处理
                    })
        
        # 查找 Tailscale IP (通常以 100. 开头)
        tailscale_ip = None
        primary_ip = None
        
        for iface in interfaces:
            if iface['ip'].startswith('100.'):
                tailscale_ip = iface['ip']
            elif not iface['ip'].startswith('127.'):
                primary_ip = iface['ip']
        
        return {
            'primary_ip': primary_ip or '127.0.0.1',
            'tailscale_ip': tailscale_ip,
            'all_interfaces': interfaces,
            'has_tailscale': tailscale_ip is not None
        }
    except Exception as e:
        return {
            'primary_ip': '127.0.0.1',
            'tailscale_ip': None,
            'all_interfaces': [],
            'has_tailscale': False,
            'error': str(e)
        }


# ==================== 传感器管理 API ====================

@router.get("/api/sensors/status")
async def get_sensor_status():
    """获取传感器状态"""
    status = await get_hw().sensor_status()
    return status


@router.post("/api/sensors/start")
async def start_sensors():
    """启动传感器"""
    result = await get_hw().sensor_start()
    return {"success": result}


@router.post("/api/sensors/stop")
async def stop_sensors():
    """停止传感器"""
    result = await get_hw().sensor_stop()
    return {"success": result}


@router.post("/api/sensors/record")
async def start_recording():
    """开始录制"""
    result = await get_hw().sensor_record()
    return {"success": result}


@router.post("/api/sensors/stop_record")
async def stop_recording():
    """停止录制"""
    result = await get_hw().sensor_stop_record()
    return {"success": result}


@router.post("/api/sensors/replay")
async def start_replay(bag_file: str = None, loop: bool = False):
    """开始回放"""
    result = await get_hw().sensor_replay(bag_file, loop)
    return {"success": result}


@router.post("/api/sensors/stop_replay")
async def stop_replay():
    """停止回放"""
    result = await get_hw().sensor_stop_replay()
    return {"success": result}


@router.post("/api/sensors/kill_all")
async def kill_all_sensors():
    """强制停止所有传感器"""
    result = await get_hw().sensor_kill_all()
    return {"success": result}


# ==================== 录制文件浏览 API ====================

@router.get("/api/recordings/folders")
async def get_recording_folders():
    """获取所有录制文件夹列表"""
    folders = await get_hw().get_recording_folders()
    return {"folders": folders}


@router.get("/api/recordings/folder/{folder_name}")
async def get_folder_contents(folder_name: str):
    """获取指定文件夹的详细内容"""
    contents = await get_hw().get_folder_contents(folder_name)
    if contents is None:
        raise HTTPException(status_code=404, detail="Folder not found")
    return contents
