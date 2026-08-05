# ROS 桥接方案：Python 3 → ROS Melodic (Python 2.7) 发布云台/升降数据

> 目标：以 ≥20Hz 频率将 SimpleCar 进程内存中的云台欧拉角和升降高度发布到 ROS topic，并被 kitti_recorder 录制。

---

## 1. 问题背景

| 约束 | 说明 |
|------|------|
| 运行环境 | Ubuntu 18.04 + ROS Melodic |
| ROS 语言 | rospy 仅支持 Python 2.7 |
| SimpleCar | Python 3.10+ 进程，数据在进程内存中 |
| 频率要求 | ≥20Hz |
| 录制需求 | kitti_recorder (C++) 录 rosbag，topic 需注册 |

**核心矛盾：** Python 3 进程持有数据，但 ROS Melodic 的 rospy 只能在 Python 2.7 中运行。

---

## 2. 方案选型

| 方案 | 延迟 | 额外依赖 | 复杂度 | 选定 |
|------|------|----------|--------|------|
| Python 2.7 子进程 + stdin pipe | ~0.1ms | 无 | 低 | ✅ |
| roslibpy + rosbridge_server | ~1-5ms | rosbridge_server | 中 | |
| Unix Domain Socket | ~0.1ms | 无 | 中 | |
| 共享内存 (mmap) | ~0.01ms | 无 | 高 | |

**选择 stdin pipe 的理由：**
- 零额外依赖（subprocess + pipe 是 Python 标准库）
- 20Hz 下 JSON 序列化开销 < 0.1ms，完全够用
- 实现最简单：Python 3 写一行 JSON，Python 2.7 读一行 JSON
- 生命周期管理清晰：pipe 断开 = 子进程退出

---

## 3. 架构总览

```
┌─────────────────────────────────────────────────────┐
│  SimpleCar (Python 3, FastAPI 进程)                  │
│                                                      │
│  HardwareManager                                     │
│    ├─ GimbalController  ──→ get_state()              │
│    │     yaw, pitch, roll, yaw_rate, pitch_rate, ... │
│    └─ LiftController    ──→ get_state()              │
│          position_mm, ...                            │
│                    │                                 │
│                    ▼                                 │
│  RosBridgeManager (ros_bridge.py)                    │
│    ├─ 20Hz 定时线程                                   │
│    ├─ 读取 gimbal/lift 状态                           │
│    ├─ JSON 序列化 → stdin pipe                        │
│    └─ 管理子进程生命周期                                │
└────────────────────┬────────────────────────────────┘
                     │ stdin pipe (JSON lines)
                     ▼
┌─────────────────────────────────────────────────────┐
│  ros_bridge_publisher.py (Python 2.7, rospy 子进程)  │
│                                                      │
│  stdin 逐行读取 JSON                                  │
│    │                                                 │
│    ├─→ /simplecar/gimbal/euler  (Vector3)            │
│    │     x=yaw, y=pitch, z=roll (度)                 │
│    ├─→ /simplecar/gimbal/rate   (Vector3)            │
│    │     x=yaw_rate, y=pitch_rate, z=roll_rate       │
│    └─→ /simplecar/lift/height   (Float64)            │
│          data=position_mm (毫米)                      │
└────────────────────┬────────────────────────────────┘
                     │ ROS topic
                     ▼
┌─────────────────────────────────────────────────────┐
│  kitti_recorder (C++, 现有节点)                       │
│                                                      │
│  bag_topic_list 增加:                                 │
│    /simplecar/gimbal/euler                           │
│    /simplecar/gimbal/rate                            │
│    /simplecar/lift/height                            │
│                                                      │
│  → rosbag 录制                                        │
│  → kitti 格式输出 (可选扩展)                           │
└─────────────────────────────────────────────────────┘
```

---

## 4. 数据格式

### 4.1 stdin pipe 协议（JSON Lines）

每行一个 JSON 对象，Python 2.7 子进程逐行读取：

```json
{
  "ts": 1716800000.123,
  "gimbal": {
    "yaw": 15.0,
    "pitch": -10.0,
    "roll": 5.0,
    "yaw_rate": 0.5,
    "pitch_rate": -0.3,
    "roll_rate": 0.1
  },
  "lift": {
    "height_mm": 100.0
  }
}
```

字段说明：

| 字段 | 类型 | 单位 | 说明 |
|------|------|------|------|
| `ts` | float | 秒 (epoch) | 时间戳，Python 3 侧 `time.time()` |
| `gimbal.yaw` | float | 度 | 偏航角 |
| `gimbal.pitch` | float | 度 | 俯仰角 |
| `gimbal.roll` | float | 度 | 翻滚角 |
| `gimbal.yaw_rate` | float | 度/秒 | 偏航角速率 |
| `gimbal.pitch_rate` | float | 度/秒 | 俯仰角速率 |
| `gimbal.roll_rate` | float | 度/秒 | 翻滚角速率 |
| `lift.height_mm` | float | 毫米 | 升降台高度 |

### 4.2 ROS topic 与消息类型

| Topic | 消息类型 | 映射 |
|-------|----------|------|
| `/simplecar/gimbal/euler` | `geometry_msgs/Vector3` | x=yaw, y=pitch, z=roll |
| `/simplecar/gimbal/rate` | `geometry_msgs/Vector3` | x=yaw_rate, y=pitch_rate, z=roll_rate |
| `/simplecar/lift/height` | `std_msgs/Float64` | data=height_mm |

选择标准消息类型而非自定义 msg，原因：
- 不需要额外编译 msg 包
- kitti_recorder 可直接录制，无需修改 C++ 代码
- 下游消费方（rosbag play、rviz）都能直接使用

---

## 5. 文件清单与职责

### 5.1 新建文件

| 文件 | 语言 | 归属 | 职责 |
|------|------|------|------|
| `integrate/ros_bridge_publisher.py` | Python 2.7 | integrate 仓库 | rospy 发布者，stdin 读 JSON，发布 3 个 topic |
| `simple-car/ros_bridge.py` | Python 3 | simple-car 仓库 | 桥接管理器，子进程生命周期 + 20Hz 数据推送 |

### 5.2 修改文件

| 文件 | 修改内容 |
|------|----------|
| `integrate/code/src/kitti_recorder/launch/recorder.launch` | bag_topic_list 增加 3 个新 topic |

### 5.3 不动的文件

- `HardwareManager` / `GimbalController` / `LiftController` — 不修改，只读取状态
- `kitti_recorder` C++ 源码 — 不修改，只通过 launch 参数增加 topic

---

## 6. 详细设计

### 6.1 `integrate/ros_bridge_publisher.py`（Python 2.7）

```python
#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
ROS Bridge Publisher — 运行在 Python 2.7 (ROS Melodic)

从 stdin 逐行读取 JSON，发布到 ROS topic。
SimpleCar (Python 3) 通过 subprocess 启动本脚本。

用法：
    python2.7 ros_bridge_publisher.py [--node-name simplecar_bridge]
"""

import sys
import json
import rospy
from geometry_msgs.msg import Vector3
from std_msgs.msg import Float64


def main():
    rospy.init_node('simplecar_bridge', anonymous=False)

    pub_euler = rospy.Publisher(
        '/simplecar/gimbal/euler', Vector3, queue_size=10)
    pub_rate = rospy.Publisher(
        '/simplecar/gimbal/rate', Vector3, queue_size=10)
    pub_lift = rospy.Publisher(
        '/simplecar/lift/height', Float64, queue_size=10)

    # 等待 subscriber 连接（可选，避免丢失前几帧）
    rospy.sleep(0.5)

    rate = rospy.Rate(100)  # 内循环频率高于 20Hz，实际由 stdin 数据驱动
    seq = 0

    while not rospy.is_shutdown():
        line = sys.stdin.readline()
        if not line:
            # stdin 关闭 = 父进程退出，正常结束
            break

        line = line.strip()
        if not line:
            continue

        try:
            data = json.loads(line)
        except ValueError:
            rospy.logwarn("Invalid JSON, skipping: %s", line[:80])
            continue

        now = rospy.Time.now()

        # --- 云台欧拉角 ---
        g = data.get('gimbal', {})
        euler_msg = Vector3()
        euler_msg.x = g.get('yaw', 0.0)
        euler_msg.y = g.get('pitch', 0.0)
        euler_msg.z = g.get('roll', 0.0)
        pub_euler.publish(euler_msg)

        # --- 云台角速率 ---
        rate_msg = Vector3()
        rate_msg.x = g.get('yaw_rate', 0.0)
        rate_msg.y = g.get('pitch_rate', 0.0)
        rate_msg.z = g.get('roll_rate', 0.0)
        pub_rate.publish(rate_msg)

        # --- 升降高度 ---
        l = data.get('lift', {})
        lift_msg = Float64()
        lift_msg.data = l.get('height_mm', 0.0)
        pub_lift.publish(lift_msg)

        seq += 1

    rospy.loginfo("Bridge publisher shutting down (stdin closed), sent %d frames", seq)


if __name__ == '__main__':
    try:
        main()
    except rospy.ROSInterruptException:
        pass
```

**关键设计点：**
- `sys.stdin.readline()` 是阻塞调用，频率由 Python 3 侧写入速度决定
- stdin 关闭时自动退出，无需额外信号处理
- `rospy.Time.now()` 给每帧打上 ROS 时间戳（也可用 Python 3 侧的 `ts` 字段）
- `queue_size=10` 防止慢 subscriber 丢帧时阻塞发布

### 6.2 `simple-car/ros_bridge.py`（Python 3）

```python
"""
RosBridgeManager — Python 3 侧桥接管理器

职责：
1. 启动 Python 2.7 rospy 子进程
2. 20Hz 定时线程读取 gimbal/lift 状态
3. JSON 序列化后写入子进程 stdin
4. 管理子进程生命周期（启动、停止、崩溃恢复）
"""

import json
import logging
import subprocess
import threading
import time
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

# 发布频率
BRIDGE_HZ = 20
BRIDGE_INTERVAL = 1.0 / BRIDGE Hz


class RosBridgeManager:
    """管理 Python 2.7 rospy 发布者子进程。"""

    def __init__(
        self,
        publisher_script: str,
        python2_path: str = 'python2.7',
        node_name: str = 'simplecar_bridge',
    ):
        """
        Args:
            publisher_script: ros_bridge_publisher.py 的绝对路径
            python2_path: Python 2.7 可执行文件路径
            node_name: ROS 节点名称
        """
        self._script = publisher_script
        self._python2 = python2_path
        self._node_name = node_name

        self._proc: Optional[subprocess.Popen] = None
        self._thread: Optional[threading.Thread] = None
        self._running = threading.Event()
        self._lock = threading.Lock()

        # 状态数据（由外部通过 update() 更新）
        self._gimbal_state = {}
        self._lift_state = {}

    def start(self) -> bool:
        """启动子进程和推送线程。返回是否成功。"""
        with self._lock:
            if self._proc is not None:
                logger.warning("Bridge already running")
                return True

            try:
                self._proc = subprocess.Popen(
                    [self._python2, self._script, '--node-name', self._node_name],
                    stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    bufsize=1,  # 行缓冲
                )
                logger.info("ROS bridge subprocess started (PID=%d)", self._proc.pid)
            except FileNotFoundError:
                logger.error("Python 2.7 not found at: %s", self._python2)
                return False
            except Exception as e:
                logger.error("Failed to start bridge subprocess: %s", e)
                return False

        self._running.set()
        self._thread = threading.Thread(
            target=self._push_loop, name='ros-bridge-push', daemon=True)
        self._thread.start()
        return True

    def stop(self):
        """停止推送线程和子进程。"""
        self._running.clear()

        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=2.0)

        with self._lock:
            if self._proc:
                try:
                    self._proc.stdin.close()
                    self._proc.wait(timeout=3.0)
                except subprocess.TimeoutExpired:
                    self._proc.kill()
                except Exception as e:
                    logger.warning("Error stopping bridge: %s", e)
                finally:
                    self._proc = None
                logger.info("ROS bridge stopped")

    @property
    def is_running(self) -> bool:
        return self._running.is_set() and self._proc is not None

    def update_gimbal(self, state: dict):
        """更新云台状态（由外部调用）。"""
        self._gimbal_state = state

    def update_lift(self, state: dict):
        """更新升降状态（由外部调用）。"""
        self._lift_state = state

    def _push_loop(self):
        """20Hz 推送循环，在独立线程中运行。"""
        logger.info("Bridge push loop started (%d Hz)", BRIDGE_HZ)

        while self._running.is_set():
            t_start = time.monotonic()

            # 检查子进程是否还活着
            if self._proc and self._proc.poll() is not None:
                logger.error("Bridge subprocess exited unexpectedly (code=%d)",
                             self._proc.returncode)
                self._running.clear()
                break

            # 组装 JSON
            payload = {
                'ts': time.time(),
                'gimbal': {
                    'yaw': self._gimbal_state.get('yaw', 0.0),
                    'pitch': self._gimbal_state.get('pitch', 0.0),
                    'roll': self._gimbal_state.get('roll', 0.0),
                    'yaw_rate': self._gimbal_state.get('yaw_rate', 0.0),
                    'pitch_rate': self._gimbal_state.get('pitch_rate', 0.0),
                    'roll_rate': self._gimbal_state.get('roll_rate', 0.0),
                },
                'lift': {
                    'height_mm': self._lift_state.get('position_mm', 0.0),
                },
            }

            # 写入 stdin
            try:
                line = json.dumps(payload, separators=(',', ':')) + '\n'
                self._proc.stdin.write(line.encode('utf-8'))
                self._proc.stdin.flush()
            except (BrokenPipeError, OSError) as e:
                logger.error("Pipe broken: %s", e)
                self._running.clear()
                break

            # 精确 sleep
            elapsed = time.monotonic() - t_start
            sleep_time = BRIDGE_INTERVAL - elapsed
            if sleep_time > 0:
                time.sleep(sleep_time)

        logger.info("Bridge push loop exited")
```

**关键设计点：**
- `update_gimbal()` / `update_lift()` 由 HardwareManager 的广播回调调用，线程安全（dict 赋值是原子的）
- `_push_loop` 检测子进程存活状态，pipe 断开时自动退出
- `separators=(',', ':')` 压缩 JSON，减少 pipe 传输量
- `daemon=True` 线程不阻止进程退出

### 6.3 集成方式（在 HardwareManager 中调用）

```python
# web_backend/app/core/hardware.py 中的伪代码示意

class HardwareManager:
    def __init__(self):
        ...
        self._ros_bridge: Optional[RosBridgeManager] = None

    async def initialize(self):
        ...
        # 在硬件初始化完成后启动 bridge
        if self._gimbal and self._lift:
            from ros_bridge import RosBridgeManager
            script_path = Path(__file__).parent.parent.parent.parent.parent \
                / 'integrate' / 'ros_bridge_publisher.py'
            self._ros_bridge = RosBridgeManager(
                publisher_script=str(script_path),
                python2_path='python2.7',
            )
            self._ros_bridge.start()

    # 在状态广播回调中更新 bridge
    def _on_state_broadcast(self, state: dict):
        if self._ros_bridge and self._ros_bridge.is_running:
            self._ros_bridge.update_gimbal(state.get('gimbal', {}))
            self._ros_bridge.update_lift(state.get('lift', {}))

    async def shutdown(self):
        if self._ros_bridge:
            self._ros_bridge.stop()
        ...
```

### 6.4 kitti_recorder launch 修改

在 `integrate/code/src/kitti_recorder/launch/recorder.launch` 的 `bag_topic_list` 中追加 3 个 topic：

```xml
<!-- 修改前 -->
<param name="bag_topic_list" value="/livox/lidar,/camera_publisher/camera/image/compressed,/left/compressed,/right/compressed,/sensorgps"/>

<!-- 修改后 -->
<param name="bag_topic_list" value="/livox/lidar,/camera_publisher/camera/image/compressed,/left/compressed,/right/compressed,/sensorgps,/simplecar/gimbal/euler,/simplecar/gimbal/rate,/simplecar/lift/height"/>
```

---

## 7. 启动顺序

Jetson 上的完整启动流程：

```bash
# 终端 1 — 启动 ROS core
roscore

# 终端 2 — 启动传感器（LiDAR, Camera, GPS, ZED）
roslaunch sensorgps sensorgps.launch
# ... 其他传感器 launch

# 终端 3 — 启动 kitti_recorder（已包含新 topic）
roslaunch kitti_recorder recorder.launch

# 终端 4 — 启动 SimpleCar（会自动启动 bridge 子进程）
cd ~/SimpleCar
source venv/bin/activate
export SIMPLECAR_HARDWARE_MODE=auto
python main.py
```

启动后 `rostopic hz` 验证：

```bash
rostopic hz /simplecar/gimbal/euler
rostopic hz /simplecar/gimbal/rate
rostopic hz /simplecar/lift/height
```

预期输出：`average rate: 20.0 Hz`

---

## 8. 故障处理

| 场景 | 表现 | 处理 |
|------|------|------|
| Python 2.7 不在 PATH | `start()` 返回 False | 配置 `python2_path` 参数 |
| roscore 未启动 | 子进程 stderr 输出连接错误 | 先启动 roscore |
| SimpleCar 退出 | stdin 关闭 → 子进程自动退出 | 无需额外处理 |
| 子进程崩溃 | `_push_loop` 检测到 proc.poll() | 日志报错，可重试 start() |
| pipe 写满（极 unlikely@20Hz） | `stdin.flush()` 阻塞 | 20Hz JSON ~200B/帧，pipe 缓冲 64KB，不会满 |
| kitti_recorder 未收到 topic | rosbag 中无对应数据 | 确认 launch 文件已修改并重启 recorder |

---

## 9. 性能估算

| 指标 | 值 |
|------|-----|
| JSON 单帧大小 | ~180 字节 |
| 20Hz 带宽 | ~3.6 KB/s |
| stdin write 延迟 | < 0.05ms |
| 子进程 parse + publish 延迟 | < 0.1ms |
| 端到端延迟 | < 0.5ms |
| pipe 缓冲区 | 64KB (Linux 默认)，可容纳 ~350 帧 |

结论：20Hz 完全没有压力，甚至可以轻松推到 100Hz+。

---

## 10. 后续扩展

1. **自定义 msg 类型**：如果需要更丰富的元数据（如 enable 状态、限位标志），可以定义 `simplecar/VehicleState.msg`，但需要在 `integrate/code/src/msgs/` 中添加并 catkin_make
2. **反向控制**：如果需要从 ROS 侧发送控制命令到 SimpleCar，可以在子进程中增加 stdout → pipe → Python 3 的反向通道
3. **自动重连**：如果子进程崩溃，RosBridgeManager 可以增加自动重启逻辑（带退避）
4. **rosbag play 回放**：录制的 topic 可以通过 `rosbag play` 回放，用于离线分析或仿真
