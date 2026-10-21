from __future__ import annotations
"""Tests for ConnectionManager singleton and subscription methods."""

import asyncio
import sys
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


@pytest.fixture
def mock_hardware() -> MagicMock:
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


def test_has_state_subscription(mock_hardware: MagicMock) -> None:
    """has_state_subscription 反映注册状态。"""
    from types import SimpleNamespace

    from web_backend.app.services.websocket import (  # noqa: E402
        ConnectionManager,
    )

    mock_hardware.get_state.return_value = SimpleNamespace(
        to_dict=lambda: {"ok": True}
    )
    cm = ConnectionManager()
    fake_ws = MagicMock()
    fake_ws.send_json = AsyncMock()
    assert cm.has_state_subscription(fake_ws) is False
    asyncio.run(cm.register_state_subscription(fake_ws))
    assert cm.has_state_subscription(fake_ws) is True


def test_register_state_subscription_duplicate_returns_false(mock_hardware: MagicMock) -> None:
    from types import SimpleNamespace

    from web_backend.app.services.websocket import (  # noqa: E402
        ConnectionManager,
    )

    mock_hardware.get_state.return_value = SimpleNamespace(
        to_dict=lambda: {"ok": True}
    )
    cm = ConnectionManager()
    fake_ws = MagicMock()
    fake_ws.send_json = AsyncMock()
    first = asyncio.run(cm.register_state_subscription(fake_ws))
    second = asyncio.run(cm.register_state_subscription(fake_ws))
    assert first is True
    assert second is False


def test_state_callback_send_failure_is_swallowed(mock_hardware: MagicMock) -> None:
    """状态回调向已断开连接发送失败时静默吞掉，不抛异常。"""
    from types import SimpleNamespace

    from web_backend.app.services.websocket import (  # noqa: E402
        ConnectionManager,
    )

    mock_hardware.get_state.return_value = SimpleNamespace(
        to_dict=lambda: {"ok": True}
    )
    cm = ConnectionManager()
    fake_ws = MagicMock()
    fake_ws.send_json = AsyncMock()
    asyncio.run(cm.register_state_subscription(fake_ws))
    callback = cm._state_callbacks[fake_ws]

    fake_ws.send_json = AsyncMock(side_effect=RuntimeError("socket gone"))
    # 不应抛出
    asyncio.run(callback({"ok": True}))


def test_send_personal_swallows_send_failure(mock_hardware: MagicMock) -> None:
    from web_backend.app.services.websocket import (  # noqa: E402
        ConnectionManager,
    )

    cm = ConnectionManager()
    fake_ws = MagicMock()
    fake_ws.send_json = AsyncMock(side_effect=RuntimeError("socket gone"))
    # 不应抛出
    asyncio.run(cm.send_personal(fake_ws, {"type": "status", "data": {}}))


# ---------------------------------------------------------------------------
# 手动运动持有者：断连立即停车（dead-man 租约为兜底）
# ---------------------------------------------------------------------------

def _fresh_cm_with_stop(mock_hardware: MagicMock):
    from web_backend.app.services.websocket import ConnectionManager

    mock_hardware.chassis_stop = AsyncMock(return_value=None)
    return ConnectionManager()


def test_motion_owner_disconnect_stops_chassis(mock_hardware: MagicMock) -> None:
    cm = _fresh_cm_with_stop(mock_hardware)
    owner = MagicMock()
    cm.claim_chassis_motion(owner)
    assert cm.has_chassis_motion_owner() is True

    asyncio.run(cm.disconnect(owner))

    mock_hardware.chassis_stop.assert_awaited_once_with()
    assert cm.has_chassis_motion_owner() is False


def test_non_owner_disconnect_does_not_stop_chassis(mock_hardware: MagicMock) -> None:
    cm = _fresh_cm_with_stop(mock_hardware)
    owner = MagicMock()
    other = MagicMock()
    cm.claim_chassis_motion(owner)

    asyncio.run(cm.disconnect(other))

    mock_hardware.chassis_stop.assert_not_awaited()
    assert cm.has_chassis_motion_owner() is True


def test_release_chassis_motion_only_matches_owner(mock_hardware: MagicMock) -> None:
    from web_backend.app.services.websocket import (  # noqa: E402
        ConnectionManager,
    )

    cm = ConnectionManager()
    owner = MagicMock()
    other = MagicMock()
    cm.claim_chassis_motion(owner)

    cm.release_chassis_motion(other)
    assert cm.has_chassis_motion_owner() is True

    cm.release_chassis_motion(owner)
    assert cm.has_chassis_motion_owner() is False


def test_clear_chassis_motion_drops_any_owner(mock_hardware: MagicMock) -> None:
    from web_backend.app.services.websocket import (  # noqa: E402
        ConnectionManager,
    )

    cm = ConnectionManager()
    owner = MagicMock()
    cm.claim_chassis_motion(owner)

    cm.clear_chassis_motion()
    assert cm.has_chassis_motion_owner() is False


def test_owner_disconnect_stop_failure_is_contained(
    mock_hardware: MagicMock, monkeypatch: pytest.MonkeyPatch
) -> None:
    """断连后的停车失败不能打断连接清理，且要有错误日志（租约看门狗兜底）。"""
    from types import SimpleNamespace

    import web_backend.app.services.websocket as ws_service

    mock_hardware.chassis_stop = AsyncMock(side_effect=RuntimeError("bus down"))
    errors: list[str] = []
    monkeypatch.setattr(
        ws_service,
        "get_backend_logger",
        lambda: SimpleNamespace(
            info=lambda _m: None,
            warning=lambda _m: None,
            error=errors.append,
        ),
    )

    cm = _fresh_cm_with_stop(mock_hardware)
    cm._hardware.chassis_stop = AsyncMock(side_effect=RuntimeError("bus down"))
    owner = MagicMock()
    cm.claim_chassis_motion(owner)

    # 不应抛出
    asyncio.run(cm.disconnect(owner))

    assert cm.has_chassis_motion_owner() is False
    assert any("owner disconnect failed" in e for e in errors)


def test_owner_stop_success_logs_warning(
    mock_hardware: MagicMock, monkeypatch: pytest.MonkeyPatch
) -> None:
    from types import SimpleNamespace

    import web_backend.app.services.websocket as ws_service

    warnings: list[str] = []
    monkeypatch.setattr(
        ws_service,
        "get_backend_logger",
        lambda: SimpleNamespace(
            info=lambda _m: None,
            warning=warnings.append,
            error=lambda _m: None,
        ),
    )

    cm = _fresh_cm_with_stop(mock_hardware)
    owner = MagicMock()
    cm.claim_chassis_motion(owner)

    asyncio.run(cm.disconnect(owner))

    assert any("chassis stopped" in w for w in warnings)