# ROS Bridge / KITTI Deployment

更新日期：`2026-05-28`

这份文档是当前 ROS bridge 收尾后的主说明，专门回答四件事：

1. `simple-car` 里已经实现了什么
2. 虚拟机里怎么最小跑通
3. 工控机上机时哪些改动留在外部 ROS 工作区
4. 出问题先查哪里

## 1. 当前真实行为

当前 Linux ROS 链路已经固定为：

- `sensor.start()`：
  - 启动 ROS master 和传感器节点
  - 启动 `Py3 -> Unix domain socket -> Py2 -> ROS topic` bridge
  - 只要 bridge 可用，就持续发布：
    - `/simplecar/gimbal_attitude`
    - `/simplecar/lift_height`
- `sensor.record()`：
  - 只启动 `kitti_recorder`
  - 开始写 `rosbag/`
  - 开始写 `simplecar_pose/`
- `sensor.stop_record()`：
  - 只停止录制
  - 不关闭 bridge
- `sensor.stop()` / `sensor.close()`：
  - 关闭传感器图
  - 关闭 bridge

这意味着现在调试姿态角和升降值时，不需要先开录制；只要启动传感器，就能直接看 ROS topic。

## 2. 仓库边界

`simple-car` 仓库内包含：

- Python 3 bridge runtime
- Python 2.7 ROS sidecar
- 启动脚本
- 查询脚本
- 部署文档

`simple-car` 仓库不包含工控机上的 `kitti_recorder` 工作区代码。

因此上机时的原则是：

- `simple-car` 只负责 bridge 和后端
- 工控机现有 ROS workspace 只做最小 `kitti_recorder` 改动

## 3. 虚拟机最小跑通

### 3.1 前提

假设：

- `simple-car` 仓库路径：`/path/to/simple-car`
- 外部 ROS workspace 路径：`/path/to/ros_ws`
- 已有：
  - `/opt/ros/melodic/setup.bash`
  - `/path/to/ros_ws/devel/setup.bash`
  - `python2.7`
  - `common_msgs`
  - `simplecar_dummy_sensors`
  - `kitti_recorder`

### 3.2 启动后端

推荐直接用仓库根目录脚本：

```bash
cd /path/to/simple-car

export SIMPLECAR_SENSOR_WORKSPACE=/path/to/ros_ws/src
export SIMPLECAR_SENSOR_BAG_PATH=/path/to/ros_ws/kitti_data
export SIMPLECAR_HARDWARE_MODE=simulation
export SIMPLECAR_SENSOR_PROFILE=dummy
export SIMPLECAR_RECORD_BRIDGE_ENABLED=1
export SIMPLECAR_PY2_EXECUTABLE=python2.7

./start.sh
```

默认访问地址：

```text
http://127.0.0.1:8000
```

### 3.3 启动传感器并检查 bridge

后端启动后，先启动传感器：

```bash
curl -X POST http://127.0.0.1:8000/api/sensors/start
```

再用仓库根目录查询脚本：

```bash
./ros_query.sh
```

正常情况下应该能看到：

- `/gimbal_lift_bridge`
- `/simplecar/gimbal_attitude`
- `/simplecar/lift_height`

如果你再通过前端或 WebSocket 改云台/升降值，重新执行：

```bash
./ros_query.sh
```

终端里应能看到对应 topic 样本变化。

### 3.4 开始录制

```bash
curl -X POST http://127.0.0.1:8000/api/sensors/record
```

或者使用辅助脚本：

```bash
tools/start_vm_ros_record_chain.sh full
```

录制后输出目录应包含：

```text
<bag_path>/<timestamp>/
├── rosbag/
├── simplecar_pose/
└── ...
```

停止录制：

```bash
curl -X POST http://127.0.0.1:8000/api/sensors/stop_record
```

停止传感器：

```bash
curl -X POST http://127.0.0.1:8000/api/sensors/stop
```

## 4. 工控机上机时的最小改动

工控机上不需要搬运外部 `code/` 目录到本仓库；只需要在工控机已有 ROS workspace 里做最小修改。

### 4.1 `recorder.launch`

要求：

- `output_path` 改为读取 `SIMPLECAR_SENSOR_BAG_PATH`
- `bag_topic_list` 加入：
  - `/simplecar/gimbal_attitude`
  - `/simplecar/lift_height`

### 4.2 `kitti_recorder` C++ 逻辑

要求：

- 订阅：
  - `/simplecar/gimbal_attitude`
  - `/simplecar/lift_height`
- 缓存最新姿态和升降值
- 在录制目录下额外写：
  - `simplecar_pose/000000xxxx.txt`

当前建议的数据字段：

```text
timestamp
yaw_deg
pitch_deg
roll_deg
yaw_vel_deg_s
pitch_vel_deg_s
roll_vel_deg_s
lift_mm
lift_pulses
```

当前实现口径是：

- `simplecar_pose` 独立由这两路 simplecar topic 驱动
- 不再要求它挂到原 KITTI 五路同步器上

### 4.3 编译

工控机 ROS workspace 修改后重新编译：

```bash
cd /path/to/ros_ws
catkin_make
```

### 4.4 simple-car 侧环境变量

工控机后端启动前至少设置：

```bash
export SIMPLECAR_HARDWARE_MODE=auto
export SIMPLECAR_SENSOR_PROFILE=real
export SIMPLECAR_SENSOR_WORKSPACE=/path/to/ros_ws/src
export SIMPLECAR_SENSOR_BAG_PATH=/data/kitti_data
export SIMPLECAR_RECORD_BRIDGE_ENABLED=1
export SIMPLECAR_PY2_EXECUTABLE=python2.7
```

如果系统里只有 `python2`：

```bash
export SIMPLECAR_PY2_EXECUTABLE=python2
```

## 5. 跨平台边界

### 5.1 Linux

完整支持：

- Unix domain socket bridge
- Python 2.7 ROS sidecar
- ROS topic 发布
- `kitti_recorder`
- `rosbag`
- `simplecar_pose`

### 5.2 Windows / macOS

当前不建议跑完整录制链：

- 主程序可以继续跑仿真
- ROS bridge 不作为默认调试路径
- 不建议启用 `SIMPLECAR_RECORD_BRIDGE_ENABLED=1`

### 5.3 虚拟机

支持完整链路，但建议遵守两点：

1. 只保留一套 `roscore`
2. 不要把手动 `roslaunch` 和后端 `sensor.start()` 的节点管理混在一起

## 6. 排障入口

### 6.1 看 topic 和节点

```bash
./ros_query.sh
```

### 6.2 看 sidecar 日志

```bash
tail -n 100 log_file/sensor_processes/gimbal_lift_bridge_sidecar.log
```

### 6.3 看后端传感器状态

```bash
curl http://127.0.0.1:8000/api/sensors/status
```

### 6.4 工控机常见检查

```bash
which python2.7
source /opt/ros/melodic/setup.bash
source /path/to/ros_ws/devel/setup.bash
rospack find common_msgs
```
