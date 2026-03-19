# Sensor Manager Module

ROS传感器节点管理器，用于管理传感器发布、数据采集、回放和状态查询。

## 目录结构

```
sensor_manager_module/
├── __init__.py          # 单例导出
├── sensor_manager.py     # 核心模块
└── sensor_cli.py        # CLI入口
```

## 快速开始

### 1. 安装依赖

```bash
# 确保已编译workspace
cd /home/nvidia/Documents/camera
source /opt/ros/melodic/setup.bash
catkin build
```

### 2. 使用

```python
from sensor_manager_module import manager

# 默认路径已配置好，可直接使用
# 如需修改（部署到其他机器）：
# manager.set_path(
#     workspace="/path/to/workspace/src",
#     bag_path="/path/to/bag_data",
#     ros_path="/opt/ros/melodic/setup.bash"
# )

# 启动传感器（不录制）
manager.start()

# 启动传感器（含kitti_recorder，会自动录制）
manager.start(include_recorder=True)

# 查看状态
print(manager.status())

# 查看topic
print(manager.topics())
print(manager.topics("zed2"))

# 查看topic频率
print(manager.hz("/livox/lidar"))

# 查看topic详情
print(manager.info("/livox/lidar"))

# 开始录制
manager.record()

# 停止录制
manager.stop_record()

# 回放（自动使用最新的bag）
manager.replay()

# 回放指定文件
manager.replay("/path/to/your/file.bag")

# 停止回放
manager.stop_replay()

# 停止所有
manager.stop()

# 强制停止所有
manager.kill_all()
```

### 3. 命令行使用

```bash
cd /home/juanwang/code/integrate

python3 sensor_manager_module/sensor_cli.py start
python3 sensor_manager_module/sensor_cli.py status
python3 sensor_manager_module/sensor_cli.py topics zed2
python3 sensor_manager_module/sensor_cli.py hz /livox/lidar
python3 sensor_manager_module/sensor_cli.py record
python3 sensor_manager_module/sensor_cli.py stop_record
python3 sensor_manager_module/sensor_cli.py replay
python3 sensor_manager_module/sensor_cli.py stop
```

## 重要提示

### 1. Workspace必须编译

使用前必须先编译ROS workspace，否则 `devel/setup.bash` 不存在：

```bash
cd /home/nvidia/Documents/camera
source /opt/ros/melodic/setup.bash
catkin build
```

### 2. 路径配置

部署到目标机器前，必须根据目标机器配置路径：

| 参数 | 说明 | 示例 |
|------|------|------|
| `workspace` | ROS包所在src目录 | `/home/nvidia/Documents/camera/src` |
| `ros_path` | ROS环境setup.bash | `/opt/ros/melodic/setup.bash` |
| `bag_path` | bag文件存储目录 | `/home/nvidia/Documents/camera/kitti_data` |

### 3. Launch文件中硬编码的路径

部分launch文件中有硬编码路径，不受代码控制：

**kitti_recorder/launch/recorder.launch:**
```xml
<param name="output_path" value="/home/zhuxuxkui/kitti_data" type="string"/>
```

如需修改，启动时传入参数：
```bash
roslaunch kitti_recorder recorder.launch output_path:=/your/path
```

### 4. ROS版本

默认使用 `melodic`。如需切换到 `noetic`：
```python
manager.set_path(ros_path="/opt/ros/noetic/setup.bash")
```

## 功能列表

| 功能 | 方法 |
|------|------|
| 启动传感器发布 | `start(include_recorder=False)` |
| 停止传感器发布 | `stop()` |
| 开始rosbag录制 | `record()` |
| 停止rosbag录制 | `stop_record()` |
| 开始回放 | `replay(bag_file=None, loop=False)` |
| 停止回放 | `stop_replay()` |
| 查询状态 | `status()` |
| 查询topic列表 | `topics(node=None)` |
| 查询topic频率 | `hz(topic)` |
| 查询topic详情 | `info(topic)` |
| 强制停止所有 | `kill_all()` |
| 设置路径 | `set_path(workspace=None, bag_path=None, ros_path=None)` |

## 状态返回值

```python
{
    "roscore": True/False,           # roscore是否运行
    "nodes": {                         # 各节点状态
        "sensorgps": True/False,
        "camera_publisher": True/False,
        "zed2": True/False,
        "camera_compress": True/False,
        "livox": True/False,
        "kitti_recorder": True/False  # 如果start(include_recorder=True)
    },
    "recording": True/False,          # rosbag录制状态
    "replaying": True/False,         # 回放状态
    "bag_files": [...]                # 最近的5个bag文件
}
```
