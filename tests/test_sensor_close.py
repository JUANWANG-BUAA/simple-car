#!/usr/bin/env python3
"""Regression tests for sensor close()/__del__ idempotency."""

import sys
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sensor.core import SensorManagerV2


def _build_manager():
    manager = object.__new__(SensorManagerV2)
    manager._lock = threading.RLock()
    manager._closed = False
    manager._executor = object()
    return manager


def test_close_is_idempotent():
    manager = _build_manager()
    calls = {"stop": 0, "broadcast": 0, "auto_update": 0}

    def stop():
        calls["stop"] += 1
        return True

    def stop_status_broadcast():
        calls["broadcast"] += 1

    def stop_auto_update():
        calls["auto_update"] += 1

    manager.stop = stop
    manager.stop_status_broadcast = stop_status_broadcast
    manager._stop_auto_update = stop_auto_update

    manager.close()
    manager.close()

    assert calls == {"stop": 1, "broadcast": 1, "auto_update": 1}
    assert manager._closed is True
    assert manager._executor is None


def test_del_delegates_to_close_once():
    manager = _build_manager()
    calls = {"close": 0}

    def close():
        calls["close"] += 1

    manager.close = close

    manager.__del__()

    assert calls["close"] == 1
