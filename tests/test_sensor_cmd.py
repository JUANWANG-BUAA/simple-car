#!/usr/bin/env python3
"""Regression tests for sensor command spawning kwargs."""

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
    return manager


def test_cmd_uses_setsid_when_available(monkeypatch):
    manager = _build_manager()
    captured = {}

    def fake_popen(cmd, **kwargs):
        captured["cmd"] = cmd
        captured["kwargs"] = kwargs
        return SimpleNamespace(pid=1234)

    monkeypatch.setattr(sensor_core.subprocess, "Popen", fake_popen)
    monkeypatch.setattr(sensor_core.os, "setsid", object(), raising=False)

    proc = manager._cmd(["echo", "hello"], pipe=False)

    assert proc.pid == 1234
    assert captured["cmd"] == ["echo", "hello"]
    assert captured["kwargs"]["preexec_fn"] is sensor_core.os.setsid
    assert captured["kwargs"]["stdout"] is sensor_core.subprocess.DEVNULL
    assert captured["kwargs"]["stderr"] is sensor_core.subprocess.DEVNULL


def test_cmd_omits_setsid_when_unavailable(monkeypatch):
    manager = _build_manager()
    captured = {}

    def fake_popen(cmd, **kwargs):
        captured["cmd"] = cmd
        captured["kwargs"] = kwargs
        return SimpleNamespace(pid=5678)

    monkeypatch.setattr(sensor_core.subprocess, "Popen", fake_popen)
    monkeypatch.delattr(sensor_core.os, "setsid", raising=False)

    proc = manager._cmd(["echo", "hello"], pipe=True)

    assert proc.pid == 5678
    assert captured["cmd"] == ["echo", "hello"]
    assert "preexec_fn" not in captured["kwargs"]
    assert captured["kwargs"]["stdout"] is sensor_core.subprocess.PIPE
    assert captured["kwargs"]["stderr"] is sensor_core.subprocess.PIPE
