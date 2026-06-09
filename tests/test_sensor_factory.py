#!/usr/bin/env python3
from __future__ import annotations
from typing import Any
"""Regression tests for sensor factory singleton reset behavior."""

import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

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