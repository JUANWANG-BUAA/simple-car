#!/usr/bin/env python3
"""Regression tests for remaining sensor merge-prep cleanups."""

import sys
import threading
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sensor.core import SensorManagerV2
from sensor.file_browser import RecordingFileBrowser
from sensor.ros_query import RosQueryManager


def _build_manager():
    manager = object.__new__(SensorManagerV2)
    manager._lock = threading.RLock()
    manager._cmd_locks = {
        "start": threading.Lock(),
        "stop": threading.Lock(),
        "record": threading.Lock(),
        "stop_record": threading.Lock(),
        "replay": threading.Lock(),
        "stop_replay": threading.Lock(),
        "kill_all": threading.Lock(),
    }
    manager._mode = "simulation"
    manager._available = True
    manager._sim_pid_counter = iter(range(1000, 2000))
    return manager


def test_start_returns_false_when_command_lock_busy():
    manager = _build_manager()
    manager._cmd_locks["start"].acquire()

    assert manager.start() is False

    manager._cmd_locks["start"].release()


def test_stop_returns_false_when_command_lock_busy():
    manager = _build_manager()
    manager._cmd_locks["stop"].acquire()

    assert manager.stop() is False

    manager._cmd_locks["stop"].release()


def test_detect_mode_uses_subprocess_on_linux(monkeypatch):
    manager = _build_manager()
    manager.ros_path = "/opt/ros/melodic/setup.bash"

    monkeypatch.setattr("sensor.core.platform.system", lambda: "Linux")
    monkeypatch.setattr("sensor.core.os.path.exists", lambda path: True)
    monkeypatch.setattr(
        "sensor.core.subprocess.run",
        lambda *args, **kwargs: SimpleNamespace(returncode=0),
    )

    assert manager._detect_mode() == "real"


def test_record_family_returns_false_when_command_lock_busy():
    manager = _build_manager()

    for name, method_name in [
        ("record", "record"),
        ("stop_record", "stop_record"),
        ("replay", "replay"),
        ("stop_replay", "stop_replay"),
        ("kill_all", "kill_all"),
    ]:
        manager._cmd_locks[name].acquire()
        try:
            method = getattr(manager, method_name)
            assert method() is False
        finally:
            manager._cmd_locks[name].release()


def test_sim_generate_pid_uses_monotonic_counter():
    manager = _build_manager()

    assert manager._sim_generate_pid() == 1000
    assert manager._sim_generate_pid() == 1001
    assert manager._sim_generate_pid() == 1002


def test_query_ros_topics_shell_limit_matches_xmlrpc(monkeypatch):
    manager = RosQueryManager("/opt/ros/melodic/setup.bash")
    manager._xmlrpc = SimpleNamespace(list_topics=lambda: [])

    topic_names = "\n".join(f"/topic_{i}" for i in range(60)) + "\n"
    outputs = [SimpleNamespace(returncode=0, stdout=topic_names)]
    for i in range(50):
        outputs.append(SimpleNamespace(returncode=0, stdout="std_msgs/String\n"))
        outputs.append(
            SimpleNamespace(
                returncode=0,
                stdout=(
                    "Type: std_msgs/String\n"
                    "Publishers:\n"
                    f" * /pub_{i}\n"
                    "Subscribers:\n"
                    f" * /sub_{i}\n"
                ),
            )
        )
    outputs = iter(outputs)

    monkeypatch.setattr("sensor.ros_query.subprocess.run", lambda *args, **kwargs: next(outputs))

    topics = manager.query_ros_topics()

    assert len(topics) == 50
    assert topics[0]["name"] == "/topic_0"
    assert topics[-1]["name"] == "/topic_49"


def test_file_browser_invalid_folder_uses_oldest_fallback():
    browser = RecordingFileBrowser(str(Path.cwd()))

    ts, created_str = browser._parse_folder_time("weird_name")

    assert ts == 0.0
    assert created_str == "weird_name"
