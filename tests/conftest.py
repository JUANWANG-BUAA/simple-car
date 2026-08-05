"""Shared pytest fixtures for the SimpleCar test suite."""

from __future__ import annotations

from typing import Any
from unittest.mock import Mock

import pytest


@pytest.fixture
def mock_can_bus() -> Any:
    """Mock CAN bus with send/recv/shutdown methods."""
    bus = Mock()
    bus.send = Mock(return_value=None)
    bus.recv = Mock(return_value=None)
    bus.shutdown = Mock(return_value=None)
    return bus
