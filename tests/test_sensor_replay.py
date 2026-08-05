#!/usr/bin/env python3
from __future__ import annotations
"""Regression tests for rosbag replay process handling."""
from typing import Any
import pytest

import threading
from pathlib import Path
from types import SimpleNamespace

from sensor.core import SensorManagerV2
from sensor import core as sensor_core


class FakeProcess:
    def __init__(self, pid: int, alive: bool = True) -> None:
        self.pid = pid
        self.alive = alive

    def poll(self) -> Any:
        return None if self.alive else 1


def _build_manager(mode: str = "real") -> Any:
    manager = object.__new__(SensorManagerV2)
    manager._lock = threading.RLock()
    manager._mode = mode
    manager.ros_path = "/opt/ros/melodic/setup.bash"
    manager._replay_proc = None
    manager._closing = False
    manager._closed = False
    manager._cmd_locks = {"replay": threading.Lock()}
    manager._sim_state = {"roscore": False, "nodes": {}, "recording": False, "replaying": False}
    return manager


def _capture_sensor_logs(monkeypatch: pytest.MonkeyPatch) -> Any:
    entries = {"info": [], "warning": [], "error": []}
    monkeypatch.setattr(sensor_core, "_log_info", entries["info"].append)
    monkeypatch.setattr(sensor_core, "_log_warning", entries["warning"].append)
    monkeypatch.setattr(sensor_core, "_log_error", entries["error"].append)
    return entries


def test_replay_routes_output_to_log_file_not_pipe(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    captured: dict[str, Any] = {}
    manager._runtime = SimpleNamespace(
        cmd=lambda _cmd, **kwargs: captured.update(kwargs) or FakeProcess(4001),
        process_log_path=lambda name: Path(f"{name}.log"),
    )

    assert manager.replay("demo.bag", loop=False) is True
    assert set(captured) == {"log_path"}
    assert captured["log_path"] == Path("rosbag_play.log")
    assert manager._replay_proc.pid == 4001


def test_replay_rejects_second_start_while_running(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    manager._replay_proc = FakeProcess(4001)
    manager._runtime = SimpleNamespace(
        cmd=lambda _cmd, **_kwargs: (_ for _ in ()).throw(AssertionError("cmd must not run")),
        process_log_path=lambda name: Path(f"{name}.log"),
    )
    logs = _capture_sensor_logs(monkeypatch)

    assert manager.replay("demo.bag", loop=False) is False
    assert manager._replay_proc.pid == 4001
    assert logs["warning"] == ["rosbag replay already running; replay request ignored"]


def test_replay_drops_stale_process_reference(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    manager._replay_proc = FakeProcess(4001, alive=False)
    manager._runtime = SimpleNamespace(
        cmd=lambda _cmd, **_kwargs: FakeProcess(4002),
        process_log_path=lambda name: Path(f"{name}.log"),
    )

    assert manager.replay("demo.bag", loop=False) is True
    assert manager._replay_proc.pid == 4002


def test_sim_replay_rejects_when_already_replaying(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager(mode="simulation")
    manager._sim_state["replaying"] = True
    logs = _capture_sensor_logs(monkeypatch)

    assert manager.replay(None, loop=False) is False
    assert logs["warning"] == ["[SIMULATION] Replay already active; replay request ignored"]


def test_sim_replay_starts_when_idle(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager(mode="simulation")
    _capture_sensor_logs(monkeypatch)

    assert manager.replay(None, loop=True) is True
    assert manager._sim_state["replaying"] is True
