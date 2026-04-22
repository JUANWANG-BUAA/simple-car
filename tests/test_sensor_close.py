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
    manager._cmd_locks = {"stop": threading.Lock()}
    return manager


def test_close_is_idempotent():
    manager = _build_manager()
    calls = {"stop": 0, "updater": 0}

    def stop():
        calls["stop"] += 1
        return True

    manager.stop = stop
    manager._updater = type("FakeUpdater", (), {"close": lambda self: calls.__setitem__("updater", calls["updater"] + 1)})()

    manager.close()
    manager.close()

    assert calls == {"stop": 1, "updater": 1}
    assert manager._closed is True


def test_del_delegates_to_close_once():
    manager = _build_manager()
    calls = {"close": 0}

    def close():
        calls["close"] += 1

    manager.close = close

    manager.__del__()

    assert calls["close"] == 1


def test_close_skips_half_initialized_manager_without_warnings(monkeypatch):
    manager = object.__new__(SensorManagerV2)
    manager._closed = False

    warnings = []
    monkeypatch.setattr("sensor.core._log_warning", lambda message: warnings.append(message))

    manager.close()

    assert manager._closed is True
    assert warnings == []
