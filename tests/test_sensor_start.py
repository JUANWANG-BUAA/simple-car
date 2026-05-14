#!/usr/bin/env python3
"""Regression tests for sensor real-mode startup validation."""

import sys
import threading
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sensor.core import SensorManagerV2
from sensor import core as sensor_core


class FakeProcess:
    def __init__(self, pid, alive=True):
        self.pid = pid
        self.alive = alive

    def poll(self):
        return None if self.alive else 1


def _build_manager():
    manager = object.__new__(SensorManagerV2)
    manager._lock = threading.RLock()
    manager.ros_path = "/opt/ros/melodic/setup.bash"
    manager.profile = "real"
    manager._nodes = {}
    manager._roscore = None
    return manager


def _capture_sensor_logs(monkeypatch):
    entries = {"info": [], "warning": [], "error": []}
    monkeypatch.setattr(sensor_core, "_log_info", entries["info"].append)
    monkeypatch.setattr(sensor_core, "_log_warning", entries["warning"].append)
    monkeypatch.setattr(sensor_core, "_log_error", entries["error"].append)
    return entries


def test_real_start_returns_false_when_roscore_process_fails_to_launch(monkeypatch):
    manager = _build_manager()
    manager._runtime = SimpleNamespace(cmd=lambda _cmd: None, rosrun=lambda _pkg, _launch: None)
    manager._active_sensor_nodes = lambda: [("sensorgps", "pkg", "launch")]
    manager._start_auto_update = lambda: (_ for _ in ()).throw(AssertionError("should not start auto update"))
    monkeypatch.setattr(sensor_core.time, "sleep", lambda _seconds: None)

    assert manager._real_start() is False
    assert manager._roscore is None


def test_real_start_returns_false_when_roscore_exits_early(monkeypatch):
    manager = _build_manager()
    manager._runtime = SimpleNamespace(cmd=lambda _cmd: SimpleNamespace(pid=1001, poll=lambda: 1), rosrun=lambda _pkg, _launch: None)
    manager._active_sensor_nodes = lambda: [("sensorgps", "pkg", "launch")]
    manager._start_auto_update = lambda: (_ for _ in ()).throw(AssertionError("should not start auto update"))
    monkeypatch.setattr(sensor_core.time, "sleep", lambda _seconds: None)

    assert manager._real_start() is False
    assert manager._roscore is None


def test_real_start_continues_when_roscore_is_alive(monkeypatch):
    manager = _build_manager()
    manager._active_sensor_nodes = lambda: [("sensorgps", "pkg", "launch")]
    started = {"nodes": 0, "auto_update": 0}

    def rosrun(_pkg, _launch):
        started["nodes"] += 1
        return SimpleNamespace(pid=2001)

    def start_auto_update():
        started["auto_update"] += 1

    manager._runtime = SimpleNamespace(
        cmd=lambda _cmd: SimpleNamespace(pid=1002, poll=lambda: None),
        rosrun=rosrun,
    )
    manager._start_auto_update = start_auto_update
    monkeypatch.setattr(sensor_core.time, "sleep", lambda _seconds: None)

    assert manager._real_start() is True
    assert started == {"nodes": 1, "auto_update": 1}
    assert manager._nodes["sensorgps"].pid == 2001


def test_real_start_returns_false_when_sensor_node_fails_to_launch(monkeypatch):
    manager = _build_manager()
    manager._active_sensor_nodes = lambda: [("sensorgps", "pkg", "launch")]
    cleanup = {"stopped": 0, "auto_update": 0}

    manager._runtime = SimpleNamespace(
        cmd=lambda _cmd: SimpleNamespace(pid=1002, poll=lambda: None),
        rosrun=lambda _pkg, _launch: None,
    )
    manager._real_stop = lambda: cleanup.__setitem__("stopped", cleanup["stopped"] + 1) or True
    manager._start_auto_update = lambda: cleanup.__setitem__("auto_update", cleanup["auto_update"] + 1)
    monkeypatch.setattr(sensor_core.time, "sleep", lambda _seconds: None)

    assert manager._real_start() is False
    assert cleanup == {"stopped": 1, "auto_update": 0}
    assert manager._nodes == {}


def test_real_start_returns_false_when_sensor_node_exits_early(monkeypatch):
    manager = _build_manager()
    manager._active_sensor_nodes = lambda: [("sensorgps", "pkg", "launch")]
    cleanup = {"stopped": 0, "auto_update": 0}

    manager._runtime = SimpleNamespace(
        cmd=lambda _cmd: SimpleNamespace(pid=1002, poll=lambda: None),
        rosrun=lambda _pkg, _launch: FakeProcess(2001, alive=False),
    )
    manager._real_stop = lambda: cleanup.__setitem__("stopped", cleanup["stopped"] + 1) or True
    manager._start_auto_update = lambda: cleanup.__setitem__("auto_update", cleanup["auto_update"] + 1)
    logs = _capture_sensor_logs(monkeypatch)
    monkeypatch.setattr(sensor_core.time, "sleep", lambda _seconds: None)

    assert manager._real_start() is False
    assert cleanup == {"stopped": 1, "auto_update": 0}
    assert manager._nodes == {}
    assert any("exited early" in message for message in logs["error"])


def test_real_start_rejects_invalid_ros_environment(monkeypatch):
    manager = _build_manager()
    manager._active_sensor_nodes = lambda: [("sensorgps", "pkg", "launch")]
    manager._runtime = SimpleNamespace(
        validate_ros_environment=lambda _packages: "bad ROS environment",
        cmd=lambda _cmd: (_ for _ in ()).throw(AssertionError("roscore must not start")),
        rosrun=lambda _pkg, _launch: (_ for _ in ()).throw(AssertionError("node must not start")),
    )
    manager._start_auto_update = lambda: (_ for _ in ()).throw(AssertionError("auto update must not start"))
    logs = _capture_sensor_logs(monkeypatch)

    assert manager._real_start() is False
    assert logs["error"] == ["bad ROS environment"]


def test_real_start_is_idempotent_when_ros_processes_are_alive(monkeypatch):
    manager = _build_manager()
    manager._roscore = FakeProcess(1002)
    manager._nodes = {"sensorgps": FakeProcess(2001)}
    manager._active_sensor_nodes = lambda: [("sensorgps", "pkg", "launch")]
    started = {"roscore": 0, "nodes": 0, "auto_update": 0}

    manager._runtime = SimpleNamespace(
        cmd=lambda _cmd: (_ for _ in ()).throw(AssertionError("roscore must not restart")),
        rosrun=lambda _pkg, _launch: (_ for _ in ()).throw(AssertionError("node must not restart")),
    )
    manager._start_auto_update = lambda: started.__setitem__("auto_update", started["auto_update"] + 1)
    monkeypatch.setattr(sensor_core.time, "sleep", lambda _seconds: None)

    assert manager._real_start() is True
    assert manager._roscore.pid == 1002
    assert manager._nodes["sensorgps"].pid == 2001
    assert started == {"roscore": 0, "nodes": 0, "auto_update": 1}


def test_real_start_restarts_only_stale_node_references(monkeypatch):
    manager = _build_manager()
    manager._roscore = FakeProcess(1002)
    manager._nodes = {
        "sensorgps": FakeProcess(2001),
        "camera_publisher": FakeProcess(2002, alive=False),
    }
    manager._active_sensor_nodes = lambda: [
        ("sensorgps", "gps_pkg", "gps.launch"),
        ("camera_publisher", "camera_pkg", "camera.launch"),
    ]
    started = {"nodes": []}

    def rosrun(pkg, launch):
        started["nodes"].append((pkg, launch))
        return FakeProcess(3001)

    manager._runtime = SimpleNamespace(
        cmd=lambda _cmd: (_ for _ in ()).throw(AssertionError("roscore must not restart")),
        rosrun=rosrun,
    )
    manager._start_auto_update = lambda: None
    monkeypatch.setattr(sensor_core.time, "sleep", lambda _seconds: None)

    assert manager._real_start() is True
    assert started["nodes"] == [("camera_pkg", "camera.launch")]
    assert manager._nodes["sensorgps"].pid == 2001
    assert manager._nodes["camera_publisher"].pid == 3001


def test_record_returns_false_when_recorder_process_fails():
    manager = _build_manager()
    manager._mode = "real"
    manager._cmd_locks = {"record": threading.Lock()}
    manager._closing = False
    manager._closed = False
    manager._runtime = SimpleNamespace(rosrun=lambda _pkg, _launch: None)

    assert manager.record() is False
    assert "kitti_recorder" not in manager._nodes


def test_replay_returns_false_when_subprocess_spawn_fails():
    manager = _build_manager()
    manager._mode = "real"
    manager._cmd_locks = {"replay": threading.Lock()}
    manager._closing = False
    manager._closed = False
    manager._replay_proc = None
    manager._file_browser = SimpleNamespace(get_bag_files=lambda: ["demo.bag"])
    manager._runtime = SimpleNamespace(cmd=lambda _cmd, pipe=False: None)

    assert manager.replay(None, loop=False) is False
    assert manager._replay_proc is None


def test_record_logs_start_and_success(monkeypatch):
    manager = _build_manager()
    manager._mode = "real"
    manager._cmd_locks = {"record": threading.Lock()}
    manager._closing = False
    manager._closed = False
    manager._runtime = SimpleNamespace(rosrun=lambda _pkg, _launch: FakeProcess(3001))
    logs = _capture_sensor_logs(monkeypatch)

    assert manager.record() is True
    assert manager._nodes["kitti_recorder"].pid == 3001
    assert logs["info"] == [
        "Starting kitti recorder...",
        "kitti_recorder started (PID: 3001)",
    ]
    assert logs["warning"] == []
    assert logs["error"] == []


def test_stop_record_logs_stop_and_cleanup(monkeypatch):
    manager = _build_manager()
    manager._mode = "real"
    manager._cmd_locks = {"stop_record": threading.Lock()}
    manager._closing = False
    manager._closed = False
    manager._nodes = {"kitti_recorder": FakeProcess(3002)}
    killed = []
    shutdowns = []
    manager._runtime = SimpleNamespace(
        kill=lambda proc, name: killed.append((proc.pid, name)),
        shutdown_expected_nodes=lambda nodes: shutdowns.append(list(nodes)),
    )
    logs = _capture_sensor_logs(monkeypatch)

    assert manager.stop_record() is True
    assert manager._nodes == {}
    assert killed == [(3002, "kitti_recorder")]
    assert shutdowns == [SensorManagerV2.EXPECTED_ROLE_NODES["record"]]
    assert logs["info"] == [
        "Stopping kitti recorder...",
        "Recording stopped",
    ]
    assert logs["warning"] == []
    assert logs["error"] == []


def test_replay_logs_start_and_success(monkeypatch):
    manager = _build_manager()
    manager._mode = "real"
    manager._cmd_locks = {"replay": threading.Lock()}
    manager._closing = False
    manager._closed = False
    manager._replay_proc = None
    manager._runtime = SimpleNamespace(cmd=lambda _cmd, pipe=False: FakeProcess(4001))
    logs = _capture_sensor_logs(monkeypatch)

    assert manager.replay("demo.bag", loop=True) is True
    assert manager._replay_proc.pid == 4001
    assert logs["info"] == [
        "Starting rosbag replay: file=demo.bag loop=True",
        "rosbag replay started (PID: 4001)",
    ]
    assert logs["warning"] == []
    assert logs["error"] == []


def test_stop_replay_logs_stop_and_cleanup(monkeypatch):
    manager = _build_manager()
    manager._mode = "real"
    manager._cmd_locks = {"stop_replay": threading.Lock()}
    manager._closing = False
    manager._closed = False
    manager._replay_proc = FakeProcess(4002)
    shutdowns = []
    killpg_calls = []
    manager._runtime = SimpleNamespace(
        shutdown_expected_nodes=lambda nodes: shutdowns.append(list(nodes)),
    )
    monkeypatch.setattr(sensor_core.os, "getpgid", lambda pid: pid, raising=False)
    monkeypatch.setattr(
        sensor_core.os,
        "killpg",
        lambda pgid, sig: killpg_calls.append((pgid, sig)),
        raising=False,
    )
    logs = _capture_sensor_logs(monkeypatch)

    assert manager.stop_replay() is True
    assert manager._replay_proc is None
    assert killpg_calls == [(4002, sensor_core.signal.SIGINT)]
    assert shutdowns == [SensorManagerV2.EXPECTED_ROLE_NODES["replay"]]
    assert logs["info"] == [
        "Stopping rosbag replay...",
        "Replay stopped",
    ]
    assert logs["warning"] == []
    assert logs["error"] == []
