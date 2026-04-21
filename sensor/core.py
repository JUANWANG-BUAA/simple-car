#!/usr/bin/env python3
"""
ROS传感器节点管理器 V2 - 核心模块

特性:
- 自动检测运行环境 (Windows/Linux)
- 模拟模式：无ROS环境时提供模拟状态
- 真实模式：完整ROS传感器管理
- 统一的PID/PGID管理
- 实时状态监控
"""

import subprocess
import time
import signal
import os
import platform
import threading
import concurrent.futures
import itertools
import shlex
from typing import List, Dict, Optional, Callable
from pathlib import Path

from .enums import SensorStatus, RecordStatus
from .models import ProcessInfo, SensorNodeInfo, SensorManagerState, SystemResources
from .utils import _log_info, _log_warning, _log_error
from .system_monitor import get_system_resources
from .file_browser import RecordingFileBrowser
from .ros_query import RosQueryManager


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
        ("sensorgps", "sensorgpsstar", "sensorgps.launch"),
        ("camera_publisher", "opencv_camera_publisher", "camera_publisher.launch"),
        ("zed2", "zed_wrapper", "zed2.launch"),
        ("camera_compress", "opencv_camera_publisher", "camera_compress.launch"),
        ("livox", "livox_ros_driver2", "rviz_HAP.launch"),
    ]
    DUMMY_SENSOR_NODES = [
        ("sensorgps", "simplecar_dummy_sensors", "dummy_gps.launch"),
        ("camera_publisher", "simplecar_dummy_sensors", "dummy_camera_publisher.launch"),
        ("camera_compress", "simplecar_dummy_sensors", "dummy_camera_compress.launch"),
        ("zed2", "simplecar_dummy_sensors", "dummy_zed2.launch"),
        ("livox", "simplecar_dummy_sensors", "dummy_livox.launch"),
        ("sensor_health", "simplecar_dummy_sensors", "dummy_health.launch"),
    ]
    EXPECTED_ROLE_NODES = {
        "sensors": [
            "/sensorgps",
            "/camera_publisher",
            "/zed2",
            "/camera_compress",
            "/livox",
            "/sensor_health",
        ],
        "record": ["/kitti_recorder"],
        "replay": ["/rosbag_play"],
    }
    LIMITED_CLEANUP_PATTERNS = [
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
        "rosbag play",
    ]
    
    def __init__(
        self,
        workspace: str = "/home/nvidia/Documents/camera/src",
        bag_path: str = "/home/nvidia/Documents/camera/kitti_data",
        ros_path: str = "/opt/ros/melodic/setup.bash",
        profile: str = "real",
    ):
        self.workspace = workspace
        self.bag_path = bag_path
        self.ros_path = ros_path
        self.profile = profile
        
        # 创建bag目录
        try:
            os.makedirs(self.bag_path, exist_ok=True)
        except OSError:
            pass
        
        # 检测运行模式
        self._mode = self._detect_mode()
        self._available = True  # 模拟模式也是可用的
        
        # 进程管理
        self._roscore: Optional[subprocess.Popen] = None
        self._nodes: Dict[str, subprocess.Popen] = {}
        self._bag_proc: Optional[subprocess.Popen] = None
        self._replay_proc: Optional[subprocess.Popen] = None
        
        # 模拟模式状态
        self._sim_state = {
            'roscore': False,
            'nodes': {},
            'recording': False,
            'replaying': False,
        }
        
        # 状态回调
        self._status_callbacks: List[Callable[[dict], None]] = []
        self._status_thread: Optional[threading.Thread] = None
        self._running = False
        
        # 自动状态更新线程
        self._auto_update_thread: Optional[threading.Thread] = None
        self._auto_update_running = False
        self._auto_update_interval = 1.0
        
        # 线程池用于异步执行ROS查询
        self._executor: Optional[concurrent.futures.ThreadPoolExecutor] = None
        
        # 缓存的ROS节点和Topic信息
        self._ros_nodes: List[Dict] = []
        self._ros_topics: List[Dict] = []
        self._ros_info_update_lock = threading.Lock()
        
        # 锁
        self._lock = threading.RLock()
        self._closed = False
        
        # 命令执行状态锁
        self._cmd_locks = {
            'start': threading.Lock(),
            'stop': threading.Lock(),
            'record': threading.Lock(),
            'stop_record': threading.Lock(),
            'replay': threading.Lock(),
            'stop_replay': threading.Lock(),
            'kill_all': threading.Lock(),
        }
        self._sim_pid_counter = itertools.count(start=1000)
        
        # 初始化子模块
        self._file_browser = RecordingFileBrowser(bag_path)
        self._ros_query = RosQueryManager(ros_path)
        
        if self._mode == 'simulation':
            self._init_sim_state()
    
    def _init_sim_state(self):
        """初始化模拟节点状态"""
        for name, pkg, launch in self._active_sensor_nodes():
            self._sim_state['nodes'][name] = {
                'alive': False,
                'pid': None,
                'pgid': None,
                'start_time': None
            }

    def _active_sensor_nodes(self):
        if self.profile == "dummy":
            return self.DUMMY_SENSOR_NODES
        return self.SENSOR_NODES
    
    def _detect_mode(self) -> str:
        """检测运行模式"""
        if platform.system() == 'Windows':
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
    
    # ==================== 模拟模式辅助方法 ====================
    
    def _sim_generate_pid(self) -> int:
        """生成模拟PID"""
        return next(self._sim_pid_counter)
    
    def _sim_get_process_info(self, name: str, alive: bool = False) -> ProcessInfo:
        """获取模拟进程信息"""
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
    
    def _sim_get_topics(self, node_name: str) -> List[str]:
        """获取模拟节点的topic列表"""
        topics_map = {
            'sensorgps': ['/gps/fix', '/gps/vel', '/gps/navsat'],
            'camera_publisher': ['/camera/image_raw', '/camera/camera_info'],
            'zed2': ['/zed2/left/image_rect_color', '/zed2/depth/depth_registered'],
            'camera_compress': ['/camera/image_raw/compressed'],
            'livox': ['/livox/lidar', '/livox/imu'],
        }
        return topics_map.get(node_name, [])
    
    # ==================== 核心控制方法 ====================

    def _try_acquire_cmd_lock(self, name: str) -> bool:
        return self._cmd_locks[name].acquire(blocking=False)

    def _release_cmd_lock(self, name: str) -> None:
        lock = self._cmd_locks[name]
        if lock.locked():
            lock.release()
    
    def start(self) -> bool:
        """启动传感器发布"""
        if not self._try_acquire_cmd_lock('start'):
            return False

        try:
            with self._lock:
                if self._mode == 'simulation':
                    return self._sim_start()
                return self._real_start()
        finally:
            self._release_cmd_lock('start')
    
    def _sim_start(self) -> bool:
        """模拟模式启动"""
        _log_info("[SIMULATION] Starting sensors...")
        time.sleep(0.5)
        self._sim_state['roscore'] = True
        
        for name, pkg, launch in self._active_sensor_nodes():
            time.sleep(0.2)
            pid = self._sim_generate_pid()
            self._sim_state['nodes'][name] = {
                'alive': True,
                'pid': pid,
                'pgid': pid,
                'start_time': time.time()
            }
            _log_info(f"[SIMULATION] Node '{name}' started (PID: {pid})")
        
        self._start_auto_update()
        _log_info(f"[SIMULATION] All {len(self._active_sensor_nodes())} nodes started")
        return True
    
    def _real_start(self) -> bool:
        """真实模式启动"""
        try:
            _log_info("Starting roscore...")
            self._roscore = self._cmd(
                ["bash", "-c", f"source {shlex.quote(self.ros_path)} && roscore"]
            )
            if self._roscore is None:
                _log_error("Failed to launch roscore process")
                return False

            _log_info(f"roscore started (PID: {self._roscore.pid})")
            time.sleep(2)
            roscore_exit_code = self._roscore.poll()
            if roscore_exit_code is not None:
                _log_error(f"roscore exited early with code {roscore_exit_code}")
                self._roscore = None
                return False
            
            active_nodes = self._active_sensor_nodes()
            _log_info(f"Starting {len(active_nodes)} sensor nodes for profile '{self.profile}'...")
            for name, pkg, launch in active_nodes:
                _log_info(f"Starting node '{name}' ({pkg}/{launch})...")
                self._nodes[name] = self._rosrun(pkg, launch)
                if self._nodes[name]:
                    _log_info(f"Node '{name}' started (PID: {self._nodes[name].pid})")
                time.sleep(1)
            
            self._start_auto_update()
            _log_info("All sensor nodes started successfully")
            return True
        except Exception as e:
            _log_error(f"Failed to start sensors: {e}")
            return False
    
    def stop(self) -> bool:
        """停止所有传感器节点"""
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
        """模拟模式停止"""
        self._stop_auto_update()
        
        _log_info("[SIMULATION] Stopping sensors...")
        time.sleep(0.3)
        self._sim_state['roscore'] = False
        for name in self._sim_state['nodes']:
            self._sim_state['nodes'][name]['alive'] = False
            self._sim_state['nodes'][name]['pid'] = None
            self._sim_state['nodes'][name]['pgid'] = None
        
        self._ros_nodes = []
        self._ros_topics = []
        _log_info("[SIMULATION] All nodes stopped")
        return True
    
    def _real_stop(self) -> bool:
        """真实模式停止"""
        try:
            self._stop_auto_update()

            for name, proc in list(self._nodes.items()):
                self._kill(proc, name)
            self._nodes.clear()

            self._shutdown_expected_nodes(self.EXPECTED_ROLE_NODES["record"])
            self._shutdown_expected_nodes(self.EXPECTED_ROLE_NODES["replay"])
            self._shutdown_expected_nodes(self.EXPECTED_ROLE_NODES["sensors"])
            self._limited_cleanup()

            self._kill(self._roscore, "roscore")
            self._roscore = None

            self._ros_nodes = []
            self._ros_topics = []

            _log_info("All sensors stopped")
            return True
        except Exception as e:
            _log_error(f"Failed to stop sensors: {e}")
            return False
    
    # ==================== 录制控制 ====================
    
    def record(self) -> bool:
        """开始录制"""
        if not self._try_acquire_cmd_lock('record'):
            return True

        try:
            with self._lock:
                if self._mode == 'simulation':
                    if self._sim_state['recording']:
                        return False
                    self._sim_state['recording'] = True
                    return True
                
                if "kitti_recorder" in self._nodes:
                    return False
                
                self._nodes["kitti_recorder"] = self._rosrun("kitti_recorder", "recorder.launch")
                return True
        finally:
            self._release_cmd_lock('record')
    
    def stop_record(self) -> bool:
        """停止录制"""
        if not self._try_acquire_cmd_lock('stop_record'):
            return True

        try:
            with self._lock:
                if self._mode == 'simulation':
                    self._sim_state['recording'] = False
                    return True
                
                if "kitti_recorder" in self._nodes:
                    self._kill(self._nodes["kitti_recorder"], "kitti_recorder")
                    del self._nodes["kitti_recorder"]
                self._shutdown_expected_nodes(self.EXPECTED_ROLE_NODES["record"])
                return True
        finally:
            self._release_cmd_lock('stop_record')
    
    def replay(self, bag_file: str = None, loop: bool = False) -> bool:
        """回放bag文件"""
        if not self._try_acquire_cmd_lock('replay'):
            return True

        try:
            with self._lock:
                if self._mode == 'simulation':
                    self._sim_state['replaying'] = True
                    return True
                
                if bag_file is None:
                    files = self._file_browser.get_bag_files()
                    if not files:
                        return False
                    bag_file = files[-1]
                
                loop_flag = "-l" if loop else ""
                cmd = f"source {shlex.quote(self.ros_path)} && rosbag play {loop_flag} {shlex.quote(bag_file)}"
                self._replay_proc = self._cmd(["bash", "-c", cmd], pipe=True)
                return True
        finally:
            self._release_cmd_lock('replay')
    
    def stop_replay(self) -> bool:
        """停止回放"""
        if not self._try_acquire_cmd_lock('stop_replay'):
            return True

        try:
            with self._lock:
                if self._mode == 'simulation':
                    self._sim_state['replaying'] = False
                    return True
                
                if self._replay_proc:
                    try:
                        os.killpg(os.getpgid(self._replay_proc.pid), signal.SIGINT)
                    except OSError:
                        pass
                    self._replay_proc = None
                self._shutdown_expected_nodes(self.EXPECTED_ROLE_NODES["replay"])
                return True
        finally:
            self._release_cmd_lock('stop_replay')
    
    def kill_all(self) -> bool:
        """强制停止所有"""
        if not self._try_acquire_cmd_lock('kill_all'):
            return True

        try:
            self.stop()
            self.stop_record()
            self.stop_replay()
            return True
        finally:
            self._release_cmd_lock('kill_all')
    
    # ==================== 状态查询 ====================
    
    def status(self) -> SensorManagerState:
        """获取完整状态"""
        with self._lock:
            if self._mode == 'simulation':
                return self._sim_status()
            return self._real_status()
    
    def _sim_status(self) -> SensorManagerState:
        """模拟模式状态"""
        roscore_alive = self._sim_state['roscore']
        roscore_info = self._sim_get_process_info("roscore", roscore_alive)
        
        nodes = {}
        for name, pkg, launch in self._active_sensor_nodes():
            node_state = self._sim_state['nodes'].get(name, {})
            alive = node_state.get('alive', False)
            
            process_info = ProcessInfo(
                pid=node_state.get('pid'),
                pgid=node_state.get('pgid'),
                name=name,
                alive=alive,
                start_time=node_state.get('start_time')
            )
            
            status = SensorStatus.RUNNING if alive else SensorStatus.STOPPED
            
            nodes[name] = SensorNodeInfo(
                name=name,
                package=pkg,
                launch=launch,
                status=status,
                process=process_info,
                topics=self._sim_get_topics(name) if alive else []
            )
        
        recording = self._sim_state['recording']
        record_info = self._sim_get_process_info("kitti_recorder", recording)
        record_status = RecordStatus.RECORDING if recording else RecordStatus.IDLE
        
        replaying = self._sim_state['replaying']
        replay_info = self._sim_get_process_info("rosbag_play", replaying)
        if replaying:
            record_status = RecordStatus.REPLAYING
        
        return SensorManagerState(
            mode='simulation',
            available=True,
            roscore=roscore_info,
            nodes=nodes,
            record_status=record_status.value,
            record_process=record_info,
            replay_process=replay_info,
            bag_files=[],
            ros_nodes=[],
            ros_topics=[],
            system_resources=get_system_resources()
        )
    
    def _real_status(self) -> SensorManagerState:
        """真实模式状态"""
        def is_alive(p):
            return p is not None and p.poll() is None
        
        def get_pid(p):
            return p.pid if p else None
        
        def get_pgid(pid):
            if pid is None:
                return None
            try:
                return os.getpgid(pid)
            except OSError:
                return None
        
        roscore_pid = get_pid(self._roscore)
        roscore_pgid = get_pgid(roscore_pid)
        roscore_alive = is_alive(self._roscore)
        
        roscore_info = ProcessInfo(
            pid=roscore_pid,
            pgid=roscore_pgid,
            name="roscore",
            alive=roscore_alive
        )
        
        nodes = {}
        for name, pkg, launch in self._active_sensor_nodes():
            proc = self._nodes.get(name)
            pid = get_pid(proc)
            pgid = get_pgid(pid)
            alive = is_alive(proc)
            
            process_info = ProcessInfo(
                pid=pid,
                pgid=pgid,
                name=name,
                alive=alive
            )
            
            status = SensorStatus.RUNNING if alive else SensorStatus.STOPPED
            
            nodes[name] = SensorNodeInfo(
                name=name,
                package=pkg,
                launch=launch,
                status=status,
                process=process_info
            )
        
        recorder_proc = self._nodes.get("kitti_recorder")
        recorder_pid = get_pid(recorder_proc)
        recorder_pgid = get_pgid(recorder_pid)
        recording = is_alive(recorder_proc)
        
        record_info = ProcessInfo(
            pid=recorder_pid,
            pgid=recorder_pgid,
            name="kitti_recorder",
            alive=recording
        )
        
        record_status = RecordStatus.RECORDING if recording else RecordStatus.IDLE
        
        replay_pid = get_pid(self._replay_proc)
        replay_pgid = get_pgid(replay_pid)
        replaying = is_alive(self._replay_proc)
        
        replay_info = ProcessInfo(
            pid=replay_pid,
            pgid=replay_pgid,
            name="rosbag_play",
            alive=replaying
        )
        
        if replaying:
            record_status = RecordStatus.REPLAYING
        
        system_resources = get_system_resources()
        
        return SensorManagerState(
            mode='real',
            available=True,
            roscore=roscore_info,
            nodes=nodes,
            record_status=record_status.value,
            record_process=record_info,
            replay_process=replay_info,
            bag_files=self._file_browser.get_bag_files(),
            ros_nodes=self._ros_nodes,
            ros_topics=self._ros_topics,
            system_resources=system_resources
        )
    
    # ==================== 文件浏览 ====================
    
    def get_recording_folders(self) -> List[Dict]:
        """获取录制文件夹列表"""
        return self._file_browser.get_recording_folders()
    
    def get_folder_contents(self, folder_name: str) -> Optional[Dict]:
        """获取文件夹内容"""
        return self._file_browser.get_folder_contents(folder_name)
    
    # ==================== ROS 图信息 ====================
    
    def get_ros_graph(self) -> Dict:
        """获取ROS图信息"""
        with self._lock:
            return {
                'nodes': self._ros_nodes,
                'topics': self._ros_topics
            }
    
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
        self._status_thread = threading.Thread(target=self._status_loop, args=(interval,))
        self._status_thread.daemon = True
        self._status_thread.start()
    
    def stop_status_broadcast(self):
        """停止状态广播"""
        self._running = False
        if self._status_thread:
            self._status_thread.join(timeout=2)
            self._status_thread = None
    
    def _status_loop(self, interval: float):
        """状态广播循环"""
        while self._running:
            try:
                state = self.status()
                data = state.to_dict()
                
                for callback in self._status_callbacks:
                    try:
                        callback(data)
                    except Exception as e:
                        _log_warning(f"Status callback failed: {e}")
                
                time.sleep(interval)
            except Exception as e:
                _log_warning(f"Status loop error: {e}")
                time.sleep(interval)
    
    # ==================== 自动状态更新 ====================
    
    def _start_auto_update(self):
        """启动自动状态更新线程"""
        if self._auto_update_thread is not None and self._auto_update_thread.is_alive():
            return
        
        self._auto_update_running = True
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
            self._auto_update_thread = None
        if self._executor:
            try:
                self._executor.shutdown(wait=False)
            except Exception:
                pass
            self._executor = None
        self._release_ros_info_update_lock()
        _log_info("Auto update thread stopped")
    
    def _release_ros_info_update_lock(self, _future=None):
        """释放 ROS 图更新锁。"""
        try:
            if self._ros_info_update_lock.locked():
                self._ros_info_update_lock.release()
        except RuntimeError:
            pass
    
    def _auto_update_loop(self):
        """自动状态更新循环"""
        while self._auto_update_running:
            try:
                if self._mode == 'real' and self._roscore is not None:
                    if self._ros_info_update_lock.acquire(blocking=False):
                        executor = self._executor
                        if executor is None:
                            self._release_ros_info_update_lock()
                            time.sleep(self._auto_update_interval)
                            continue
                        try:
                            future = executor.submit(self._async_update_ros_info)
                            future.add_done_callback(self._release_ros_info_update_lock)
                        except Exception:
                            self._release_ros_info_update_lock()
                            raise
                elif self._mode == 'simulation':
                    self._sim_update_ros_info()
                
                time.sleep(self._auto_update_interval)
            except Exception as e:
                _log_warning(f"Auto update error: {e}")
                time.sleep(self._auto_update_interval)
    
    def _async_update_ros_info(self):
        """异步更新ROS节点和Topic信息"""
        try:
            new_nodes = self._ros_query.query_ros_nodes()
            new_topics = self._ros_query.query_ros_topics()
            with self._lock:
                self._ros_nodes = new_nodes
                self._ros_topics = new_topics
        except Exception as e:
            _log_warning(f"Async ROS info update error: {e}")
    
    def _sim_update_ros_info(self):
        """模拟模式下更新ROS信息"""
        sim_nodes = []
        sim_topics = []
        
        if self._sim_state['roscore']:
            sim_nodes.append({
                'name': '/rosout',
                'publishing': ['/rosout_agg'],
                'subscribing': ['/rosout'],
                'services': ['/rosout/get_loggers', '/rosout/set_logger_level'],
                'alive': True
            })
            
            sim_topics.append({
                'name': '/rosout_agg',
                'type': 'rosgraph_msgs/Log',
                'publishers': ['/rosout'],
                'subscribers': []
            })
            
            for name, state in self._sim_state['nodes'].items():
                if state.get('alive'):
                    node_name = f'/{name}'
                    topics = self._sim_get_topics(name)
                    
                    sim_nodes.append({
                        'name': node_name,
                        'publishing': topics,
                        'subscribing': ['/rosout'],
                        'services': [f'{node_name}/get_loggers', f'{node_name}/set_logger_level'],
                        'alive': True
                    })
                    
                    for topic in topics:
                        sim_topics.append({
                            'name': topic,
                            'type': 'sensor_msgs/Image',
                            'publishers': [node_name],
                            'subscribers': []
                        })
        
        with self._lock:
            self._ros_nodes = sim_nodes
            self._ros_topics = sim_topics
    
    # ==================== 辅助方法 ====================
    
    def _cmd(self, cmd: List[str], pipe: bool = False) -> Optional[subprocess.Popen]:
        """执行命令"""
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
        except Exception:
            return None
    
    def _kill(self, proc: subprocess.Popen, name: str = ""):
        """停止进程"""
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

    def _shutdown_expected_nodes(self, expected_nodes: List[str]) -> None:
        try:
            current_nodes = set(self._ros_query.list_node_names())
        except Exception as e:
            _log_warning(f"Failed to list residual ROS nodes during stop: {e}")
            return

        for node_name in expected_nodes:
            if node_name not in current_nodes:
                continue
            try:
                if self._ros_query.shutdown_node(node_name, reason="sensor stop requested by SimpleCar"):
                    _log_info(f"Requested ROS shutdown for residual node {node_name}")
                else:
                    _log_warning(f"Failed to request ROS shutdown for residual node {node_name}")
            except Exception as e:
                _log_warning(f"ROS shutdown request for residual node {node_name} failed: {e}")

    def _limited_cleanup(self) -> Dict[str, bool]:
        cleanup_parts = []
        for pattern in self.LIMITED_CLEANUP_PATTERNS:
            quoted_pattern = shlex.quote(pattern)
            cleanup_parts.append(f"pkill -15 -f {quoted_pattern} 2>/dev/null || true")
        if not cleanup_parts:
            return {"ok": True, "timed_out": False, "forced_kill": False}

        proc = None
        try:
            popen_kwargs = {
                "stdout": subprocess.PIPE,
                "stderr": subprocess.PIPE,
            }
            if hasattr(os, "setsid"):
                popen_kwargs["preexec_fn"] = os.setsid
            proc = subprocess.Popen(
                ["bash", "-c", "\n".join(cleanup_parts)],
                **popen_kwargs,
            )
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
    
    def _rosrun(self, pkg: str, launch: str) -> subprocess.Popen:
        """运行ROS launch"""
        workspace_setup = f"{self.workspace}/../devel/setup.bash"
        cmd = (
            f"source {shlex.quote(self.ros_path)} && "
            f"source {shlex.quote(workspace_setup)} && "
            f"roslaunch {shlex.quote(pkg)} {shlex.quote(launch)}"
        )
        proc = self._cmd(["bash", "-c", cmd])
        if proc:
            _log_info(f"  [{pkg}/{launch}] PID: {proc.pid}")
        return proc
    
    # ==================== 资源清理 ====================
    
    def close(self):
        """关闭管理器，清理所有资源"""
        if getattr(self, "_closed", False):
            return

        self._closed = True
        _log_info("Closing sensor manager...")
        try:
            self.stop()
        except Exception as e:
            _log_warning(f"Sensor manager stop during close failed: {e}")
        try:
            self.stop_status_broadcast()
        except Exception as e:
            _log_warning(f"Stop status broadcast during close failed: {e}")
        try:
            self._stop_auto_update()
        except Exception as e:
            _log_warning(f"Stop auto update during close failed: {e}")
        self._executor = None
        _log_info("Sensor manager closed")
    
    def __del__(self):
        """析构函数"""
        try:
            self.close()
        except Exception:
            pass
