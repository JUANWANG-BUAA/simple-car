#!/usr/bin/env python3
"""ROS传感器节点管理器"""

import subprocess, time, signal, os, re
from typing import List, Dict, Optional, Union


class SensorManager:
    """传感器管理器 - 管理ROS传感器节点和rosbag录制/回放"""

    def __init__(
        self,
        workspace: str = "/home/nvidia/Documents/camera/src",
        bag_path: str = "/home/nvidia/Documents/camera/kitti_data",
        ros_path: str = "/opt/ros/melodic/setup.bash",
    ):
        self.workspace = workspace
        self.bag_path = bag_path
        self.ros_path = ros_path
        os.makedirs(self.bag_path, exist_ok=True)

        self.roscore: Optional[subprocess.Popen] = None
        self.nodes: Dict[str, subprocess.Popen] = {}
        self.bag_proc: Optional[subprocess.Popen] = None
        self.replay_proc: Optional[subprocess.Popen] = None

    def set_path(
        self, workspace: str = None, bag_path: str = None, ros_path: str = None
    ):
        """运行时修改路径配置"""
        if workspace:
            self.workspace = workspace
        if bag_path:
            self.bag_path = bag_path
            os.makedirs(self.bag_path, exist_ok=True)
        if ros_path:
            self.ros_path = ros_path

    def _cmd(self, cmd: List[str], pipe: bool = False) -> Optional[subprocess.Popen]:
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
        if proc:
            try:
                pgid = os.getpgid(proc.pid)
                print(f"  停止 [{name}] PID: {proc.pid}, PGID: {pgid}")
                
                # 先尝试 SIGINT (Ctrl+C) - roslaunch 会优雅关闭
                os.killpg(pgid, signal.SIGINT)
                try:
                    proc.wait(timeout=2)
                    return
                except subprocess.TimeoutExpired:
                    pass
                
                # 再尝试 SIGTERM
                os.killpg(pgid, signal.SIGTERM)
                try:
                    proc.wait(timeout=2)
                    return
                except subprocess.TimeoutExpired:
                    pass
                
                # 最后强制 SIGKILL
                print(f"    强制杀死 [{name}]")
                os.killpg(pgid, signal.SIGKILL)
                proc.wait(timeout=1)
            except OSError as e:
                print(f"    停止 [{name}] 失败: {e}")
                pass

    def _rosrun(self, pkg: str, launch: str) -> subprocess.Popen:
        cmd = (
            f"source {self.ros_path} && "
            f"source {self.workspace}/../devel/setup.bash && "
            f"roslaunch {pkg} {launch}"
        )
        proc = self._cmd(["bash", "-c", cmd])
        if proc:
            print(f"  [{pkg}] PID: {proc.pid}")
        return proc

    def start(self) -> bool:
        """启动传感器发布（不含录制）"""
        print("启动 roscore...")
        self.roscore = self._cmd(["bash", "-c", f"source {self.ros_path} && roscore"])
        if self.roscore:
            print(f"  [roscore] PID: {self.roscore.pid}")
        time.sleep(2)

        print("启动传感器节点...")
        pkgs = [
            ("sensorgps", "sensorgps", "sensorgps.launch"),
            ("camera_publisher", "opencv_camera_publisher", "camera_publisher.launch"),
            ("zed2", "zed_wrapper", "zed2.launch"),
            ("camera_compress", "opencv_camera_publisher", "camera_compress.launch"),
            ("livox", "livox_ros_driver2", "rviz_HAP.launch"),
        ]

        for name, pkg, launch in pkgs:
            self.nodes[name] = self._rosrun(pkg, launch)
            time.sleep(1)
        print(f"启动完成，共 {len(self.nodes)} 个节点")
        return True

    def stop(self):
        """停止所有传感器节点"""
        print("停止传感器节点...")
        # 先复制节点列表，因为遍历时可能会修改
        nodes_copy = list(self.nodes.items())
        for name, p in nodes_copy:
            self._kill(p, name)
        self.nodes.clear()
        
        print("停止 roscore...")
        self._kill(self.roscore, "roscore")
        self.roscore = None
        
        # 强制清理残留进程 - 使用更强制的方式
        print("清理残留进程...")
        cleanup_cmd = """
        # 先尝试优雅关闭
        pkill -2 -f 'roslaunch' 2>/dev/null
        sleep 1
        # 强制关闭
        pkill -9 -x roscore 2>/dev/null
        pkill -9 -x rosmaster 2>/dev/null
        pkill -9 -x rosout 2>/dev/null
        pkill -9 -f 'roslaunch' 2>/dev/null
        # 清理僵尸进程
        pkill -9 -f 'sensorgps' 2>/dev/null
        pkill -9 -f 'camera_publisher' 2>/dev/null
        pkill -9 -f 'zed_wrapper' 2>/dev/null
        pkill -9 -f 'livox' 2>/dev/null
        pkill -9 -f 'kitti_recorder' 2>/dev/null
        """
        subprocess.run(["bash", "-c", cleanup_cmd], capture_output=True)
        print("停止完成")

    def record(self) -> bool:
        """开始录制 - 使用 kitti_recorder（原版方式）"""
        if "kitti_recorder" in self.nodes:
            return False  # 已经在录制

        print("启动 kitti_recorder...")
        self.nodes["kitti_recorder"] = self._rosrun("kitti_recorder", "recorder.launch")
        return True

    def stop_record(self):
        """停止录制 - 停止 kitti_recorder"""
        if "kitti_recorder" in self.nodes:
            print("停止 kitti_recorder...")
            self._kill(self.nodes["kitti_recorder"], "kitti_recorder")
            del self.nodes["kitti_recorder"]

    def replay(self, bag_file: str = None, loop: bool = False):
        """回放bag文件"""
        if bag_file is None:
            try:
                files = [f for f in os.listdir(self.bag_path) if f.endswith(".bag")]
                if not files:
                    return False
                bag_file = os.path.join(self.bag_path, sorted(files)[-1])
            except OSError:
                return False

        loop_flag = "-l" if loop else ""
        cmd = f"source {self.ros_path} && rosbag play {loop_flag} {bag_file}"
        self.replay_proc = self._cmd(["bash", "-c", cmd], pipe=True)
        return True

    def stop_replay(self):
        """停止回放"""
        if self.replay_proc:
            try:
                os.killpg(os.getpgid(self.replay_proc.pid), signal.SIGINT)
            except OSError:
                pass
            self.replay_proc = None

    def status(self) -> Dict:
        """获取状态"""

        def is_alive(p: Optional[subprocess.Popen]) -> bool:
            return p is not None and p.poll() is None

        def get_pid(p: Optional[subprocess.Popen]) -> int:
            return p.pid if p else None

        try:
            files = sorted([f for f in os.listdir(self.bag_path) if f.endswith(".bag")])
            bag_files = [os.path.join(self.bag_path, f) for f in files[-5:]]
        except OSError:
            bag_files = []

        return {
            "roscore": {"alive": is_alive(self.roscore), "pid": get_pid(self.roscore)},
            "nodes": {n: {"alive": is_alive(p), "pid": get_pid(p)} for n, p in self.nodes.items()},
            "recording": is_alive(self.bag_proc),
            "replaying": is_alive(self.replay_proc),
            "bag_files": bag_files,
        }
    
    def print_status(self):
        """打印详细状态（带 PID）"""
        status = self.status()
        print("=" * 50)
        print("进程状态:")
        print("-" * 50)
        
        roscore = status["roscore"]
        print(f"roscore: {'✓' if roscore['alive'] else '✗'} (PID: {roscore['pid']})")
        
        for name, info in status["nodes"].items():
            alive = "✓" if info["alive"] else "✗"
            pid = info["pid"] or "N/A"
            print(f"  {name}: {alive} (PID: {pid})")
        
        print("-" * 50)
        print(f"录制: {'✓' if status['recording'] else '✗'}")
        print(f"回放: {'✓' if status['replaying'] else '✗'}")
        print("=" * 50)

    def topics(self, node: str = None) -> List[str]:
        """查询topic列表"""
        if node:
            cmd = f"source {self.ros_path} && rostopic list | grep {node}"
        else:
            cmd = f"source {self.ros_path} && rostopic list"

        result = subprocess.run(["bash", "-c", cmd], capture_output=True, text=True)
        return [t.strip() for t in result.stdout.strip().split("\n") if t.strip()]

    def hz(self, topic: str) -> float:
        """查询topic频率(Hz)"""
        cmd = (
            f"source {self.ros_path} && "
            f"rostopic hz {topic} 2>/dev/null | grep average | awk '{{print $2}}'"
        )
        result = subprocess.run(["bash", "-c", cmd], capture_output=True, text=True)
        try:
            return float(result.stdout.strip())
        except (ValueError, IndexError):
            return 0.0

    def info(self, topic: str) -> Dict:
        """查询topic详情"""
        cmd = f"source {self.ros_path} && rostopic info {topic} 2>/dev/null"
        result = subprocess.run(["bash", "-c", cmd], capture_output=True, text=True)
        output = result.stdout.strip()

        msg_type_match = re.search(r"Type:\s*(.+)", output)
        publishers_match = re.findall(r"Publishers:\s*(.+)", output)
        subscribers_match = re.findall(r"Subscribers:\s*(.+)", output)

        def parse_list(text: str) -> List[str]:
            if not text:
                return []
            return [x.strip() for x in re.split(r"\s*\*\s*", text) if x.strip()]

        return {
            "type": msg_type_match.group(1).strip() if msg_type_match else "unknown",
            "publishers": parse_list(publishers_match[0]) if publishers_match else [],
            "subscribers": parse_list(subscribers_match[0])
            if subscribers_match
            else [],
        }

    def kill_all(self):
        """强制停止所有"""
        self.stop()
        self.stop_record()
        self.stop_replay()
