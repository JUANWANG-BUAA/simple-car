#!/usr/bin/env python3
"""
Runtime helpers for sensor process execution and cleanup.
"""

from __future__ import annotations

import os
import shlex
import signal
import subprocess
import sys
from pathlib import Path
from typing import TYPE_CHECKING, Any, Iterable

from .utils import _log_info, _log_warning

if TYPE_CHECKING:
    from .core import SensorManagerV2


class SensorRuntime:
    """Encapsulates subprocess execution and residual cleanup helpers."""

    def __init__(self, owner: "SensorManagerV2") -> None:
        self._owner: "SensorManagerV2" = owner

    def cmd(
        self,
        cmd: list[str],
        pipe: bool = False,
        log_path: Path | None = None,
    ) -> subprocess.Popen[Any] | None:
        if self._owner.is_closing_or_closed():
            _log_warning("Refusing to spawn sensor subprocess while manager is closing")
            return None
        log_handle = None
        try:
            kwargs: dict[str, Any] = {}
            if sys.platform != "win32" and hasattr(os, "setsid"):
                kwargs["preexec_fn"] = os.setsid
            if log_path is not None:
                log_path.parent.mkdir(parents=True, exist_ok=True)
                log_handle = open(log_path, "ab")
                kwargs["stdout"] = log_handle
                kwargs["stderr"] = subprocess.STDOUT
            elif pipe:
                kwargs["stdout"] = subprocess.PIPE
                kwargs["stderr"] = subprocess.PIPE
            else:
                kwargs["stdout"] = subprocess.DEVNULL
                kwargs["stderr"] = subprocess.DEVNULL
            return subprocess.Popen(cmd, **kwargs)
        except Exception as e:
            _log_warning(f"Failed to spawn sensor subprocess {' '.join(cmd)}: {e}")
            return None
        finally:
            if log_handle is not None:
                log_handle.close()

    def kill(self, proc: subprocess.Popen[Any] | None, name: str = "") -> None:
        if proc is None:
            return

        try:
            if sys.platform == "win32" or not (hasattr(os, "getpgid") and hasattr(os, "killpg")):
                proc.terminate()
                try:
                    proc.wait(timeout=2)
                    return
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait(timeout=1)
                    return

            pgid = os.getpgid(proc.pid)
            _log_info(f"Stopping [{name}] PID: {proc.pid}, PGID: {pgid}")

            os.killpg(pgid, signal.SIGINT)
            try:
                proc.wait(timeout=2)
                return
            except subprocess.TimeoutExpired:
                pass

            os.killpg(pgid, signal.SIGTERM)
            try:
                proc.wait(timeout=2)
                return
            except subprocess.TimeoutExpired:
                pass

            kill_signal = getattr(signal, "SIGKILL", signal.SIGTERM)
            os.killpg(pgid, kill_signal)
            try:
                proc.wait(timeout=1)
            except subprocess.TimeoutExpired:
                _log_warning(f"[{name}] process {proc.pid} did not exit after SIGKILL")
        except OSError as e:
            _log_warning(f"[{name}] stop failed: {e}")
            # Reap the child in case it already exited to avoid a zombie.
            proc.poll()

    def shutdown_expected_nodes(self, expected_nodes: list[str]) -> None:
        try:
            current_nodes = set(self._owner._ros_query.list_node_names())
        except Exception as e:
            _log_warning(f"Failed to list residual ROS nodes during stop: {e}")
            return

        for node_name in expected_nodes:
            if node_name not in current_nodes:
                continue
            try:
                if self._owner._ros_query.shutdown_node(
                    node_name, reason="sensor stop requested by SimpleCar"
                ):
                    _log_info(f"Requested ROS shutdown for residual node {node_name}")
                else:
                    _log_warning(f"Failed to request ROS shutdown for residual node {node_name}")
            except Exception as e:
                _log_warning(f"ROS shutdown request for residual node {node_name} failed: {e}")

    def limited_cleanup(self) -> dict[str, bool]:
        cleanup_parts: list[str] = []
        # Restrict pkill to the current user so other sessions' processes survive.
        user_scope = f" -u {os.getuid()}" if (sys.platform != "win32" and hasattr(os, "getuid")) else ""
        for pattern in self._owner.LIMITED_CLEANUP_PATTERNS:
            quoted_pattern = shlex.quote(pattern)
            cleanup_parts.append(f"pkill -15{user_scope} -f {quoted_pattern} 2>/dev/null || true")
        if not cleanup_parts:
            return {"ok": True, "timed_out": False, "forced_kill": False}

        proc: subprocess.Popen[Any] | None = None
        try:
            popen_kwargs: dict[str, Any] = {"stdout": subprocess.PIPE, "stderr": subprocess.PIPE}
            if sys.platform != "win32" and hasattr(os, "setsid"):
                popen_kwargs["preexec_fn"] = os.setsid
            proc = subprocess.Popen(["bash", "-c", "\n".join(cleanup_parts)], **popen_kwargs)
            proc.communicate(timeout=10)
            return {"ok": True, "timed_out": False, "forced_kill": False}
        except subprocess.TimeoutExpired:
            _log_warning("Limited cleanup timed out after 10s")
            if proc is None:
                return {"ok": False, "timed_out": True, "forced_kill": False}
            kill_signal = getattr(signal, "SIGKILL", signal.SIGTERM)
            try:
                if sys.platform != "win32" and hasattr(os, "getpgid") and hasattr(os, "killpg"):
                    os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
                else:
                    proc.terminate()
                proc.communicate(timeout=2)
                return {"ok": False, "timed_out": True, "forced_kill": False}
            except (subprocess.TimeoutExpired, OSError):
                try:
                    if sys.platform != "win32" and hasattr(os, "getpgid") and hasattr(os, "killpg"):
                        os.killpg(os.getpgid(proc.pid), kill_signal)
                    else:
                        proc.kill()
                    proc.communicate(timeout=1)
                except (subprocess.TimeoutExpired, OSError):
                    pass
                return {"ok": False, "timed_out": True, "forced_kill": True}

    def ros_setup_command(self) -> str:
        workspace_setup = self.workspace_setup_path()
        return (
            f"source {shlex.quote(self._owner.ros_path)} && "
            f"source {shlex.quote(str(workspace_setup))}"
        )

    def workspace_setup_path(self) -> Path:
        return Path(self._owner.workspace).expanduser().resolve().parent / "devel" / "setup.bash"

    def validate_ros_environment(self, packages: Iterable[str]) -> str | None:
        ros_path = Path(self._owner.ros_path).expanduser()
        if ros_path.suffix != ".bash":
            return (
                f"ROS setup path must be a bash setup script because SimpleCar launches "
                f"ROS with bash; got {self._owner.ros_path}"
            )
        if not ros_path.exists():
            return f"ROS setup script does not exist: {self._owner.ros_path}"

        workspace_setup = self.workspace_setup_path()
        if not workspace_setup.exists():
            return f"Catkin workspace setup script does not exist: {workspace_setup}"

        setup_cmd = self.ros_setup_command()
        for package in sorted(set(packages)):
            try:
                result = subprocess.run(
                    ["bash", "-c", f"{setup_cmd} && rospack find {shlex.quote(package)}"],
                    capture_output=True,
                    text=True,
                    timeout=5,
                )
            except subprocess.TimeoutExpired:
                return f"Timed out while checking ROS package '{package}' visibility"
            if result.returncode != 0:
                stderr = (result.stderr or result.stdout or "").strip()
                detail = f": {stderr}" if stderr else ""
                return f"ROS package '{package}' is not visible after sourcing workspace{detail}"
        return None

    def process_log_path(self, name: str) -> Path:
        safe_name = "".join(ch if ch.isalnum() or ch in ("-", "_") else "_" for ch in name)
        # Anchor at the project root so the path is independent of the CWD.
        project_root = Path(__file__).resolve().parents[1]
        return project_root / "log_file" / "sensor_processes" / f"{safe_name}.log"

    def rosrun(self, pkg: str, launch: str, name: str | None = None) -> subprocess.Popen[Any] | None:
        cmd = (
            f"{self.ros_setup_command()} && "
            f"roslaunch {shlex.quote(pkg)} {shlex.quote(launch)}"
        )
        log_path = self.process_log_path(name or f"{pkg}_{launch}")
        try:
            proc = self.cmd(["bash", "-c", cmd], log_path=log_path)
        except TypeError as exc:
            # 兼容注入的旧签名 cmd 实现（如测试替身未声明 log_path 参数）
            if "log_path" not in str(exc):
                raise
            proc = self.cmd(["bash", "-c", cmd])
        if proc:
            _log_info(f"  [{pkg}/{launch}] PID: {proc.pid} log={log_path}")
        return proc
