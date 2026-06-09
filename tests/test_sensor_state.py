#!/usr/bin/env python3
from __future__ import annotations
from typing import Any
"""Regression tests for sensor state snapshot assembly."""
import pytest

import sys
import threading
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sensor.core import SensorManagerV2
from sensor.state import SensorStateView


class TrackingLock:
    def __init__(self) -> None:
        self.entered = False

    def __enter__(self) -> Any:
        self.entered = True
        return self

    def __exit__(self, exc_type: Any, exc: Exception, tb: Any) -> Any:
        self.entered = False
        return False


def _base_manager(mode: str) -> Any:
    manager = object.__new__(SensorManagerV2)
    manager._lock = threading.RLock()
    manager._mode = mode
    manager.is_closing_or_closed = lambda: False
    manager._updater = SimpleNamespace(
        get_ros_graph_snapshot=lambda: ([{"name": "/node"}], [{"name": "/topic"}])
    )
    return manager


def test_sim_status_uses_cached_ros_graph_and_sim_processes(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _base_manager("simulation")
    manager._state = SensorStateView(manager)
    manager._sim_state = {
        "roscore": True,
        "recording": True,
        "replaying": False,
        "nodes": {
            "sensorgps": {"alive": True, "pid": 11, "pgid": 11, "start_time": 123.0},
        },
    }
    manager._active_sensor_nodes = lambda: [("sensorgps", "pkg", "launch")]
    manager._sim_get_topics = lambda name: [f"/{name}/topic"]
    manager._sim_get_process_info = lambda name, alive=False: SimpleNamespace(
        pid=99 if alive else None,
        pgid=99 if alive else None,
        name=name,
        alive=alive,
        start_time=None,
    )
    monkeypatch.setattr("sensor.state.get_system_resources", lambda: SimpleNamespace(to_dict=lambda: {}))

    state = manager.status()

    assert state.mode == "simulation"
    assert state.ros_nodes == [{"name": "/node"}]
    assert state.ros_topics == [{"name": "/topic"}]
    assert state.nodes["sensorgps"].process.pid == 11
    assert state.nodes["sensorgps"].topics == ["/sensorgps/topic"]
    assert state.record_status == "recording"


def test_real_status_uses_cached_ros_graph_and_runtime_processes(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _base_manager("real")
    manager._state = SensorStateView(manager)
    manager._roscore = SimpleNamespace(pid=100, poll=lambda: None)
    manager._nodes = {
        "sensorgps": SimpleNamespace(pid=200, poll=lambda: None),
        "kitti_recorder": SimpleNamespace(pid=300, poll=lambda: None),
    }
    manager._replay_proc = SimpleNamespace(pid=400, poll=lambda: None)
    manager._active_sensor_nodes = lambda: [("sensorgps", "pkg", "launch")]
    manager._file_browser = SimpleNamespace(get_bag_files=lambda: ["a.bag"])
    monkeypatch.setattr("sensor.state.get_system_resources", lambda: SimpleNamespace(to_dict=lambda: {}))
    monkeypatch.setattr("sensor.state.os.getpgid", lambda pid: pid + 1, raising=False)

    state = manager.status()

    assert state.mode == "real"
    assert state.ros_nodes == [{"name": "/node"}]
    assert state.ros_topics == [{"name": "/topic"}]
    assert state.roscore.pid == 100
    assert state.roscore.pgid == 101
    assert state.nodes["sensorgps"].process.pid == 200
    assert state.record_process.pid == 300
    assert state.replay_process.pid == 400
    assert state.record_status == "replaying"
    assert state.bag_files == ["a.bag"]


def test_status_runs_expensive_queries_outside_lock(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _base_manager("real")
    manager._state = SensorStateView(manager)
    manager._lock = TrackingLock()
    manager._roscore = SimpleNamespace(pid=100, poll=lambda: None)
    manager._nodes = {}
    manager._replay_proc = None
    manager._active_sensor_nodes = lambda: []

    def get_bag_files() -> Any:
        assert manager._lock.entered is False
        return ["b.bag"]

    manager._file_browser = SimpleNamespace(get_bag_files=get_bag_files)
    monkeypatch.setattr("sensor.state.os.getpgid", lambda pid: pid + 1, raising=False)

    def fake_resources() -> Any:
        assert manager._lock.entered is False
        return SimpleNamespace(to_dict=lambda: {})

    monkeypatch.setattr("sensor.state.get_system_resources", fake_resources)

    state = manager.status()

    assert state.bag_files == ["b.bag"]


def test_status_returns_shutdown_snapshot_while_closing(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _base_manager("real")
    manager._state = SensorStateView(manager)
    manager.is_closing_or_closed = lambda: True
    manager._active_sensor_nodes = lambda: [("sensorgps", "pkg", "launch")]
    manager._file_browser = SimpleNamespace(get_bag_files=lambda: ["a.bag"])
    monkeypatch.setattr("sensor.state.get_system_resources", lambda: SimpleNamespace(to_dict=lambda: {}))

    state = manager.status()

    assert state.mode == "real"
    assert state.available is True
    assert state.roscore.alive is False
    assert state.nodes["sensorgps"].status.value == "stopped"
    assert state.nodes["sensorgps"].process.alive is False
    assert state.record_status == "idle"
    assert state.record_process.alive is False
    assert state.replay_process.alive is False
    assert state.ros_nodes == []
    assert state.ros_topics == []
    assert state.bag_files == ["a.bag"]