from __future__ import annotations
from typing import Any
"""Tests for ConnectionManager singleton and subscription methods."""

import sys
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


@pytest.fixture
def mock_hardware() -> None:
    with patch("web_backend.app.services.websocket.get_hardware_manager") as mock:
        hw = MagicMock()
        hw.register_callback = MagicMock()
        hw.unregister_callback = MagicMock()
        hw.register_sensor_callback = MagicMock()
        hw.unregister_sensor_callback = MagicMock()
        hw.get_state = AsyncMock()
        mock.return_value = hw
        yield hw


def test_connection_manager_singleton(mock_hardware: MagicMock) -> None:
    """get_connection_manager returns the same instance."""
    from web_backend.app.services.websocket import (  # noqa: E402
        get_connection_manager,
    )

    # Reset singleton for test isolation
    import web_backend.app.services.websocket as ws_mod
    ws_mod._connection_manager = None

    cm1 = get_connection_manager()
    cm2 = get_connection_manager()
    assert cm1 is cm2


def test_has_sensor_subscription_initially_false(mock_hardware: MagicMock) -> None:
    from web_backend.app.services.websocket import (  # noqa: E402
        ConnectionManager,
    )

    cm = ConnectionManager()
    fake_ws = MagicMock()
    assert cm.has_sensor_subscription(fake_ws) is False


def test_register_sensor_subscription(mock_hardware: MagicMock) -> None:
    from web_backend.app.services.websocket import (  # noqa: E402
        ConnectionManager,
    )

    cm = ConnectionManager()
    fake_ws = MagicMock()
    callback = MagicMock()

    result = cm.register_sensor_subscription(fake_ws, callback)
    assert result is True
    assert cm.has_sensor_subscription(fake_ws) is True
    cm._hardware.register_sensor_callback.assert_called_once_with(callback)


def test_register_sensor_subscription_duplicate(mock_hardware: MagicMock) -> None:
    from web_backend.app.services.websocket import (  # noqa: E402
        ConnectionManager,
    )

    cm = ConnectionManager()
    fake_ws = MagicMock()
    callback = MagicMock()

    cm.register_sensor_subscription(fake_ws, callback)
    result = cm.register_sensor_subscription(fake_ws, callback)
    assert result is False  # Duplicate


def test_unregister_sensor_subscription(mock_hardware: MagicMock) -> None:
    from web_backend.app.services.websocket import (  # noqa: E402
        ConnectionManager,
    )

    cm = ConnectionManager()
    fake_ws = MagicMock()
    callback = MagicMock()

    cm.register_sensor_subscription(fake_ws, callback)
    cm.unregister_sensor_subscription(fake_ws)
    assert cm.has_sensor_subscription(fake_ws) is False
    cm._hardware.unregister_sensor_callback.assert_called_once_with(callback)


def test_unregister_nonexistent_sensor_subscription(mock_hardware: MagicMock) -> None:
    from web_backend.app.services.websocket import (  # noqa: E402
        ConnectionManager,
    )

    cm = ConnectionManager()
    fake_ws = MagicMock()
    # Should not raise
    cm.unregister_sensor_subscription(fake_ws)


def test_cleanup_state_callback(mock_hardware: MagicMock) -> None:
    from web_backend.app.services.websocket import (  # noqa: E402
        ConnectionManager,
    )

    cm = ConnectionManager()
    fake_ws = MagicMock()
    cm._state_callbacks[fake_ws] = MagicMock()
    cm._cleanup_state_callback(fake_ws)
    assert fake_ws not in cm._state_callbacks


def test_cleanup_sensor_callback(mock_hardware: MagicMock) -> None:
    from web_backend.app.services.websocket import (  # noqa: E402
        ConnectionManager,
    )

    cm = ConnectionManager()
    fake_ws = MagicMock()
    cm._sensor_callbacks[fake_ws] = MagicMock()
    cm._cleanup_sensor_callback(fake_ws)
    assert fake_ws not in cm._sensor_callbacks