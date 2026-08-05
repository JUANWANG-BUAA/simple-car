#!/usr/bin/env python3
from __future__ import annotations
"""Regression tests for sensor cleanup timeout behavior."""
from typing import Any
import pytest

from types import SimpleNamespace
import subprocess
import signal

from sensor.core import SensorManagerV2
from sensor.runtime import SensorRuntime


def _build_manager() -> Any:
    manager = object.__new__(SensorManagerV2)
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

def test_limited_cleanup_uses_terminate_when_killpg_unavailable(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    actions: list[str] = []

    class _Proc:
        pid = 2222

        def terminate(self) -> None:
            actions.append("terminate")

        def kill(self) -> None:
            actions.append("kill")

        def communicate(self, timeout: float = None) -> Any:
            actions.append(f"communicate:{timeout}")
            if timeout == 10:
                raise subprocess.TimeoutExpired(cmd="x", timeout=timeout)
            return (b"", b"")

    proc = _Proc()
    monkeypatch.setattr("sensor.runtime.subprocess.Popen", lambda *args, **kwargs: proc)
    monkeypatch.setattr("sensor.runtime.os.getpgid", lambda pid: pid, raising=False)
    monkeypatch.delattr("sensor.runtime.os.killpg", raising=False)

    result = manager._limited_cleanup()

    assert actions == ["communicate:10", "terminate", "communicate:2"]
    assert result == {"ok": False, "timed_out": True, "forced_kill": False}


def test_limited_cleanup_force_kills_without_killpg(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    actions: list[str] = []

    class _Proc:
        pid = 3333

        def terminate(self) -> None:
            actions.append("terminate")

        def kill(self) -> None:
            actions.append("kill")

        def communicate(self, timeout: float = None) -> Any:
            actions.append(f"communicate:{timeout}")
            raise subprocess.TimeoutExpired(cmd="x", timeout=timeout)

    proc = _Proc()
    monkeypatch.setattr("sensor.runtime.subprocess.Popen", lambda *args, **kwargs: proc)
    monkeypatch.setattr("sensor.runtime.os.getpgid", lambda pid: pid, raising=False)
    monkeypatch.delattr("sensor.runtime.os.killpg", raising=False)

    result = manager._limited_cleanup()

    assert actions == ["communicate:10", "terminate", "communicate:2", "kill", "communicate:1"]
    assert result == {"ok": False, "timed_out": True, "forced_kill": True}


def test_limited_cleanup_force_kills_via_killpg(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    signals: list[Any] = []
    communicate_calls: list[Any] = []

    class _Proc:
        pid = 4444

        def communicate(self, timeout: float = None) -> Any:
            communicate_calls.append(timeout)
            raise subprocess.TimeoutExpired(cmd="x", timeout=timeout)

    proc = _Proc()
    monkeypatch.setattr("sensor.runtime.subprocess.Popen", lambda *args, **kwargs: proc)
    monkeypatch.setattr("sensor.runtime.os.getpgid", lambda pid: pid, raising=False)
    monkeypatch.setattr("sensor.runtime.os.killpg", lambda pgid, sig: signals.append((pgid, sig)), raising=False)

    result = manager._limited_cleanup()

    assert communicate_calls == [10, 2, 1]
    assert signals == [
        (4444, signal.SIGTERM),
        (4444, getattr(signal, "SIGKILL", signal.SIGTERM)),
    ]
    assert result == {"ok": False, "timed_out": True, "forced_kill": True}


def test_limited_cleanup_handles_killpg_oserror(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    actions: list[str] = []

    class _Proc:
        pid = 5555

        def terminate(self) -> None:
            actions.append("terminate")

        def kill(self) -> None:
            actions.append("kill")

        def communicate(self, timeout: float = None) -> Any:
            actions.append(f"communicate:{timeout}")
            if timeout in (10, 2):
                raise subprocess.TimeoutExpired(cmd="x", timeout=timeout)
            raise OSError("no such process")

    proc = _Proc()
    monkeypatch.setattr("sensor.runtime.subprocess.Popen", lambda *args, **kwargs: proc)
    monkeypatch.setattr("sensor.runtime.os.getpgid", lambda pid: pid, raising=False)
    monkeypatch.setattr(
        "sensor.runtime.os.killpg",
        lambda pgid, sig: (_ for _ in ()).throw(OSError("no such process")),
    )

    result = manager._limited_cleanup()

    assert actions == ["communicate:10"]
    assert result == {"ok": False, "timed_out": True, "forced_kill": True}
