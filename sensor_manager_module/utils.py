#!/usr/bin/env python3
"""
传感器管理器工具函数
"""

# 全局日志器
_logger = None


def set_sensor_logger(logger):
    """设置传感器管理器日志器"""
    global _logger
    _logger = logger


def _log_info(msg: str):
    """输出 INFO 级别日志"""
    if _logger:
        _logger.info(msg)
    else:
        print(f"[SENSOR] {msg}")


def _log_warning(msg: str):
    """输出 WARNING 级别日志"""
    if _logger:
        _logger.warning(msg)
    else:
        print(f"[SENSOR] WARNING: {msg}")


def _log_error(msg: str):
    """输出 ERROR 级别日志"""
    if _logger:
        _logger.error(msg)
    else:
        print(f"[SENSOR] ERROR: {msg}")


def _log_state(**kwargs):
    """输出状态日志"""
    if _logger:
        _logger.state(**kwargs)
