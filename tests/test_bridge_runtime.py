#!/usr/bin/env python3
from __future__ import annotations
"""Unit tests for ROS bridge runtime lifecycle behavior."""
from typing import Any
import pytest

import json
import os
import signal
import socket
import subprocess
import sys
import threading
import time
from pathlib import Path
from types import SimpleNamespace

from sensor.bridge_runtime import (
    DEFAULT_RATE_HZ,
    DEFAULT_SOCKET_PATH,
    BridgeConfig,
    RecordingBridgeSession,
    _resolve_sample_rate_hz,
    resolve_bridge_config,
)
from sensor import bridge_runtime as bridge_module


class _FakeSocket:
    def __init__(self) -> None:
        self.closed = False

    def close(self) -> None:
        self.closed = True


class _FakeProc:
    def __init__(self, pid: int=1234) -> None:
        self.pid = pid
        self.wait_calls = []
        self.signals = []

    def poll(self) -> Any:
        return None

    def wait(self, timeout: float=None) -> Any:
        self.wait_calls.append(timeout)
        return 0

    def send_signal(self, sig: Any) -> Any:
        self.signals.append(sig)

    def terminate(self) -> Any:
        self.signals.append("terminate")

    def kill(self) -> Any:
        self.signals.append("kill")


class _FakeClient:
    def __init__(self) -> None:
        self.payloads = []
        self.closed = False

    def settimeout(self, timeout: float) -> None:
        pass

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


def _build_session_cfg(tmp_path: Path, **overrides: Any) -> Any:
    defaults: dict[str, Any] = {"enabled": True, "socket_path": str(tmp_path / "bridge.sock")}
    defaults.update(overrides)
    return RecordingBridgeSession(
        project_root=tmp_path,
        py2_executable="python2.7",
        launch_command_builder=lambda: "true",
        config=BridgeConfig(**defaults),
    )


def _short_sock_path() -> str:
    # macOS limits AF_UNIX socket paths to ~104 bytes; pytest tmp_paths are too long.
    import uuid
    return f"/tmp/simplecar_bridge_test_{os.getpid()}_{uuid.uuid4().hex[:8]}.sock"


def test_bridge_health_reflects_runtime_state(tmp_path: Path) -> None:
    session = _build_session(tmp_path)

    assert session.is_healthy() is False

    session._running.set()
    session._sidecar_proc = _FakeProc()
    session._sample_thread = SimpleNamespace(is_alive=lambda: True)
    with session._client_lock:
        session._client_socket = object()
        session._client_ready.set()

    assert session.is_running() is True
    assert session.is_sidecar_alive() is True
    assert session.is_connected() is True
    assert session.is_healthy() is True


def test_bridge_health_fails_when_sample_thread_is_dead(tmp_path: Path) -> None:
    session = _build_session(tmp_path)
    session._running.set()
    session._sidecar_proc = _FakeProc()
    session._sample_thread = SimpleNamespace(is_alive=lambda: False)
    with session._client_lock:
        session._client_socket = object()
        session._client_ready.set()

    assert session.is_healthy() is False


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


def test_send_sample_encodes_json_payload(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    session = _build_session(tmp_path)
    client = _FakeClient()
    session._running.set()
    with session._client_lock:
        session._client_socket = client
        session._client_ready.set()

    session._send_sample({"a": 1})

    assert client.payloads == [json.dumps({"a": 1}, separators=(",", ":")).encode("utf-8") + b"\n"]


def test_sample_loop_survives_iteration_errors(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    session = _build_session(tmp_path)
    session._config = BridgeConfig(enabled=True, sample_rate_hz=200.0)
    warnings = []
    attempts = {"count": 0}

    def failing_build(_ts: Any) -> Any:
        attempts["count"] += 1
        if attempts["count"] >= 3:
            session._running.clear()
        raise RuntimeError("sample boom")

    session._build_sample = failing_build
    monkeypatch.setattr("sensor.bridge_runtime._log_warning", warnings.append)

    session._running.set()
    session._sample_loop()

    assert attempts["count"] == 3
    assert warnings == ["Recording bridge sample iteration failed: sample boom"]

# ---------------------------------------------------------------------------
# Motion source loading / health helpers
# ---------------------------------------------------------------------------

def test_load_motion_sources_uses_runtime_imports(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    fake_damiao = SimpleNamespace(
        motors=SimpleNamespace(get_pos=lambda axis: {"yaw": 1.0, "pitch": 2.0, "roll": 3.0}[axis])
    )
    fake_lift = SimpleNamespace(
        lift=SimpleNamespace(get_position=lambda: 12345),
        pulse_to_mm=lambda pulses: pulses / 10000.0,
    )
    monkeypatch.setitem(sys.modules, "damiao", fake_damiao)
    monkeypatch.setitem(sys.modules, "lift", fake_lift)

    session = _build_session(tmp_path)
    motors, lift, pulse_to_mm = session._load_motion_sources()

    assert motors.get_pos("yaw") == 1.0
    assert lift.get_position() == 12345
    assert pulse_to_mm(10000) == 1.0


def test_is_sidecar_alive_returns_false_when_poll_raises(tmp_path: Path) -> None:
    session = _build_session(tmp_path)
    session._sidecar_proc = SimpleNamespace(poll=lambda: (_ for _ in ()).throw(OSError("reaped")))

    assert session.is_sidecar_alive() is False


def test_is_healthy_true_when_disabled(tmp_path: Path) -> None:
    session = _build_session(tmp_path)
    session._config = BridgeConfig(enabled=False)

    assert session.enabled is False
    assert session.is_healthy() is True


# ---------------------------------------------------------------------------
# start() / close() lifecycle
# ---------------------------------------------------------------------------

def test_start_noop_when_disabled(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    session = _build_session_cfg(tmp_path, enabled=False)
    infos: list[str] = []
    monkeypatch.setattr(bridge_module, "_log_info", infos.append)

    assert session.start() is True
    assert session._running.is_set() is False
    assert infos == ["Recording bridge disabled by configuration"]


def test_start_noop_when_already_running(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    session = _build_session_cfg(tmp_path)
    session._running.set()
    warnings: list[str] = []
    monkeypatch.setattr(bridge_module, "_log_warning", warnings.append)

    assert session.start() is True
    assert warnings == ["Recording bridge already running"]


def test_start_success_path(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    session = _build_session_cfg(tmp_path)
    started = {"server": 0, "sidecar": 0, "threads": 0}
    session._start_server = lambda: started.__setitem__("server", started["server"] + 1)
    session._start_sidecar = lambda: started.__setitem__("sidecar", started["sidecar"] + 1)
    session._start_threads = lambda: started.__setitem__("threads", started["threads"] + 1)
    session._client_ready.set()

    assert session.start() is True
    assert started == {"server": 1, "sidecar": 1, "threads": 1}
    assert session.is_running() is True


def test_start_fails_when_sidecar_never_connects(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    session = _build_session_cfg(tmp_path)
    session._start_server = lambda: None
    session._start_sidecar = lambda: None
    session._start_threads = lambda: None
    monkeypatch.setattr(session._client_ready, "wait", lambda timeout: False)
    errors: list[str] = []
    monkeypatch.setattr(bridge_module, "_log_error", errors.append)

    assert session.start() is False
    assert session._running.is_set() is False  # close() ran inside start()
    assert errors == ["Recording bridge sidecar failed to connect to unix socket"]


def test_start_cleans_up_when_server_start_raises(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    session = _build_session_cfg(tmp_path)
    session._start_server = lambda: (_ for _ in ()).throw(RuntimeError("bind failed"))
    errors: list[str] = []
    monkeypatch.setattr(bridge_module, "_log_error", errors.append)

    assert session.start() is False
    assert session._running.is_set() is False
    assert errors == ["Failed to start recording bridge: bind failed"]


def test_close_closes_sockets_and_joins_threads(tmp_path: Path) -> None:
    session = _build_session_cfg(tmp_path)

    class _RaisingSocket:
        def close(self) -> None:
            raise OSError("already closed")

    class _AliveThread:
        def __init__(self) -> None:
            self.joined: list[Any] = []

        def is_alive(self) -> bool:
            return True

        def join(self, timeout: float = None) -> None:
            self.joined.append(timeout)

    session._running.set()
    with session._client_lock:
        session._client_socket = _RaisingSocket()
        session._client_ready.set()
    session._server_socket = _RaisingSocket()
    session._sidecar_proc = None
    accept_thread = _AliveThread()
    sample_thread = _AliveThread()
    session._accept_thread = accept_thread
    session._sample_thread = sample_thread
    session._cleanup_socket_path = lambda: None
    session._log_recent_sidecar_output = lambda: None

    session.close()

    assert session._client_socket is None
    assert session._server_socket is None
    assert session._accept_thread is None
    assert session._sample_thread is None
    assert accept_thread.joined == [1.5]
    assert sample_thread.joined == [1.5]


# ---------------------------------------------------------------------------
# Server / sidecar / thread spawning
# ---------------------------------------------------------------------------

def test_start_server_binds_unix_socket(tmp_path: Path) -> None:
    sock_path = _short_sock_path()
    session = _build_session_cfg(tmp_path, socket_path=sock_path)
    try:
        session._start_server()

        assert session._server_socket is not None
        assert Path(sock_path).exists()
    finally:
        if session._server_socket is not None:
            session._server_socket.close()
        os.unlink(sock_path)


def test_start_server_logs_chmod_failure(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    sock_path = _short_sock_path()
    session = _build_session_cfg(tmp_path, socket_path=sock_path)
    monkeypatch.setattr(bridge_module.os, "chmod", lambda path, mode: (_ for _ in ()).throw(OSError("chmod denied")))
    warnings: list[str] = []
    monkeypatch.setattr(bridge_module, "_log_warning", warnings.append)
    try:
        session._start_server()

        assert warnings == ["Failed to restrict bridge socket permissions: chmod denied"]
        assert session._server_socket is not None
    finally:
        if session._server_socket is not None:
            session._server_socket.close()
        os.unlink(sock_path)


def test_start_sidecar_raises_when_script_missing(tmp_path: Path) -> None:
    session = _build_session_cfg(tmp_path)

    with pytest.raises(FileNotFoundError):
        session._start_sidecar()


def test_start_sidecar_spawns_process_with_env(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    script = tmp_path / "ros_bridge_py2" / "gimbal_lift_bridge" / "scripts" / "gimbal_lift_bridge_node.py"
    script.parent.mkdir(parents=True)
    script.write_text("#!/usr/bin/env python2\n", encoding="utf-8")
    session = _build_session_cfg(tmp_path)
    captured: dict[str, Any] = {}

    def fake_popen(cmd: Any, **kwargs: Any) -> Any:
        captured.update(cmd=cmd, kwargs=kwargs)
        return SimpleNamespace(pid=555)

    monkeypatch.setattr(bridge_module.subprocess, "Popen", fake_popen)

    session._start_sidecar()

    assert session._sidecar_proc.pid == 555
    env = captured["kwargs"]["env"]
    assert env["SIMPLECAR_BRIDGE_SOCKET_PATH"] == session._config.socket_path
    assert env["SIMPLECAR_BRIDGE_GIMBAL_TOPIC"] == session._config.gimbal_topic
    assert env["SIMPLECAR_BRIDGE_LIFT_TOPIC"] == session._config.lift_topic
    assert env.get("PYTHONUNBUFFERED") == "1"
    assert captured["kwargs"]["cwd"] == str(tmp_path)
    shell = captured["cmd"][2]
    assert "python2.7" in shell
    assert str(script) in shell
    assert session._sidecar_log_path.exists()
    assert captured["kwargs"]["stdout"].closed is True  # parent handle closed after spawn


def test_start_threads_launches_daemon_threads(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    session = _build_session_cfg(tmp_path)
    created: list[Any] = []

    class _FakeThread:
        def __init__(self, target: Any = None, name: str = "", daemon: bool = False) -> None:
            created.append((name, daemon))

        def start(self) -> None:
            pass

    monkeypatch.setattr(bridge_module.threading, "Thread", _FakeThread)

    session._start_threads()

    assert created == [("simplecar-bridge-accept", True), ("simplecar-bridge-sample", True)]


# ---------------------------------------------------------------------------
# Accept loop / sample loop
# ---------------------------------------------------------------------------

def test_accept_loop_handles_client_lifecycle(tmp_path: Path) -> None:
    session = _build_session_cfg(tmp_path)
    session._running.set()

    class _FakeServer:
        def __init__(self) -> None:
            self._step = 0

        def accept(self) -> Any:
            self._step += 1
            if self._step == 1:
                return _FakeClient(), "addr"
            if self._step == 2:
                return _FakeClient(), "addr2"
            raise socket.timeout()

    server = _FakeServer()
    session._server_socket = server
    sentinel = _FakeClient()

    thread = threading.Thread(target=session._accept_loop)
    thread.start()
    try:
        deadline = time.time() + 3.0
        while not session._client_ready.is_set() and time.time() < deadline:
            time.sleep(0.01)
        assert session._client_ready.is_set()
        first = session._client_socket

        # swap the current client so the inner loop exits and accepts the next one
        with session._client_lock:
            session._client_socket = sentinel

        deadline = time.time() + 3.0
        while time.time() < deadline:
            with session._client_lock:
                current = session._client_socket
            if current is not first and current is not sentinel:
                break
            time.sleep(0.01)

        assert sentinel.closed is True  # replaced client was closed by the loop
        assert session._client_socket is not first
    finally:
        session._running.clear()
        thread.join(timeout=3.0)


def test_accept_loop_breaks_on_oserror(tmp_path: Path) -> None:
    session = _build_session_cfg(tmp_path)
    session._running.set()

    class _BrokenServer:
        def accept(self) -> Any:
            raise OSError("socket closed")

    session._server_socket = _BrokenServer()

    session._accept_loop()  # must return without hanging


def test_sample_loop_success_path(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    session = _build_session_cfg(tmp_path, sample_rate_hz=200.0)
    sent: list[Any] = []

    def fake_send(sample: Any) -> None:
        sent.append(sample)
        session._running.clear()

    session._build_sample = lambda ts: {"sample_ts_wall": ts}
    session._send_sample = fake_send
    session._running.set()

    session._sample_loop()

    assert len(sent) == 1


def test_build_sample_computes_velocities(tmp_path: Path) -> None:
    session = _build_session(tmp_path)
    session._load_motion_sources = lambda: (
        SimpleNamespace(get_pos=lambda axis: {"yaw": 10.0, "pitch": 20.0, "roll": 30.0}[axis]),
        SimpleNamespace(get_position=lambda: 100000),
        lambda pulses: pulses / 10000.0,
    )

    first = session._build_sample(100.0)

    assert first["yaw_vel_deg_s"] == 0.0
    assert first["lift_vel_mm_s"] == 0.0

    second = session._build_sample(102.0)

    assert second["yaw_deg"] == 10.0
    assert second["yaw_vel_deg_s"] == 0.0
    assert second["lift_mm"] == 10.0

    session._load_motion_sources = lambda: (
        SimpleNamespace(get_pos=lambda axis: {"yaw": 12.0, "pitch": 20.0, "roll": 30.0}[axis]),
        SimpleNamespace(get_position=lambda: 100000),
        lambda pulses: pulses / 10000.0,
    )
    third = session._build_sample(103.0)

    assert third["yaw_vel_deg_s"] == pytest.approx(2.0)


def test_send_sample_returns_when_client_not_ready(tmp_path: Path) -> None:
    session = _build_session(tmp_path)
    session._client_ready.clear()

    session._send_sample({"a": 1})  # no payload, no error


def test_send_sample_returns_when_client_none(tmp_path: Path) -> None:
    session = _build_session(tmp_path)
    session._client_ready.set()
    with session._client_lock:
        session._client_socket = None

    session._send_sample({"a": 1})  # no error


def test_send_sample_handles_send_failure(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    session = _build_session(tmp_path)

    class _BrokenClient:
        def sendall(self, data: Any) -> None:
            raise OSError("broken pipe")

        def close(self) -> None:
            pass

    session._client_ready.set()
    with session._client_lock:
        session._client_socket = _BrokenClient()
    warnings: list[str] = []
    monkeypatch.setattr(bridge_module, "_log_warning", warnings.append)

    session._send_sample({"a": 1})

    assert warnings == ["Recording bridge sample send failed: broken pipe"]
    assert session._client_socket is None
    assert session._client_ready.is_set() is False


# ---------------------------------------------------------------------------
# Sidecar process teardown
# ---------------------------------------------------------------------------

def test_stop_sidecar_process_noop_when_none(tmp_path: Path) -> None:
    session = _build_session(tmp_path)
    session._sidecar_proc = None

    session._stop_sidecar_process()  # no error


def test_stop_sidecar_process_falls_back_when_getpgid_fails(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    session = _build_session(tmp_path)
    proc = _FakeProc(pid=777)
    session._sidecar_proc = proc
    monkeypatch.setattr(
        bridge_module.os, "getpgid", lambda pid: (_ for _ in ()).throw(OSError("no such process")), raising=False
    )

    session._stop_sidecar_process()

    assert proc.signals == [signal.SIGINT]
    assert proc.wait_calls == [2.0]
    assert session._sidecar_proc is None


def test_stop_sidecar_process_escalates_on_wait_timeout(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    session = _build_session(tmp_path)

    class _StubbornProc:
        def __init__(self) -> None:
            self.pid = 888
            self.waits = 0
            self.signals: list[Any] = []

        def wait(self, timeout: float = None) -> Any:
            self.waits += 1
            if self.waits <= 2:
                raise subprocess.TimeoutExpired(cmd="x", timeout=timeout)
            return 0

        def send_signal(self, sig: Any) -> None:
            self.signals.append(sig)

    proc = _StubbornProc()
    session._sidecar_proc = proc
    signals_sent: list[Any] = []
    monkeypatch.setattr(bridge_module.os, "getpgid", lambda pid: pid, raising=False)
    monkeypatch.setattr(bridge_module.os, "killpg", lambda pgid, sig: signals_sent.append(sig), raising=False)

    session._stop_sidecar_process()

    assert signals_sent == [signal.SIGINT, signal.SIGTERM, getattr(signal, "SIGKILL", signal.SIGTERM)]
    assert proc.waits == 3
    assert session._sidecar_proc is None


def test_stop_sidecar_process_reaps_on_killpg_error(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    session = _build_session(tmp_path)
    polled = {"count": 0}
    proc = SimpleNamespace(pid=999, poll=lambda: polled.__setitem__("count", polled["count"] + 1) or None)
    session._sidecar_proc = proc
    monkeypatch.setattr(bridge_module.os, "getpgid", lambda pid: pid, raising=False)
    monkeypatch.setattr(
        bridge_module.os, "killpg", lambda pgid, sig: (_ for _ in ()).throw(OSError("no process group"))
    )

    session._stop_sidecar_process()

    assert polled["count"] == 1
    assert session._sidecar_proc is None


# ---------------------------------------------------------------------------
# Socket cleanup / sidecar log tail / config resolution
# ---------------------------------------------------------------------------

def test_cleanup_socket_path_logs_oserror(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    session = _build_session_cfg(tmp_path)
    socket_path = tmp_path / "b.sock"
    socket_path.write_text("stale", encoding="utf-8")
    session._config.socket_path = str(socket_path)
    monkeypatch.setattr(bridge_module.os, "unlink", lambda path: (_ for _ in ()).throw(OSError("permission denied")))
    warnings: list[str] = []
    monkeypatch.setattr(bridge_module, "_log_warning", warnings.append)

    session._cleanup_socket_path()

    assert warnings == ["Failed to remove stale bridge socket: permission denied"]


def test_cleanup_socket_path_removes_stale_file(tmp_path: Path) -> None:
    session = _build_session_cfg(tmp_path)
    socket_path = tmp_path / "b.sock"
    socket_path.write_text("stale", encoding="utf-8")
    session._config.socket_path = str(socket_path)

    session._cleanup_socket_path()

    assert socket_path.exists() is False


def test_log_recent_sidecar_output_reads_tail(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    session = _build_session(tmp_path)
    session._sidecar_log_path.parent.mkdir(parents=True)
    session._sidecar_log_path.write_text("\n".join(f"line{i}" for i in range(10)), encoding="utf-8")
    infos: list[str] = []
    monkeypatch.setattr(bridge_module, "_log_info", infos.append)

    session._log_recent_sidecar_output()

    assert infos[0] == "Recent gimbal_lift_bridge sidecar log tail:"
    assert infos[1] == "  line2"
    assert len(infos) == 9  # header + last 8 lines


def test_log_recent_sidecar_output_handles_read_error(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    session = _build_session(tmp_path)
    session._sidecar_log_path.parent.mkdir(parents=True)
    session._sidecar_log_path.write_text("x", encoding="utf-8")
    monkeypatch.setattr(Path, "read_text", lambda self, **kwargs: (_ for _ in ()).throw(OSError("boom")))
    warnings: list[str] = []
    monkeypatch.setattr(bridge_module, "_log_warning", warnings.append)

    session._log_recent_sidecar_output()

    assert warnings == ["Failed to read sidecar log: boom"]


def test_resolve_sample_rate_hz_default_and_override(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("SIMPLECAR_RECORD_BRIDGE_HZ", raising=False)
    assert _resolve_sample_rate_hz() == DEFAULT_RATE_HZ

    monkeypatch.setenv("SIMPLECAR_RECORD_BRIDGE_HZ", "123.5")
    assert _resolve_sample_rate_hz() == 123.5

    warnings: list[str] = []
    monkeypatch.setattr(bridge_module, "_log_warning", warnings.append)
    monkeypatch.setenv("SIMPLECAR_RECORD_BRIDGE_HZ", "abc")
    assert _resolve_sample_rate_hz() == DEFAULT_RATE_HZ
    assert warnings == [f"Invalid SIMPLECAR_RECORD_BRIDGE_HZ='abc'; using default {DEFAULT_RATE_HZ}"]


def test_resolve_bridge_config_uses_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SIMPLECAR_RECORD_BRIDGE_ENABLED", "true")
    monkeypatch.setenv("SIMPLECAR_RECORD_BRIDGE_SOCKET", "/tmp/custom.sock")
    monkeypatch.setenv("SIMPLECAR_RECORD_GIMBAL_TOPIC", "/gimbal")
    monkeypatch.setenv("SIMPLECAR_RECORD_LIFT_TOPIC", "/lift")
    monkeypatch.setenv("SIMPLECAR_RECORD_BRIDGE_HZ", "30")

    config = resolve_bridge_config()

    assert config.enabled is True
    assert config.socket_path == "/tmp/custom.sock"
    assert config.gimbal_topic == "/gimbal"
    assert config.lift_topic == "/lift"
    assert config.sample_rate_hz == 30.0


def test_resolve_bridge_config_defaults_disabled(monkeypatch: pytest.MonkeyPatch) -> None:
    for var in (
        "SIMPLECAR_RECORD_BRIDGE_ENABLED",
        "SIMPLECAR_RECORD_BRIDGE_SOCKET",
        "SIMPLECAR_RECORD_GIMBAL_TOPIC",
        "SIMPLECAR_RECORD_LIFT_TOPIC",
        "SIMPLECAR_RECORD_BRIDGE_HZ",
    ):
        monkeypatch.delenv(var, raising=False)

    config = resolve_bridge_config()

    assert config.enabled is False
    assert config.socket_path == DEFAULT_SOCKET_PATH
    assert config.sample_rate_hz == DEFAULT_RATE_HZ


# ---------------------------------------------------------------------------
# Remaining defensive branches
# ---------------------------------------------------------------------------

def test_is_sidecar_alive_false_when_no_proc(tmp_path: Path) -> None:
    session = _build_session(tmp_path)
    session._sidecar_proc = None

    assert session.is_sidecar_alive() is False


def test_accept_loop_tolerates_socket_timeout(tmp_path: Path) -> None:
    session = _build_session_cfg(tmp_path)
    session._running.set()

    class _TimeoutServer:
        def accept(self) -> Any:
            raise socket.timeout()

    session._server_socket = _TimeoutServer()

    def run_loop() -> None:
        session._accept_loop()

    thread = threading.Thread(target=run_loop)
    thread.start()
    time.sleep(0.1)
    session._running.clear()
    thread.join(timeout=3.0)


def test_accept_loop_tolerates_close_error_when_replacing_client(tmp_path: Path) -> None:
    session = _build_session_cfg(tmp_path)
    session._running.set()

    class _CloseErrorClient:
        def __init__(self) -> None:
            self.closed = False

        def settimeout(self, timeout: float) -> None:
            pass

        def close(self) -> None:
            self.closed = True
            raise OSError("already closed")

    class _TwoClientServer:
        def __init__(self) -> None:
            self._step = 0

        def accept(self) -> Any:
            self._step += 1
            return _CloseErrorClient(), "addr"

    server = _TwoClientServer()
    session._server_socket = server
    first = _CloseErrorClient()

    def run_loop() -> None:
        session._accept_loop()

    thread = threading.Thread(target=run_loop)
    thread.start()
    try:
        deadline = time.time() + 3.0
        while not session._client_ready.is_set() and time.time() < deadline:
            time.sleep(0.01)

        # swap current client so the loop accepts a second one and closes the first
        with session._client_lock:
            session._client_socket = first

        deadline = time.time() + 3.0
        while time.time() < deadline:
            with session._client_lock:
                current = session._client_socket
            if current is not first:
                break
            time.sleep(0.01)
    finally:
        session._running.clear()
        thread.join(timeout=3.0)


def test_send_sample_tolerates_close_error_after_send_failure(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    session = _build_session(tmp_path)

    class _BrokenClient:
        def sendall(self, data: Any) -> None:
            raise OSError("broken pipe")

        def close(self) -> None:
            raise OSError("close boom")

    session._client_ready.set()
    with session._client_lock:
        session._client_socket = _BrokenClient()
    warnings: list[str] = []
    monkeypatch.setattr(bridge_module, "_log_warning", warnings.append)

    session._send_sample({"a": 1})

    assert warnings == ["Recording bridge sample send failed: broken pipe"]
    assert session._client_socket is None


def test_stop_sidecar_process_terminate_fallback_without_killpg(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    session = _build_session(tmp_path)

    class _StubbornProc:
        def __init__(self) -> None:
            self.pid = 1010
            self.waits = 0
            self.actions: list[Any] = []

        def wait(self, timeout: float = None) -> Any:
            self.waits += 1
            if self.waits == 1:
                raise subprocess.TimeoutExpired(cmd="x", timeout=timeout)
            return 0

        def send_signal(self, sig: Any) -> None:
            self.actions.append(("send_signal", sig))

        def terminate(self) -> None:
            self.actions.append("terminate")

        def kill(self) -> None:
            self.actions.append("kill")

    proc = _StubbornProc()
    session._sidecar_proc = proc
    monkeypatch.setattr(bridge_module.os, "getpgid", lambda pid: (_ for _ in ()).throw(OSError("gone")), raising=False)

    session._stop_sidecar_process()

    # SIGINT via send_signal, then SIGTERM via terminate (no killpg available when pgid is None)
    assert proc.actions == [("send_signal", signal.SIGINT), "terminate"]
    assert proc.waits == 2
    assert session._sidecar_proc is None


def test_log_recent_sidecar_output_returns_when_log_empty(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    session = _build_session(tmp_path)
    session._sidecar_log_path.parent.mkdir(parents=True)
    session._sidecar_log_path.write_text("", encoding="utf-8")
    infos: list[str] = []
    monkeypatch.setattr(bridge_module, "_log_info", infos.append)

    session._log_recent_sidecar_output()

    assert infos == []


def test_stop_sidecar_process_kill_fallback_without_killpg(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    session = _build_session(tmp_path)

    class _StubbornProc:
        def __init__(self) -> None:
            self.pid = 1011
            self.waits = 0
            self.actions: list[Any] = []

        def wait(self, timeout: float = None) -> Any:
            self.waits += 1
            if self.waits <= 2:
                raise subprocess.TimeoutExpired(cmd="x", timeout=timeout)
            return 0

        def send_signal(self, sig: Any) -> None:
            self.actions.append(("send_signal", sig))

        def terminate(self) -> None:
            self.actions.append("terminate")

        def kill(self) -> None:
            self.actions.append("kill")

    proc = _StubbornProc()
    session._sidecar_proc = proc
    monkeypatch.setattr(bridge_module.os, "getpgid", lambda pid: (_ for _ in ()).throw(OSError("gone")), raising=False)

    session._stop_sidecar_process()

    assert proc.actions == [
        ("send_signal", signal.SIGINT),
        "terminate",
        "kill",
    ]
    assert proc.waits == 3
    assert session._sidecar_proc is None
