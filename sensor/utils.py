#!/usr/bin/env python3
"""
传感器管理器工具函数
"""

from __future__ import annotations

from typing import Any

# 模块级日志器（通过 set_sensor_logger 设置）
_SENSOR_LOGGER: Any | None = None


def set_sensor_logger(logger: Any) -> None:
    """设置传感器管理器日志器"""
    global _SENSOR_LOGGER  # noqa: W0603
    _SENSOR_LOGGER = logger


def _log_info(msg: str) -> None:
    """输出 INFO 级别日志"""
    if _SENSOR_LOGGER:
        _SENSOR_LOGGER.info(msg)
    else:
        print(f"[SENSOR] {msg}")


def _log_warning(msg: str) -> None:
    """输出 WARNING 级别日志"""
    if _SENSOR_LOGGER:
        _SENSOR_LOGGER.warning(msg)
    else:
        print(f"[SENSOR] WARNING: {msg}")


def _log_error(msg: str) -> None:
    """输出 ERROR 级别日志"""
    if _SENSOR_LOGGER:
        _SENSOR_LOGGER.error(msg)
    else:
        print(f"[SENSOR] ERROR: {msg}")


def _log_state(**kwargs: Any) -> None:
    """输出状态日志"""
    if _SENSOR_LOGGER:
        _SENSOR_LOGGER.state(**kwargs)
