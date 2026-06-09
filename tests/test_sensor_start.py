#!/usr/bin/env python3
from __future__ import annotations
"""Regression tests for sensor real-mode startup validation."""
from typing import Any
import pytest

import sys
import threading
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sensor.core import SensorManagerV2
from sensor import core as sensor_core


class FakeProcess:
    def __init__(self, pid: int, alive: bool=True) -> None:
        self.pid = pid
        self.alive = alive

    def poll(self) -> Any:
        return None if self.alive else 1


class FakeBridge:
    def __init__(self, healthy: Any=True) -> None:
        self.healthy = healthy
        self.close_calls = 0

    def close(self) -> None:
        self.close_calls += 1

    def is_healthy(self) -> Any:
        return self.healthy


def _build_manager() -> Any:
    manager = object.__new__(SensorManagerV2)
    manager._lock = threading.RLock()
    manager.ros_path = "/opt/ros/melodic/setup.bash"
    manager.profile = "real"
    manager._nodes = {}
    manager._roscore = None
    manager._record_bridge = None
    manager._replay_proc = None
    manager._cmd_locks = {
        "start": threading.Lock(),
        "stop": threading.Lock(),
        "record": threading.Lock(),
        "stop_record": threading.Lock(),
        "replay": threading.Lock(),
        "stop_replay": threading.Lock(),
        "kill_all": threading.Lock(),
    }
    manager._closing = False
    manager._closed = False
    manager._mode = "real"
    manager._updater = SimpleNamespace(
        stop_auto_update=lambda: None,
        clear_ros_graph=lambda: None,
        _release_ros_info_update_lock=lambda _future=None: None,
        start_auto_update=lambda: None,
        register_callback=lambda _callback: None,
        unregister_callback=lambda _callback: None,
        get_ros_graph=lambda: {},
    )
    return manager


def _capture_sensor_logs(monkeypatch: pytest.MonkeyPatch) -> Any:
    entries = {"info": [], "warning": [], "error": []}
    monkeypatch.setattr(sensor_core, "_log_info", entries["info"].append)
    monkeypatch.setattr(sensor_core, "_log_warning", entries["warning"].append)
    monkeypatch.setattr(sensor_core, "_log_error", entries["error"].append)
    return entries


def test_real_start_returns_false_when_roscore_process_fails_to_launch(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    manager._runtime = SimpleNamespace(cmd=lambda _cmd: None, rosrun=lambda _pkg, _launch: None)
    manager._active_sensor_nodes = lambda: [("sensorgps", "pkg", "launch")]
    manager._start_auto_update = lambda: (_ for _ in ()).throw(AssertionError("should not start auto update"))
    monkeypatch.setattr(sensor_core.time, "sleep", lambda _seconds: None)

    assert manager._real_start() is False
    assert manager._roscore is None


def test_real_start_returns_false_when_roscore_exits_early(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    manager._runtime = SimpleNamespace(cmd=lambda _cmd: SimpleNamespace(pid=1001, poll=lambda: 1), rosrun=lambda _pkg, _launch: None)
    manager._active_sensor_nodes = lambda: [("sensorgps", "pkg", "launch")]
    manager._start_auto_update = lambda: (_ for _ in ()).throw(AssertionError("should not start auto update"))
    monkeypatch.setattr(sensor_core.time, "sleep", lambda _seconds: None)

    assert manager._real_start() is False
    assert manager._roscore is None


def test_real_start_continues_when_roscore_is_alive(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    manager._active_sensor_nodes = lambda: [("sensorgps", "pkg", "launch")]
    started = {"nodes": 0, "auto_update": 0}

    def rosrun(_pkg: Any, _launch: Any) -> Any:
        started["nodes"] += 1
        return SimpleNamespace(pid=2001)

    def start_auto_update() -> None:
        started["auto_update"] += 1

    manager._runtime = SimpleNamespace(
        cmd=lambda _cmd, **kwargs: SimpleNamespace(pid=1002, poll=lambda: None),
        rosrun=rosrun,
        process_log_path=lambda name: Path(name),
    )
    manager._start_auto_update = start_auto_update
    monkeypatch.setattr(sensor_core.time, "sleep", lambda _seconds: None)

    assert manager._real_start() is True
    assert started == {"nodes": 1, "auto_update": 1}
    assert manager._nodes["sensorgps"].pid == 2001


def test_real_start_returns_false_when_sensor_node_fails_to_launch(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    manager._active_sensor_nodes = lambda: [("sensorgps", "pkg", "launch")]
    cleanup = {"stopped": 0, "auto_update": 0}

    manager._runtime = SimpleNamespace(
        cmd=lambda _cmd, **kwargs: SimpleNamespace(pid=1002, poll=lambda: None),
        rosrun=lambda _pkg, _launch: None,
        process_log_path=lambda name: Path(name),
    )
    manager._real_stop = lambda: cleanup.__setitem__("stopped", cleanup["stopped"] + 1) or True
    manager._start_auto_update = lambda: cleanup.__setitem__("auto_update", cleanup["auto_update"] + 1)
    monkeypatch.setattr(sensor_core.time, "sleep", lambda _seconds: None)

    assert manager._real_start() is False
    assert cleanup == {"stopped": 1, "auto_update": 0}
    assert manager._nodes == {}


def test_real_start_returns_false_when_sensor_node_exits_early(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    manager._active_sensor_nodes = lambda: [("sensorgps", "pkg", "launch")]
    cleanup = {"stopped": 0, "auto_update": 0}

    manager._runtime = SimpleNamespace(
        cmd=lambda _cmd, **kwargs: SimpleNamespace(pid=1002, poll=lambda: None),
        rosrun=lambda _pkg, _launch: FakeProcess(2001, alive=False),
        process_log_path=lambda name: Path(name),
    )
    manager._real_stop = lambda: cleanup.__setitem__("stopped", cleanup["stopped"] + 1) or True
    manager._start_auto_update = lambda: cleanup.__setitem__("auto_update", cleanup["auto_update"] + 1)
    logs = _capture_sensor_logs(monkeypatch)
    monkeypatch.setattr(sensor_core.time, "sleep", lambda _seconds: None)

    assert manager._real_start() is False
    assert cleanup == {"stopped": 1, "auto_update": 0}
    assert manager._nodes == {}
    assert any("exited early" in message for message in logs["error"])


def test_real_start_rejects_invalid_ros_environment(monkeypatch: pytest.MonkeyPatch) -> None:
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


def test_real_start_is_idempotent_when_ros_processes_are_alive(monkeypatch: pytest.MonkeyPatch) -> None:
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


def test_real_start_restarts_only_stale_node_references(monkeypatch: pytest.MonkeyPatch) -> None:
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

    def rosrun(pkg: Any, launch: Any) -> Any:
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


def test_record_returns_false_when_recorder_process_fails() -> None:
    manager = _build_manager()
    manager._mode = "real"
    manager._cmd_locks = {"record": threading.Lock()}
    manager._closing = False
    manager._closed = False
    manager._runtime = SimpleNamespace(rosrun=lambda _pkg, _launch: None)

    assert manager.record() is False
    assert "kitti_recorder" not in manager._nodes


def test_replay_returns_false_when_subprocess_spawn_fails() -> None:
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


def test_record_logs_start_and_success(monkeypatch: pytest.MonkeyPatch) -> None:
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


def test_record_refuses_to_start_when_bridge_is_unavailable(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    manager._mode = "real"
    manager._cmd_locks = {"record": threading.Lock()}
    manager._closing = False
    manager._closed = False
    manager._runtime = SimpleNamespace(
        validate_ros_environment=lambda _packages: None,
        rosrun=lambda _pkg, _launch: (_ for _ in ()).throw(AssertionError("recorder must not start")),
    )
    monkeypatch.setattr(sensor_core, "resolve_bridge_config", lambda: SimpleNamespace(enabled=True))
    bridge_checks = []
    manager._start_record_bridge = lambda strict=False: bridge_checks.append(strict) or False
    logs = _capture_sensor_logs(monkeypatch)

    assert manager.record() is False
    assert bridge_checks == [True]
    assert logs["error"] == ["Refusing to start recording because ROS bridge is unavailable"]


def test_record_stops_recorder_when_bridge_drops_during_start(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    manager._mode = "real"
    manager._cmd_locks = {"record": threading.Lock()}
    manager._closing = False
    manager._closed = False
    killed = []
    shutdowns = []
    manager._record_bridge = FakeBridge(healthy=False)
    manager._runtime = SimpleNamespace(
        validate_ros_environment=lambda _packages: None,
        rosrun=lambda _pkg, _launch: FakeProcess(3003),
        kill=lambda proc, name: killed.append((proc.pid, name)),
        shutdown_expected_nodes=lambda nodes: shutdowns.append(list(nodes)),
    )
    manager._start_record_bridge = lambda strict=False: True
    monkeypatch.setattr(sensor_core, "resolve_bridge_config", lambda: SimpleNamespace(enabled=True))
    logs = _capture_sensor_logs(monkeypatch)

    assert manager.record() is False
    assert killed == [(3003, "kitti_recorder")]
    assert shutdowns == [SensorManagerV2.EXPECTED_ROLE_NODES["record"]]
    assert logs["error"] == ["Recording bridge became unavailable while starting recorder"]


def test_record_allows_start_when_bridge_disabled(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    manager._mode = "real"
    manager._cmd_locks = {"record": threading.Lock()}
    manager._closing = False
    manager._closed = False
    manager._runtime = SimpleNamespace(
        validate_ros_environment=lambda _packages: None,
        rosrun=lambda _pkg, _launch: FakeProcess(3004),
    )
    manager._start_record_bridge = lambda strict=False: (_ for _ in ()).throw(AssertionError("bridge should not be forced on"))
    monkeypatch.setattr(sensor_core, "resolve_bridge_config", lambda: SimpleNamespace(enabled=False))
    logs = _capture_sensor_logs(monkeypatch)

    assert manager.record() is True
    assert manager._nodes["kitti_recorder"].pid == 3004
    assert logs["error"] == []


def test_real_stop_stops_recorder_before_bridge(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    manager._mode = "real"
    manager._nodes = {
        "kitti_recorder": FakeProcess(3002),
        "sensorgps": FakeProcess(2001),
    }
    manager._roscore = FakeProcess(1001)
    manager._record_bridge = FakeBridge(healthy=True)
    events = []
    manager._updater = SimpleNamespace(
        stop_auto_update=lambda: events.append("stop_auto_update"),
        clear_ros_graph=lambda: events.append("clear_ros_graph"),
    )
    manager._runtime = SimpleNamespace(
        kill=lambda proc, name: events.append(f"kill:{name}:{proc.pid}"),
        shutdown_expected_nodes=lambda nodes: events.append(f"shutdown:{','.join(nodes)}"),
        limited_cleanup=lambda: events.append("limited_cleanup") or {"ok": True},
    )

    assert manager._real_stop() is True
    assert manager._nodes == {}
    assert manager._record_bridge is None
    assert events.index("kill:kitti_recorder:3002") < events.index("kill:sensorgps:2001")
    assert events.index("kill:kitti_recorder:3002") < events.index("shutdown:/gimbal_lift_bridge")


def test_start_record_bridge_restarts_unhealthy_session(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    manager = _build_manager()
    manager._mode = "real"
    old_bridge = FakeBridge(healthy=False)
    manager._record_bridge = old_bridge
    shutdowns = []
    manager._runtime = SimpleNamespace(
        workspace_setup_path=lambda: tmp_path / "devel" / "setup.bash",
        ros_setup_command=lambda: "true",
        shutdown_expected_nodes=lambda nodes: shutdowns.append(list(nodes)),
    )
    (tmp_path / "devel").mkdir()
    (tmp_path / "devel" / "setup.bash").write_text("source /opt/ros/melodic/setup.bash\n", encoding="utf-8")

    created = []

    class FakeBridgeSession:
        def __init__(self, **kwargs: Any) -> None:
            self.kwargs = kwargs
            self.started = 0
            created.append(self)

        def start(self) -> None:
            self.started += 1
            return True

        def close(self) -> None:
            pass

        def is_healthy(self) -> Any:
            return True

    monkeypatch.setattr(sensor_core, "resolve_bridge_config", lambda: SimpleNamespace(enabled=True))
    monkeypatch.setattr(sensor_core, "RecordingBridgeSession", FakeBridgeSession)

    assert manager._start_record_bridge(strict=True) is True
    assert old_bridge.close_calls == 1
    assert len(created) == 1
    assert created[0].started == 1
    assert manager._record_bridge is created[0]
    assert shutdowns == [SensorManagerV2.EXPECTED_ROLE_NODES["bridge"]]


def test_stop_record_logs_stop_and_cleanup(monkeypatch: pytest.MonkeyPatch) -> None:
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


def test_replay_logs_start_and_success(monkeypatch: pytest.MonkeyPatch) -> None:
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


def test_stop_replay_logs_stop_and_cleanup(monkeypatch: pytest.MonkeyPatch) -> None:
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