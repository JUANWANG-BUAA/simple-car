#!/usr/bin/env python3
"""
ROS传感器节点管理器 V2 - 支持模拟模式

特性:
- 自动检测运行环境 (Windows/Linux)
- 模拟模式：无ROS环境时提供模拟状态
- 真实模式：完整ROS传感器管理
- 统一的PID/PGID管理
- 实时状态监控
- 彩色日志输出 (与其他模块一致)
"""

import subprocess
import time
import signal
import os
import re
import platform
import threading
import concurrent.futures
from typing import List, Dict, Optional, Union, Callable
from dataclasses import dataclass, asdict
from enum import Enum
from pathlib import Path

# 日志模块
_logger = None


def set_sensor_logger(logger):
    """设置传感器管理器日志器"""
    global _logger
    _logger = logger


def _log_info(msg: str):
    """输出 INFO 级别日志"""
    if _logger:
        _logger.info(msg)
    else:
        print(f"[SENSOR] {msg}")


def _log_warning(msg: str):
    """输出 WARNING 级别日志"""
    if _logger:
        _logger.warning(msg)
    else:
        print(f"[SENSOR] WARNING: {msg}")


def _log_error(msg: str):
    """输出 ERROR 级别日志"""
    if _logger:
        _logger.error(msg)
    else:
        print(f"[SENSOR] ERROR: {msg}")


def _log_state(**kwargs):
    """输出状态日志"""
    if _logger:
        _logger.state(**kwargs)


class SensorStatus(Enum):
    """传感器状态"""

    STOPPED = "stopped"
    STARTING = "starting"
    RUNNING = "running"
    ERROR = "error"
    SIMULATION = "simulation"


class RecordStatus(Enum):
    """录制状态"""

    IDLE = "idle"
    RECORDING = "recording"
    REPLAYING = "replaying"


@dataclass
class ProcessInfo:
    """进程信息"""

    pid: Optional[int] = None
    pgid: Optional[int] = None
    name: str = ""
    alive: bool = False
    start_time: Optional[float] = None

    def to_dict(self) -> dict:
        return {
            "pid": self.pid,
            "pgid": self.pgid,
            "name": self.name,
            "alive": self.alive,
            "start_time": self.start_time,
        }


@dataclass
class SensorNodeInfo:
    """传感器节点信息"""

    name: str
    package: str
    launch: str
    status: SensorStatus
    process: ProcessInfo
    topics: List[str] = None

    def __post_init__(self):
        if self.topics is None:
            self.topics = []

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "package": self.package,
            "launch": self.launch,
            "status": self.status.value,
            "process": self.process.to_dict(),
            "topics": self.topics,
        }


@dataclass
class SystemResources:
    """系统资源使用情况"""

    cpu_percent: float = 0.0
    memory_percent: float = 0.0
    memory_used_gb: float = 0.0
    memory_total_gb: float = 0.0
    disk_percent: float = 0.0
    disk_used_gb: float = 0.0
    disk_total_gb: float = 0.0

    def to_dict(self) -> dict:
        return {
            "cpu_percent": round(self.cpu_percent, 1),
            "memory_percent": round(self.memory_percent, 1),
            "memory_used_gb": round(self.memory_used_gb, 2),
            "memory_total_gb": round(self.memory_total_gb, 2),
            "disk_percent": round(self.disk_percent, 1),
            "disk_used_gb": round(self.disk_used_gb, 2),
            "disk_total_gb": round(self.disk_total_gb, 2),
        }


@dataclass
class SensorManagerState:
    """传感器管理器完整状态"""

    mode: str  # 'real' or 'simulation'
    available: bool  # 是否可用
    roscore: ProcessInfo
    nodes: Dict[str, SensorNodeInfo]
    record_status: str
    record_process: ProcessInfo
    replay_process: ProcessInfo
    bag_files: List[str]
    error_message: Optional[str] = None
    ros_nodes: List[Dict] = None  # ROS节点树形结构
    ros_topics: List[Dict] = None  # ROS话题列表
    system_resources: SystemResources = None  # 系统资源使用情况

    def to_dict(self) -> dict:
        return {
            "mode": self.mode,
            "available": self.available,
            "roscore": self.roscore.to_dict(),
            "nodes": {k: v.to_dict() for k, v in self.nodes.items()},
            "record_status": self.record_status,
            "record_process": self.record_process.to_dict(),
            "replay_process": self.replay_process.to_dict(),
            "bag_files": self.bag_files,
            "error_message": self.error_message,
            "ros_nodes": self.ros_nodes or [],
            "ros_topics": self.ros_topics or [],
            "system_resources": self.system_resources.to_dict()
            if self.system_resources
            else None,
        }


class SensorManagerV2:
    """
    传感器管理器 V2

    自动检测环境，支持模拟模式:
    - Windows: 自动进入模拟模式
    - Linux无ROS: 模拟模式
    - Linux有ROS: 真实模式
    """

    # 传感器节点配置
    SENSOR_NODES = [
        ("sensorgps", "sensorgps", "sensorgps.launch"),
        ("camera_publisher", "opencv_camera_publisher", "camera_publisher.launch"),
        ("zed2", "zed_wrapper", "zed2.launch"),
        ("camera_compress", "opencv_camera_publisher", "camera_compress.launch"),
        ("livox", "livox_ros_driver2", "rviz_HAP.launch"),
    ]

    def __init__(
        self,
        workspace: str = "/home/nvidia/Documents/camera/src",
        bag_path: str = "/home/nvidia/Documents/camera/kitti_data",
        ros_path: str = "/opt/ros/melodic/setup.bash",
    ):
        self.workspace = workspace
        self.bag_path = bag_path
        self.ros_path = ros_path

        # 创建bag目录
        try:
            os.makedirs(self.bag_path, exist_ok=True)
        except OSError:
            pass

        # 检测运行模式
        self._mode = self._detect_mode()
        self._available = self._mode == "real" or True  # 模拟模式也是可用的

        # 进程管理
        self._roscore: Optional[subprocess.Popen] = None
        self._nodes: Dict[str, subprocess.Popen] = {}
        self._bag_proc: Optional[subprocess.Popen] = None
        self._replay_proc: Optional[subprocess.Popen] = None

        # 模拟模式状态
        self._sim_state = {
            "roscore": False,
            "nodes": {},
            "recording": False,
            "replaying": False,
        }

        # 状态回调
        self._status_callbacks: List[Callable[[dict], None]] = []
        self._status_thread: Optional[threading.Thread] = None
        self._running = False

        # 自动状态更新线程（start后启动，stop后停止）
        self._auto_update_thread: Optional[threading.Thread] = None
        self._auto_update_running = False
        self._auto_update_interval = 1.0  # 1秒更新一次

        # 线程池用于异步执行ROS查询
        self._executor: Optional[concurrent.futures.ThreadPoolExecutor] = None

        # 缓存的ROS节点和Topic信息
        self._ros_nodes: List[Dict] = []  # ROS节点树形结构
        self._ros_topics: List[Dict] = []  # ROS话题列表
        self._ros_info_updating = False  # 标记是否正在更新

        # 锁
        self._lock = threading.RLock()

        # 命令执行状态锁 (防止连点)
        self._cmd_locks = {
            "start": False,
            "stop": False,
            "record": False,
            "stop_record": False,
            "replay": False,
            "stop_replay": False,
            "kill_all": False,
        }

        if self._mode == "simulation":
            # 初始化模拟节点状态
            for name, pkg, launch in self.SENSOR_NODES:
                self._sim_state["nodes"][name] = {
                    "alive": False,
                    "pid": None,
                    "pgid": None,
                    "start_time": None,
                }

    def _detect_mode(self) -> str:
        """检测运行模式"""
        # Windows 自动进入模拟模式
        if platform.system() == "Windows":
            return "simulation"

        # Linux 检查ROS是否存在
        if platform.system() == "Linux":
            # 检查ROS setup.bash是否存在
            if not os.path.exists(self.ros_path):
                return "simulation"

            # 检查roscore命令是否可用
            try:
                result = subprocess.run(
                    ["which", "roscore"], capture_output=True, timeout=2
                )
                if result.returncode != 0:
                    return "simulation"
            except (subprocess.TimeoutExpired, FileNotFoundError):
                return "simulation"

        return "real"

    @property
    def mode(self) -> str:
        return self._mode

    @property
    def available(self) -> bool:
        return self._available

    def is_simulation(self) -> bool:
        return self._mode == "simulation"

    # ==================== 模拟模式辅助方法 ====================

    def _sim_generate_pid(self) -> int:
        """生成模拟PID"""
        return int(time.time() * 1000) % 65535 + 1000

    def _sim_get_process_info(self, name: str, alive: bool = False) -> ProcessInfo:
        """获取模拟进程信息"""
        if alive:
            pid = self._sim_generate_pid()
            return ProcessInfo(
                pid=pid,
                pgid=pid,  # 模拟模式下PGID=PID
                name=name,
                alive=True,
                start_time=time.time(),
            )
        return ProcessInfo(name=name, alive=False)

    # ==================== 核心控制方法 ====================

    def start(self) -> bool:
        """启动传感器发布"""
        # 检查是否正在执行
        if self._cmd_locks["start"]:
            print("[SensorManager] start() already running, ignoring")
            return True  # 返回 True 表示"正在执行中"

        self._cmd_locks["start"] = True
        try:
            with self._lock:
                if self._mode == "simulation":
                    return self._sim_start()
                return self._real_start()
        finally:
            self._cmd_locks["start"] = False

    def _sim_start(self) -> bool:
        """模拟模式启动"""
        _log_info("[SIMULATION] Starting sensors...")
        time.sleep(0.5)  # 模拟启动延迟
        self._sim_state["roscore"] = True
        _log_info("[SIMULATION] roscore started")

        for name, pkg, launch in self.SENSOR_NODES:
            time.sleep(0.2)  # 模拟启动间隔
            pid = self._sim_generate_pid()
            self._sim_state["nodes"][name] = {
                "alive": True,
                "pid": pid,
                "pgid": pid,
                "start_time": time.time(),
            }
            _log_info(f"[SIMULATION] Node '{name}' started (PID: {pid})")

        # 启动自动状态更新线程（模拟模式也需要）
        self._start_auto_update()

        _log_info(f"[SIMULATION] All {len(self.SENSOR_NODES)} nodes started")
        return True

    def _real_start(self) -> bool:
        """真实模式启动"""
        try:
            _log_info("Starting roscore...")
            # 启动roscore
            self._roscore = self._cmd(
                ["bash", "-c", f"source {self.ros_path} && roscore"]
            )
            if self._roscore:
                _log_info(f"roscore started (PID: {self._roscore.pid})")
            time.sleep(2)

            # 启动传感器节点
            _log_info(f"Starting {len(self.SENSOR_NODES)} sensor nodes...")
            for name, pkg, launch in self.SENSOR_NODES:
                _log_info(f"Starting node '{name}' ({pkg}/{launch})...")
                self._nodes[name] = self._rosrun(pkg, launch)
                if self._nodes[name]:
                    _log_info(f"Node '{name}' started (PID: {self._nodes[name].pid})")
                time.sleep(1)

            # 启动自动状态更新线程
            self._start_auto_update()

            _log_info("All sensor nodes started successfully")
            return True
        except Exception as e:
            _log_error(f"Failed to start sensors: {e}")
            return False

    def stop(self) -> bool:
        """停止所有传感器节点"""
        if self._cmd_locks["stop"]:
            print("[SensorManager] stop() already running, ignoring")
            return True

        self._cmd_locks["stop"] = True
        try:
            with self._lock:
                if self._mode == "simulation":
                    return self._sim_stop()
                return self._real_stop()
        finally:
            self._cmd_locks["stop"] = False

    def _sim_stop(self) -> bool:
        """模拟模式停止"""
        # 停止自动状态更新线程
        self._stop_auto_update()

        _log_info("[SIMULATION] Stopping sensors...")
        time.sleep(0.3)
        self._sim_state["roscore"] = False
        for name in self._sim_state["nodes"]:
            self._sim_state["nodes"][name]["alive"] = False
            self._sim_state["nodes"][name]["pid"] = None
            self._sim_state["nodes"][name]["pgid"] = None
            _log_info(f"[SIMULATION] Node '{name}' stopped")
        self._sim_state["recording"] = False
        self._sim_state["replaying"] = False

        # 清空ROS节点和Topic缓存
        self._ros_nodes = []
        self._ros_topics = []

        _log_info("[SIMULATION] All nodes stopped")
        return True

    def _real_stop(self) -> bool:
        """真实模式停止"""
        try:
            # 停止自动状态更新线程
            self._stop_auto_update()

            _log_info("Stopping sensor nodes...")
            # 停止节点
            for name, proc in list(self._nodes.items()):
                self._kill(proc, name)
            self._nodes.clear()

            _log_info("Stopping roscore...")
            # 停止roscore
            self._kill(self._roscore, "roscore")
            self._roscore = None

            # 清空ROS节点和Topic缓存
            self._ros_nodes = []
            self._ros_topics = []

            _log_info("Cleaning up residual processes...")
            # 清理残留进程
            cleanup_cmd = """
            pkill -2 -f 'roslaunch' 2>/dev/null
            sleep 1
            pkill -9 -x roscore 2>/dev/null
            pkill -9 -x rosmaster 2>/dev/null
            pkill -9 -x rosout 2>/dev/null
            pkill -9 -f 'roslaunch' 2>/dev/null
            pkill -9 -f 'sensorgps' 2>/dev/null
            pkill -9 -f 'camera_publisher' 2>/dev/null
            pkill -9 -f 'zed_wrapper' 2>/dev/null
            pkill -9 -f 'livox' 2>/dev/null
            pkill -9 -f 'kitti_recorder' 2>/dev/null
            """
            subprocess.run(["bash", "-c", cleanup_cmd], capture_output=True)

            _log_info("All sensors stopped")
            return True
        except Exception as e:
            _log_error(f"Failed to stop sensors: {e}")
            return False

    def record(self) -> bool:
        """开始录制"""
        if self._cmd_locks["record"]:
            _log_warning("record() already running, ignoring duplicate request")
            return True

        self._cmd_locks["record"] = True
        try:
            with self._lock:
                if self._mode == "simulation":
                    if self._sim_state["recording"]:
                        _log_warning("Already recording")
                        return False
                    _log_info("[SIMULATION] Starting recording...")
                    time.sleep(0.2)
                    self._sim_state["recording"] = True
                    _log_info("[SIMULATION] Recording started")
                    return True

                # 真实模式
                if "kitti_recorder" in self._nodes:
                    _log_warning("kitti_recorder already running")
                    return False

                _log_info("Starting kitti_recorder...")
                self._nodes["kitti_recorder"] = self._rosrun(
                    "kitti_recorder", "recorder.launch"
                )
                if self._nodes["kitti_recorder"]:
                    _log_info("Recording started")
                return True
        finally:
            self._cmd_locks["record"] = False

    def stop_record(self) -> bool:
        """停止录制"""
        if self._cmd_locks["stop_record"]:
            _log_warning("stop_record() already running, ignoring duplicate request")
            return True

        self._cmd_locks["stop_record"] = True
        try:
            with self._lock:
                if self._mode == "simulation":
                    _log_info("[SIMULATION] Stopping recording...")
                    time.sleep(0.2)
                    self._sim_state["recording"] = False
                    _log_info("[SIMULATION] Recording stopped")
                    return True

                # 真实模式
                if "kitti_recorder" in self._nodes:
                    _log_info("Stopping kitti_recorder...")
                    self._kill(self._nodes["kitti_recorder"], "kitti_recorder")
                    del self._nodes["kitti_recorder"]
                    _log_info("Recording stopped")
                return True
        finally:
            self._cmd_locks["stop_record"] = False

    def replay(self, bag_file: str = None, loop: bool = False) -> bool:
        """回放bag文件"""
        if self._cmd_locks["replay"]:
            _log_warning("replay() already running, ignoring duplicate request")
            return True

        self._cmd_locks["replay"] = True
        try:
            with self._lock:
                if self._mode == "simulation":
                    _log_info("[SIMULATION] Starting replay...")
                    time.sleep(0.2)
                    self._sim_state["replaying"] = True
                    _log_info("[SIMULATION] Replay started")
                    return True

                # 真实模式
                if bag_file is None:
                    try:
                        files = [
                            f for f in os.listdir(self.bag_path) if f.endswith(".bag")
                        ]
                        if not files:
                            _log_warning("No bag files found")
                            return False
                        bag_file = os.path.join(self.bag_path, sorted(files)[-1])
                        _log_info(f"Using latest bag file: {bag_file}")
                    except OSError as e:
                        _log_error(f"Failed to list bag files: {e}")
                        return False

                _log_info(f"Starting replay: {bag_file}")
                loop_flag = "-l" if loop else ""
                cmd = f"source {self.ros_path} && rosbag play {loop_flag} {bag_file}"
                self._replay_proc = self._cmd(["bash", "-c", cmd], pipe=True)
                if self._replay_proc:
                    _log_info(f"Replay started (PID: {self._replay_proc.pid})")
                return True
        finally:
            self._cmd_locks["replay"] = False

    def stop_replay(self) -> bool:
        """停止回放"""
        if self._cmd_locks["stop_replay"]:
            _log_warning("stop_replay() already running, ignoring duplicate request")
            return True

        self._cmd_locks["stop_replay"] = True
        try:
            with self._lock:
                if self._mode == "simulation":
                    _log_info("[SIMULATION] Stopping replay...")
                    time.sleep(0.2)
                    self._sim_state["replaying"] = False
                    _log_info("[SIMULATION] Replay stopped")
                    return True

                # 真实模式
                if self._replay_proc:
                    _log_info("Stopping replay...")
                    try:
                        os.killpg(os.getpgid(self._replay_proc.pid), signal.SIGINT)
                        _log_info("Replay stopped")
                    except OSError as e:
                        _log_warning(f"Failed to stop replay: {e}")
                    self._replay_proc = None
                return True
        finally:
            self._cmd_locks["stop_replay"] = False

    def kill_all(self) -> bool:
        """强制停止所有"""
        if self._cmd_locks["kill_all"]:
            _log_warning("kill_all() already running, ignoring duplicate request")
            return True

        self._cmd_locks["kill_all"] = True
        try:
            _log_info("Killing all sensor processes...")
            self.stop()
            self.stop_record()
            self.stop_replay()
            _log_info("All processes killed")
            return True
        finally:
            self._cmd_locks["kill_all"] = False

    # ==================== 状态查询 ====================

    def status(self) -> SensorManagerState:
        """获取完整状态"""
        with self._lock:
            if self._mode == "simulation":
                return self._sim_status()
            return self._real_status()

    def _sim_status(self) -> SensorManagerState:
        """模拟模式状态"""
        with self._lock:
            # roscore状态
            roscore_alive = self._sim_state["roscore"]
            roscore_info = self._sim_get_process_info("roscore", roscore_alive)

            # 节点状态
            nodes = {}
            for name, pkg, launch in self.SENSOR_NODES:
                node_state = self._sim_state["nodes"].get(name, {})
                alive = node_state.get("alive", False)

                process_info = ProcessInfo(
                    pid=node_state.get("pid"),
                    pgid=node_state.get("pgid"),
                    name=name,
                    alive=alive,
                    start_time=node_state.get("start_time"),
                )

                status = SensorStatus.RUNNING if alive else SensorStatus.STOPPED

                nodes[name] = SensorNodeInfo(
                    name=name,
                    package=pkg,
                    launch=launch,
                    status=status,
                    process=process_info,
                    topics=self._sim_get_topics(name) if alive else [],
                )

            # 录制状态
            recording = self._sim_state["recording"]
            record_info = self._sim_get_process_info("kitti_recorder", recording)
            record_status = RecordStatus.RECORDING if recording else RecordStatus.IDLE

            # 回放状态
            replaying = self._sim_state["replaying"]
            replay_info = self._sim_get_process_info("rosbag_play", replaying)
            if replaying:
                record_status = RecordStatus.REPLAYING

            # 获取ROS图信息
            ros_graph = self.get_ros_graph()

            return SensorManagerState(
                mode="simulation",
                available=True,
                roscore=roscore_info,
                nodes=nodes,
                record_status=record_status.value,
                record_process=record_info,
                replay_process=replay_info,
                bag_files=self._get_bag_files(),
                ros_nodes=ros_graph.get("nodes", []),
                ros_topics=ros_graph.get("topics", []),
            )

            status = SensorStatus.RUNNING if alive else SensorStatus.STOPPED

            nodes[name] = SensorNodeInfo(
                name=name,
                package=pkg,
                launch=launch,
                status=status,
                process=process_info,
                topics=self._sim_get_topics(name) if alive else [],
            )

        # 录制状态
        recording = self._sim_state["recording"]
        record_info = self._sim_get_process_info("kitti_recorder", recording)
        record_status = RecordStatus.RECORDING if recording else RecordStatus.IDLE

        # 回放状态
        replaying = self._sim_state["replaying"]
        replay_info = self._sim_get_process_info("rosbag_play", replaying)
        if replaying:
            record_status = RecordStatus.REPLAYING

        # 获取ROS图信息
        ros_graph = self.get_ros_graph()

        return SensorManagerState(
            mode="simulation",
            available=True,
            roscore=roscore_info,
            nodes=nodes,
            record_status=record_status.value,
            record_process=record_info,
            replay_process=replay_info,
            bag_files=self._get_bag_files(),
            ros_nodes=ros_graph.get("nodes", []),
            ros_topics=ros_graph.get("topics", []),
        )

    def _real_status(self) -> SensorManagerState:
        """真实模式状态"""

        def is_alive(p: Optional[subprocess.Popen]) -> bool:
            return p is not None and p.poll() is None

        def get_pid(p: Optional[subprocess.Popen]) -> Optional[int]:
            return p.pid if p else None

        def get_pgid(pid: Optional[int]) -> Optional[int]:
            if pid is None:
                return None
            try:
                return os.getpgid(pid)
            except OSError:
                return None

        # roscore状态
        roscore_pid = get_pid(self._roscore)
        roscore_pgid = get_pgid(roscore_pid)
        roscore_alive = is_alive(self._roscore)

        roscore_info = ProcessInfo(
            pid=roscore_pid, pgid=roscore_pgid, name="roscore", alive=roscore_alive
        )

        # 节点状态
        nodes = {}
        for name, pkg, launch in self.SENSOR_NODES:
            proc = self._nodes.get(name)
            pid = get_pid(proc)
            pgid = get_pgid(pid)
            alive = is_alive(proc)

            process_info = ProcessInfo(pid=pid, pgid=pgid, name=name, alive=alive)

            status = SensorStatus.RUNNING if alive else SensorStatus.STOPPED

            nodes[name] = SensorNodeInfo(
                name=name,
                package=pkg,
                launch=launch,
                status=status,
                process=process_info,
            )

        # kitti_recorder状态
        recorder_proc = self._nodes.get("kitti_recorder")
        recorder_pid = get_pid(recorder_proc)
        recorder_pgid = get_pgid(recorder_pid)
        recording = is_alive(recorder_proc)

        record_info = ProcessInfo(
            pid=recorder_pid, pgid=recorder_pgid, name="kitti_recorder", alive=recording
        )

        record_status = RecordStatus.RECORDING if recording else RecordStatus.IDLE

        # 回放状态
        replay_pid = get_pid(self._replay_proc)
        replay_pgid = get_pgid(replay_pid)
        replaying = is_alive(self._replay_proc)

        replay_info = ProcessInfo(
            pid=replay_pid, pgid=replay_pgid, name="rosbag_play", alive=replaying
        )

        if replaying:
            record_status = RecordStatus.REPLAYING

        # 获取ROS图信息
        ros_graph = self.get_ros_graph()

        # 获取系统资源信息
        system_resources = self.get_system_resources()

        return SensorManagerState(
            mode="real",
            available=True,
            roscore=roscore_info,
            nodes=nodes,
            record_status=record_status.value,
            record_process=record_info,
            replay_process=replay_info,
            bag_files=self._get_bag_files(),
            ros_nodes=ros_graph.get("nodes", []),
            ros_topics=ros_graph.get("topics", []),
            system_resources=system_resources,
        )

    def _sim_get_topics(self, node_name: str) -> List[str]:
        """获取模拟节点的topic列表"""
        topics_map = {
            "sensorgps": ["/gps/fix", "/gps/vel", "/gps/navsat"],
            "camera_publisher": ["/camera/image_raw", "/camera/camera_info"],
            "zed2": ["/zed2/left/image_rect_color", "/zed2/depth/depth_registered"],
            "camera_compress": ["/camera/image_raw/compressed"],
            "livox": ["/livox/lidar", "/livox/imu"],
        }
        return topics_map.get(node_name, [])

    def _get_bag_files(self) -> List[str]:
        """获取bag文件列表"""
        try:
            files = sorted([f for f in os.listdir(self.bag_path) if f.endswith(".bag")])
            return [os.path.join(self.bag_path, f) for f in files[-5:]]
        except OSError:
            return []

    # ==================== 辅助方法 ====================

    def _cmd(self, cmd: List[str], pipe: bool = False) -> Optional[subprocess.Popen]:
        """执行命令"""
        try:
            kwargs = {"preexec_fn": os.setsid}
            if pipe:
                kwargs["stdout"] = subprocess.PIPE
                kwargs["stderr"] = subprocess.PIPE
            else:
                kwargs["stdout"] = subprocess.DEVNULL
                kwargs["stderr"] = subprocess.DEVNULL
            return subprocess.Popen(cmd, **kwargs)
        except Exception:
            return None

    def _kill(self, proc: subprocess.Popen, name: str = ""):
        """停止进程"""
        if proc is None:
            return

        try:
            pgid = os.getpgid(proc.pid)
            _log_info(f"Stopping [{name}] PID: {proc.pid}, PGID: {pgid}")

            # 先尝试 SIGINT
            os.killpg(pgid, signal.SIGINT)
            try:
                proc.wait(timeout=2)
                _log_info(f"[{name}] stopped gracefully")
                return
            except subprocess.TimeoutExpired:
                pass

            # 再尝试 SIGTERM
            _log_warning(f"[{name}] SIGINT timeout, trying SIGTERM...")
            os.killpg(pgid, signal.SIGTERM)
            try:
                proc.wait(timeout=2)
                _log_info(f"[{name}] stopped with SIGTERM")
                return
            except subprocess.TimeoutExpired:
                pass

            # 最后 SIGKILL
            _log_warning(f"[{name}] SIGTERM timeout, forcing SIGKILL...")
            os.killpg(pgid, signal.SIGKILL)
            proc.wait(timeout=1)
            _log_info(f"[{name}] killed with SIGKILL")
        except OSError as e:
            _log_warning(f"[{name}] stop failed: {e}")

    def _rosrun(self, pkg: str, launch: str) -> subprocess.Popen:
        """运行ROS launch"""
        cmd = (
            f"source {self.ros_path} && "
            f"source {self.workspace}/../devel/setup.bash && "
            f"roslaunch {pkg} {launch}"
        )
        proc = self._cmd(["bash", "-c", cmd])
        if proc:
            _log_info(f"  [{pkg}/{launch}] PID: {proc.pid}")
        return proc

    # ==================== 状态广播 ====================

    def register_callback(self, callback: Callable[[dict], None]):
        """注册状态回调"""
        if callback not in self._status_callbacks:
            self._status_callbacks.append(callback)

    def unregister_callback(self, callback: Callable[[dict], None]):
        """注销状态回调"""
        if callback in self._status_callbacks:
            self._status_callbacks.remove(callback)

    def start_status_broadcast(self, interval: float = 1.0):
        """启动状态广播线程"""
        if self._status_thread is not None and self._status_thread.is_alive():
            return

        self._running = True
        self._status_thread = threading.Thread(
            target=self._status_loop, args=(interval,)
        )
        self._status_thread.daemon = True
        self._status_thread.start()

    def stop_status_broadcast(self):
        """停止状态广播"""
        self._running = False
        if self._status_thread:
            self._status_thread.join(timeout=2)

    def _status_loop(self, interval: float):
        """状态广播循环"""
        while self._running:
            try:
                state = self.status()
                data = state.to_dict()

                for callback in self._status_callbacks:
                    try:
                        callback(data)
                    except Exception:
                        pass

                time.sleep(interval)
            except Exception:
                time.sleep(interval)

    # ==================== 自动状态更新 ====================

    def _start_auto_update(self):
        """启动自动状态更新线程"""
        if self._auto_update_thread is not None and self._auto_update_thread.is_alive():
            _log_info("Auto update thread already running")
            return

        self._auto_update_running = True

        # 创建线程池用于异步查询
        self._executor = concurrent.futures.ThreadPoolExecutor(max_workers=2)

        self._auto_update_thread = threading.Thread(target=self._auto_update_loop)
        self._auto_update_thread.daemon = True
        self._auto_update_thread.start()
        _log_info("Auto update thread started (1s interval, async ROS queries)")

    def _stop_auto_update(self):
        """停止自动状态更新线程"""
        self._auto_update_running = False
        if self._auto_update_thread:
            self._auto_update_thread.join(timeout=2)
        if self._executor:
            try:
                self._executor.shutdown(wait=False)
            except Exception:
                pass
            _log_info("Auto update thread stopped")

    def _auto_update_loop(self):
        """自动状态更新循环 - 异步查询ROS节点和Topic"""
        while self._auto_update_running:
            try:
                if self._mode == "real" and self._roscore is not None:
                    # 异步查询ROS节点和Topic（不阻塞主循环）
                    # 先尝试设置标志，如果已经有人在更新则跳过
                    if not self._ros_info_updating:
                        self._ros_info_updating = True
                        try:
                            self._executor.submit(self._async_update_ros_info)
                        except Exception as e:
                            _log_warning(f"Failed to submit ROS info update: {e}")
                            self._ros_info_updating = False
                elif self._mode == "simulation":
                    # 模拟模式下生成模拟数据（快，同步执行）
                    self._sim_update_ros_info()

                time.sleep(self._auto_update_interval)
            except Exception as e:
                _log_warning(f"Auto update error: {e}")
                time.sleep(self._auto_update_interval)

    def _async_update_ros_info(self):
        """异步更新ROS节点和Topic信息 - 并发执行"""
        try:
            # 使用线程池并发查询节点和topics
            with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
                future_nodes = executor.submit(self._query_ros_nodes)
                future_topics = executor.submit(self._query_ros_topics)
                # 等待两者完成，设置总超时
                concurrent.futures.wait(
                    [future_nodes, future_topics], 
                    timeout=15,  # 总体超时15秒
                    return_when=concurrent.futures.ALL_COMPLETED
                )
        except Exception as e:
            _log_warning(f"Async ROS info update error: {e}")
        finally:
            self._ros_info_updating = False

    def _query_ros_nodes(self):
        """查询ROS节点列表和详细信息 - 批量命令优化版"""
        try:
            # 获取节点列表
            result = subprocess.run(
                ["bash", "-c", f"source {self.ros_path} && rosnode list"],
                capture_output=True,
                text=True,
                timeout=5,
            )

            if result.returncode != 0:
                return

            node_names = [
                n.strip() for n in result.stdout.strip().split("\n") if n.strip()
            ][:20]  # 限制最多20个节点

            if not node_names:
                with self._lock:
                    self._ros_nodes = []
                return

            # 批量获取节点信息（一次source执行多个命令）
            batch_cmds = []
            for name in node_names:
                safe_name = name.replace('"', '\\"')
                batch_cmds.append(f'echo "NODE:{safe_name}" && rosnode info "{safe_name}" 2>/dev/null || echo "ERROR"')
            
            batch_script = " && ".join(batch_cmds)
            result = subprocess.run(
                ["bash", "-c", f"source {self.ros_path} && {batch_script}"],
                capture_output=True,
                text=True,
                timeout=20,  # 批量命令给更多时间
            )

            # 解析批量输出
            nodes = self._parse_batch_node_output(result.stdout)

            with self._lock:
                self._ros_nodes = nodes

        except (subprocess.TimeoutExpired, Exception) as e:
            _log_warning(f"Failed to query ROS nodes: {e}")

    def _parse_batch_node_output(self, output: str) -> List[Dict]:
        """解析批量节点查询的输出"""
        nodes = []
        current_node = None
        current_section = None
        
        for line in output.split("\n"):
            line = line.strip()
            
            if line.startswith("NODE:"):
                # 保存上一个节点
                if current_node:
                    nodes.append(current_node)
                
                node_name = line[5:].strip()
                current_node = {
                    "name": node_name,
                    "publishing": [],
                    "subscribing": [],
                    "services": [],
                    "alive": True,
                }
                current_section = None
            
            elif current_node is None:
                continue
            
            elif line == "ERROR":
                current_node["alive"] = False
            
            elif line.startswith("Publications:"):
                current_section = "pub"
            elif line.startswith("Subscriptions:"):
                current_section = "sub"
            elif line.startswith("Services:"):
                current_section = "srv"
            elif line.startswith("*") and current_section:
                item = line[1:].strip()
                if current_section == "pub":
                    current_node["publishing"].append(item)
                elif current_section == "sub":
                    current_node["subscribing"].append(item)
                elif current_section == "srv":
                    current_node["services"].append(item)
        
        # 添加最后一个节点
        if current_node:
            nodes.append(current_node)
        
        return nodes

    def _query_ros_topics(self):
        """查询ROS Topic列表和详细信息 - 批量命令优化版"""
        try:
            # 第一步：获取topic列表（一次source）
            result = subprocess.run(
                ["bash", "-c", f"source {self.ros_path} && rostopic list"],
                capture_output=True,
                text=True,
                timeout=5,
            )

            if result.returncode != 0:
                return

            topic_names = [
                t.strip() for t in result.stdout.strip().split("\n") if t.strip()
            ][:20]  # 限制数量

            if not topic_names:
                with self._lock:
                    self._ros_topics = []
                return

            # 第二步：批量获取所有topic信息（一次source执行多个命令）
            # 获取类型和发布者/订阅者信息
            batch_cmds = []
            for name in topic_names:
                safe_name = name.replace('"', '\\"')
                # 获取类型和info信息
                batch_cmds.append(
                    f'echo "TOPIC:{safe_name}" && '
                    f'rostopic type "{safe_name}" 2>/dev/null || echo "unknown" && '
                    f'echo "INFO_START" && '
                    f'rostopic info "{safe_name}" 2>/dev/null || echo "" && '
                    f'echo "INFO_END"'
                )
            
            batch_script = " && ".join(batch_cmds)
            result = subprocess.run(
                ["bash", "-c", f"source {self.ros_path} && {batch_script}"],
                capture_output=True,
                text=True,
                timeout=20,  # 批量命令给更多时间
            )

            # 解析批量输出
            topics = self._parse_batch_topic_output(result.stdout)

            with self._lock:
                self._ros_topics = topics

        except (subprocess.TimeoutExpired, Exception) as e:
            _log_warning(f"Failed to query ROS topics: {e}")

    def _parse_batch_topic_output(self, output: str) -> List[Dict]:
        """解析批量topic查询的输出（包含类型和发布者/订阅者）"""
        topics = []
        current_topic = None
        in_info_section = False
        current_section = None
        
        for line in output.split("\n"):
            line_stripped = line.strip()
            
            if line_stripped.startswith("TOPIC:"):
                # 保存上一个topic
                if current_topic:
                    topics.append(current_topic)
                
                topic_name = line_stripped[6:].strip()
                current_topic = {
                    "name": topic_name,
                    "type": "unknown",
                    "publishers": [],
                    "subscribers": [],
                }
                in_info_section = False
                current_section = None
            
            elif current_topic is None:
                continue
            
            elif line_stripped == "INFO_START":
                in_info_section = True
                current_section = None
            
            elif line_stripped == "INFO_END":
                in_info_section = False
                current_section = None
            
            elif not in_info_section and current_topic["type"] == "unknown":
                # 这是类型行
                if line_stripped and not line_stripped.startswith("TOPIC:"):
                    current_topic["type"] = line_stripped
            
            elif in_info_section:
                # 解析 rostopic info 输出
                if line_stripped.startswith("Type:"):
                    # 类型行，可以覆盖之前的类型
                    type_str = line_stripped[5:].strip()
                    if type_str:
                        current_topic["type"] = type_str
                elif line_stripped.startswith("Publishers:"):
                    current_section = "pub"
                elif line_stripped.startswith("Subscribers:"):
                    current_section = "sub"
                elif line_stripped.startswith("*") and current_section:
                    # 节点行: "* /node_name (http://...)"
                    node_name = line_stripped[1:].strip().split(" ")[0]
                    if current_section == "pub":
                        current_topic["publishers"].append(node_name)
                    elif current_section == "sub":
                        current_topic["subscribers"].append(node_name)
        
        # 添加最后一个topic
        if current_topic:
            topics.append(current_topic)
        
        return topics

    def _sim_update_ros_info(self):
        """模拟模式下更新ROS信息"""
        # 生成模拟的节点和topic数据
        sim_nodes = []
        sim_topics = []

        if self._sim_state["roscore"]:
            # 模拟roscore节点
            sim_nodes.append(
                {
                    "name": "/rosout",
                    "publishing": ["/rosout_agg"],
                    "subscribing": ["/rosout"],
                    "services": ["/rosout/get_loggers", "/rosout/set_logger_level"],
                    "alive": True,
                }
            )

            # 模拟/rosout_agg topic
            sim_topics.append(
                {
                    "name": "/rosout_agg",
                    "type": "rosgraph_msgs/Log",
                    "publishers": ["/rosout"],
                    "subscribers": [],
                }
            )

            # 根据启动的传感器节点生成模拟数据
            for name, state in self._sim_state["nodes"].items():
                if state.get("alive"):
                    node_name = f"/{name}"
                    topics = self._sim_get_topics(name)

                    sim_nodes.append(
                        {
                            "name": node_name,
                            "publishing": topics,
                            "subscribing": ["/rosout"],
                            "services": [
                                f"{node_name}/get_loggers",
                                f"{node_name}/set_logger_level",
                            ],
                            "alive": True,
                        }
                    )

                    # 生成topic信息
                    for topic in topics:
                        msg_type = self._sim_get_topic_type(topic)
                        sim_topics.append(
                            {
                                "name": topic,
                                "type": msg_type,
                                "publishers": [node_name],
                                "subscribers": ["/rviz"] if "image" in topic else [],
                            }
                        )

            # 录制状态下添加kitti_recorder节点
            if self._sim_state.get("recording"):
                sim_nodes.append(
                    {
                        "name": "/kitti_recorder",
                        "publishing": [],
                        "subscribing": [
                            "/gps/fix",
                            "/camera/image_raw",
                            "/zed2/left/image_rect_color",
                            "/livox/lidar",
                            "/livox/imu",
                        ],
                        "services": [
                            "/kitti_recorder/get_loggers",
                            "/kitti_recorder/set_logger_level",
                        ],
                        "alive": True,
                    }
                )
                # 给相关topics添加订阅者
                for topic in sim_topics:
                    if topic["name"] in [
                        "/gps/fix",
                        "/camera/image_raw",
                        "/zed2/left/image_rect_color",
                        "/livox/lidar",
                        "/livox/imu",
                    ]:
                        if "/kitti_recorder" not in topic["subscribers"]:
                            topic["subscribers"].append("/kitti_recorder")

            # 回放状态下添加rosbag_play节点
            if self._sim_state.get("replaying"):
                sim_nodes.append(
                    {
                        "name": "/rosbag_play",
                        "publishing": [
                            "/gps/fix",
                            "/camera/image_raw",
                            "/zed2/left/image_rect_color",
                            "/livox/lidar",
                            "/livox/imu",
                        ],
                        "subscribing": [],
                        "services": [],
                        "alive": True,
                    }
                )
                # 给相关topics添加发布者
                for topic in sim_topics:
                    if topic["name"] in [
                        "/gps/fix",
                        "/camera/image_raw",
                        "/zed2/left/image_rect_color",
                        "/livox/lidar",
                        "/livox/imu",
                    ]:
                        if "/rosbag_play" not in topic["publishers"]:
                            topic["publishers"].append("/rosbag_play")

            # 添加一些通用的模拟订阅者（如rviz）
            image_topics = [t["name"] for t in sim_topics if "image" in t["name"]]
            for topic in sim_topics:
                if (
                    topic["name"] in image_topics
                    and "/rviz" not in topic["subscribers"]
                ):
                    topic["subscribers"].append("/rviz")

        with self._lock:
            self._ros_nodes = sim_nodes
            self._ros_topics = sim_topics

    def _sim_get_topic_type(self, topic: str) -> str:
        """根据topic名称获取模拟的消息类型"""
        type_map = {
            "/gps/fix": "sensor_msgs/NavSatFix",
            "/gps/vel": "geometry_msgs/TwistStamped",
            "/gps/navsat": "sensor_msgs/NavSatFix",
            "/camera/image_raw": "sensor_msgs/Image",
            "/camera/camera_info": "sensor_msgs/CameraInfo",
            "/camera/image_raw/compressed": "sensor_msgs/CompressedImage",
            "/zed2/left/image_rect_color": "sensor_msgs/Image",
            "/zed2/depth/depth_registered": "sensor_msgs/Image",
            "/zed2/left/camera_info": "sensor_msgs/CameraInfo",
            "/livox/lidar": "sensor_msgs/PointCloud2",
            "/livox/imu": "sensor_msgs/Imu",
            "/rosout": "rosgraph_msgs/Log",
            "/rosout_agg": "rosgraph_msgs/Log",
        }
        return type_map.get(topic, "std_msgs/String")

    def get_ros_graph(self) -> Dict:
        """获取ROS图信息（节点和Topic）"""
        with self._lock:
            return {"nodes": self._ros_nodes, "topics": self._ros_topics}

    def get_system_resources(self) -> SystemResources:
        """获取系统资源使用情况"""
        try:
            # 使用 psutil 获取系统资源
            import psutil

            # CPU 使用率
            cpu_percent = psutil.cpu_percent(interval=0.1)

            # 内存信息
            memory = psutil.virtual_memory()
            memory_used_gb = memory.used / (1024**3)
            memory_total_gb = memory.total / (1024**3)
            memory_percent = memory.percent

            # 磁盘信息（根目录）
            disk = psutil.disk_usage("/")
            disk_used_gb = disk.used / (1024**3)
            disk_total_gb = disk.total / (1024**3)
            disk_percent = disk.percent

            return SystemResources(
                cpu_percent=cpu_percent,
                memory_percent=memory_percent,
                memory_used_gb=memory_used_gb,
                memory_total_gb=memory_total_gb,
                disk_percent=disk_percent,
                disk_used_gb=disk_used_gb,
                disk_total_gb=disk_total_gb,
            )
        except ImportError:
            # psutil 未安装，返回空值
            return SystemResources()
        except Exception as e:
            _log_warning(f"Failed to get system resources: {e}")
            return SystemResources()

    def _parse_folder_time(self, folder_name: str) -> tuple:
        """从文件夹名解析时间，返回 (timestamp, time_str)"""
        try:
            # 格式: 2025-11-04_15-00
            from datetime import datetime

            dt = datetime.strptime(folder_name, "%Y-%m-%d_%H-%M")
            return dt.timestamp(), dt.strftime("%Y-%m-%d %H:%M")
        except ValueError:
            # 解析失败，返回当前时间
            import time

            now = time.time()
            return now, time.strftime("%Y-%m-%d %H:%M", time.localtime(now))

    def get_recording_folders(self) -> List[Dict]:
        """获取所有录制文件夹列表（按时间排序）"""
        try:
            base_path = Path(self.bag_path)
            if not base_path.exists():
                return []

            folders = []
            for folder in base_path.iterdir():
                if folder.is_dir() and "_" in folder.name:
                    try:
                        stat = folder.stat()
                        # 从文件夹名解析时间
                        parsed_ts, parsed_str = self._parse_folder_time(folder.name)
                        folders.append(
                            {
                                "name": folder.name,
                                "path": str(folder),
                                "created": parsed_ts,  # 使用解析的时间戳用于排序
                                "created_str": parsed_str,  # 使用解析的时间字符串
                            }
                        )
                    except OSError:
                        continue

            # 按解析的时间倒序（最新的在前）
            folders.sort(key=lambda x: x["created"], reverse=True)
            return folders

        except Exception as e:
            _log_warning(f"Failed to get recording folders: {e}")
            return []

    def get_folder_contents(self, folder_name: str) -> Optional[Dict]:
        """获取指定文件夹的内容和大小信息"""
        try:
            base_path = Path(self.bag_path)
            folder_path = base_path / folder_name

            # 安全检查：确保路径在 bag_path 下
            if not str(folder_path.resolve()).startswith(str(base_path.resolve())):
                _log_warning(f"Invalid folder path: {folder_name}")
                return None

            if not folder_path.exists() or not folder_path.is_dir():
                return None

            # 获取子目录信息
            contents = []
            total_size = 0

            for item in sorted(folder_path.iterdir()):
                if item.is_dir():
                    # 计算目录大小
                    size = self._calc_dir_size(item)
                    total_size += size

                    # 特殊处理 rosbag 目录，列出 bag 文件
                    bag_files = []
                    if item.name == "rosbag":
                        for bag in sorted(item.glob("*.bag*")):  # 包括 .bag.active
                            bag_size = bag.stat().st_size
                            bag_files.append(
                                {
                                    "name": bag.name,
                                    "size": bag_size,
                                    "size_str": self._format_size(bag_size),
                                    "is_active": bag.name.endswith(".active"),
                                }
                            )

                    contents.append(
                        {
                            "name": item.name,
                            "size": size,
                            "size_str": self._format_size(size),
                            "type": "directory",
                            "bag_files": bag_files if bag_files else None,
                        }
                    )

            return {
                "folder_name": folder_name,
                "path": str(folder_path),
                "total_size": total_size,
                "total_size_str": self._format_size(total_size),
                "contents": contents,
                "created": folder_path.stat().st_ctime,
            }

        except Exception as e:
            _log_warning(f"Failed to get folder contents: {e}")
            return None

    def _calc_dir_size(self, path: Path) -> int:
        """计算目录总大小（字节）"""
        total = 0
        try:
            for item in path.rglob("*"):
                if item.is_file():
                    total += item.stat().st_size
        except OSError:
            pass
        return total

    def _format_size(self, size_bytes: int) -> str:
        """格式化文件大小显示"""
        if size_bytes < 1024:
            return f"{size_bytes}B"
        elif size_bytes < 1024 * 1024:
            return f"{size_bytes / 1024:.1f}K"
        elif size_bytes < 1024 * 1024 * 1024:
            return f"{size_bytes / (1024 * 1024):.1f}M"
        else:
            return f"{size_bytes / (1024 * 1024 * 1024):.2f}G"

    def close(self):
        """关闭管理器，清理所有资源"""
        _log_info("Closing sensor manager...")
        self.stop()
        self.stop_status_broadcast()
        self._stop_auto_update()
        self._safe_shutdown_executor(wait=True)
        _log_info("Sensor manager closed")

    def __del__(self):
        """析构函数，确保资源被释放"""
        self._safe_shutdown_executor(wait=False)

    def _safe_shutdown_executor(self, wait: bool = True):
        """安全关闭线程池，避免重复关闭"""
        if self._executor is None:
            return
        try:
            self._executor.shutdown(wait=wait)
        except RuntimeError:
            # Executor already shutdown
            pass
        except Exception as e:
            _log_warning(f"Failed to shutdown executor: {e}")


# 全局单例
_sensor_manager: Optional[SensorManagerV2] = None


def get_sensor_manager(
    workspace: str = "/home/nvidia/Documents/camera/src",
    bag_path: str = "/home/nvidia/Documents/camera/kitti_data",
    ros_path: str = "/opt/ros/melodic/setup.bash",
) -> SensorManagerV2:
    """获取传感器管理器单例"""
    global _sensor_manager
    if _sensor_manager is None:
        _sensor_manager = SensorManagerV2(workspace, bag_path, ros_path)
    return _sensor_manager


def reset_sensor_manager():
    """重置单例（用于测试）"""
    global _sensor_manager
    _sensor_manager = None
