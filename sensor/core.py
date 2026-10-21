#!/usr/bin/env python3
"""
ROS传感器节点管理器 V2 - 核心模块

特性:
- 自动检测运行环境 (Windows/macOS/Linux)
- 模拟模式：无ROS环境时提供模拟状态
- 真实模式：完整ROS传感器管理
- 统一的PID/PGID管理
- 实时状态监控
"""

from __future__ import annotations

import itertools
import os
import platform
import shlex
import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import Any, Callable, Iterator, cast

from .bridge_runtime import RecordingBridgeSession, resolve_bridge_config
from .file_browser import RecordingFileBrowser
from .models import ProcessInfo, SensorManagerState
from .ros_query import RosQueryManager
from .runtime import SensorRuntime
from .state import SensorStateView
from .updater import SensorUpdater
from .utils import _log_error, _log_info, _log_warning


class SensorManagerV2:
    """
    传感器管理器 V2

    自动检测环境，支持模拟模式:
    - Windows/macOS: 自动进入模拟模式
    - Linux无ROS: 模拟模式
    - Linux有ROS: 真实模式
    """

    SENSOR_NODES: list[tuple[str, str, str]] = [
        ("sensorgps", "sensorgpsstar", "sensorgps.launch"),
        ("camera_publisher", "opencv_camera_publisher", "camera_publisher.launch"),
        ("zed2", "zed_wrapper", "zed2.launch"),
        ("camera_compress", "opencv_camera_publisher", "camera_compress.launch"),
        ("livox", "livox_ros_driver2", "rviz_HAP.launch"),
    ]
    DUMMY_SENSOR_NODES: list[tuple[str, str, str]] = [
        ("sensorgps", "simplecar_dummy_sensors", "dummy_gps.launch"),
        ("camera_publisher", "simplecar_dummy_sensors", "dummy_camera_publisher.launch"),
        ("camera_compress", "simplecar_dummy_sensors", "dummy_camera_compress.launch"),
        ("zed2", "simplecar_dummy_sensors", "dummy_zed2.launch"),
        ("livox", "simplecar_dummy_sensors", "dummy_livox.launch"),
        ("sensor_health", "simplecar_dummy_sensors", "dummy_health.launch"),
    ]
    EXPECTED_ROLE_NODES: dict[str, list[str]] = {
        "sensors": [
            "/sensorgps",
            "/camera_publisher",
            "/zed2",
            "/camera_compress",
            "/livox",
            "/sensor_health",
        ],
        "bridge": ["/gimbal_lift_bridge"],
        "record": ["/kitti_recorder"],
        "replay": ["/rosbag_play"],
    }
    LIMITED_CLEANUP_PATTERNS: list[str] = [
        "roslaunch sensorgpsstar sensorgps.launch",
        "roslaunch opencv_camera_publisher camera_publisher.launch",
        "roslaunch zed_wrapper zed2.launch",
        "roslaunch opencv_camera_publisher camera_compress.launch",
        "roslaunch livox_ros_driver2 rviz_HAP.launch",
        "roslaunch simplecar_dummy_sensors dummy_gps.launch",
        "roslaunch simplecar_dummy_sensors dummy_camera_publisher.launch",
        "roslaunch simplecar_dummy_sensors dummy_camera_compress.launch",
        "roslaunch simplecar_dummy_sensors dummy_zed2.launch",
        "roslaunch simplecar_dummy_sensors dummy_livox.launch",
        "roslaunch simplecar_dummy_sensors dummy_health.launch",
        "roslaunch kitti_recorder recorder.launch",
        "gimbal_lift_bridge_node.py",
        "rosbag play",
    ]

    def __init__(
        self,
        workspace: str = "/home/nvidia/Documents/camera/src",
        bag_path: str = "/home/nvidia/Documents/camera/kitti_data",
        ros_path: str = "/opt/ros/melodic/setup.bash",
        profile: str = "real",
    ) -> None:
        self.workspace: str = workspace
        self.bag_path: str = bag_path
        self.ros_path: str = ros_path
        self.profile: str = profile

        try:
            os.makedirs(self.bag_path, exist_ok=True)
        except OSError as e:
            _log_warning(f"Failed to create bag directory {self.bag_path}: {e}")

        self._mode: str = self._detect_mode()
        self._available: bool = True

        self._roscore: subprocess.Popen[Any] | None = None
        self._nodes: dict[str, subprocess.Popen[Any]] = {}
        self._bag_proc: subprocess.Popen[Any] | None = None
        self._replay_proc: subprocess.Popen[Any] | None = None

        self._sim_state: dict[str, Any] = {
            'roscore': False,
            'nodes': {},
            'recording': False,
            'replaying': False,
        }

        self._lock: threading.RLock = threading.RLock()
        self._close_lock: threading.Lock = threading.Lock()
        self._closing: bool = False
        self._closed: bool = False

        self._cmd_locks: dict[str, threading.Lock] = {
            'start': threading.Lock(),
            'stop': threading.Lock(),
            'record': threading.Lock(),
            'stop_record': threading.Lock(),
            'replay': threading.Lock(),
            'stop_replay': threading.Lock(),
            'kill_all': threading.Lock(),
        }
        self._sim_pid_counter: Iterator[int] = itertools.count(start=1000)

        self._file_browser: RecordingFileBrowser = RecordingFileBrowser(bag_path)
        self._ros_query: RosQueryManager = RosQueryManager(ros_path)
        self._runtime: SensorRuntime = SensorRuntime(self)
        self._updater: SensorUpdater = SensorUpdater(self)
        self._state: SensorStateView = SensorStateView(self)
        self._record_bridge: RecordingBridgeSession | None = None

        if self._mode == 'simulation':
            self._init_sim_state()

    def _init_sim_state(self) -> None:
        for name, _pkg, _launch in self._active_sensor_nodes():
            self._sim_state['nodes'][name] = {
                'alive': False,
                'pid': None,
                'pgid': None,
                'start_time': None
            }

    def _active_sensor_nodes(self) -> list[tuple[str, str, str]]:
        if self.profile == "dummy":
            return self.DUMMY_SENSOR_NODES
        return self.SENSOR_NODES

    def _detect_mode(self) -> str:
        if os.environ.get("SIMPLECAR_HARDWARE_MODE", "").strip().lower() == "simulation":
            return 'simulation'
        if platform.system() in {'Windows', 'Darwin'}:
            return 'simulation'

        if platform.system() == 'Linux':
            if not os.path.exists(self.ros_path):
                return 'simulation'

            try:
                result = subprocess.run(
                    ['which', 'roscore'],
                    capture_output=True,
                    timeout=2
                )
                if result.returncode != 0:
                    return 'simulation'
            except (subprocess.TimeoutExpired, FileNotFoundError):
                return 'simulation'

        return 'real'

    @property
    def mode(self) -> str:
        return self._mode

    @property
    def available(self) -> bool:
        return self._available

    def is_simulation(self) -> bool:
        return self._mode == 'simulation'

    def _sim_generate_pid(self) -> int:
        return next(self._sim_pid_counter)

    def _sim_get_process_info(self, name: str, alive: bool = False) -> ProcessInfo:
        if alive:
            pid = self._sim_generate_pid()
            return ProcessInfo(
                pid=pid,
                pgid=pid,
                name=name,
                alive=True,
                start_time=time.time()
            )
        return ProcessInfo(name=name, alive=False)

    def _sim_get_topics(self, node_name: str) -> list[str]:
        topics_map: dict[str, list[str]] = {
            'sensorgps': ['/gps/fix', '/gps/vel', '/gps/navsat'],
            'camera_publisher': ['/camera/image_raw', '/camera/camera_info'],
            'zed2': ['/zed2/left/image_rect_color', '/zed2/depth/depth_registered'],
            'camera_compress': ['/camera/image_raw/compressed'],
            'livox': ['/livox/lidar', '/livox/imu'],
        }
        return topics_map.get(node_name, [])

    @staticmethod
    def _process_alive(proc: subprocess.Popen[Any] | None) -> bool:
        if proc is None:
            return False
        try:
            return proc.poll() is None
        except Exception:
            return False

    def _process_exit_code(self, proc: subprocess.Popen[Any] | None) -> int | None:
        if proc is None:
            return None
        try:
            return proc.poll()
        except Exception:
            return None

    def _wait_for_process_start(self, proc: subprocess.Popen[Any] | None, name: str, grace_seconds: float = 1.0) -> bool:
        time.sleep(grace_seconds)
        exit_code = self._process_exit_code(proc)
        if exit_code is None:
            return True
        _log_error(
            f"Process '{name}' exited early with code {exit_code}; "
            "check log_file/sensor_processes for ROS launch output"
        )
        self._log_process_tail(name)
        return False

    def _log_process_tail(self, name: str, lines: int = 8) -> None:
        log_path = self._runtime.process_log_path(name)
        if not log_path.exists():
            return
        try:
            content = log_path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            return
        log_lines = content.splitlines()
        if not log_lines:
            return
        tail = log_lines[-lines:]
        _log_info(f"Last {len(tail)} lines from [{name}] log:")
        for line in tail:
            _log_info(f"  {line}")

    def _rosrun_process(self, pkg: str, launch: str, name: str) -> subprocess.Popen[Any] | None:
        try:
            return self._runtime.rosrun(pkg, launch, name=name)
        except TypeError as exc:
            # 兼容注入的旧签名 runtime 实现（如测试替身未声明 name 参数）
            if "name" not in str(exc):
                raise
            return self._runtime.rosrun(pkg, launch)

    def _try_acquire_cmd_lock(self, name: str) -> bool:
        if self.is_closing_or_closed():
            return False
        return self._cmd_locks[name].acquire(blocking=False)

    def _release_cmd_lock(self, name: str) -> None:
        lock = self._cmd_locks[name]
        if lock.locked():
            lock.release()

    def is_closing_or_closed(self) -> bool:
        return getattr(self, "_closing", False) or getattr(self, "_closed", False)

    def start(self) -> bool:
        if not self._try_acquire_cmd_lock('start'):
            return False

        try:
            if self._mode == 'simulation':
                # 仿真延迟不持锁，避免阻塞并发的 status/stop
                return self._sim_start()
            with self._lock:
                return self._real_start()
        finally:
            self._release_cmd_lock('start')

    def _sim_start(self) -> bool:
        with self._lock:
            already_running = self._sim_state.get('roscore') or any(
                node.get('alive') for node in self._sim_state.get('nodes', {}).values()
            )
        if already_running:
            _log_warning("[SIMULATION] Sensors already running; start request ignored")
            self._start_auto_update()
            return True

        _log_info("[SIMULATION] Starting sensors...")
        time.sleep(0.5)
        with self._lock:
            self._sim_state['roscore'] = True

        for name, _pkg, _launch in self._active_sensor_nodes():
            time.sleep(0.2)
            pid = self._sim_generate_pid()
            with self._lock:
                self._sim_state['nodes'][name] = {
                    'alive': True,
                    'pid': pid,
                    'pgid': pid,
                    'start_time': time.time()
                }
            _log_info(f"[SIMULATION] Node '{name}' started (PID: {pid})")

        if not self._start_record_bridge():
            with self._lock:
                self._sim_stop()
            return False

        self._start_auto_update()
        _log_info(f"[SIMULATION] All {len(self._active_sensor_nodes())} nodes started")
        return True

    def _real_start(self) -> bool:
        try:
            active_nodes = self._active_sensor_nodes()
            validate_environment = cast(
                "Callable[..., str | None] | None",
                getattr(self._runtime, "validate_ros_environment", None),
            )
            if callable(validate_environment):
                validation_error = validate_environment(pkg for _name, pkg, _launch in active_nodes)
                if validation_error:
                    _log_error(validation_error)
                    return False

            if self._process_alive(self._roscore):
                _log_warning("roscore already running; reusing existing process")
            else:
                if self._roscore is not None:
                    _log_warning("Dropping stale roscore process reference before restart")
                    self._roscore = None

                _log_info("Starting roscore...")
                roscore_log = self._runtime.process_log_path("roscore")
                self._roscore = self._runtime.cmd(
                    ["bash", "-c", f"source {shlex.quote(self.ros_path)} && roscore"],
                    log_path=roscore_log,
                )
                if self._roscore is None:
                    _log_error("Failed to launch roscore process")
                    return False

                _log_info(f"roscore started (PID: {self._roscore.pid})")
                time.sleep(2)
            # 上面两条分支都保证 roscore 已就绪：复用分支仅在存活时进入，
            # 新建分支在 None 时提前返回
            assert self._roscore is not None
            roscore_exit_code = self._roscore.poll()
            if roscore_exit_code is not None:
                _log_error(f"roscore exited early with code {roscore_exit_code}")
                self._log_process_tail("roscore")
                self._roscore = None
                return False

            _log_info(f"Starting {len(active_nodes)} sensor nodes for profile '{self.profile}'...")
            for name, pkg, launch in active_nodes:
                existing = self._nodes.get(name)
                if self._process_alive(existing):
                    _log_warning(f"Node '{name}' already running; start request ignored")
                    continue
                if existing is not None:
                    _log_warning(f"Dropping stale node process reference for '{name}'")
                    self._nodes.pop(name, None)

                _log_info(f"Starting node '{name}' ({pkg}/{launch})...")
                proc = self._rosrun_process(pkg, launch, name)
                if proc is None:
                    _log_error(f"Failed to start node '{name}' ({pkg}/{launch})")
                    self._nodes.pop(name, None)
                    self._real_stop()
                    return False
                self._nodes[name] = proc
                _log_info(f"Node '{name}' started (PID: {proc.pid})")
                if not self._wait_for_process_start(proc, name):
                    self._nodes.pop(name, None)
                    self._real_stop()
                    return False

            if not self._start_record_bridge():
                self._real_stop()
                return False

            self._start_auto_update()
            _log_info("All sensor nodes started successfully")
            return True
        except Exception as e:
            _log_error(f"Failed to start sensors: {e}")
            # Clean up any processes started before the failure.
            try:
                self._real_stop()
            except Exception as stop_error:
                _log_warning(f"Cleanup after failed sensor start raised: {stop_error}")
            return False

    def stop(self) -> bool:
        if not self._try_acquire_cmd_lock('stop'):
            return False

        try:
            with self._lock:
                if self._mode == 'simulation':
                    return self._sim_stop()
                return self._real_stop()
        finally:
            self._release_cmd_lock('stop')

    def _sim_stop(self) -> bool:
        self._updater.stop_auto_update()

        _log_info("[SIMULATION] Stopping sensors...")
        self._sim_state['recording'] = False
        self._sim_state['replaying'] = False
        self._stop_record_bridge()
        time.sleep(0.3)
        self._sim_state['roscore'] = False
        for name in self._sim_state['nodes']:
            self._sim_state['nodes'][name]['alive'] = False
            self._sim_state['nodes'][name]['pid'] = None
            self._sim_state['nodes'][name]['pgid'] = None

        self._updater.clear_ros_graph()
        _log_info("[SIMULATION] All nodes stopped")
        return True

    def _real_stop(self) -> bool:
        try:
            self._updater.stop_auto_update()

            self._stop_record_process()

            for name, proc in list(self._nodes.items()):
                self._runtime.kill(proc, name)
            self._nodes.clear()

            self._stop_record_bridge()
            self._runtime.shutdown_expected_nodes(self.EXPECTED_ROLE_NODES["record"])
            self._runtime.shutdown_expected_nodes(self.EXPECTED_ROLE_NODES["replay"])
            self._runtime.shutdown_expected_nodes(self.EXPECTED_ROLE_NODES["sensors"])
            self._runtime.limited_cleanup()

            self._runtime.kill(self._roscore, "roscore")
            self._roscore = None

            self._updater.clear_ros_graph()

            _log_info("All sensors stopped")
            return True
        except Exception as e:
            _log_error(f"Failed to stop sensors: {e}")
            return False

    def record(self) -> bool:
        if not self._try_acquire_cmd_lock('record'):
            return False

        try:
            with self._lock:
                if self._mode == 'simulation':
                    if self._sim_state['recording']:
                        _log_warning("[SIMULATION] Recording already active; record request ignored")
                        return False
                    _log_info("[SIMULATION] Starting recording...")
                    self._sim_state['recording'] = True
                    _log_info("[SIMULATION] Recording started")
                    return True

                if "kitti_recorder" in self._nodes:
                    _log_warning("Recording already active; record request ignored")
                    return False

                validate_environment = cast(
                    "Callable[..., str | None] | None",
                    getattr(self._runtime, "validate_ros_environment", None),
                )
                if callable(validate_environment):
                    validation_error = validate_environment(["kitti_recorder"])
                    if validation_error:
                        _log_error(validation_error)
                        return False

                bridge_required = bool(resolve_bridge_config().enabled)
                if bridge_required and not self._start_record_bridge(strict=True):
                    _log_error("Refusing to start recording because ROS bridge is unavailable")
                    return False

                _log_info("Starting kitti recorder...")
                proc = self._rosrun_process("kitti_recorder", "recorder.launch", "kitti_recorder")
                if proc is None:
                    _log_error("Failed to start kitti_recorder process")
                    return False
                if not self._wait_for_process_start(proc, "kitti_recorder"):
                    return False

                if bridge_required and not self._record_bridge_is_healthy():
                    _log_error("Recording bridge became unavailable while starting recorder")
                    self._runtime.kill(proc, "kitti_recorder")
                    self._runtime.shutdown_expected_nodes(self.EXPECTED_ROLE_NODES["record"])
                    return False

                self._nodes["kitti_recorder"] = proc
                _log_info(f"kitti_recorder started (PID: {proc.pid})")
                return True
        finally:
            self._release_cmd_lock('record')

    def stop_record(self) -> bool:
        if not self._try_acquire_cmd_lock('stop_record'):
            return False

        try:
            with self._lock:
                if self._mode == 'simulation':
                    if not self._sim_state['recording']:
                        _log_warning("[SIMULATION] Recording stop requested while recorder is idle")
                    else:
                        _log_info("[SIMULATION] Stopping recording...")
                    self._sim_state['recording'] = False
                    _log_info("[SIMULATION] Recording stopped")
                    return True

                if not self._stop_record_process():
                    _log_warning("Recording stop requested while kitti_recorder is not running")
                self._runtime.shutdown_expected_nodes(self.EXPECTED_ROLE_NODES["record"])
                return True
        finally:
            self._release_cmd_lock('stop_record')

    def replay(self, bag_file: str | None = None, loop: bool = False) -> bool:
        if not self._try_acquire_cmd_lock('replay'):
            return False

        try:
            with self._lock:
                if self._mode == 'simulation':
                    if self._sim_state['replaying']:
                        _log_warning("[SIMULATION] Replay already active; replay request ignored")
                        return False
                    _log_info(f"[SIMULATION] Starting replay loop={loop}")
                    self._sim_state['replaying'] = True
                    _log_info("[SIMULATION] Replay started")
                    return True

                if self._process_alive(self._replay_proc):
                    _log_warning("rosbag replay already running; replay request ignored")
                    return False
                if self._replay_proc is not None:
                    _log_warning("Dropping stale replay process reference before restart")
                    self._replay_proc = None

                if bag_file is None:
                    files = self._file_browser.get_bag_files()
                    if not files:
                        _log_warning("Replay requested but no bag files were found")
                        return False
                    bag_file = files[-1]

                loop_flag = "-l" if loop else ""
                _log_info(f"Starting rosbag replay: file={bag_file} loop={loop}")
                cmd = f"source {shlex.quote(self.ros_path)} && rosbag play {loop_flag} {shlex.quote(bag_file)}"
                replay_log = self._runtime.process_log_path("rosbag_play")
                proc = self._runtime.cmd(["bash", "-c", cmd], log_path=replay_log)
                if proc is None:
                    _log_error("Failed to start rosbag replay process")
                    return False
                self._replay_proc = proc
                _log_info(f"rosbag replay started (PID: {proc.pid})")
                return True
        finally:
            self._release_cmd_lock('replay')

    def stop_replay(self) -> bool:
        if not self._try_acquire_cmd_lock('stop_replay'):
            return False

        try:
            with self._lock:
                if self._mode == 'simulation':
                    if not self._sim_state['replaying']:
                        _log_warning("[SIMULATION] Replay stop requested while replay is idle")
                    else:
                        _log_info("[SIMULATION] Stopping replay...")
                    self._sim_state['replaying'] = False
                    _log_info("[SIMULATION] Replay stopped")
                    return True

                if self._replay_proc:
                    _log_info("Stopping rosbag replay...")
                    self._runtime.kill(self._replay_proc, "rosbag_play")
                    self._replay_proc = None
                    _log_info("Replay stopped")
                else:
                    _log_warning("Replay stop requested while rosbag replay is not running")
                self._runtime.shutdown_expected_nodes(self.EXPECTED_ROLE_NODES["replay"])
                return True
        finally:
            self._release_cmd_lock('stop_replay')

    def kill_all(self) -> bool:
        if not self._try_acquire_cmd_lock('kill_all'):
            return False

        try:
            results = [
                self.stop_record(),
                self.stop_replay(),
                self.stop(),
            ]
            return all(results)
        finally:
            self._release_cmd_lock('kill_all')

    def _close_runtime(self) -> None:
        with self._lock:
            if self._mode == 'simulation':
                self._sim_stop()
                return

            if self._replay_proc:
                # 与 stop_replay 一致：经 runtime.kill 走 SIGINT→SIGTERM→SIGKILL
                # 阶梯并逐级 wait，避免只发信号不回收导致的僵尸进程
                self._runtime.kill(self._replay_proc, "rosbag_play")
                self._replay_proc = None

            self._real_stop()

    def _record_bridge_is_healthy(self) -> bool:
        bridge = getattr(self, "_record_bridge", None)
        if bridge is None:
            return False

        checker = getattr(bridge, "is_healthy", None)
        if not callable(checker):
            return True
        try:
            return bool(checker())
        except Exception as e:
            _log_warning(f"Failed to query recording bridge health: {e}")
            return False

    def _stop_record_process(self) -> bool:
        proc = self._nodes.get("kitti_recorder")
        if proc is None:
            return False

        _log_info("Stopping kitti recorder...")
        self._runtime.kill(proc, "kitti_recorder")
        self._nodes.pop("kitti_recorder", None)
        _log_info("Recording stopped")
        return True

    def _start_record_bridge(self, *, strict: bool = False) -> bool:
        config = resolve_bridge_config()
        if not config.enabled:
            return True
        if self._mode != "real":
            _log_info("Skipping ROS bridge start outside real sensor mode")
            return True
        workspace_setup = self._runtime.workspace_setup_path()
        if not workspace_setup.exists():
            message = f"Recording bridge workspace setup is missing: {workspace_setup}"
            if strict:
                _log_error(message)
                return False
            _log_warning(message)
            return True

        current_bridge = getattr(self, "_record_bridge", None)
        if current_bridge is not None:
            if self._record_bridge_is_healthy():
                return True
            _log_warning("Recording bridge is unhealthy; restarting it")
            self._stop_record_bridge()

        py2_executable = os.environ.get("SIMPLECAR_PY2_EXECUTABLE", "python2.7")
        project_root = Path(__file__).resolve().parent.parent
        bridge = RecordingBridgeSession(
            project_root=project_root,
            py2_executable=py2_executable,
            launch_command_builder=self._runtime.ros_setup_command,
            config=config,
        )
        if not bridge.start():
            return False
        self._record_bridge = bridge
        return True

    def _stop_record_bridge(self) -> None:
        bridge = getattr(self, "_record_bridge", None)
        if bridge is not None:
            try:
                bridge.close()
            except Exception as e:
                _log_warning(f"Failed to close recording bridge: {e}")
            finally:
                self._record_bridge = None

        if self._mode == "real":
            try:
                self._runtime.shutdown_expected_nodes(self.EXPECTED_ROLE_NODES["bridge"])
            except Exception as e:
                _log_warning(f"Failed to request shutdown for residual bridge nodes: {e}")

    def status(self) -> SensorManagerState:
        return self._state.status()

    def _sim_status(self) -> SensorManagerState:
        return self._state._sim_status()

    def _real_status(self) -> SensorManagerState:
        return self._state._real_status()

    def get_recording_folders(self) -> list[dict[str, Any]]:
        return self._file_browser.get_recording_folders()

    def get_folder_contents(self, folder_name: str) -> dict[str, Any] | None:
        return self._file_browser.get_folder_contents(folder_name)

    def get_ros_graph(self) -> dict[str, Any]:
        return self._updater.get_ros_graph()

    def register_callback(self, callback: Callable[[dict], None]) -> None:
        self._updater.register_callback(callback)

    def unregister_callback(self, callback: Callable[[dict], None]) -> None:
        self._updater.unregister_callback(callback)

    def start_status_broadcast(self, interval: float = 1.0) -> None:
        self._updater.start_status_broadcast(interval)

    def stop_status_broadcast(self) -> None:
        self._updater.stop_status_broadcast()

    def _status_loop(self, interval: float) -> None:
        self._updater._status_loop(interval)

    def _start_auto_update(self) -> None:
        self._updater.start_auto_update()

    def _stop_auto_update(self) -> None:
        self._updater.stop_auto_update()

    def _release_ros_info_update_lock(self, _future: Any = None) -> None:
        self._updater._release_ros_info_update_lock(_future)

    def _auto_update_loop(self) -> None:
        self._updater._auto_update_loop()

    def _async_update_ros_info(self) -> None:
        self._updater._async_update_ros_info()

    def _sim_update_ros_info(self) -> None:
        self._updater._sim_update_ros_info()

    def _cmd(self, cmd: list[str], pipe: bool = False) -> subprocess.Popen[Any] | None:
        return self._runtime.cmd(cmd, pipe=pipe)

    def _kill(self, proc: subprocess.Popen[Any] | None, name: str = "") -> None:
        self._runtime.kill(proc, name)

    def _shutdown_expected_nodes(self, expected_nodes: list[str]) -> None:
        self._runtime.shutdown_expected_nodes(expected_nodes)

    def _limited_cleanup(self) -> dict[str, bool]:
        return self._runtime.limited_cleanup()

    def _rosrun(self, pkg: str, launch: str) -> subprocess.Popen[Any] | None:
        return self._runtime.rosrun(pkg, launch)

    def close(self) -> None:
        close_lock = getattr(self, "_close_lock", None)
        if close_lock is None:
            close_lock = threading.Lock()
            self._close_lock = close_lock

        # Hold the lock for the whole body so concurrent callers block until
        # cleanup has fully finished instead of returning while resources are
        # still being released.
        with close_lock:
            if getattr(self, "_closed", False):
                return
            self._closing = True
            try:
                _log_info("Closing sensor manager...")

                updater = getattr(self, "_updater", None)
                if updater is not None and hasattr(updater, "close"):
                    try:
                        updater.close()
                    except Exception as e:
                        _log_warning(f"Close updater during close failed: {e}")

                if getattr(self, "_cmd_locks", None) is not None:
                    try:
                        self._close_runtime()
                    except Exception as e:
                        _log_warning(f"Sensor manager stop during close failed: {e}")

                self._closed = True
            finally:
                self._closing = False
            _log_info("Sensor manager closed")

    def __del__(self) -> None:
        try:
            self.close()
        except Exception as e:
            if getattr(sys, "is_finalizing", lambda: False)():
                return
            try:
                _log_warning(f"Sensor manager destructor close failed: {e}")
            except Exception:
                pass
