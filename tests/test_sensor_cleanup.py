#!/usr/bin/env python3
from __future__ import annotations
"""Regression tests for sensor cleanup timeout behavior."""
from typing import Any
import pytest

import sys
from pathlib import Path
from types import SimpleNamespace
import subprocess
import signal

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sensor.core import SensorManagerV2
from sensor.runtime import SensorRuntime


def _build_manager() -> Any:
    manager = SensorManagerV2(simulation=True) if False else object.__new__(SensorManagerV2)
    manager.LIMITED_CLEANUP_PATTERNS = ["roslaunch demo_pkg demo.launch", "rosbag play"]
    manager._runtime = SensorRuntime(manager)
    return manager


def test_limited_cleanup_uses_timeout(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    calls = []
    communicate_calls = []

    class FakeProcess:
        pid = 1234

        def communicate(self, timeout: float=None) -> Any:
            communicate_calls.append(timeout)
            return (b"", b"")

    def fake_popen(*args: Any, **kwargs: Any) -> Any:
        calls.append((args, kwargs))
        return FakeProcess()

    monkeypatch.setattr("sensor.runtime.subprocess.Popen", fake_popen)

    result = manager._limited_cleanup()

    assert len(calls) == 1
    args, kwargs = calls[0]
    assert args[0][0:2] == ["bash", "-c"]
    assert kwargs["stdout"] == subprocess.PIPE
    assert kwargs["stderr"] == subprocess.PIPE
    assert "preexec_fn" in kwargs
    assert communicate_calls == [10]
    assert result == {"ok": True, "timed_out": False, "forced_kill": False}


def test_limited_cleanup_swallows_timeout(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    signals = []
    communicate_calls = []

    class FakeProcess:
        pid = 5678

        def communicate(self, timeout: float=None) -> Any:
            communicate_calls.append(timeout)
            if len(communicate_calls) == 1:
                raise subprocess.TimeoutExpired(cmd="cleanup", timeout=timeout)
            return (b"", b"")

    def fake_popen(*args: Any, **kwargs: Any) -> Any:
        return FakeProcess()

    monkeypatch.setattr("sensor.runtime.subprocess.Popen", fake_popen)
    monkeypatch.setattr("sensor.runtime.os.getpgid", lambda pid: pid, raising=False)
    monkeypatch.setattr("sensor.runtime.os.killpg", lambda pgid, sig: signals.append((pgid, sig)), raising=False)

    result = manager._limited_cleanup()

    assert communicate_calls == [10, 2]
    assert signals == [(5678, signal.SIGTERM)]
    assert result == {"ok": False, "timed_out": True, "forced_kill": False}


def test_limited_cleanup_force_kills_after_term_timeout(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    signals = []
    communicate_calls = []

    class FakeProcess:
        pid = 9876

        def communicate(self, timeout: float=None) -> Any:
            communicate_calls.append(timeout)
            if len(communicate_calls) <= 2:
                raise subprocess.TimeoutExpired(cmd="cleanup", timeout=timeout)
            return (b"", b"")

    def fake_popen(*args: Any, **kwargs: Any) -> Any:
        return FakeProcess()

    monkeypatch.setattr("sensor.runtime.subprocess.Popen", fake_popen)
    monkeypatch.setattr("sensor.runtime.os.getpgid", lambda pid: pid, raising=False)
    monkeypatch.setattr("sensor.runtime.os.killpg", lambda pgid, sig: signals.append((pgid, sig)), raising=False)

    result = manager._limited_cleanup()

    assert communicate_calls == [10, 2, 1]
    assert signals == [
        (9876, signal.SIGTERM),
        (9876, getattr(signal, "SIGKILL", signal.SIGTERM)),
    ]
    assert result == {"ok": False, "timed_out": True, "forced_kill": True}


def test_limited_cleanup_skips_when_no_patterns(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    manager.LIMITED_CLEANUP_PATTERNS = []
    called = {"popen": False}

    def fake_popen(*args: Any, **kwargs: Any) -> Any:
        called["popen"] = True
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr("sensor.runtime.subprocess.Popen", fake_popen)

    result = manager._limited_cleanup()

    assert called["popen"] is False
    assert result == {"ok": True, "timed_out": False, "forced_kill": False}