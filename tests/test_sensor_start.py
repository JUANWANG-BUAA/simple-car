#!/usr/bin/env python3
"""Regression tests for sensor real-mode startup validation."""

import sys
import threading
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sensor.core import SensorManagerV2
from sensor import core as sensor_core


def _build_manager():
    manager = object.__new__(SensorManagerV2)
    manager._lock = threading.RLock()
    manager.ros_path = "/opt/ros/melodic/setup.bash"
    manager.profile = "real"
    manager._nodes = {}
    manager._roscore = None
    return manager


def test_real_start_returns_false_when_roscore_process_fails_to_launch(monkeypatch):
    manager = _build_manager()
    manager._cmd = lambda _cmd: None
    manager._active_sensor_nodes = lambda: [("sensorgps", "pkg", "launch")]
    manager._rosrun = lambda _pkg, _launch: (_ for _ in ()).throw(AssertionError("should not start nodes"))
    manager._start_auto_update = lambda: (_ for _ in ()).throw(AssertionError("should not start auto update"))
    monkeypatch.setattr(sensor_core.time, "sleep", lambda _seconds: None)

    assert manager._real_start() is False
    assert manager._roscore is None


def test_real_start_returns_false_when_roscore_exits_early(monkeypatch):
    manager = _build_manager()
    manager._cmd = lambda _cmd: SimpleNamespace(pid=1001, poll=lambda: 1)
    manager._active_sensor_nodes = lambda: [("sensorgps", "pkg", "launch")]
    manager._rosrun = lambda _pkg, _launch: (_ for _ in ()).throw(AssertionError("should not start nodes"))
    manager._start_auto_update = lambda: (_ for _ in ()).throw(AssertionError("should not start auto update"))
    monkeypatch.setattr(sensor_core.time, "sleep", lambda _seconds: None)

    assert manager._real_start() is False
    assert manager._roscore is None


def test_real_start_continues_when_roscore_is_alive(monkeypatch):
    manager = _build_manager()
    manager._cmd = lambda _cmd: SimpleNamespace(pid=1002, poll=lambda: None)
    manager._active_sensor_nodes = lambda: [("sensorgps", "pkg", "launch")]
    started = {"nodes": 0, "auto_update": 0}

    def rosrun(_pkg, _launch):
        started["nodes"] += 1
        return SimpleNamespace(pid=2001)

    def start_auto_update():
        started["auto_update"] += 1

    manager._rosrun = rosrun
    manager._start_auto_update = start_auto_update
    monkeypatch.setattr(sensor_core.time, "sleep", lambda _seconds: None)

    assert manager._real_start() is True
    assert started == {"nodes": 1, "auto_update": 1}
    assert manager._nodes["sensorgps"].pid == 2001
