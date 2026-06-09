"""Logging module with per-session directory isolation.

Usage:
    from log import Logger

    session = Logger(enable_can=True)
    damiao_log = session.module('damiao')
    damiao_log.info('Motor enabled')
    damiao_log.state(yaw=15.2, pitch=-3.5)
    session.close()
"""
from __future__ import annotations

from .core import Logger, ModuleInterface

__all__: list[str] = ['Logger', 'ModuleInterface']
