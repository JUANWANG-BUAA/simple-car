#!/usr/bin/env python3
from __future__ import annotations
"""Regression tests for sensor real-mode startup validation."""
from typing import Any
import pytest

import threading
from pathlib import Path
from types import SimpleNamespace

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
    # 显式关闭 ROS 记录桥，避免受 SIMPLECAR_RECORD_BRIDGE_ENABLED 环境变量影响
    monkeypatch.setattr(sensor_core, "resolve_bridge_config", lambda: SimpleNamespace(enabled=False))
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
    # 显式关闭 ROS 记录桥，避免受 SIMPLECAR_RECORD_BRIDGE_ENABLED 环境变量影响
    monkeypatch.setattr(sensor_core, "resolve_bridge_config", lambda: SimpleNamespace(enabled=False))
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
    # 显式关闭 ROS 记录桥，避免受 SIMPLECAR_RECORD_BRIDGE_ENABLED 环境变量影响
    monkeypatch.setattr(sensor_core, "resolve_bridge_config", lambda: SimpleNamespace(enabled=False))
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


def test_record_returns_false_when_recorder_process_fails(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    # 显式关闭 ROS 记录桥，避免受 SIMPLECAR_RECORD_BRIDGE_ENABLED 环境变量影响
    monkeypatch.setattr(sensor_core, "resolve_bridge_config", lambda: SimpleNamespace(enabled=False))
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
    manager._runtime = SimpleNamespace(
        cmd=lambda _cmd, **_kwargs: None,
        process_log_path=lambda name: Path(f"{name}.log"),
    )

    assert manager.replay(None, loop=False) is False
    assert manager._replay_proc is None


def test_record_logs_start_and_success(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    # 显式关闭 ROS 记录桥，避免受 SIMPLECAR_RECORD_BRIDGE_ENABLED 环境变量影响
    monkeypatch.setattr(sensor_core, "resolve_bridge_config", lambda: SimpleNamespace(enabled=False))
    manager._mode = "real"
    manager._cmd_locks = {"record": threading.Lock()}
    manager._closing = False
    manager._closed = False
    manager._runtime = SimpleNamespace(rosrun=lambda _pkg, _launch: FakeProcess(3001))
    logs = _capture_sensor_logs(monkeypatch)
    # 跳过 _wait_for_process_start 的 1s 真实等待
    monkeypatch.setattr(sensor_core.time, "sleep", lambda _seconds: None)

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
    # 跳过 _wait_for_process_start 的 1s 真实等待
    monkeypatch.setattr(sensor_core.time, "sleep", lambda _seconds: None)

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
    # 跳过 _wait_for_process_start 的 1s 真实等待
    monkeypatch.setattr(sensor_core.time, "sleep", lambda _seconds: None)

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
    manager._runtime = SimpleNamespace(
        cmd=lambda _cmd, **_kwargs: FakeProcess(4001),
        process_log_path=lambda name: Path(f"{name}.log"),
    )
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
    killed = []
    manager._runtime = SimpleNamespace(
        kill=lambda proc, name: killed.append((proc.pid, name)),
        shutdown_expected_nodes=lambda nodes: shutdowns.append(list(nodes)),
    )
    logs = _capture_sensor_logs(monkeypatch)

    assert manager.stop_replay() is True
    assert manager._replay_proc is None
    assert killed == [(4002, "rosbag_play")]
    assert shutdowns == [SensorManagerV2.EXPECTED_ROLE_NODES["replay"]]
    assert logs["info"] == [
        "Stopping rosbag replay...",
        "Replay stopped",
    ]
    assert logs["warning"] == []
    assert logs["error"] == []

# ---------------------------------------------------------------------------
# Real-mode record / replay branch coverage
# ---------------------------------------------------------------------------

def test_record_returns_false_when_recorder_already_running(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    manager._mode = "real"
    manager._cmd_locks = {"record": threading.Lock()}
    manager._closing = False
    manager._closed = False
    manager._nodes = {"kitti_recorder": FakeProcess(3001)}
    manager._runtime = SimpleNamespace(
        rosrun=lambda *a, **kw: (_ for _ in ()).throw(AssertionError("must not spawn"))
    )
    logs = _capture_sensor_logs(monkeypatch)

    assert manager.record() is False
    assert logs["warning"] == ["Recording already active; record request ignored"]


def test_record_returns_false_on_environment_validation_error(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    manager._mode = "real"
    manager._cmd_locks = {"record": threading.Lock()}
    manager._closing = False
    manager._closed = False
    manager._runtime = SimpleNamespace(validate_ros_environment=lambda _packages: "ROS missing")
    logs = _capture_sensor_logs(monkeypatch)
    monkeypatch.setattr(sensor_core, "resolve_bridge_config", lambda: SimpleNamespace(enabled=False))

    assert manager.record() is False
    assert logs["error"] == ["ROS missing"]


def test_record_returns_false_when_recorder_exits_early(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    manager._mode = "real"
    manager._cmd_locks = {"record": threading.Lock()}
    manager._closing = False
    manager._closed = False
    manager._runtime = SimpleNamespace(
        validate_ros_environment=lambda _packages: None,
        rosrun=lambda _pkg, _launch: FakeProcess(3002, alive=False),
        process_log_path=lambda name: Path(name),
    )
    monkeypatch.setattr(sensor_core, "resolve_bridge_config", lambda: SimpleNamespace(enabled=False))
    monkeypatch.setattr(sensor_core.time, "sleep", lambda _seconds: None)

    assert manager.record() is False
    assert "kitti_recorder" not in manager._nodes


def test_replay_returns_false_when_no_bag_files(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    manager._mode = "real"
    manager._cmd_locks = {"replay": threading.Lock()}
    manager._closing = False
    manager._closed = False
    manager._replay_proc = None
    manager._file_browser = SimpleNamespace(get_bag_files=lambda: [])
    manager._runtime = SimpleNamespace(
        cmd=lambda *a, **kw: (_ for _ in ()).throw(AssertionError("must not spawn"))
    )
    logs = _capture_sensor_logs(monkeypatch)

    assert manager.replay(None, loop=False) is False
    assert logs["warning"] == ["Replay requested but no bag files were found"]


def test_replay_returns_false_when_already_running() -> None:
    manager = _build_manager()
    manager._mode = "real"
    manager._cmd_locks = {"replay": threading.Lock()}
    manager._closing = False
    manager._closed = False
    manager._replay_proc = FakeProcess(4001)
    manager._runtime = SimpleNamespace(
        cmd=lambda *a, **kw: (_ for _ in ()).throw(AssertionError("must not spawn"))
    )

    assert manager.replay("demo.bag") is False


def test_stop_replay_when_idle_logs_warning(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    manager._mode = "real"
    manager._cmd_locks = {"stop_replay": threading.Lock()}
    manager._closing = False
    manager._closed = False
    manager._replay_proc = None
    manager._runtime = SimpleNamespace(
        kill=lambda *a, **kw: (_ for _ in ()).throw(AssertionError("must not kill")),
        shutdown_expected_nodes=lambda nodes: None,
    )
    logs = _capture_sensor_logs(monkeypatch)

    assert manager.stop_replay() is True
    assert logs["warning"] == ["Replay stop requested while rosbag replay is not running"]


def test_stop_record_when_idle_logs_warning(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    manager._mode = "real"
    manager._cmd_locks = {"stop_record": threading.Lock()}
    manager._closing = False
    manager._closed = False
    manager._nodes = {}
    manager._runtime = SimpleNamespace(
        kill=lambda *a, **kw: (_ for _ in ()).throw(AssertionError("must not kill")),
        shutdown_expected_nodes=lambda nodes: None,
    )
    logs = _capture_sensor_logs(monkeypatch)

    assert manager.stop_record() is True
    assert logs["warning"] == ["Recording stop requested while kitti_recorder is not running"]


def test_close_runtime_kills_replay_in_real_mode() -> None:
    manager = _build_manager()
    manager._mode = "real"
    manager._replay_proc = FakeProcess(4002)
    killed = []
    manager._runtime = SimpleNamespace(kill=lambda proc, name: killed.append((proc.pid, name)))
    manager._real_stop = lambda: None

    manager._close_runtime()

    assert killed == [(4002, "rosbag_play")]
    assert manager._replay_proc is None


# ---------------------------------------------------------------------------
# Record bridge helpers
# ---------------------------------------------------------------------------

def test_record_bridge_is_healthy_variants() -> None:
    manager = _build_manager()

    manager._record_bridge = None
    assert manager._record_bridge_is_healthy() is False

    manager._record_bridge = SimpleNamespace()  # no is_healthy attribute
    assert manager._record_bridge_is_healthy() is True


def test_record_bridge_is_healthy_handles_checker_failure(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    manager._record_bridge = SimpleNamespace(
        is_healthy=lambda: (_ for _ in ()).throw(RuntimeError("health boom"))
    )
    logs = _capture_sensor_logs(monkeypatch)

    assert manager._record_bridge_is_healthy() is False
    assert logs["warning"] == ["Failed to query recording bridge health: health boom"]


def test_start_record_bridge_disabled(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    monkeypatch.setattr(sensor_core, "resolve_bridge_config", lambda: SimpleNamespace(enabled=False))

    assert manager._start_record_bridge(strict=True) is True


def test_start_record_bridge_skipped_in_sim_mode(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    manager._mode = "simulation"
    monkeypatch.setattr(sensor_core, "resolve_bridge_config", lambda: SimpleNamespace(enabled=True))
    logs = _capture_sensor_logs(monkeypatch)

    assert manager._start_record_bridge(strict=True) is True
    assert logs["info"] == ["Skipping ROS bridge start outside real sensor mode"]


def test_start_record_bridge_missing_workspace_strict_and_lenient(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    manager = _build_manager()
    manager._mode = "real"
    manager._runtime = SimpleNamespace(workspace_setup_path=lambda: tmp_path / "missing" / "setup.bash")
    monkeypatch.setattr(sensor_core, "resolve_bridge_config", lambda: SimpleNamespace(enabled=True))
    logs = _capture_sensor_logs(monkeypatch)

    assert manager._start_record_bridge(strict=True) is False
    assert len(logs["error"]) == 1
    assert "workspace setup is missing" in logs["error"][0]

    assert manager._start_record_bridge(strict=False) is True
    assert len(logs["warning"]) == 1
    assert "workspace setup is missing" in logs["warning"][0]


def test_start_record_bridge_keeps_healthy_session(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    manager = _build_manager()
    manager._mode = "real"
    healthy = FakeBridge(healthy=True)
    manager._record_bridge = healthy
    manager._runtime = SimpleNamespace(workspace_setup_path=lambda: tmp_path / "devel" / "setup.bash")
    monkeypatch.setattr(sensor_core, "resolve_bridge_config", lambda: SimpleNamespace(enabled=True))
    (tmp_path / "devel").mkdir()
    (tmp_path / "devel" / "setup.bash").write_text("x", encoding="utf-8")

    assert manager._start_record_bridge(strict=True) is True
    assert manager._record_bridge is healthy
    assert healthy.close_calls == 0


def test_start_record_bridge_fails_when_session_start_fails(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    manager = _build_manager()
    manager._mode = "real"
    manager._runtime = SimpleNamespace(
        workspace_setup_path=lambda: tmp_path / "devel" / "setup.bash",
        ros_setup_command=lambda: "true",
    )
    (tmp_path / "devel").mkdir()
    (tmp_path / "devel" / "setup.bash").write_text("x", encoding="utf-8")
    monkeypatch.setattr(sensor_core, "resolve_bridge_config", lambda: SimpleNamespace(enabled=True))

    class _FailingSession:
        def __init__(self, **kwargs: Any) -> None:
            pass

        def start(self) -> bool:
            return False

    monkeypatch.setattr(sensor_core, "RecordingBridgeSession", _FailingSession)

    assert manager._start_record_bridge(strict=True) is False
    assert manager._record_bridge is None


def test_stop_record_bridge_handles_close_exception(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    manager._mode = "real"

    class _BrokenBridge:
        def close(self) -> None:
            raise RuntimeError("close boom")

    manager._record_bridge = _BrokenBridge()
    shutdowns: list[Any] = []
    manager._runtime = SimpleNamespace(shutdown_expected_nodes=lambda nodes: shutdowns.append(list(nodes)))
    logs = _capture_sensor_logs(monkeypatch)

    manager._stop_record_bridge()

    assert manager._record_bridge is None
    assert any("Failed to close recording bridge" in m for m in logs["warning"])
    assert shutdowns == [SensorManagerV2.EXPECTED_ROLE_NODES["bridge"]]


def test_stop_record_bridge_handles_shutdown_exception(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    manager._mode = "real"
    manager._record_bridge = None
    manager._runtime = SimpleNamespace(
        shutdown_expected_nodes=lambda nodes: (_ for _ in ()).throw(RuntimeError("shutdown boom"))
    )
    logs = _capture_sensor_logs(monkeypatch)

    manager._stop_record_bridge()

    assert any("Failed to request shutdown for residual bridge nodes" in m for m in logs["warning"])


# ---------------------------------------------------------------------------
# Delegate wrappers and close() error paths
# ---------------------------------------------------------------------------

def test_delegate_wrappers_forward_to_updater_and_runtime() -> None:
    manager = _build_manager()
    calls: list[Any] = []
    manager._updater = SimpleNamespace(
        _status_loop=lambda interval: calls.append(("status_loop", interval)),
        start_auto_update=lambda: calls.append(("start_auto_update",)),
        stop_auto_update=lambda: calls.append(("stop_auto_update",)),
        _release_ros_info_update_lock=lambda future=None: calls.append(("release_lock", future)),
        _auto_update_loop=lambda: calls.append(("auto_update_loop",)),
        _async_update_ros_info=lambda: calls.append(("async_update",)),
        _sim_update_ros_info=lambda: calls.append(("sim_update",)),
        register_callback=lambda cb: calls.append(("register", cb)),
        unregister_callback=lambda cb: calls.append(("unregister", cb)),
        start_status_broadcast=lambda interval=1.0: calls.append(("start_broadcast", interval)),
        stop_status_broadcast=lambda: calls.append(("stop_broadcast",)),
        get_ros_graph=lambda: "graph",
    )
    manager._runtime = SimpleNamespace(
        cmd=lambda cmd, pipe=False: calls.append(("cmd", cmd, pipe)),
        kill=lambda proc, name="": calls.append(("kill", proc, name)),
        shutdown_expected_nodes=lambda nodes: calls.append(("shutdown", nodes)),
        limited_cleanup=lambda: calls.append(("limited_cleanup",)) or {"ok": True},
        rosrun=lambda pkg, launch: calls.append(("rosrun", pkg, launch)),
    )

    callback = lambda data: None
    manager._status_loop(1.0)
    manager._start_auto_update()
    manager._stop_auto_update()
    manager._release_ros_info_update_lock("future")
    manager._auto_update_loop()
    manager._async_update_ros_info()
    manager._sim_update_ros_info()
    manager.register_callback(callback)
    manager.unregister_callback(callback)
    manager.start_status_broadcast(2.0)
    manager.stop_status_broadcast()
    assert manager.get_ros_graph() == "graph"
    manager._cmd(["ls"])
    manager._kill("proc", "name")
    manager._shutdown_expected_nodes(["/x"])
    assert manager._limited_cleanup() == {"ok": True}
    manager._rosrun("pkg", "launch")

    assert ("status_loop", 1.0) in calls
    assert ("start_auto_update",) in calls
    assert ("release_lock", "future") in calls
    assert ("register", callback) in calls
    assert ("start_broadcast", 2.0) in calls
    assert ("cmd", ["ls"], False) in calls
    assert ("kill", "proc", "name") in calls
    assert ("shutdown", ["/x"]) in calls
    assert ("rosrun", "pkg", "launch") in calls


def test_close_reports_updater_failure(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    manager._close_lock = threading.Lock()
    manager._closed = False
    manager._closing = False
    manager._cmd_locks = None
    manager._updater = SimpleNamespace(close=lambda: (_ for _ in ()).throw(RuntimeError("updater boom")))
    logs = _capture_sensor_logs(monkeypatch)

    manager.close()

    assert manager._closed is True
    assert any("Close updater during close failed" in m for m in logs["warning"])


def test_close_reports_stop_failure(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    manager._close_lock = threading.Lock()
    manager._closed = False
    manager._closing = False
    manager._cmd_locks = {"dummy": threading.Lock()}
    manager._updater = SimpleNamespace(close=lambda: None)
    manager._close_runtime = lambda: (_ for _ in ()).throw(RuntimeError("stop boom"))
    logs = _capture_sensor_logs(monkeypatch)

    manager.close()

    assert manager._closed is True
    assert any("Sensor manager stop during close failed" in m for m in logs["warning"])


def test_del_returns_silently_during_finalization(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    manager.close = lambda: (_ for _ in ()).throw(RuntimeError("close boom"))
    warnings: list[str] = []
    monkeypatch.setattr(sensor_core.sys, "is_finalizing", lambda: True)
    monkeypatch.setattr(sensor_core, "_log_warning", warnings.append)

    SensorManagerV2.__del__(manager)

    assert warnings == []


def test_del_swallows_logger_failure(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    manager.close = lambda: (_ for _ in ()).throw(RuntimeError("close boom"))
    monkeypatch.setattr(sensor_core.sys, "is_finalizing", lambda: False)
    monkeypatch.setattr(sensor_core, "_log_warning", lambda msg: (_ for _ in ()).throw(RuntimeError("logger boom")))

    SensorManagerV2.__del__(manager)  # must not raise


# ---------------------------------------------------------------------------
# Real-start inner branches that existing tests reach via the exception path
# ---------------------------------------------------------------------------

def test_log_process_tail_returns_when_log_is_empty(tmp_path: Path) -> None:
    manager = _build_manager()
    manager._runtime = SimpleNamespace(process_log_path=lambda name: tmp_path / f"{name}.log")
    (tmp_path / "sensorgps.log").write_text("", encoding="utf-8")

    manager._log_process_tail("sensorgps")  # must not crash


def test_start_public_api_delegates_to_real_start() -> None:
    manager = _build_manager()
    manager._mode = "real"
    manager._cmd_locks = {"start": threading.Lock()}
    manager._closing = False
    manager._closed = False
    started = {"count": 0}
    manager._real_start = lambda: started.__setitem__("count", started["count"] + 1) or True

    assert manager.start() is True
    assert started["count"] == 1


def test_stop_public_api_delegates_to_real_stop() -> None:
    manager = _build_manager()
    manager._mode = "real"
    manager._cmd_locks = {"stop": threading.Lock()}
    manager._closing = False
    manager._closed = False
    stopped = {"count": 0}
    manager._real_stop = lambda: stopped.__setitem__("count", stopped["count"] + 1) or True
    manager._sim_stop = lambda: (_ for _ in ()).throw(AssertionError("sim path must not run"))

    assert manager.stop() is True
    assert stopped["count"] == 1


def test_real_start_drops_stale_roscore_reference(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    manager._roscore = FakeProcess(9999, alive=False)
    manager._active_sensor_nodes = lambda: [("sensorgps", "pkg", "launch")]
    manager._runtime = SimpleNamespace(
        cmd=lambda _cmd, **kwargs: SimpleNamespace(pid=1002, poll=lambda: None),
        process_log_path=lambda name: Path(name),
        rosrun=lambda _pkg, _launch: SimpleNamespace(pid=2001),
    )
    manager._start_auto_update = lambda: None
    monkeypatch.setattr(sensor_core.time, "sleep", lambda _seconds: None)

    assert manager._real_start() is True
    assert manager._roscore.pid == 1002
    assert manager._nodes["sensorgps"].pid == 2001


def test_real_start_reports_roscore_launch_failure(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    manager._active_sensor_nodes = lambda: [("sensorgps", "pkg", "launch")]
    manager._runtime = SimpleNamespace(
        cmd=lambda _cmd, **kwargs: None,
        process_log_path=lambda name: Path(name),
        rosrun=lambda _pkg, _launch: None,
    )
    logs = _capture_sensor_logs(monkeypatch)
    monkeypatch.setattr(sensor_core.time, "sleep", lambda _seconds: None)

    assert manager._real_start() is False
    assert logs["error"] == ["Failed to launch roscore process"]


def test_real_start_reports_roscore_early_exit_with_tail(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    manager._active_sensor_nodes = lambda: [("sensorgps", "pkg", "launch")]
    manager._runtime = SimpleNamespace(
        cmd=lambda _cmd, **kwargs: SimpleNamespace(pid=1001, poll=lambda: 1),
        process_log_path=lambda name: Path(name),
        rosrun=lambda _pkg, _launch: None,
    )
    manager._start_auto_update = lambda: None
    logs = _capture_sensor_logs(monkeypatch)
    monkeypatch.setattr(sensor_core.time, "sleep", lambda _seconds: None)

    assert manager._real_start() is False
    assert any("roscore exited early with code 1" in m for m in logs["error"])
    assert manager._roscore is None


def test_real_start_rolls_back_when_bridge_fails(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    manager._active_sensor_nodes = lambda: [("sensorgps", "pkg", "launch")]
    manager._runtime = SimpleNamespace(
        cmd=lambda _cmd, **kwargs: SimpleNamespace(pid=1002, poll=lambda: None),
        process_log_path=lambda name: Path(name),
        rosrun=lambda _pkg, _launch: SimpleNamespace(pid=2001),
    )
    cleanup = {"stopped": 0}
    manager._real_stop = lambda: cleanup.__setitem__("stopped", cleanup["stopped"] + 1) or True
    manager._start_record_bridge = lambda strict=False: False
    monkeypatch.setattr(sensor_core.time, "sleep", lambda _seconds: None)

    assert manager._real_start() is False
    assert cleanup["stopped"] == 1


def test_real_start_logs_cleanup_failure_on_exception(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    manager._active_sensor_nodes = lambda: (_ for _ in ()).throw(RuntimeError("boom"))
    manager._real_stop = lambda: (_ for _ in ()).throw(RuntimeError("stop boom"))
    logs = _capture_sensor_logs(monkeypatch)

    assert manager._real_start() is False
    assert any("Failed to start sensors: boom" in m for m in logs["error"])
    assert any("Cleanup after failed sensor start raised: stop boom" in m for m in logs["warning"])
