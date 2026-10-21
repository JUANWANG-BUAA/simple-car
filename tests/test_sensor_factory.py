#!/usr/bin/env python3
from __future__ import annotations
"""Regression tests for sensor factory singleton reset behavior."""

import pytest
from typing import Any
from types import SimpleNamespace

import sensor.factory as factory


def test_reset_sensor_service_closes_existing_instance() -> None:
    events = []

    class FakeService:
        def close(self) -> None:
            events.append("closed")

    original = factory._sensor_service
    try:
        factory._sensor_service = FakeService()

        factory.reset_sensor_service()

        assert events == ["closed"]
        assert factory._sensor_service is None
    finally:
        factory._sensor_service = original


def test_reset_sensor_service_clears_instance_even_if_close_fails() -> None:
    class FakeService:
        def close(self) -> None:
            raise RuntimeError("close failed")

    original = factory._sensor_service
    warnings = []
    try:
        factory._sensor_service = FakeService()
        original_log_warning = factory._log_warning
        factory._log_warning = warnings.append

        factory.reset_sensor_service()

        assert factory._sensor_service is None
        assert warnings == ["Failed to close sensor service during reset: close failed"]
    finally:
        factory._log_warning = original_log_warning
        factory._sensor_service = original

def test_create_sensor_service_builds_singleton(monkeypatch: pytest.MonkeyPatch) -> None:
    original = factory._sensor_service
    created: list[tuple[Any, Any]] = []

    class FakeService:
        def __init__(self, *args: Any, **kwargs: Any) -> None:
            created.append((args, kwargs))

    try:
        factory._sensor_service = None
        monkeypatch.setattr(factory, "_build_service", lambda *args, **kwargs: FakeService(*args, **kwargs))

        service = factory.create_sensor_service("ws", "bag", "ros")

        assert isinstance(service, FakeService)
        assert len(created) == 1
        assert factory.create_sensor_service("other", "paths", "ignored") is service
        assert len(created) == 1  # singleton reused
    finally:
        factory._sensor_service = original


def test_build_service_applies_environment_overrides(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SIMPLECAR_SENSOR_WORKSPACE", "/env/ws")
    monkeypatch.setenv("SIMPLECAR_SENSOR_BAG_PATH", "/env/bag")
    monkeypatch.setenv("SIMPLECAR_SENSOR_ROS_PATH", "/env/ros")
    monkeypatch.setenv("SIMPLECAR_SENSOR_PROFILE", "  DUMMY  ")
    captured: dict[str, str] = {}

    class FakeManager:
        def __init__(self, workspace: str, bag_path: str, ros_path: str, profile: str) -> None:
            captured.update(workspace=workspace, bag_path=bag_path, ros_path=ros_path, profile=profile)

    monkeypatch.setattr(factory, "SensorManagerV2", FakeManager)

    factory._build_service("default_ws", "default_bag", "default_ros")

    assert captured == {
        "workspace": "/env/ws",
        "bag_path": "/env/bag",
        "ros_path": "/env/ros",
        "profile": "dummy",
    }


def test_build_service_defaults_profile_to_real(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("SIMPLECAR_SENSOR_PROFILE", raising=False)
    monkeypatch.delenv("SIMPLECAR_SENSOR_WORKSPACE", raising=False)
    captured: dict[str, str] = {}

    class FakeManager:
        def __init__(self, workspace: str, bag_path: str, ros_path: str, profile: str) -> None:
            captured["profile"] = profile

    monkeypatch.setattr(factory, "SensorManagerV2", FakeManager)

    factory._build_service("ws", "bag", "ros")

    assert captured["profile"] == "real"


def test_sensor_package_wrappers_delegate_to_factory(monkeypatch: pytest.MonkeyPatch) -> None:
    import sensor as sensor_pkg

    calls: list[Any] = []
    fake_service = SimpleNamespace(close=lambda: None)
    monkeypatch.setattr(sensor_pkg, "create_sensor_service", lambda *a, **kw: calls.append(("create", a, kw)) or fake_service)
    monkeypatch.setattr(sensor_pkg, "reset_sensor_service", lambda: calls.append(("reset",)) or None)

    service1 = sensor_pkg.get_sensor_service("ws", "bag", "ros")
    service2 = sensor_pkg.get_sensor_manager("ws", "bag", "ros")
    sensor_pkg.reset_sensor_manager()

    assert service1 is fake_service
    assert service2 is fake_service
    assert calls == [
        ("create", ("ws", "bag", "ros"), {}),
        ("create", ("ws", "bag", "ros"), {}),
        ("reset",),
    ]


def test_set_sensor_logger_routes_log_calls(monkeypatch: pytest.MonkeyPatch) -> None:
    import sensor.utils as utils

    entries: dict[str, list[str]] = {"info": [], "warning": [], "error": []}
    logger = SimpleNamespace(
        info=lambda msg: entries["info"].append(msg),
        warning=lambda msg: entries["warning"].append(msg),
        error=lambda msg: entries["error"].append(msg),
    )
    original = utils._SENSOR_LOGGER
    try:
        utils.set_sensor_logger(logger)
        utils._log_info("i")
        utils._log_warning("w")
        utils._log_error("e")

        assert entries == {"info": ["i"], "warning": ["w"], "error": ["e"]}
    finally:
        utils._SENSOR_LOGGER = original


def test_explicit_simulation_never_probes_ros(monkeypatch: pytest.MonkeyPatch) -> None:
    from unittest.mock import Mock
    from sensor.core import SensorManagerV2

    monkeypatch.setenv("SIMPLECAR_HARDWARE_MODE", "simulation")
    monkeypatch.setattr("sensor.core.platform.system", lambda: "Linux")
    probe = Mock(side_effect=AssertionError("simulation must not start ROS commands"))
    monkeypatch.setattr("sensor.core.subprocess.run", probe)
    service = object.__new__(SensorManagerV2)
    service.ros_path = "/opt/ros/melodic/setup.bash"
    assert service._detect_mode() == "simulation"
    probe.assert_not_called()
