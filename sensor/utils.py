#!/usr/bin/env python3
"""
传感器管理器工具函数
"""

# 模块级日志器（通过 set_sensor_logger 设置）
_SENSOR_LOGGER = None


def set_sensor_logger(logger):
    """设置传感器管理器日志器"""
    global _SENSOR_LOGGER  # noqa: W0603
    _SENSOR_LOGGER = logger


def _log_info(msg: str):
    """输出 INFO 级别日志"""
    if _SENSOR_LOGGER:
        _SENSOR_LOGGER.info(msg)
    else:
        print(f"[SENSOR] {msg}")


def _log_warning(msg: str):
    """输出 WARNING 级别日志"""
    if _SENSOR_LOGGER:
        _SENSOR_LOGGER.warning(msg)
    else:
        print(f"[SENSOR] WARNING: {msg}")


def _log_error(msg: str):
    """输出 ERROR 级别日志"""
    if _SENSOR_LOGGER:
        _SENSOR_LOGGER.error(msg)
    else:
        print(f"[SENSOR] ERROR: {msg}")


def _log_state(**kwargs):
    """输出状态日志"""
    if _SENSOR_LOGGER:
        _SENSOR_LOGGER.state(**kwargs)
