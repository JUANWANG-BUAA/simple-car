#!/usr/bin/env python3
"""Regression tests for sensor runtime warning paths."""

import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sensor.core import SensorManagerV2
from sensor import core as sensor_core
from sensor import runtime as sensor_runtime
from sensor.updater import SensorUpdater
from sensor import updater as sensor_updater
from sensor.runtime import SensorRuntime


def _build_manager():
    manager = object.__new__(SensorManagerV2)
    return manager


def _build_updater():
    owner = SimpleNamespace(status=None)
    return SensorUpdater(owner)


def test_shutdown_expected_nodes_handles_list_failure(monkeypatch):
    manager = _build_manager()
    manager._runtime = SensorRuntime(manager)
    manager._ros_query = SimpleNamespace(
        list_node_names=lambda: (_ for _ in ()).throw(RuntimeError("master down"))
    )
    warnings = []
    monkeypatch.setattr(sensor_runtime, "_log_warning", warnings.append)

    manager._shutdown_expected_nodes(["/camera_compress"])

    assert warnings == ["Failed to list residual ROS nodes during stop: master down"]


def test_shutdown_expected_nodes_handles_single_node_shutdown_failure(monkeypatch):
    manager = _build_manager()
    manager._runtime = SensorRuntime(manager)
    manager._ros_query = SimpleNamespace(
        list_node_names=lambda: ["/camera_compress", "/livox"],
        shutdown_node=lambda node_name, reason: (_ for _ in ()).throw(RuntimeError(f"{node_name} failed"))
        if node_name == "/camera_compress"
        else True,
    )
    warnings = []
    infos = []
    monkeypatch.setattr(sensor_runtime, "_log_warning", warnings.append)
    monkeypatch.setattr(sensor_runtime, "_log_info", infos.append)

    manager._shutdown_expected_nodes(["/camera_compress", "/livox"])

    assert warnings == ["ROS shutdown request for residual node /camera_compress failed: /camera_compress failed"]
    assert infos == ["Requested ROS shutdown for residual node /livox"]


def test_status_loop_logs_callback_failure_and_continues(monkeypatch):
    updater = _build_updater()
    updater._running = True
    warnings = []
    callback_data = []

    def bad_callback(_data):
        raise RuntimeError("callback boom")

    def good_callback(data):
        callback_data.append(data)

    updater.register_callback(bad_callback)
    updater.register_callback(good_callback)
    updater._owner.status = lambda: SimpleNamespace(to_dict=lambda: {"ok": True})

    def fake_sleep(_interval):
        updater._running = False

    monkeypatch.setattr(sensor_updater, "_log_warning", warnings.append)
    monkeypatch.setattr(sensor_updater.time, "sleep", fake_sleep)

    updater._status_loop(0)

    assert warnings == ["Status callback failed: callback boom"]
    assert callback_data == [{"ok": True}]


def test_status_loop_logs_outer_error(monkeypatch):
    updater = _build_updater()
    updater._running = True
    warnings = []
    call_count = {"status": 0}

    def bad_status():
        call_count["status"] += 1
        raise RuntimeError("state boom")

    def fake_sleep(_interval):
        updater._running = False

    updater._owner.status = bad_status
    monkeypatch.setattr(sensor_updater, "_log_warning", warnings.append)
    monkeypatch.setattr(sensor_updater.time, "sleep", fake_sleep)

    updater._status_loop(0)

    assert call_count["status"] == 1
    assert warnings == ["Status loop error: state boom"]
