#!/usr/bin/env python3
"""Recording-session bridge for gimbal/lift ROS publishing."""

from __future__ import annotations

from dataclasses import dataclass
import json
import os
from pathlib import Path
import socket
import signal
import subprocess
import threading
import time
from typing import Any, Callable

from .utils import _log_error, _log_info, _log_warning


DEFAULT_SOCKET_PATH = "/tmp/simplecar_gimbal_lift_bridge.sock"
DEFAULT_GIMBAL_TOPIC = "/simplecar/gimbal_attitude"
DEFAULT_LIFT_TOPIC = "/simplecar/lift_height"
DEFAULT_RATE_HZ = 50.0


@dataclass
class BridgeConfig:
    socket_path: str = DEFAULT_SOCKET_PATH
    gimbal_topic: str = DEFAULT_GIMBAL_TOPIC
    lift_topic: str = DEFAULT_LIFT_TOPIC
    sample_rate_hz: float = DEFAULT_RATE_HZ
    enabled: bool = True


class RecordingBridgeSession:
    """Unix-socket server and py2 sidecar lifecycle for record sessions."""

    def __init__(
        self,
        *,
        project_root: Path,
        py2_executable: str,
        launch_command_builder: Callable[[], str],
        config: BridgeConfig,
    ) -> None:
        self._project_root: Path = Path(project_root)
        self._py2_executable: str = py2_executable
        self._launch_command_builder: Callable[[], str] = launch_command_builder
        self._config: BridgeConfig = config
        self._server_socket: socket.socket | None = None
        self._client_socket: socket.socket | None = None
        self._accept_thread: threading.Thread | None = None
        self._sample_thread: threading.Thread | None = None
        self._sidecar_proc: subprocess.Popen[Any] | None = None
        self._sidecar_log_path: Path = (
            self._project_root / "log_file" / "sensor_processes" / "gimbal_lift_bridge_sidecar.log"
        )
        self._running: threading.Event = threading.Event()
        self._client_ready: threading.Event = threading.Event()
        self._client_lock: threading.Lock = threading.Lock()
        self._last_sample: dict[str, Any] | None = None
        self._sample_lock: threading.Lock = threading.Lock()
        self._prev_sample: dict[str, Any] | None = None

    def _load_motion_sources(self) -> tuple[Any, Any, Any]:
        from damiao import motors
        from lift import lift, pulse_to_mm

        return motors, lift, pulse_to_mm

    @property
    def enabled(self) -> bool:
        return bool(self._config.enabled)

    def is_running(self) -> bool:
        return self._running.is_set()

    def is_sidecar_alive(self) -> bool:
        proc = self._sidecar_proc
        if proc is None:
            return False
        try:
            return proc.poll() is None
        except Exception:
            return False

    def is_connected(self) -> bool:
        with self._client_lock:
            return self._client_socket is not None and self._client_ready.is_set()

    def is_healthy(self) -> bool:
        if not self.enabled:
            return True
        sample_thread = self._sample_thread
        sample_alive = sample_thread is not None and sample_thread.is_alive()
        return (
            self.is_running()
            and self.is_sidecar_alive()
            and self.is_connected()
            and sample_alive
        )

    def start(self) -> bool:
        if not self.enabled:
            _log_info("Recording bridge disabled by configuration")
            return True
        if self._running.is_set():
            _log_warning("Recording bridge already running")
            return True

        self._cleanup_socket_path()
        self._running.set()

        try:
            self._start_server()
            self._start_sidecar()
            self._start_threads()
        except Exception as exc:
            self.close()
            _log_error(f"Failed to start recording bridge: {exc}")
            return False

        if not self._client_ready.wait(timeout=10.0):
            self.close()
            _log_error("Recording bridge sidecar failed to connect to unix socket")
            return False

        _log_info("Recording bridge session started")
        return True

    def close(self) -> None:
        self._running.clear()

        with self._client_lock:
            if self._client_socket is not None:
                try:
                    self._client_socket.close()
                except OSError:
                    pass
                self._client_socket = None
            self._client_ready.clear()

        if self._server_socket is not None:
            try:
                self._server_socket.close()
            except OSError:
                pass
            self._server_socket = None

        self._stop_sidecar_process()

        for thread_name in ("_accept_thread", "_sample_thread"):
            thread = getattr(self, thread_name)
            if thread is not None and thread.is_alive():
                thread.join(timeout=1.5)
            setattr(self, thread_name, None)

        self._cleanup_socket_path()
        self._prev_sample = None
        self._last_sample = None
        self._log_recent_sidecar_output()

    def _start_server(self) -> None:
        server = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        server.bind(self._config.socket_path)
        try:
            # Restrict access so other local users cannot inject samples.
            os.chmod(self._config.socket_path, 0o600)
        except OSError as exc:
            _log_warning(f"Failed to restrict bridge socket permissions: {exc}")
        server.listen(1)
        server.settimeout(0.5)
        self._server_socket = server

    def _start_sidecar(self) -> None:
        script = (
            self._project_root
            / "ros_bridge_py2"
            / "gimbal_lift_bridge"
            / "scripts"
            / "gimbal_lift_bridge_node.py"
        )
        if not script.exists():
            raise FileNotFoundError(f"Missing py2 bridge script: {script}")

        env = os.environ.copy()
        env.setdefault("PYTHONUNBUFFERED", "1")
        env["SIMPLECAR_BRIDGE_SOCKET_PATH"] = self._config.socket_path
        env["SIMPLECAR_BRIDGE_GIMBAL_TOPIC"] = self._config.gimbal_topic
        env["SIMPLECAR_BRIDGE_LIFT_TOPIC"] = self._config.lift_topic

        ros_setup = self._launch_command_builder()
        cmd = [
            "bash",
            "-c",
            "{ros_setup} && {py2} {script}".format(
                ros_setup=ros_setup,
                py2=self._py2_executable,
                script=str(script),
            ),
        ]
        self._sidecar_log_path.parent.mkdir(parents=True, exist_ok=True)
        log_handle = open(self._sidecar_log_path, "ab")
        try:
            self._sidecar_proc = subprocess.Popen(
                cmd,
                cwd=str(self._project_root),
                env=env,
                stdout=log_handle,
                stderr=subprocess.STDOUT,
                preexec_fn=os.setsid if hasattr(os, "setsid") else None,
            )
        finally:
            # 无论 Popen 成功与否都要关闭父进程侧句柄，避免启动失败时句柄泄漏
            log_handle.close()

    def _start_threads(self) -> None:
        self._accept_thread = threading.Thread(
            target=self._accept_loop,
            name="simplecar-bridge-accept",
            daemon=True,
        )
        self._accept_thread.start()

        self._sample_thread = threading.Thread(
            target=self._sample_loop,
            name="simplecar-bridge-sample",
            daemon=True,
        )
        self._sample_thread.start()

    def _accept_loop(self) -> None:
        while self._running.is_set() and self._server_socket is not None:
            try:
                client, _addr = self._server_socket.accept()
            except socket.timeout:
                continue
            except OSError:
                break

            client.settimeout(0.5)
            with self._client_lock:
                if self._client_socket is not None:
                    try:
                        self._client_socket.close()
                    except OSError:
                        pass
                self._client_socket = client
            self._client_ready.set()
            _log_info("Recording bridge sidecar connected")
            while self._running.is_set():
                with self._client_lock:
                    if self._client_socket is not client:
                        break
                time.sleep(0.2)

    def _sample_loop(self) -> None:
        interval = max(0.01, 1.0 / max(1.0, self._config.sample_rate_hz))
        last_warning_ts = 0.0
        while self._running.is_set():
            started = time.time()
            try:
                sample = self._build_sample(started)
                self._send_sample(sample)
            except Exception as exc:
                # Throttle warnings so a persistent failure does not spam the log.
                if started - last_warning_ts >= 5.0:
                    last_warning_ts = started
                    _log_warning(f"Recording bridge sample iteration failed: {exc}")
            elapsed = time.time() - started
            time.sleep(max(0.0, interval - elapsed))

    def _build_sample(self, sample_ts_wall: float) -> dict[str, Any]:
        motors, lift, pulse_to_mm = self._load_motion_sources()
        gimbal = {
            axis: motors.get_pos(axis) or 0.0
            for axis in ("yaw", "pitch", "roll")
        }
        lift_pulses = lift.get_position()
        lift_mm = pulse_to_mm(lift_pulses)

        prev = self._prev_sample
        if prev is None:
            yaw_vel = pitch_vel = roll_vel = lift_vel = 0.0
        else:
            dt = max(1e-6, sample_ts_wall - prev["sample_ts_wall"])
            yaw_vel = (gimbal["yaw"] - prev["yaw_deg"]) / dt
            pitch_vel = (gimbal["pitch"] - prev["pitch_deg"]) / dt
            roll_vel = (gimbal["roll"] - prev["roll_deg"]) / dt
            lift_vel = (lift_mm - prev["lift_mm"]) / dt

        sample: dict[str, Any] = {
            "sample_ts_wall": sample_ts_wall,
            "yaw_deg": float(gimbal["yaw"]),
            "pitch_deg": float(gimbal["pitch"]),
            "roll_deg": float(gimbal["roll"]),
            "yaw_vel_deg_s": float(yaw_vel),
            "pitch_vel_deg_s": float(pitch_vel),
            "roll_vel_deg_s": float(roll_vel),
            "lift_mm": float(lift_mm),
            "lift_pulses": int(lift_pulses),
            "lift_vel_mm_s": float(lift_vel),
        }
        self._prev_sample = sample
        return sample

    def _send_sample(self, sample: dict[str, Any]) -> None:
        if not self._client_ready.is_set():
            return
        payload = json.dumps(sample, separators=(",", ":")) + "\n"
        data = payload.encode("utf-8")

        with self._client_lock:
            client = self._client_socket

        if client is None:
            return

        try:
            client.sendall(data)
        except OSError as exc:
            _log_warning(f"Recording bridge sample send failed: {exc}")
            with self._client_lock:
                if self._client_socket is client:
                    try:
                        client.close()
                    except OSError:
                        pass
                    self._client_socket = None
                    self._client_ready.clear()

    def _stop_sidecar_process(self) -> None:
        proc = self._sidecar_proc
        if proc is None:
            return

        try:
            pgid = os.getpgid(proc.pid) if hasattr(os, "getpgid") else None
        except OSError:
            pgid = None

        stop_sequence: list[tuple[int, float]] = [
            (signal.SIGINT, 2.0),
            (signal.SIGTERM, 2.0),
            (getattr(signal, "SIGKILL", signal.SIGTERM), 1.0),
        ]

        try:
            for sig, timeout in stop_sequence:
                try:
                    if pgid is not None and hasattr(os, "killpg"):
                        os.killpg(pgid, sig)
                    elif sig == signal.SIGINT:
                        proc.send_signal(sig)
                    elif sig == signal.SIGTERM:
                        proc.terminate()
                    else:
                        proc.kill()
                except OSError:
                    # Reap the child in case it already exited to avoid a zombie.
                    proc.poll()
                    break

                try:
                    proc.wait(timeout=timeout)
                    return
                except subprocess.TimeoutExpired:
                    continue
        finally:
            self._sidecar_proc = None

    def _cleanup_socket_path(self) -> None:
        try:
            os.unlink(self._config.socket_path)
        except FileNotFoundError:
            return
        except OSError as exc:
            _log_warning(f"Failed to remove stale bridge socket: {exc}")

    def _log_recent_sidecar_output(self) -> None:
        if not self._sidecar_log_path.exists():
            return
        try:
            lines = self._sidecar_log_path.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError as exc:
            _log_warning(f"Failed to read sidecar log: {exc}")
            return
        if not lines:
            return
        tail = lines[-8:]
        _log_info("Recent gimbal_lift_bridge sidecar log tail:")
        for line in tail:
            _log_info(f"  {line}")


def _resolve_sample_rate_hz() -> float:
    raw = os.environ.get("SIMPLECAR_RECORD_BRIDGE_HZ", "").strip()
    if not raw:
        return DEFAULT_RATE_HZ
    try:
        return float(raw)
    except ValueError:
        _log_warning(
            f"Invalid SIMPLECAR_RECORD_BRIDGE_HZ={raw!r}; using default {DEFAULT_RATE_HZ}"
        )
        return DEFAULT_RATE_HZ


def resolve_bridge_config() -> BridgeConfig:
    enabled_raw = os.environ.get("SIMPLECAR_RECORD_BRIDGE_ENABLED", "").strip().lower()
    enabled = enabled_raw in {"1", "true", "on", "yes"}
    return BridgeConfig(
        socket_path=os.environ.get("SIMPLECAR_RECORD_BRIDGE_SOCKET", DEFAULT_SOCKET_PATH),
        gimbal_topic=os.environ.get("SIMPLECAR_RECORD_GIMBAL_TOPIC", DEFAULT_GIMBAL_TOPIC),
        lift_topic=os.environ.get("SIMPLECAR_RECORD_LIFT_TOPIC", DEFAULT_LIFT_TOPIC),
        sample_rate_hz=_resolve_sample_rate_hz(),
        enabled=enabled,
    )
