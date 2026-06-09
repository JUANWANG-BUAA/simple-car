#!/usr/bin/env python3
from __future__ import annotations
"""Regression tests for sensor command spawning kwargs."""
from typing import Any
import pytest

import sys
import threading
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sensor.core import SensorManagerV2
from sensor import core as sensor_core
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