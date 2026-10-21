#!/usr/bin/env python3
from __future__ import annotations
"""Regression tests for remaining sensor merge-prep cleanups."""
from typing import Any
import pytest

import os
import subprocess
import threading
import time
from pathlib import Path
from types import SimpleNamespace

from sensor.core import SensorManagerV2
from sensor import core as sensor_core
from sensor.file_browser import RecordingFileBrowser
from sensor import file_browser as file_browser_module
from sensor.ros_query import RosQueryManager


def _build_manager() -> Any:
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


def test_start_returns_false_when_command_lock_busy() -> None:
    manager = _build_manager()
    manager._cmd_locks["start"].acquire()

    assert manager.start() is False

    manager._cmd_locks["start"].release()


def test_stop_returns_false_when_command_lock_busy() -> None:
    manager = _build_manager()
    manager._cmd_locks["stop"].acquire()

    assert manager.stop() is False

    manager._cmd_locks["stop"].release()


def test_detect_mode_uses_subprocess_on_linux(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SIMPLECAR_HARDWARE_MODE", "auto")
    manager = _build_manager()
    manager.ros_path = "/opt/ros/melodic/setup.bash"

    monkeypatch.setattr("sensor.core.platform.system", lambda: "Linux")
    monkeypatch.setattr("sensor.core.os.path.exists", lambda path: True)
    monkeypatch.setattr(
        "sensor.core.subprocess.run",
        lambda *args, **kwargs: SimpleNamespace(returncode=0),
    )

    assert manager._detect_mode() == "real"


def test_detect_mode_uses_simulation_on_macos(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    manager.ros_path = "/opt/ros/melodic/setup.bash"

    monkeypatch.setattr("sensor.core.platform.system", lambda: "Darwin")

    assert manager._detect_mode() == "simulation"


def test_record_family_returns_false_when_command_lock_busy() -> None:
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


def test_kill_all_requires_each_stop_step_to_succeed(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    calls = []

    manager.stop_record = lambda: calls.append("stop_record") or False
    manager.stop_replay = lambda: calls.append("stop_replay") or True
    manager.stop = lambda: calls.append("stop") or True

    assert manager.kill_all() is False
    assert calls == ["stop_record", "stop_replay", "stop"]


def test_sim_start_is_idempotent_when_sensors_are_already_running(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    manager._mode = "simulation"
    manager._sim_state = {
        "roscore": True,
        "nodes": {"sensorgps": {"alive": True, "pid": 1000, "pgid": 1000, "start_time": 1.0}},
        "recording": False,
        "replaying": False,
    }
    started = {"auto_update": 0}
    manager._start_auto_update = lambda: started.__setitem__("auto_update", started["auto_update"] + 1)

    assert manager._sim_start() is True
    assert manager._sim_state["nodes"]["sensorgps"]["pid"] == 1000
    assert started["auto_update"] == 1


def test_sim_generate_pid_uses_monotonic_counter() -> None:
    manager = _build_manager()

    assert manager._sim_generate_pid() == 1000
    assert manager._sim_generate_pid() == 1001
    assert manager._sim_generate_pid() == 1002


def test_query_ros_topics_shell_limit_matches_xmlrpc(monkeypatch: pytest.MonkeyPatch) -> None:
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


def test_file_browser_invalid_folder_uses_oldest_fallback() -> None:
    browser = RecordingFileBrowser(str(Path.cwd()))

    ts, created_str = browser._parse_folder_time("weird_name")

    assert ts == 0.0
    assert created_str == "weird_name"

# ---------------------------------------------------------------------------
# Constructor / environment detection / sim helpers
# ---------------------------------------------------------------------------

def _capture_sensor_logs(monkeypatch: pytest.MonkeyPatch) -> Any:
    entries = {"info": [], "warning": [], "error": []}
    monkeypatch.setattr(sensor_core, "_log_info", entries["info"].append)
    monkeypatch.setattr(sensor_core, "_log_warning", entries["warning"].append)
    monkeypatch.setattr(sensor_core, "_log_error", entries["error"].append)
    return entries


def _sim_manager(tmp_path: Path) -> Any:
    manager = SensorManagerV2(
        workspace=str(tmp_path / "ws" / "src"),
        bag_path=str(tmp_path / "bag"),
        ros_path=str(tmp_path / "ros" / "setup.bash"),
    )
    return manager


def test_constructor_simulation_mode_initializes_sim_state(tmp_path: Path) -> None:
    manager = _sim_manager(tmp_path)
    try:
        assert manager.mode == "simulation"
        assert manager.is_simulation() is True
        assert manager.available is True
        assert manager._sim_state["roscore"] is False
        assert len(manager._sim_state["nodes"]) == len(SensorManagerV2.SENSOR_NODES)
        assert (tmp_path / "bag").is_dir()
        assert manager._file_browser.bag_path == str(tmp_path / "bag")
    finally:
        manager.close()


def test_constructor_dummy_profile_uses_dummy_nodes(tmp_path: Path) -> None:
    manager = SensorManagerV2(
        workspace=str(tmp_path / "ws" / "src"),
        bag_path=str(tmp_path / "bag"),
        ros_path=str(tmp_path / "ros" / "setup.bash"),
        profile="dummy",
    )
    try:
        assert manager.profile == "dummy"
        assert len(manager._sim_state["nodes"]) == len(SensorManagerV2.DUMMY_SENSOR_NODES)
    finally:
        manager.close()


def test_constructor_tolerates_bag_dir_creation_failure(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    warnings: list[str] = []

    def broken_makedirs(*args: Any, **kwargs: Any) -> Any:
        raise OSError("permission denied")

    monkeypatch.setattr(sensor_core.os, "makedirs", broken_makedirs)
    monkeypatch.setattr(sensor_core, "_log_warning", warnings.append)

    manager = SensorManagerV2(
        workspace=str(tmp_path / "ws" / "src"),
        bag_path=str(tmp_path / "bag"),
        ros_path=str(tmp_path / "ros" / "setup.bash"),
    )
    try:
        assert any("Failed to create bag directory" in w for w in warnings)
    finally:
        manager.close()


def test_detect_mode_linux_without_ros_returns_simulation(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SIMPLECAR_HARDWARE_MODE", "auto")
    manager = _build_manager()
    manager.ros_path = "/opt/ros/melodic/setup.bash"

    monkeypatch.setattr("sensor.core.platform.system", lambda: "Linux")
    monkeypatch.setattr("sensor.core.os.path.exists", lambda path: False)

    assert manager._detect_mode() == "simulation"


def test_detect_mode_linux_roscore_missing_returns_simulation(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SIMPLECAR_HARDWARE_MODE", "auto")
    manager = _build_manager()
    manager.ros_path = "/opt/ros/melodic/setup.bash"

    monkeypatch.setattr("sensor.core.platform.system", lambda: "Linux")
    monkeypatch.setattr("sensor.core.os.path.exists", lambda path: True)
    monkeypatch.setattr(
        "sensor.core.subprocess.run",
        lambda *args, **kwargs: SimpleNamespace(returncode=1),
    )

    assert manager._detect_mode() == "simulation"


def test_detect_mode_linux_subprocess_exception_returns_simulation(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SIMPLECAR_HARDWARE_MODE", "auto")
    manager = _build_manager()
    manager.ros_path = "/opt/ros/melodic/setup.bash"

    def broken_run(*args: Any, **kwargs: Any) -> Any:
        raise subprocess.TimeoutExpired(cmd="which roscore", timeout=2)

    monkeypatch.setattr("sensor.core.platform.system", lambda: "Linux")
    monkeypatch.setattr("sensor.core.os.path.exists", lambda path: True)
    monkeypatch.setattr("sensor.core.subprocess.run", broken_run)

    assert manager._detect_mode() == "simulation"


def test_sim_get_process_info_alive_and_idle() -> None:
    manager = _build_manager()

    alive = manager._sim_get_process_info("sensorgps", alive=True)

    assert alive.alive is True
    assert alive.pid is not None
    assert alive.pgid == alive.pid

    idle = manager._sim_get_process_info("sensorgps", alive=False)

    assert idle.alive is False
    assert idle.pid is None
    assert idle.pgid is None


def test_sim_get_topics_known_and_unknown() -> None:
    manager = _build_manager()

    assert "/gps/fix" in manager._sim_get_topics("sensorgps")
    assert manager._sim_get_topics("zed2") == [
        "/zed2/left/image_rect_color",
        "/zed2/depth/depth_registered",
    ]
    assert manager._sim_get_topics("unknown_node") == []


def test_process_alive_and_exit_code_handle_poll_exceptions() -> None:
    manager = _build_manager()

    class _RaisingProc:
        def poll(self) -> Any:
            raise OSError("poll boom")

    assert manager._process_alive(_RaisingProc()) is False
    assert manager._process_exit_code(_RaisingProc()) is None
    assert manager._process_alive(None) is False
    assert manager._process_exit_code(None) is None


def test_try_acquire_cmd_lock_obeys_closing_state() -> None:
    manager = _build_manager()
    manager._cmd_locks = {"start": threading.Lock()}

    manager._closing = True
    assert manager._try_acquire_cmd_lock("start") is False

    manager._closing = False
    assert manager._try_acquire_cmd_lock("start") is True
    assert manager._cmd_locks["start"].locked() is True

    manager._release_cmd_lock("start")
    assert manager._cmd_locks["start"].locked() is False


def test_rosrun_process_handles_typeerror_fallback() -> None:
    manager = _build_manager()

    class _OldSignatureRuntime:
        def rosrun(self, pkg: str, launch: str, name: str | None = None) -> Any:
            if name is not None:
                raise TypeError("rosrun() got an unexpected keyword argument 'name'")
            return "legacy-ok"

    manager._runtime = _OldSignatureRuntime()

    assert manager._rosrun_process("pkg", "launch", "node") == "legacy-ok"

    class _BrokenRuntime:
        def rosrun(self, pkg: str, launch: str, name: str | None = None) -> Any:
            raise TypeError("other boom")

    manager._runtime = _BrokenRuntime()

    with pytest.raises(TypeError):
        manager._rosrun_process("pkg", "launch", "node")


def test_wait_for_process_start_handles_early_exit_and_success(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    manager._runtime = SimpleNamespace(process_log_path=lambda name: tmp_path / f"{name}.log")
    (tmp_path / "sensorgps.log").write_text("line1\nline2\n", encoding="utf-8")
    logs = _capture_sensor_logs(monkeypatch)
    monkeypatch.setattr(sensor_core.time, "sleep", lambda _seconds: None)

    assert manager._wait_for_process_start(SimpleNamespace(poll=lambda: 3), "sensorgps") is False
    assert any("exited early with code 3" in m for m in logs["error"])
    assert any("line2" in m for m in logs["info"])

    # missing log file -> no crash
    assert manager._wait_for_process_start(SimpleNamespace(poll=lambda: 1), "missing") is False

    # still-running process -> success
    assert manager._wait_for_process_start(SimpleNamespace(poll=lambda: None), "ok") is True


def test_log_process_tail_handles_read_errors(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    manager._runtime = SimpleNamespace(process_log_path=lambda name: tmp_path / f"{name}.log")
    log = tmp_path / "sensorgps.log"
    log.write_text("x", encoding="utf-8")

    def broken_read_text(_self: Any, **kwargs: Any) -> Any:
        raise OSError("read boom")

    monkeypatch.setattr(Path, "read_text", broken_read_text)

    manager._log_process_tail("sensorgps")  # must not raise


# ---------------------------------------------------------------------------
# Sim-mode command flows
# ---------------------------------------------------------------------------

def test_sim_start_and_stop_full_flow(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _sim_manager(tmp_path)
    started = {"auto": 0, "stop": 0, "clear": 0}
    monkeypatch.setattr(sensor_core.time, "sleep", lambda _seconds: None)
    monkeypatch.setattr(manager._updater, "start_auto_update", lambda: started.__setitem__("auto", started["auto"] + 1))
    monkeypatch.setattr(manager._updater, "stop_auto_update", lambda: started.__setitem__("stop", started["stop"] + 1))
    monkeypatch.setattr(manager._updater, "clear_ros_graph", lambda: started.__setitem__("clear", started["clear"] + 1))
    monkeypatch.setattr(manager, "_start_record_bridge", lambda strict=False: True)
    try:
        assert manager.start() is True
        assert manager._sim_state["roscore"] is True
        assert all(node["alive"] for node in manager._sim_state["nodes"].values())
        assert manager._sim_state["nodes"]["sensorgps"]["pid"] >= 1000

        assert manager.stop() is True
        assert manager._sim_state["roscore"] is False
        assert all(not node["alive"] for node in manager._sim_state["nodes"].values())
        assert started["auto"] == 1
        assert started["clear"] == 1
    finally:
        manager.close()


def test_sim_start_rolls_back_when_bridge_fails(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _sim_manager(tmp_path)
    monkeypatch.setattr(sensor_core.time, "sleep", lambda _seconds: None)
    monkeypatch.setattr(manager._updater, "stop_auto_update", lambda: None)
    monkeypatch.setattr(manager._updater, "clear_ros_graph", lambda: None)
    monkeypatch.setattr(manager, "_start_record_bridge", lambda strict=False: False)

    try:
        assert manager.start() is False
        assert manager._sim_state["roscore"] is False
        assert all(not node["alive"] for node in manager._sim_state["nodes"].values())
    finally:
        manager.close()


def test_sim_record_and_stop_record(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _sim_manager(tmp_path)
    monkeypatch.setattr(manager, "_start_record_bridge", lambda strict=False: True)
    try:
        assert manager.record() is True
        assert manager._sim_state["recording"] is True

        assert manager.record() is False  # already active

        assert manager.stop_record() is True
        assert manager._sim_state["recording"] is False
    finally:
        manager.close()


def test_sim_stop_record_when_idle(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _sim_manager(tmp_path)
    logs = _capture_sensor_logs(monkeypatch)
    try:
        assert manager.stop_record() is True
        assert any("Recording stop requested while recorder is idle" in m for m in logs["warning"])
    finally:
        manager.close()


def test_sim_replay_and_stop_replay(tmp_path: Path) -> None:
    manager = _sim_manager(tmp_path)
    try:
        assert manager.replay() is True
        assert manager._sim_state["replaying"] is True

        assert manager.replay() is False  # already replaying

        assert manager.stop_replay() is True
        assert manager._sim_state["replaying"] is False

        assert manager.stop_replay() is True  # idle -> warning path
    finally:
        manager.close()


def test_status_wrappers_delegate_to_state_view(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _sim_manager(tmp_path)
    monkeypatch.setattr("sensor.state.get_system_resources", lambda: SimpleNamespace(to_dict=lambda: {}))
    try:
        status = manager.status()
        assert status.mode == "simulation"

        sim = manager._sim_status()
        assert sim.record_status == "idle"

        real = manager._real_status()
        assert real.mode == "real"
    finally:
        manager.close()


def test_recording_folder_wrappers(tmp_path: Path) -> None:
    manager = _sim_manager(tmp_path)
    try:
        assert manager.get_recording_folders() == []
        assert manager.get_folder_contents("none") is None
    finally:
        manager.close()


# ---------------------------------------------------------------------------
# RecordingFileBrowser (merged from test_sensor_file_browser.py)
# ---------------------------------------------------------------------------

def _capture_warnings(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    warnings: list[str] = []
    monkeypatch.setattr(file_browser_module, "_log_warning", warnings.append)
    return warnings


def test_parse_folder_time_valid_format() -> None:
    browser = RecordingFileBrowser("/tmp/unused")

    ts, created_str = browser._parse_folder_time("2026-08-05_14-30")

    assert created_str == "2026-08-05 14:30"
    assert ts > 0


def test_get_recording_folders_returns_empty_when_bag_path_missing(tmp_path: Path) -> None:
    browser = RecordingFileBrowser(str(tmp_path / "missing"))

    assert browser.get_recording_folders() == []


def test_get_recording_folders_sorts_by_time_desc(tmp_path: Path) -> None:
    bag = tmp_path / "bag"
    (bag / "2026-08-05_10-00").mkdir(parents=True)
    (bag / "2026-08-05_09-00").mkdir()
    (bag / "not_a_folder.txt").write_text("x", encoding="utf-8")  # not a dir -> ignored
    (bag / "bad_name").mkdir()  # has '_' but unparseable -> ts 0.0 -> sorted last
    (bag / "2026-08-05_11-00").mkdir()
    browser = RecordingFileBrowser(str(bag))

    folders = browser.get_recording_folders()

    assert [f["name"] for f in folders] == [
        "2026-08-05_11-00",
        "2026-08-05_10-00",
        "2026-08-05_09-00",
        "bad_name",
    ]
    assert folders[0]["path"] == str(bag / "2026-08-05_11-00")


def test_get_recording_folders_swallows_iteration_errors(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    bag = tmp_path / "bag"
    bag.mkdir(parents=True)
    browser = RecordingFileBrowser(str(bag))
    warnings = _capture_warnings(monkeypatch)

    def broken_iterdir(_self: Any) -> Any:
        raise OSError("disk error")

    monkeypatch.setattr(Path, "iterdir", broken_iterdir)

    assert browser.get_recording_folders() == []
    assert any("Failed to get recording folders" in w for w in warnings)


def test_get_folder_contents_rejects_path_traversal(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    bag = tmp_path / "bag"
    bag.mkdir(parents=True)
    browser = RecordingFileBrowser(str(bag))
    warnings = _capture_warnings(monkeypatch)

    assert browser.get_folder_contents("../outside") is None
    assert any("Invalid folder path" in w for w in warnings)


def test_get_folder_contents_returns_none_for_missing_or_non_dir(tmp_path: Path) -> None:
    bag = tmp_path / "bag"
    bag.mkdir(parents=True)
    (bag / "2026-08-05_10-00").write_text("plain file", encoding="utf-8")
    browser = RecordingFileBrowser(str(bag))

    assert browser.get_folder_contents("does_not_exist") is None
    assert browser.get_folder_contents("2026-08-05_10-00") is None  # exists but is a file


def test_get_folder_contents_lists_rosbag_and_sizes(tmp_path: Path) -> None:
    bag = tmp_path / "bag"
    folder = bag / "2026-08-05_10-00"
    (folder / "rosbag").mkdir(parents=True)
    (folder / "images").mkdir()
    (folder / "rosbag" / "a.bag").write_bytes(b"a" * 100)
    (folder / "rosbag" / "a.bag.active").write_bytes(b"b" * 50)
    (folder / "images" / "img1.png").write_bytes(b"c" * 200)
    (folder / "rosbag" / "plain.txt").write_text("no bag", encoding="utf-8")
    browser = RecordingFileBrowser(str(bag))

    contents = browser.get_folder_contents("2026-08-05_10-00")

    assert contents is not None
    assert contents["folder_name"] == "2026-08-05_10-00"
    assert contents["path"] == str(folder)
    assert contents["total_size"] == 100 + 50 + 200 + len("no bag")
    assert contents["total_size_str"] != ""
    assert contents["created"] > 0

    by_name = {item["name"]: item for item in contents["contents"]}
    rosbag = by_name["rosbag"]
    assert rosbag["type"] == "directory"
    assert rosbag["size"] == 100 + 50 + len("no bag")
    assert rosbag["bag_files"] == [
        {"name": "a.bag", "size": 100, "size_str": "100B", "is_active": False},
        {"name": "a.bag.active", "size": 50, "size_str": "50B", "is_active": True},
    ]
    assert by_name["images"]["bag_files"] is None


def test_get_folder_contents_swallows_errors(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    bag = tmp_path / "bag"
    (bag / "2026-08-05_10-00").mkdir(parents=True)
    browser = RecordingFileBrowser(str(bag))
    warnings = _capture_warnings(monkeypatch)

    def broken_iterdir(_self: Any) -> Any:
        raise OSError("boom")

    monkeypatch.setattr(Path, "iterdir", broken_iterdir)

    assert browser.get_folder_contents("2026-08-05_10-00") is None
    assert any("Failed to get folder contents" in w for w in warnings)


def test_calc_dir_size_counts_files_and_ignores_oserror(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    d = tmp_path / "d"
    (d / "sub").mkdir(parents=True)
    (d / "sub" / "a.bin").write_bytes(b"x" * 7)
    browser = RecordingFileBrowser(str(tmp_path))

    assert browser._calc_dir_size(d) == 7

    def broken_rglob(_self: Any, _pattern: str) -> Any:
        raise OSError("glob boom")

    monkeypatch.setattr(Path, "rglob", broken_rglob)
    assert browser._calc_dir_size(d) == 0


def test_format_size_units() -> None:
    browser = RecordingFileBrowser("/tmp/unused")

    assert browser._format_size(0) == "0B"
    assert browser._format_size(1023) == "1023B"
    assert browser._format_size(1024) == "1.0K"
    assert browser._format_size(1024 * 1024) == "1.0M"
    assert browser._format_size(1024 * 1024 * 1024) == "1.00G"


def test_get_bag_files_serves_fresh_cache(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    bag = tmp_path / "bag"
    bag.mkdir()
    browser = RecordingFileBrowser(str(bag))
    browser._bag_files_cache = (time.time(), ["cached.bag"])
    scanned = {"count": 0}

    def fake_rglob(_self: Any, _pattern: str) -> Any:
        scanned["count"] += 1
        return iter([])

    monkeypatch.setattr(Path, "rglob", fake_rglob)

    assert browser.get_bag_files() == ["cached.bag"]
    assert scanned["count"] == 0


def test_get_bag_files_scans_and_returns_latest_five(tmp_path: Path) -> None:
    bag = tmp_path / "bag"
    bag.mkdir()
    for i in range(7):
        p = bag / f"rec_{i}.bag"
        p.write_bytes(b"x")
        os.utime(p, (1_000_000_000 + i * 100, 1_000_000_000 + i * 100))
    (bag / "note.txt").write_text("x", encoding="utf-8")  # not *.bag -> ignored
    browser = RecordingFileBrowser(str(bag))
    browser._bag_files_cache = None

    result = browser.get_bag_files()

    assert len(result) == 5
    assert result[0].endswith("rec_2.bag")
    assert result[-1].endswith("rec_6.bag")
    assert browser._bag_files_cache is not None
    assert browser._bag_files_cache[1] == result


def test_get_bag_files_skips_entries_that_cannot_be_statted(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    bag = tmp_path / "bag"
    (bag / "sub").mkdir(parents=True)
    (bag / "a.bag").write_bytes(b"x")
    browser = RecordingFileBrowser(str(bag))

    real_stat = Path.stat

    def broken_stat(self: Any) -> Any:
        if self.name == "a.bag":
            raise OSError("stat boom")
        return real_stat(self)

    monkeypatch.setattr(Path, "is_file", lambda _self: True)
    monkeypatch.setattr(Path, "stat", broken_stat)

    browser.get_bag_files()

    assert browser._bag_files_cache[1] == []


def test_get_bag_files_returns_empty_on_scan_oserror(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    bag = tmp_path / "bag"
    bag.mkdir()
    browser = RecordingFileBrowser(str(bag))

    def broken_rglob(_self: Any, _pattern: str) -> Any:
        raise OSError("glob boom")

    monkeypatch.setattr(Path, "rglob", broken_rglob)

    assert browser.get_bag_files() == []
    assert browser._bag_files_cache is not None


def test_get_bag_files_skips_directories_in_scan(tmp_path: Path) -> None:
    bag = tmp_path / "bag"
    (bag / "fake.bag").mkdir(parents=True)  # directory whose name matches *.bag -> skipped
    (bag / "a.bag").write_bytes(b"x")
    browser = RecordingFileBrowser(str(bag))

    browser.get_bag_files()

    assert browser._bag_files_cache[1] == [str(bag / "a.bag")]
