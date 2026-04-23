#!/usr/bin/env python3
"""Regression tests for runtime loop resilience and non-blocking monitoring."""

import sys
import threading
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from chassis.controller import ChassisController
from damiao.controller import MotorController
from lift.config import CanId
from lift.controller import LiftController
from sensor.system_monitor import get_system_resources


def test_chassis_recv_loop_logs_error_and_continues():
    ctrl = object.__new__(ChassisController)
    warnings = []
    ctrl.log = SimpleNamespace(
        warning=warnings.append,
        can_rx=lambda *_args, **_kwargs: None,
    )
    ctrl._running = threading.Event()
    ctrl._running.set()
    ctrl._last_recv_error_log = 0.0
    ctrl._process_frame = lambda _msg: None
    ctrl._update_odometry_real = lambda _dt: None

    state = {"count": 0}

    def recv(_timeout):
        state["count"] += 1
        if state["count"] == 1:
            raise RuntimeError("boom")
        ctrl._running.clear()
        return None

    ctrl.bus = SimpleNamespace(recv=recv)

    ctrl._recv_loop()

    assert warnings == ["CAN receive loop error: boom"]
    assert state["count"] == 2


def test_damiao_recv_loop_logs_error_and_continues():
    ctrl = object.__new__(MotorController)
    warnings = []
    ctrl.log = SimpleNamespace(
        info=lambda *_args, **_kwargs: None,
        warning=warnings.append,
        can_rx=lambda *_args, **_kwargs: None,
    )
    ctrl._running = threading.Event()
    ctrl._running.set()
    ctrl._last_recv_error_log = 0.0
    ctrl.motors = {}
    ctrl._send_frame = lambda *_args, **_kwargs: True
    ctrl._process_frame = lambda _msg: None

    state = {"count": 0}

    def recv(_timeout):
        state["count"] += 1
        if state["count"] == 1:
            raise RuntimeError("boom")
        ctrl._running.clear()
        return None

    ctrl.bus = SimpleNamespace(recv=recv)

    ctrl._recv_loop()

    assert warnings == ["CAN receive loop error: boom"]
    assert state["count"] == 2


def test_lift_recv_loop_logs_error_and_continues():
    ctrl = object.__new__(LiftController)
    warnings = []
    ctrl.log = SimpleNamespace(
        warning=warnings.append,
        can_rx=lambda *_args, **_kwargs: None,
    )
    ctrl._running = threading.Event()
    ctrl._running.set()
    ctrl._last_recv_error_log = 0.0
    ctrl._process_frame = lambda _msg: None
    ctrl._send_frame = lambda *_args, **_kwargs: True

    state = {"count": 0}

    def recv(_timeout):
        state["count"] += 1
        if state["count"] == 1:
            raise RuntimeError("boom")
        ctrl._running.clear()
        return None

    ctrl.bus = SimpleNamespace(recv=recv)

    ctrl._recv_loop()

    assert warnings == ["CAN receive loop error: boom"]
    assert state["count"] == 2


def test_system_monitor_uses_non_blocking_cpu_percent(monkeypatch):
    calls = []

    class FakePsutil:
        @staticmethod
        def cpu_percent(interval=None):
            calls.append(interval)
            return 12.5

        @staticmethod
        def virtual_memory():
            return SimpleNamespace(used=8 * 1024**3, total=16 * 1024**3, percent=50.0)

        @staticmethod
        def disk_usage(_path):
            return SimpleNamespace(used=100 * 1024**3, total=200 * 1024**3, percent=50.0)

    monkeypatch.setattr("sensor.system_monitor.psutil", FakePsutil)

    resources = get_system_resources()

    assert calls == [None]
    assert resources.cpu_percent == 12.5
