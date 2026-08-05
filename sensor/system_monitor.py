#!/usr/bin/env python3
"""
系统资源监控模块
"""

from __future__ import annotations

import os
import platform
import shutil
import time
from typing import Any

try:
    import psutil  # type: ignore
except ImportError:
    psutil = None

from .models import SystemResources
from .utils import _log_warning

# Throttle repeated errors to avoid log spam (state is built ~1 Hz)
_last_resource_error: float = 0.0
_RESOURCE_ERROR_INTERVAL_S = 30.0


def get_system_resources() -> SystemResources:
    """获取系统资源使用情况"""
    global _last_resource_error

    if psutil is None:
        _throttled_warning("import", ImportError("psutil is not available"))
        return SystemResources()

    try:
        cpu_percent = psutil.cpu_percent(interval=None)
    except Exception as e:
        _throttled_warning("cpu_percent", e)
        return SystemResources()

    try:
        memory = psutil.virtual_memory()
        memory_used_gb = memory.used / (1024**3)
        memory_total_gb = memory.total / (1024**3)
        memory_percent = memory.percent
    except Exception as e:
        _throttled_warning("virtual_memory", e)
        return SystemResources()

    try:
        disk = _get_disk_usage()
        disk_used_gb = disk.used / (1024**3)
        disk_total_gb = disk.total / (1024**3)
        disk_percent = disk.percent
    except Exception as e:
        _throttled_warning("disk_usage", e)
        return SystemResources()

    return SystemResources(
        cpu_percent=cpu_percent,
        memory_percent=memory_percent,
        memory_used_gb=memory_used_gb,
        memory_total_gb=memory_total_gb,
        disk_percent=disk_percent,
        disk_used_gb=disk_used_gb,
        disk_total_gb=disk_total_gb
    )


def _get_disk_usage() -> Any:
    """Return disk usage with a stdlib fallback for broken psutil builds."""
    disk_path = _disk_usage_path()
    if psutil is not None:
        try:
            return psutil.disk_usage(disk_path)
        except Exception:
            pass
    usage = shutil.disk_usage(disk_path)
    percent = (usage.used / usage.total * 100) if usage.total else 0.0
    return SystemResourcesDiskUsage(
        used=usage.used,
        total=usage.total,
        percent=percent,
    )


def _disk_usage_path() -> str:
    """Pick a stable root path for disk usage across Windows, macOS, and Linux."""
    if platform.system() != 'Windows':
        return '/'
    drive = os.path.splitdrive(os.getcwd())[0]
    return f"{drive}\\" if drive else os.path.abspath(os.sep)


class SystemResourcesDiskUsage:
    """Small adapter matching the psutil disk_usage object shape."""

    def __init__(self, *, used: int, total: int, percent: float) -> None:
        self.used: int = used
        self.total: int = total
        self.percent: float = percent


def _throttled_warning(call_name: str, exc: Exception) -> None:
    """Log a warning at most once per _RESOURCE_ERROR_INTERVAL_S."""
    global _last_resource_error
    now = time.time()
    if now - _last_resource_error < _RESOURCE_ERROR_INTERVAL_S:
        return
    _last_resource_error = now
    error_msg = str(exc).replace('%', '%%')
    _log_warning(f"Failed to get system resources ({call_name}): {error_msg}")
