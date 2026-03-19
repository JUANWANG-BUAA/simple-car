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

    def _kill(self, proc: subprocess.Popen):
        if proc:
            try:
                os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
            except OSError:
                pass

    def _rosrun(self, pkg: str, launch: str) -> subprocess.Popen:
        cmd = (
            f"source {self.ros_path} && "
            f"source {self.workspace}/../devel/setup.bash && "
            f"roslaunch {pkg} {launch}"
        )
        return self._cmd(["bash", "-c", cmd])

    def start(self, include_recorder: bool = False) -> bool:
        """启动传感器发布"""
        self.roscore = self._cmd(["bash", "-c", f"source {self.ros_path} && roscore"])
        time.sleep(2)

        pkgs = [
            ("sensorgps", "sensorgps", "sensorgps.launch"),
            ("camera_publisher", "opencv_camera_publisher", "camera_publisher.launch"),
            ("zed2", "zed_wrapper", "zed2.launch"),
            ("camera_compress", "opencv_camera_publisher", "camera_compress.launch"),
            ("livox", "livox_ros_driver2", "rviz_HAP.launch"),
        ]
        if include_recorder:
            pkgs.append(("kitti_recorder", "kitti_recorder", "recorder.launch"))

        for name, pkg, launch in pkgs:
            self.nodes[name] = self._rosrun(pkg, launch)
            time.sleep(1)
        return True

    def stop(self):
        """停止所有传感器节点"""
        for p in self.nodes.values():
            self._kill(p)
        self._kill(self.roscore)
        self.nodes.clear()
        self.roscore = None
        subprocess.run(
            ["bash", "-c", "pkill -9 -x roscore; pkill -9 -f 'roslaunch'"],
            capture_output=True,
        )

    def record(
        self, topics: List[str] = None, name: str = None, size: int = 1024
    ) -> bool:
        """开始rosbag录制"""
        if self.bag_proc and self.bag_proc.poll() is None:
            return False

        if topics is None:
            topics = [
                "/livox/lidar",
                "/camera_publisher/camera/image/compressed",
                "/left/compressed",
                "/right/compressed",
                "/sensorgps",
            ]

        if name is None:
            name = f"data_{time.strftime('%Y%m%d_%H%M%S')}"

        cmd = (
            f"source {self.ros_path} && "
            f"rosbag record -o {self.bag_path}/{name} "
            f"--split --size={size} {' '.join(topics)}"
        )
        self.bag_proc = self._cmd(["bash", "-c", cmd], pipe=True)
        return True

    def stop_record(self):
        """停止rosbag录制"""
        if self.bag_proc:
            try:
                os.killpg(os.getpgid(self.bag_proc.pid), signal.SIGINT)
            except OSError:
                pass
            self.bag_proc = None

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

        try:
            files = sorted([f for f in os.listdir(self.bag_path) if f.endswith(".bag")])
            bag_files = [os.path.join(self.bag_path, f) for f in files[-5:]]
        except OSError:
            bag_files = []

        return {
            "roscore": is_alive(self.roscore),
            "nodes": {n: is_alive(p) for n, p in self.nodes.items()},
            "recording": is_alive(self.bag_proc),
            "replaying": is_alive(self.replay_proc),
            "bag_files": bag_files,
        }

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
