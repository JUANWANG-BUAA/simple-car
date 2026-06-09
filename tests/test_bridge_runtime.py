#!/usr/bin/env python3
from __future__ import annotations
"""Unit tests for ROS bridge runtime lifecycle behavior."""
from typing import Any
import pytest

import json
import os
import signal
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sensor.bridge_runtime import BridgeConfig, RecordingBridgeSession


class _FakeSocket:
    def __init__(self) -> None:
        self.closed = False

    def close(self) -> None:
        self.closed = True


class _FakeProc:
    def __init__(self, pid: int=1234) -> None:
        self.pid = pid
        self.wait_calls = []

    def poll(self) -> Any:
        return None

    def wait(self, timeout: float=None) -> Any:
        self.wait_calls.append(timeout)
        return 0

    def send_signal(self, _sig: Any) -> Any:
        return None

    def terminate(self) -> Any:
        return None

    def kill(self) -> Any:
        return None


class _FakeClient:
    def __init__(self) -> None:
        self.payloads = []
        self.closed = False

    def sendall(self, data: Any) -> None:
        self.payloads.append(data)

    def close(self) -> None:
        self.closed = True


def _build_session(tmp_path: Path) -> Any:
    return RecordingBridgeSession(
        project_root=tmp_path,
        py2_executable="python2.7",
        launch_command_builder=lambda: "true",
        config=BridgeConfig(enabled=True),
    )


def test_bridge_health_reflects_runtime_state(tmp_path: Path) -> None:
    session = _build_session(tmp_path)

    assert session.is_healthy() is False

    session._running.set()
    session._sidecar_proc = _FakeProc()
    with session._client_lock:
        session._client_socket = object()
        session._client_ready.set()

    assert session.is_running() is True
    assert session.is_sidecar_alive() is True
    assert session.is_connected() is True
    assert session.is_healthy() is True


def test_close_stops_sidecar_process_group(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    session = _build_session(tmp_path)
    client_socket = _FakeSocket()
    server_socket = _FakeSocket()
    proc = _FakeProc(pid=4321)
    signals = []

    session._running.set()
    session._client_socket = client_socket
    session._client_ready.set()
    session._server_socket = server_socket
    session._sidecar_proc = proc
    session._cleanup_socket_path = lambda: None
    session._log_recent_sidecar_output = lambda: None

    monkeypatch.setattr("sensor.bridge_runtime.os.getpgid", lambda pid: pid, raising=False)
    monkeypatch.setattr(
        "sensor.bridge_runtime.os.killpg",
        lambda pgid, sig: signals.append((pgid, sig)),
        raising=False,
    )

    session.close()

    assert client_socket.closed is True
    assert server_socket.closed is True
    assert proc.wait_calls == [2.0]
    assert signals == [(4321, signal.SIGINT)]
    assert session._sidecar_proc is None


def test_build_sample_emits_json_line(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    session = _build_session(tmp_path)
    session._load_motion_sources = lambda: (
        SimpleNamespace(get_pos=lambda axis: {"yaw": 1.0, "pitch": 2.0, "roll": 3.0}[axis]),
        SimpleNamespace(get_position=lambda: 120000),
        lambda pulses: 12.0,
    )
    sample = session._build_sample(123.456)

    assert sample["yaw_deg"] == 1.0
    assert sample["lift_mm"] == 12.0
    assert sample["lift_pulses"] == 120000


def test_send_sample_clears_dead_client_atomically(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    session = _build_session(tmp_path)
    client = _FakeClient()
    session._running.set()
    with session._client_lock:
        session._client_socket = client
        session._client_ready.set()

    session._send_sample({"a": 1})

    assert client.payloads == [json.dumps({"a": 1}, separators=(",", ":")).encode("utf-8") + b"\n"]