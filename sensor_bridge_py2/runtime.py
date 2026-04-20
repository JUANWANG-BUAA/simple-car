#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Minimal runtime state for the Python 2 sensor bridge skeleton.
"""

import os
import signal
import platform
import subprocess
import threading
import time

try:
    from .config import load_bridge_config
except (ImportError, ValueError):  # pragma: no cover
    from config import load_bridge_config


class BridgeRuntime(object):
    def __init__(self):
        self._config = load_bridge_config()
        self._lock = threading.RLock()
        self._started = False
        self._start_time = None
        self._recording = False
        self._record_start_time = None
        self._replaying = False
        self._replay_start_time = None
        self._replay_loop = False
        self._replay_bag_file = None
        self._roscore_proc = None

    def health(self):
        env = self._detect_environment()
        return {
            "ok": env["available"],
            "service": "sensor-bridge-py2",
            "runtime": "python2",
            "mode": env["mode"],
            "available": env["available"],
            "ros_ready": env["ros_ready"],
            "config": self._public_config(),
            "error_message": env["error_message"],
        }

    def start(self):
        env = self._detect_environment()
        if env["ros_ready"]:
            proc = self._ensure_roscore()
            if proc is None:
                return {
                    "success": False,
                    "message": "failed to start roscore",
                }
        with self._lock:
            self._started = True
            if self._start_time is None:
                self._start_time = time.time()
        return {
            "success": True,
            "message": "bridge start accepted",
        }

    def stop(self):
        self._stop_roscore()
        with self._lock:
            self._started = False
            self._start_time = None
        return {
            "success": True,
            "message": "bridge stop accepted",
        }

    def record(self):
        with self._lock:
            self._recording = True
            self._record_start_time = time.time()
            self._replaying = False
            self._replay_start_time = None
            self._replay_loop = False
            self._replay_bag_file = None
        return {
            "success": True,
            "message": "bridge record accepted",
        }

    def stop_record(self):
        with self._lock:
            self._recording = False
            self._record_start_time = None
        return {
            "success": True,
            "message": "bridge stop_record accepted",
        }

    def replay(self, bag_file=None, loop=False):
        with self._lock:
            self._replaying = True
            self._replay_start_time = time.time()
            self._replay_loop = bool(loop)
            self._replay_bag_file = bag_file
            self._recording = False
            self._record_start_time = None
        return {
            "success": True,
            "message": "bridge replay accepted",
        }

    def stop_replay(self):
        with self._lock:
            self._replaying = False
            self._replay_start_time = None
            self._replay_loop = False
            self._replay_bag_file = None
        return {
            "success": True,
            "message": "bridge stop_replay accepted",
        }

    def kill_all(self):
        self._stop_roscore()
        with self._lock:
            self._started = False
            self._start_time = None
            self._recording = False
            self._record_start_time = None
            self._replaying = False
            self._replay_start_time = None
            self._replay_loop = False
            self._replay_bag_file = None
        return {
            "success": True,
            "message": "bridge kill_all accepted",
        }

    def status(self):
        env = self._detect_environment()
        with self._lock:
            roscore_proc = self._roscore_proc
            started = self._started
            start_time = self._start_time
            recording = self._recording
            record_start_time = self._record_start_time
            replaying = self._replaying
            replay_start_time = self._replay_start_time
            replay_loop = self._replay_loop
            replay_bag_file = self._replay_bag_file

        if roscore_proc is not None and roscore_proc.poll() is not None:
            with self._lock:
                self._roscore_proc = None
                roscore_proc = None
                if env["ros_ready"]:
                    self._started = False
                    started = False

        roscore_pid = roscore_proc.pid if roscore_proc is not None else None
        roscore_pgid = self._get_pgid(roscore_pid)
        roscore_alive = bool(roscore_proc is not None and roscore_proc.poll() is None)

        roscore = {
            "pid": roscore_pid,
            "pgid": roscore_pgid,
            "name": "roscore",
            "alive": roscore_alive if env["ros_ready"] else False,
            "start_time": start_time,
        }
        if replaying:
            record_status = "replaying"
        elif recording:
            record_status = "recording"
        else:
            record_status = "idle"

        return {
            "state": {
                "mode": env["mode"],
                "available": env["available"],
                "roscore": roscore,
                "nodes": {},
                "record_status": record_status,
                "record_process": {
                    "pid": None,
                    "pgid": None,
                    "name": "record",
                    "alive": recording,
                    "start_time": record_start_time,
                },
                "replay_process": {
                    "pid": None,
                    "pgid": None,
                    "name": "replay",
                    "alive": replaying,
                    "start_time": replay_start_time,
                },
                "bag_files": [replay_bag_file] if replay_bag_file else [],
                "error_message": env["error_message"],
                "ros_nodes": [],
                "ros_topics": [],
                "system_resources": None,
                "bridge_meta": {
                    "replay_loop": replay_loop,
                    "start_requested": started,
                    "platform": env["platform"],
                    "ros_ready": env["ros_ready"],
                    "ros_master_uri": self._config["ros_master_uri"],
                    "workspace": self._config["workspace"],
                    "bag_path": self._config["bag_path"],
                    "ros_path": self._config["ros_path"],
                },
            }
        }

    def _detect_environment(self):
        ros_path = self._config["ros_path"]
        ros_ready = False
        error_message = None

        if platform.system() != "Linux":
            error_message = "bridge runtime expects Linux"
        elif not os.path.exists(ros_path):
            error_message = "ros setup script not found: %s" % ros_path
        else:
            try:
                result = subprocess.call(
                    ["bash", "-lc", "command -v roscore >/dev/null 2>&1"],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                )
                ros_ready = (result == 0)
                if not ros_ready:
                    error_message = "roscore command not found in environment"
            except Exception as exc:
                error_message = "failed to inspect ros environment: %s" % exc

        available = bool(ros_ready)
        if available:
            mode = "real"
        else:
            mode = "degraded"

        return {
            "platform": platform.system(),
            "mode": mode,
            "available": available,
            "ros_ready": ros_ready,
            "error_message": error_message,
        }

    def _ensure_roscore(self):
        with self._lock:
            if self._roscore_proc is not None and self._roscore_proc.poll() is None:
                return self._roscore_proc

            cmd = "source {ros} && roscore".format(ros=self._config["ros_path"])
            kwargs = {
                "stdout": subprocess.PIPE,
                "stderr": subprocess.PIPE,
            }
            if hasattr(os, "setsid"):
                kwargs["preexec_fn"] = os.setsid
            try:
                proc = subprocess.Popen(["bash", "-lc", cmd], **kwargs)
            except Exception:
                return None

            self._roscore_proc = proc
            self._start_time = time.time()
            return proc

    def _stop_roscore(self):
        with self._lock:
            proc = self._roscore_proc
            self._roscore_proc = None

        if proc is None:
            return
        try:
            pgid = self._get_pgid(proc.pid)
            if pgid is not None:
                os.killpg(pgid, signal.SIGINT)
            else:
                proc.terminate()
            self._wait_for_exit(proc, 2.0)
        except Exception:
            try:
                if self._get_pgid(proc.pid) is not None:
                    os.killpg(self._get_pgid(proc.pid), signal.SIGKILL)
                else:
                    proc.kill()
            except Exception:
                pass

    def _get_pgid(self, pid):
        if pid is None or not hasattr(os, "getpgid"):
            return None
        try:
            return os.getpgid(pid)
        except Exception:
            return None

    def _wait_for_exit(self, proc, timeout_seconds):
        deadline = time.time() + timeout_seconds
        while time.time() < deadline:
            if proc.poll() is not None:
                return True
            time.sleep(0.1)
        return proc.poll() is not None

    def _public_config(self):
        return {
            "workspace": self._config["workspace"],
            "bag_path": self._config["bag_path"],
            "ros_path": self._config["ros_path"],
            "ros_master_uri": self._config["ros_master_uri"],
        }
