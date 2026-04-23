#!/usr/bin/env python3
"""
系统资源监控模块
"""

try:
    import psutil  # type: ignore
except ImportError:
    psutil = None

from .models import SystemResources
from .utils import _log_warning


def get_system_resources() -> SystemResources:
    """获取系统资源使用情况"""
    if psutil is None:
        _log_warning("psutil is not available; returning empty system resources")
        return SystemResources()

    try:
        # 使用 psutil 获取系统资源
        cpu_percent = psutil.cpu_percent(interval=None)
        
        # 内存信息
        memory = psutil.virtual_memory()
        memory_used_gb = memory.used / (1024**3)
        memory_total_gb = memory.total / (1024**3)
        memory_percent = memory.percent
        
        # 磁盘信息（根目录）
        disk = psutil.disk_usage('/')
        disk_used_gb = disk.used / (1024**3)
        disk_total_gb = disk.total / (1024**3)
        disk_percent = disk.percent
        
        return SystemResources(
            cpu_percent=cpu_percent,
            memory_percent=memory_percent,
            memory_used_gb=memory_used_gb,
            memory_total_gb=memory_total_gb,
            disk_percent=disk_percent,
            disk_used_gb=disk_used_gb,
            disk_total_gb=disk_total_gb
        )
    except Exception as e:
        _log_warning(f"Failed to get system resources: {e}")
        return SystemResources()
