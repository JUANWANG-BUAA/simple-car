"""Open-loop sequence orchestrator.

Usage:
    from orchestrator import Orchestrator, set_orchestrator_logger
    from log import Logger

    log = Logger(enable_can=True)
    set_orchestrator_logger(log.module('orchestrator'))

    with Orchestrator('seq.json') as orch:
        orch.start()
        orch.run()
"""
from __future__ import annotations

from base import BaseDummyLog
from log import ModuleInterface
from .core import Orchestrator, Point

_orchestrator_logger: ModuleInterface | BaseDummyLog | None = None


def set_orchestrator_logger(logger: ModuleInterface | BaseDummyLog) -> None:
    """Set the orchestrator module logger.

    Args:
        logger: Logger with info/debug/warning/error/state/can_tx/can_rx methods.
    """
    global _orchestrator_logger
    _orchestrator_logger = logger


def get_orchestrator_logger() -> ModuleInterface | BaseDummyLog | None:
    """Get the current orchestrator logger."""
    return _orchestrator_logger


__all__ = ['Orchestrator', 'Point', 'set_orchestrator_logger', 'get_orchestrator_logger']
