#!/usr/bin/env python3
from __future__ import annotations
"""Regression tests for sensor command spawning kwargs."""
from typing import Any
import pytest

import threading
import signal
import subprocess
from pathlib import Path
from types import SimpleNamespace

from sensor.core import SensorManagerV2
from sensor.runtime import SensorRuntime
from sensor import runtime as sensor_runtime


def _build_manager() -> Any:
    manager = object.__new__(SensorManagerV2)
    manager._lock = threading.RLock()
    manager._runtime = SensorRuntime(manager)
    return manager


def test_cmd_uses_setsid_when_available(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    captured = {}

    def fake_popen(cmd: Any, **kwargs: Any) -> Any:
        captured["cmd"] = cmd
        captured["kwargs"] = kwargs
        return SimpleNamespace(pid=1234)

    monkeypatch.setattr(sensor_runtime.subprocess, "Popen", fake_popen)
    monkeypatch.setattr(sensor_runtime.os, "setsid", object(), raising=False)

    proc = manager._cmd(["echo", "hello"], pipe=False)

    assert proc.pid == 1234
    assert captured["cmd"] == ["echo", "hello"]
    assert captured["kwargs"]["preexec_fn"] is sensor_runtime.os.setsid
    assert captured["kwargs"]["stdout"] is sensor_runtime.subprocess.DEVNULL
    assert captured["kwargs"]["stderr"] is sensor_runtime.subprocess.DEVNULL


def test_cmd_omits_setsid_when_unavailable(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    captured = {}

    def fake_popen(cmd: Any, **kwargs: Any) -> Any:
        captured["cmd"] = cmd
        captured["kwargs"] = kwargs
        return SimpleNamespace(pid=5678)

    monkeypatch.setattr(sensor_runtime.subprocess, "Popen", fake_popen)
    monkeypatch.delattr(sensor_runtime.os, "setsid", raising=False)

    proc = manager._cmd(["echo", "hello"], pipe=True)

    assert proc.pid == 5678
    assert captured["cmd"] == ["echo", "hello"]
    assert "preexec_fn" not in captured["kwargs"]
    assert captured["kwargs"]["stdout"] is sensor_runtime.subprocess.PIPE
    assert captured["kwargs"]["stderr"] is sensor_runtime.subprocess.PIPE


def test_runtime_rosrun_uses_path_based_workspace_setup(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = object.__new__(SensorManagerV2)
    manager.workspace = "/tmp/ws/src/"
    manager.ros_path = "/opt/ros/melodic/setup.bash"
    runtime = SensorRuntime(manager)
    captured = {}

    def fake_cmd(cmd: Any, pipe: Any=False) -> Any:
        captured["cmd"] = cmd
        captured["pipe"] = pipe
        return None

    runtime.cmd = fake_cmd

    runtime.rosrun("demo_pkg", "demo.launch")

    shell_cmd = captured["cmd"][2]
    assert "source /opt/ros/melodic/setup.bash" in shell_cmd
    assert "devel" in shell_cmd
    assert "setup.bash" in shell_cmd
    assert "../devel/setup.bash" not in shell_cmd


def test_runtime_validate_ros_environment_rejects_zsh_setup_path() -> None:
    manager = object.__new__(SensorManagerV2)
    manager.workspace = "/tmp/ws/src"
    manager.ros_path = "/opt/ros/melodic/setup.zsh"
    runtime = SensorRuntime(manager)

    error = runtime.validate_ros_environment(["simplecar_dummy_sensors"])

    assert "bash setup script" in error
    assert "setup.zsh" in error


def test_runtime_validate_ros_environment_checks_package_visibility(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    workspace = tmp_path / "catkin_ws" / "src"
    workspace.mkdir(parents=True)
    workspace_setup = tmp_path / "catkin_ws" / "devel" / "setup.bash"
    workspace_setup.parent.mkdir()
    workspace_setup.write_text("# test workspace\n", encoding="utf-8")
    ros_setup = tmp_path / "ros" / "setup.bash"
    ros_setup.parent.mkdir()
    ros_setup.write_text("# test ros\n", encoding="utf-8")

    manager = object.__new__(SensorManagerV2)
    manager.workspace = str(workspace)
    manager.ros_path = str(ros_setup)
    runtime = SensorRuntime(manager)
    calls = []

    def fake_run(cmd: Any, **kwargs: Any) -> Any:
        calls.append((cmd, kwargs))
        return SimpleNamespace(returncode=1, stdout="", stderr="[rospack] Error: package not found")

    monkeypatch.setattr(sensor_runtime.subprocess, "run", fake_run)

    error = runtime.validate_ros_environment(["missing_pkg"])

    assert "missing_pkg" in error
    assert "package not found" in error
    assert "rospack find missing_pkg" in calls[0][0][2]

# ---------------------------------------------------------------------------
# runtime.cmd log-path branch / runtime.kill staircase / shutdown_expected_nodes
# ---------------------------------------------------------------------------

def test_cmd_with_log_path_redirects_output(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    log_path = tmp_path / "sub" / "node.log"
    captured: dict[str, Any] = {}

    def fake_popen(cmd: Any, **kwargs: Any) -> Any:
        captured.update(kwargs)
        return SimpleNamespace(pid=99)

    monkeypatch.setattr(sensor_runtime.subprocess, "Popen", fake_popen)
    monkeypatch.setattr(sensor_runtime.os, "setsid", object(), raising=False)

    proc = manager._runtime.cmd(["bash", "-c", "true"], log_path=log_path)

    assert proc.pid == 99
    assert captured["stdout"].name == str(log_path)
    assert captured["stderr"] is sensor_runtime.subprocess.STDOUT


def test_cmd_with_log_path_closes_handle_on_failure(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    log_path = tmp_path / "node.log"

    def fake_popen(cmd: Any, **kwargs: Any) -> Any:
        raise RuntimeError("spawn boom")

    monkeypatch.setattr(sensor_runtime.subprocess, "Popen", fake_popen)
    monkeypatch.setattr(sensor_runtime, "_log_warning", lambda msg: None)

    assert manager._runtime.cmd(["bash", "-c", "true"], log_path=log_path) is None


class _StubbornProc:
    def __init__(self, pid: int, stubborn_waits: int) -> None:
        self.pid = pid
        self.waits = 0
        self.stubborn_waits = stubborn_waits

    def wait(self, timeout: float = None) -> Any:
        self.waits += 1
        if self.waits <= self.stubborn_waits:
            raise subprocess.TimeoutExpired(cmd="x", timeout=timeout)
        return 0


def test_runtime_kill_returns_after_first_signal(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    runtime = manager._runtime
    signals: list[Any] = []
    proc = _StubbornProc(pid=111, stubborn_waits=0)

    monkeypatch.setattr(sensor_runtime.os, "getpgid", lambda pid: pid + 1, raising=False)
    monkeypatch.setattr(sensor_runtime.os, "killpg", lambda pgid, sig: signals.append((pgid, sig)), raising=False)

    runtime.kill(proc, "node")

    assert signals == [(112, signal.SIGINT)]
    assert proc.waits == 1


def test_runtime_kill_escalates_to_sigkill(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    runtime = manager._runtime
    signals: list[Any] = []
    warnings: list[str] = []
    proc = _StubbornProc(pid=111, stubborn_waits=2)

    monkeypatch.setattr(sensor_runtime.os, "getpgid", lambda pid: pid + 1, raising=False)
    monkeypatch.setattr(sensor_runtime.os, "killpg", lambda pgid, sig: signals.append((pgid, sig)), raising=False)
    monkeypatch.setattr(sensor_runtime, "_log_warning", warnings.append)

    runtime.kill(proc, "node")

    assert signals == [
        (112, signal.SIGINT),
        (112, signal.SIGTERM),
        (112, getattr(signal, "SIGKILL", signal.SIGTERM)),
    ]
    assert proc.waits == 3


def test_runtime_kill_handles_oserror(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    runtime = manager._runtime
    polled = {"count": 0}
    proc = SimpleNamespace(
        pid=111,
        poll=lambda: polled.__setitem__("count", polled["count"] + 1) or None,
    )
    warnings: list[str] = []

    monkeypatch.setattr(sensor_runtime.os, "getpgid", lambda pid: pid, raising=False)
    monkeypatch.setattr(
        sensor_runtime.os,
        "killpg",
        lambda pgid, sig: (_ for _ in ()).throw(OSError("no such process")),
    )
    monkeypatch.setattr(sensor_runtime, "_log_warning", warnings.append)

    runtime.kill(proc, "node")

    assert any("stop failed" in w for w in warnings)
    assert polled["count"] == 1


def test_shutdown_expected_nodes_skips_absent_and_logs_success(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    manager._ros_query = SimpleNamespace(
        list_node_names=lambda: ["/livox"],
        shutdown_node=lambda node_name, reason: True,
    )
    infos: list[str] = []
    monkeypatch.setattr(sensor_runtime, "_log_info", infos.append)

    manager._shutdown_expected_nodes(["/camera_compress", "/livox"])

    assert infos == ["Requested ROS shutdown for residual node /livox"]


def test_shutdown_expected_nodes_logs_failure_result(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    manager._ros_query = SimpleNamespace(
        list_node_names=lambda: ["/livox"],
        shutdown_node=lambda node_name, reason: False,
    )
    warnings: list[str] = []
    monkeypatch.setattr(sensor_runtime, "_log_warning", warnings.append)

    manager._shutdown_expected_nodes(["/livox"])

    assert warnings == ["Failed to request ROS shutdown for residual node /livox"]


def test_validate_ros_environment_missing_ros_setup(tmp_path: Path) -> None:
    manager = object.__new__(SensorManagerV2)
    manager.workspace = str(tmp_path / "ws" / "src")
    manager.ros_path = str(tmp_path / "missing" / "setup.bash")
    runtime = SensorRuntime(manager)

    error = runtime.validate_ros_environment(["pkg"])

    assert "ROS setup script does not exist" in error
    assert "setup.bash" in error


def test_validate_ros_environment_missing_workspace(tmp_path: Path) -> None:
    manager = object.__new__(SensorManagerV2)
    manager.workspace = str(tmp_path / "ws" / "src")
    manager.ros_path = str(tmp_path / "ros" / "setup.bash")
    (tmp_path / "ros").mkdir()
    (tmp_path / "ros" / "setup.bash").write_text("x", encoding="utf-8")
    runtime = SensorRuntime(manager)

    error = runtime.validate_ros_environment(["pkg"])

    assert "Catkin workspace setup script does not exist" in error


def test_validate_ros_environment_times_out(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    manager = object.__new__(SensorManagerV2)
    manager.workspace = str(tmp_path / "ws" / "src")
    manager.ros_path = str(tmp_path / "ros" / "setup.bash")
    (tmp_path / "ros").mkdir()
    (tmp_path / "ros" / "setup.bash").write_text("x", encoding="utf-8")
    ws_setup = tmp_path / "ws" / "devel" / "setup.bash"
    ws_setup.parent.mkdir(parents=True)
    ws_setup.write_text("x", encoding="utf-8")
    runtime = SensorRuntime(manager)

    def fake_run(*args: Any, **kwargs: Any) -> Any:
        raise subprocess.TimeoutExpired(cmd="x", timeout=5)

    monkeypatch.setattr(sensor_runtime.subprocess, "run", fake_run)

    error = runtime.validate_ros_environment(["pkg"])

    assert "Timed out while checking ROS package 'pkg' visibility" in error


def test_validate_ros_environment_success(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    manager = object.__new__(SensorManagerV2)
    manager.workspace = str(tmp_path / "ws" / "src")
    manager.ros_path = str(tmp_path / "ros" / "setup.bash")
    (tmp_path / "ros").mkdir()
    (tmp_path / "ros" / "setup.bash").write_text("x", encoding="utf-8")
    ws_setup = tmp_path / "ws" / "devel" / "setup.bash"
    ws_setup.parent.mkdir(parents=True)
    ws_setup.write_text("x", encoding="utf-8")
    runtime = SensorRuntime(manager)
    calls: list[Any] = []
    monkeypatch.setattr(
        sensor_runtime.subprocess,
        "run",
        lambda cmd, **kwargs: calls.append(cmd[2]) or SimpleNamespace(returncode=0, stdout="", stderr=""),
    )

    assert runtime.validate_ros_environment(["pkg_b", "pkg_a"]) is None
    assert any("rospack find pkg_a" in c for c in calls)
    assert any("rospack find pkg_b" in c for c in calls)


def test_rosrun_falls_back_when_cmd_lacks_log_path(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = object.__new__(SensorManagerV2)
    manager.workspace = "/tmp/ws/src"
    manager.ros_path = "/opt/ros/melodic/setup.bash"
    runtime = SensorRuntime(manager)
    calls: list[Any] = []

    def fake_cmd(cmd: Any, pipe: bool = False, log_path: Any = None) -> Any:
        calls.append(log_path)
        if len(calls) == 1:
            raise TypeError("cmd() got an unexpected keyword argument 'log_path'")
        return SimpleNamespace(pid=77)

    runtime.cmd = fake_cmd
    monkeypatch.setattr(sensor_runtime, "_log_info", lambda msg: None)

    proc = runtime.rosrun("pkg", "launch", name="node")

    assert proc.pid == 77
    assert calls[0] is not None
    assert calls[1] is None


def test_rosrun_propagates_unrelated_typeerror(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = object.__new__(SensorManagerV2)
    manager.workspace = "/tmp/ws/src"
    manager.ros_path = "/opt/ros/melodic/setup.bash"
    runtime = SensorRuntime(manager)

    def fake_cmd(cmd: Any, pipe: bool = False, log_path: Any = None) -> Any:
        raise TypeError("other boom")

    runtime.cmd = fake_cmd

    with pytest.raises(TypeError):
        runtime.rosrun("pkg", "launch", name="node")


def test_rosrun_logs_pid_on_success(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = object.__new__(SensorManagerV2)
    manager.workspace = "/tmp/ws/src"
    manager.ros_path = "/opt/ros/melodic/setup.bash"
    runtime = SensorRuntime(manager)
    runtime.cmd = lambda cmd, pipe=False, log_path=None: SimpleNamespace(pid=4242)
    infos: list[str] = []
    monkeypatch.setattr(sensor_runtime, "_log_info", infos.append)

    runtime.rosrun("pkg", "launch", name="node")

    assert any("4242" in m for m in infos)


def test_runtime_kill_returns_after_sigterm(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    runtime = manager._runtime
    signals: list[Any] = []
    proc = _StubbornProc(pid=111, stubborn_waits=1)

    monkeypatch.setattr(sensor_runtime.os, "getpgid", lambda pid: pid + 1, raising=False)
    monkeypatch.setattr(sensor_runtime.os, "killpg", lambda pgid, sig: signals.append((pgid, sig)), raising=False)

    runtime.kill(proc, "node")

    assert signals == [(112, signal.SIGINT), (112, signal.SIGTERM)]
    assert proc.waits == 2


def test_runtime_kill_warns_when_sigkill_times_out(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    runtime = manager._runtime
    signals: list[Any] = []
    warnings: list[str] = []
    proc = _StubbornProc(pid=111, stubborn_waits=3)

    monkeypatch.setattr(sensor_runtime.os, "getpgid", lambda pid: pid + 1, raising=False)
    monkeypatch.setattr(sensor_runtime.os, "killpg", lambda pgid, sig: signals.append((pgid, sig)), raising=False)
    monkeypatch.setattr(sensor_runtime, "_log_warning", warnings.append)

    runtime.kill(proc, "node")

    assert len(signals) == 3
    assert warnings == ["[node] process 111 did not exit after SIGKILL"]


def test_runtime_kill_returns_immediately_for_none(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    called = {"getpgid": False}
    monkeypatch.setattr(sensor_runtime.os, "getpgid", lambda pid: called.__setitem__("getpgid", True) or pid)

    manager._runtime.kill(None, "node")

    assert called["getpgid"] is False
