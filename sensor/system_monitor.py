#!/usr/bin/env python3
"""
系统资源监控模块
"""

import os
import platform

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
        # Windows 使用盘符，Linux/Mac 使用 /
        if platform.system() == 'Windows':
            # 获取当前工作目录所在的盘符
            disk_path = os.path.splitdrive(os.getcwd())[0] + '\\'
        else:
            disk_path = '/'

        disk = psutil.disk_usage(disk_path)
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
        # 转义异常消息中的 % 字符，避免 logging 格式化错误
        error_msg = str(e).replace('%', '%%')
        _log_warning(f"Failed to get system resources: {error_msg}")
        return SystemResources()
