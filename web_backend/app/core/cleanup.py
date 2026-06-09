"""Resource cleanup manager.

SIGINT (Ctrl+C): not intercepted, fully handled by native uvicorn.
uvicorn triggers lifespan shutdown -> hardware.shutdown() -> log output -> graceful exit.
timeout_graceful_shutdown=3 prevents hanging.

SIGBREAK (Windows console close/X button): uvicorn cannot handle it, force os._exit.
"""
from __future__ import annotations

import os
import sys
import signal
import threading
from typing import Callable

_cleanup_func: Callable[[], None] | None = None
_registered: bool = False
_shutdown_requested: threading.Event = threading.Event()


def register_cleanup(func: Callable[[], None]) -> None:
    global _cleanup_func
    _cleanup_func = func


def shutdown_requested() -> bool:
    return _shutdown_requested.is_set()


def _sigbreak_handler(signum: int, _frame: object) -> None:
    if _shutdown_requested.is_set():
        return

    sig_name = signal.Signals(signum).name
    print(f"\n[Cleanup] Received {sig_name}, forcing exit...")
    _shutdown_requested.set()

    global _cleanup_func
    if _cleanup_func:
        try:
            _cleanup_func()
        except Exception as e:
            print(f"[Cleanup] Error during cleanup: {e}")

    os._exit(0)


def setup() -> None:
    global _registered
    if _registered:
        return

    _registered = True
    if sys.platform == 'win32':
        signal.signal(signal.SIGBREAK, _sigbreak_handler)


setup()
