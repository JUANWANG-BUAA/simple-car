#!/usr/bin/env python3
from __future__ import annotations
from typing import Any
"""Static regression checks for frontend runtime resilience guards."""

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_websocket_emit_isolates_handler_exceptions() -> None:
    source = (ROOT / "web_frontend" / "src" / "utils" / "websocket.ts").read_text(encoding="utf-8")

    assert "handlers.slice().forEach" in source
    assert "try {" in source
    assert "handler(data)" in source
    assert "WebSocket handler failed" in source


def test_vue_app_has_global_error_boundaries() -> None:
    source = (ROOT / "web_frontend" / "src" / "main.ts").read_text(encoding="utf-8")

    assert "app.config.errorHandler" in source
    assert "window.addEventListener('error'" in source
    assert "window.addEventListener('unhandledrejection'" in source


def test_log_stream_view_uses_paged_history_and_incremental_websocket() -> None:
    source = (ROOT / "web_frontend" / "src" / "views" / "LogStreamView.vue").read_text(encoding="utf-8")

    assert "/api/log-stream?lines=" in source
    assert "history_limit" in source
    assert "logStore.replaceLogs" in source
    assert "logStore.appendOlderLogs" in source


def test_lift_view_separates_manual_jog_stop_from_absolute_move_stop() -> None:
    source = (ROOT / "web_frontend" / "src" / "views" / "LiftView.vue").read_text(encoding="utf-8")

    assert "manualMoveActive" in source
    assert "function cancelManualMove()" in source
    assert "function stopManualMove" in source
    assert "function requestStop()" in source
    assert "sendLiftStop('manual-jog-end'" in source
    assert "sendLiftStop('operator-stop-button'" in source


def test_sensor_view_mobile_folder_cards_use_grid_instead_of_horizontal_strip() -> None:
    source = (ROOT / "web_frontend" / "src" / "views" / "SensorView.vue").read_text(encoding="utf-8")

    assert "sensorStore.recordingFolders.slice(0, 5)" not in source
    assert "grid-template-columns: 1fr;" in source
    assert "overflow-x: hidden;" in source
    assert "overflow-y: auto;" in source
    assert "scrollbar-width: thin;" in source
    assert ".folder-select-cards::-webkit-scrollbar" in source
    assert "min-height: 72px;" in source
    assert "-webkit-line-clamp: 1;" in source
    assert "background: var(--bg-tertiary);" in source
    assert "border: 1px solid var(--separator);" in source


def test_sensor_view_recording_folder_dropdown_is_visible_in_dark_mode() -> None:
    source = (ROOT / "web_frontend" / "src" / "views" / "SensorView.vue").read_text(encoding="utf-8")

    assert ".folder-dropdown option" in source
    assert "background: transparent;" not in source[source.index(".folder-dropdown {") : source.index(".folder-dropdown:focus")]
    assert "background: var(--bg-primary);" in source
    assert (
        ':global(html[data-theme="dark"]) .folder-dropdown' in source
        or ":global(html[data-theme='dark']) .folder-dropdown" in source
    )
    assert "background: var(--panel);" in source


def test_sensor_view_uses_long_timeouts_for_slow_lifecycle_commands() -> None:
    source = (ROOT / "web_frontend" / "src" / "views" / "SensorView.vue").read_text(encoding="utf-8")
    command_source = (ROOT / "web_frontend" / "src" / "composables" / "useCommandLifecycle.ts").read_text(
        encoding="utf-8"
    )

    assert "const SENSOR_COMMAND_TIMEOUT_MS = 30000" in source
    assert "const SENSOR_LONG_COMMAND_TIMEOUT_MS = 75000" in source
    assert "useCommandLifecycle" in source
    assert "sendSensorCommand('sensor.start', {}, SENSOR_LONG_COMMAND_TIMEOUT_MS)" in source
    assert "sendSensorCommand('sensor.stop', {}, SENSOR_LONG_COMMAND_TIMEOUT_MS)" in source
    assert "sendSensorCommand('sensor.kill_all', {}, SENSOR_LONG_COMMAND_TIMEOUT_MS)" in source
    assert "handlers.error = (data) =>" in source
    assert "clearPendingCommand(command)" in source
    assert "const commandTimeouts = new Map" in command_source
    assert "onUnmounted(clearAllPendingCommands)" in command_source


def test_sensor_view_hydrates_and_resubscribes_status_after_refresh() -> None:
    view_source = (ROOT / "web_frontend" / "src" / "views" / "SensorView.vue").read_text(encoding="utf-8")
    store_source = (ROOT / "web_frontend" / "src" / "stores" / "sensors.ts").read_text(encoding="utf-8")
    status_sync_source = (
        ROOT / "web_frontend" / "src" / "composables" / "useSensorStatusSync.ts"
    ).read_text(encoding="utf-8")

    assert "async function fetchStatus()" in store_source
    assert "apiFetch('/api/sensors/status')" in store_source
    assert "registerSensorStatusHandlers(handlers)" in view_source
    assert "handlers.connected = () =>" in status_sync_source
    assert "void syncSensorStatusNow()" in view_source
    assert "sensorStore.updateStatus(data.status)" in view_source
    assert "if (!data.status)" in view_source
    assert "sensorStore.loading" in view_source
    assert view_source.index("Object.entries(handlers)") < view_source.index("void syncSensorStatusNow()")


def test_sensor_view_exposes_resource_briefing_without_infinite_animation() -> None:
    source = (ROOT / "web_frontend" / "src" / "views" / "SensorView.vue").read_text(encoding="utf-8")

    assert "sensor-briefing" in source
    assert "SENSOR ARRAY" in source
    assert "const resourceCards = computed" in source
    assert "resource-strip" in source
    assert "resource-track" in source
    assert "sensorStore.systemResources" in source
    assert "infinite" not in source


def test_log_views_force_mobile_page_header_left_alignment() -> None:
    logs_source = (ROOT / "web_frontend" / "src" / "views" / "LogsView.vue").read_text(encoding="utf-8")
    stream_source = (ROOT / "web_frontend" / "src" / "views" / "LogStreamView.vue").read_text(encoding="utf-8")

    for source in (logs_source, stream_source):
        assert ":deep(.page-heading > div:first-child)" in source
        assert "text-align: left;" in source
        assert ":deep(.heading-actions)" in source
        assert "justify-content: flex-start;" in source


def test_gimbal_view_uses_mobile_inline_euler_summary_and_hides_ball_overlay() -> None:
    gimbal_source = (ROOT / "web_frontend" / "src" / "views" / "GimbalView.vue").read_text(encoding="utf-8")
    ball_source = (ROOT / "web_frontend" / "src" / "components" / "ui" / "AttitudeBall.vue").read_text(
        encoding="utf-8"
    )

    assert ':show-overlay="false"' in gimbal_source
    assert "attitude-inline-mobile" in gimbal_source
    assert "Yaw {{ hardware.gimbal.yaw.toFixed(1) }}" in gimbal_source
    assert "overflow-x: auto;" in gimbal_source
    assert ".attitude-stack {" in gimbal_source
    assert "showOverlay: { type: Boolean, default: true }" in ball_source
    assert 'v-if="showOverlay"' in ball_source


def test_gimbal_and_lift_views_expose_recover_controls_and_results() -> None:
    gimbal_source = (ROOT / "web_frontend" / "src" / "views" / "GimbalView.vue").read_text(encoding="utf-8")
    lift_source = (ROOT / "web_frontend" / "src" / "views" / "LiftView.vue").read_text(encoding="utf-8")

    for source, command, result in (
        (gimbal_source, "gimbal.recover", "gimbal.recover.result"),
        (lift_source, "lift.recover", "lift.recover.result"),
    ):
        assert "驱动恢复" in source
        assert "CAN重连" in source
        assert "type RecoverLevel = 'driver' | 'bus'" in source
        assert f"'{command}'" in source
        assert f"'{result}'" in source
        assert "window.confirm" in source
        assert "recovering" in source