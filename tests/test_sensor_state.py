#!/usr/bin/env python3
from __future__ import annotations
from typing import Any
"""Regression tests for sensor state snapshot assembly."""
import pytest

import threading
from types import SimpleNamespace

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

def test_sim_status_wrapper_uses_sim_snapshot(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _base_manager("simulation")
    manager._state = SensorStateView(manager)
    manager._sim_state = {"roscore": False, "recording": False, "replaying": False, "nodes": {}}
    manager._active_sensor_nodes = lambda: []
    monkeypatch.setattr("sensor.state.get_system_resources", lambda: SimpleNamespace(to_dict=lambda: {}))

    state = manager._sim_status()

    assert state.mode == "simulation"
    assert state.record_status == "idle"


def test_real_status_wrapper_uses_real_snapshot(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _base_manager("real")
    manager._state = SensorStateView(manager)
    manager._roscore = None
    manager._nodes = {}
    manager._replay_proc = None
    manager._active_sensor_nodes = lambda: []
    manager._file_browser = SimpleNamespace(get_bag_files=lambda: [])
    monkeypatch.setattr("sensor.state.get_system_resources", lambda: SimpleNamespace(to_dict=lambda: {}))

    state = manager._real_status()

    assert state.mode == "real"
    assert state.roscore.alive is False


def test_sim_status_reports_replaying(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _base_manager("simulation")
    manager._state = SensorStateView(manager)
    manager._sim_state = {"roscore": False, "recording": True, "replaying": True, "nodes": {}}
    manager._active_sensor_nodes = lambda: []
    manager._sim_get_process_info = lambda name, alive=False: SimpleNamespace(
        pid=None, pgid=None, name=name, alive=alive, start_time=None,
    )
    monkeypatch.setattr("sensor.state.get_system_resources", lambda: SimpleNamespace(to_dict=lambda: {}))

    state = manager._sim_status()

    assert state.record_status == "replaying"


def test_real_status_tolerates_getpgid_failure(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _base_manager("real")
    manager._state = SensorStateView(manager)
    manager._roscore = SimpleNamespace(pid=100, poll=lambda: None)
    manager._nodes = {}
    manager._replay_proc = None
    manager._active_sensor_nodes = lambda: []
    manager._file_browser = SimpleNamespace(get_bag_files=lambda: [])

    def broken_getpgid(pid: Any) -> Any:
        raise OSError("no such process")

    monkeypatch.setattr("sensor.state.os.getpgid", broken_getpgid)
    monkeypatch.setattr("sensor.state.get_system_resources", lambda: SimpleNamespace(to_dict=lambda: {}))

    state = manager._real_status()

    assert state.roscore.pgid is None


def test_models_to_dict_roundtrip() -> None:
    from sensor.enums import RecordStatus, SensorStatus
    from sensor.models import ProcessInfo, SensorManagerState, SensorNodeInfo, SystemResources

    proc = ProcessInfo(pid=1, pgid=1, name="n", alive=True, start_time=10.0)
    assert proc.to_dict() == {"pid": 1, "pgid": 1, "name": "n", "alive": True, "start_time": 10.0}

    node = SensorNodeInfo(name="n", package="p", launch="l", status=SensorStatus.RUNNING, process=proc)
    assert node.topics == []
    node_dict = node.to_dict()
    assert node_dict["status"] == "running"
    assert node_dict["process"]["pid"] == 1

    res = SystemResources(
        cpu_percent=12.34,
        memory_percent=50.0,
        memory_used_gb=1.234,
        memory_total_gb=2.345,
        disk_percent=60.0,
        disk_used_gb=3.456,
        disk_total_gb=4.567,
    )
    res_dict = res.to_dict()
    assert res_dict["cpu_percent"] == 12.3
    assert res_dict["memory_used_gb"] == 1.23

    state = SensorManagerState(
        mode="simulation",
        available=True,
        roscore=proc,
        nodes={"n": node},
        record_status=RecordStatus.IDLE.value,
        record_process=proc,
        replay_process=proc,
        bag_files=["a.bag"],
    )
    state_dict = state.to_dict()
    assert state_dict["error_message"] is None
    assert state_dict["ros_nodes"] == []
    assert state_dict["system_resources"] is None

    state_full = SensorManagerState(
        mode="real",
        available=True,
        roscore=proc,
        nodes={"n": node},
        record_status=RecordStatus.RECORDING.value,
        record_process=proc,
        replay_process=proc,
        bag_files=[],
        ros_nodes=[{"x": 1}],
        ros_topics=[{"y": 2}],
        system_resources=res,
    )
    state_full_dict = state_full.to_dict()
    assert state_full_dict["ros_nodes"] == [{"x": 1}]
    assert state_full_dict["ros_topics"] == [{"y": 2}]
    assert state_full_dict["system_resources"] == res_dict


# ---------------------------------------------------------------------------
# System resource monitoring (merged from test_sensor_system_monitor.py)
# ---------------------------------------------------------------------------

from sensor.system_monitor import (
    SystemResources,
    SystemResourcesDiskUsage,
    get_system_resources,
    _disk_usage_path,
    _get_disk_usage,
    _throttled_warning,
)
from sensor import system_monitor as system_monitor_module


def _reset_throttle() -> None:
    system_monitor_module._last_resource_error = 0.0


def test_get_system_resources_returns_defaults_when_psutil_missing(monkeypatch: pytest.MonkeyPatch) -> None:
    _reset_throttle()
    warnings: list[str] = []
    monkeypatch.setattr(system_monitor_module, "psutil", None)
    monkeypatch.setattr(system_monitor_module, "_log_warning", warnings.append)

    resources = get_system_resources()

    assert resources == SystemResources()
    assert warnings == ["Failed to get system resources (import): psutil is not available"]


def test_get_system_resources_success_path(monkeypatch: pytest.MonkeyPatch) -> None:
    _reset_throttle()
    fake_psutil = SimpleNamespace(
        cpu_percent=lambda interval=None: 12.5,
        virtual_memory=lambda: SimpleNamespace(used=4 * 1024**3, total=8 * 1024**3, percent=50.0),
    )
    monkeypatch.setattr(system_monitor_module, "psutil", fake_psutil)
    monkeypatch.setattr(
        system_monitor_module,
        "_get_disk_usage",
        lambda: SimpleNamespace(used=1 * 1024**3, total=2 * 1024**3, percent=50.0),
    )

    resources = get_system_resources()

    assert resources.cpu_percent == 12.5
    assert resources.memory_percent == 50.0
    assert resources.memory_used_gb == pytest.approx(4.0)
    assert resources.memory_total_gb == pytest.approx(8.0)
    assert resources.disk_used_gb == pytest.approx(1.0)
    assert resources.disk_total_gb == pytest.approx(2.0)
    assert resources.disk_percent == 50.0


def test_get_system_resources_handles_cpu_failure(monkeypatch: pytest.MonkeyPatch) -> None:
    _reset_throttle()
    warnings: list[str] = []
    fake_psutil = SimpleNamespace(
        cpu_percent=lambda interval=None: (_ for _ in ()).throw(RuntimeError("cpu boom"))
    )
    monkeypatch.setattr(system_monitor_module, "psutil", fake_psutil)
    monkeypatch.setattr(system_monitor_module, "_log_warning", warnings.append)

    assert get_system_resources() == SystemResources()
    assert any("cpu_percent" in w for w in warnings)


def test_get_system_resources_handles_memory_failure(monkeypatch: pytest.MonkeyPatch) -> None:
    _reset_throttle()
    warnings: list[str] = []
    fake_psutil = SimpleNamespace(
        cpu_percent=lambda interval=None: 1.0,
        virtual_memory=lambda: (_ for _ in ()).throw(RuntimeError("mem boom")),
    )
    monkeypatch.setattr(system_monitor_module, "psutil", fake_psutil)
    monkeypatch.setattr(system_monitor_module, "_log_warning", warnings.append)

    assert get_system_resources() == SystemResources()
    assert any("virtual_memory" in w for w in warnings)


def test_get_system_resources_handles_disk_failure(monkeypatch: pytest.MonkeyPatch) -> None:
    _reset_throttle()
    warnings: list[str] = []
    fake_psutil = SimpleNamespace(
        cpu_percent=lambda interval=None: 1.0,
        virtual_memory=lambda: SimpleNamespace(used=1, total=2, percent=3.0),
    )
    monkeypatch.setattr(system_monitor_module, "psutil", fake_psutil)
    monkeypatch.setattr(
        system_monitor_module,
        "_get_disk_usage",
        lambda: (_ for _ in ()).throw(RuntimeError("disk boom")),
    )
    monkeypatch.setattr(system_monitor_module, "_log_warning", warnings.append)

    assert get_system_resources() == SystemResources()
    assert any("disk_usage" in w for w in warnings)


def test_get_disk_usage_falls_back_to_shutil(monkeypatch: pytest.MonkeyPatch) -> None:
    fake_psutil = SimpleNamespace(
        disk_usage=lambda path: (_ for _ in ()).throw(OSError("broken psutil"))
    )
    monkeypatch.setattr(system_monitor_module, "psutil", fake_psutil)
    monkeypatch.setattr(
        system_monitor_module,
        "shutil",
        SimpleNamespace(disk_usage=lambda path: SimpleNamespace(used=5 * 1024**3, total=10 * 1024**3)),
    )
    monkeypatch.setattr(system_monitor_module, "_disk_usage_path", lambda: "/")

    usage = _get_disk_usage()

    assert isinstance(usage, SystemResourcesDiskUsage)
    assert usage.used == 5 * 1024**3
    assert usage.total == 10 * 1024**3
    assert usage.percent == pytest.approx(50.0)


def test_get_disk_usage_fallback_zero_total(monkeypatch: pytest.MonkeyPatch) -> None:
    fake_psutil = SimpleNamespace(
        disk_usage=lambda path: (_ for _ in ()).throw(OSError("broken psutil"))
    )
    monkeypatch.setattr(system_monitor_module, "psutil", fake_psutil)
    monkeypatch.setattr(
        system_monitor_module,
        "shutil",
        SimpleNamespace(disk_usage=lambda path: SimpleNamespace(used=0, total=0)),
    )
    monkeypatch.setattr(system_monitor_module, "_disk_usage_path", lambda: "/")

    assert _get_disk_usage().percent == 0.0


def test_disk_usage_path_is_root_on_posix(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(system_monitor_module.platform, "system", lambda: "Darwin")

    assert _disk_usage_path() == "/"


def test_disk_usage_path_windows_with_drive(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(system_monitor_module.platform, "system", lambda: "Windows")
    monkeypatch.setattr(system_monitor_module.os, "getcwd", lambda: "C:\\some\\dir")
    monkeypatch.setattr(system_monitor_module.os.path, "splitdrive", lambda p: ("C:", p[2:]))

    assert _disk_usage_path() == "C:\\"


def test_disk_usage_path_windows_without_drive(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(system_monitor_module.platform, "system", lambda: "Windows")
    monkeypatch.setattr(system_monitor_module.os, "getcwd", lambda: "/some/dir")
    monkeypatch.setattr(system_monitor_module.os.path, "splitdrive", lambda p: ("", p))
    monkeypatch.setattr(system_monitor_module.os.path, "abspath", lambda p: "/anchored" + p)

    assert _disk_usage_path() == "/anchored/"


def test_throttled_warning_logs_then_skips_within_interval(monkeypatch: pytest.MonkeyPatch) -> None:
    _reset_throttle()
    warnings: list[str] = []
    monkeypatch.setattr(system_monitor_module, "_log_warning", warnings.append)
    monkeypatch.setattr(system_monitor_module.time, "time", lambda: 100.0)

    _throttled_warning("cpu_percent", RuntimeError("50% cpu boom"))

    assert warnings == ["Failed to get system resources (cpu_percent): 50%% cpu boom"]

    _throttled_warning("cpu_percent", RuntimeError("again"))

    assert len(warnings) == 1
