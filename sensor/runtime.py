#!/usr/bin/env python3
"""
Runtime helpers for sensor process execution and cleanup.
"""

from __future__ import annotations

import os
import shlex
import signal
import subprocess
from pathlib import Path
from typing import TYPE_CHECKING, Dict, List, Optional

from .utils import _log_info, _log_warning

if TYPE_CHECKING:
    from .core import SensorManagerV2


class SensorRuntime:
    """Encapsulates subprocess execution and residual cleanup helpers."""

    def __init__(self, owner: "SensorManagerV2"):
        self._owner = owner

    def cmd(self, cmd: List[str], pipe: bool = False) -> Optional[subprocess.Popen]:
        if self._owner.is_closing_or_closed():
            _log_warning("Refusing to spawn sensor subprocess while manager is closing")
            return None
        try:
            kwargs = {}
            if hasattr(os, "setsid"):
                kwargs["preexec_fn"] = os.setsid
            if pipe:
                kwargs["stdout"] = subprocess.PIPE
                kwargs["stderr"] = subprocess.PIPE
            else:
                kwargs["stdout"] = subprocess.DEVNULL
                kwargs["stderr"] = subprocess.DEVNULL
            return subprocess.Popen(cmd, **kwargs)
        except Exception as e:
            _log_warning(f"Failed to spawn sensor subprocess {' '.join(cmd)}: {e}")
            return None

    def kill(self, proc: subprocess.Popen, name: str = "") -> None:
        if proc is None:
            return

        try:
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

            os.killpg(pgid, signal.SIGKILL)
            proc.wait(timeout=1)
        except OSError as e:
            _log_warning(f"[{name}] stop failed: {e}")

    def shutdown_expected_nodes(self, expected_nodes: List[str]) -> None:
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

    def limited_cleanup(self) -> Dict[str, bool]:
        cleanup_parts = []
        for pattern in self._owner.LIMITED_CLEANUP_PATTERNS:
            quoted_pattern = shlex.quote(pattern)
            cleanup_parts.append(f"pkill -15 -f {quoted_pattern} 2>/dev/null || true")
        if not cleanup_parts:
            return {"ok": True, "timed_out": False, "forced_kill": False}

        proc = None
        try:
            popen_kwargs = {"stdout": subprocess.PIPE, "stderr": subprocess.PIPE}
            if hasattr(os, "setsid"):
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
                if hasattr(os, "getpgid") and hasattr(os, "killpg"):
                    os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
                else:
                    proc.terminate()
                proc.communicate(timeout=2)
                return {"ok": False, "timed_out": True, "forced_kill": False}
            except (subprocess.TimeoutExpired, OSError):
                try:
                    if hasattr(os, "getpgid") and hasattr(os, "killpg"):
                        os.killpg(os.getpgid(proc.pid), kill_signal)
                    else:
                        proc.kill()
                    proc.communicate(timeout=1)
                except (subprocess.TimeoutExpired, OSError):
                    pass
                return {"ok": False, "timed_out": True, "forced_kill": True}

    def rosrun(self, pkg: str, launch: str) -> Optional[subprocess.Popen]:
        workspace_setup = Path(self._owner.workspace).resolve().parent / "devel" / "setup.bash"
        cmd = (
            f"source {shlex.quote(self._owner.ros_path)} && "
            f"source {shlex.quote(str(workspace_setup))} && "
            f"roslaunch {shlex.quote(pkg)} {shlex.quote(launch)}"
        )
        proc = self.cmd(["bash", "-c", cmd])
        if proc:
            _log_info(f"  [{pkg}/{launch}] PID: {proc.pid}")
        return proc
