# ROS Bridge Minimal Deployment

这份文档只回答三件事：

1. 现在这套 `Py3 -> Unix domain socket -> Py2 -> ROS topic` 如何最小部署
2. 虚拟机调试、工控机上机、非 Linux 平台分别怎么处理
3. 出问题先看哪里

## 1. 当前链路

当前实现拆成两层：

- `simple-car` Python 3 主程序
  - 在 `sensor.start()` 后启动 bridge
  - 周期采样云台与升降仿真/真实状态
  - 通过 Unix domain socket 发送 JSON 行
- ROS Melodic Python 2 sidecar
  - 连接 Unix socket
  - 发布到：
    - `/simplecar/gimbal_attitude`
    - `/simplecar/lift_height`

只要 ROS 侧消息定义和话题名不变，工控机端通常不需要改 bridge 架构。

## 2. 最小依赖

Linux / 工控机最少需要：

- Python 3.10 主环境
- ROS1 Melodic 或兼容环境
- `python2.7`
- `common_msgs`
  - `GimbalAttitude.msg`
  - `LiftHeight.msg`
- ROS 工作区已编译并可 `source devel/setup.bash`

虚拟机调试额外需要：

- `simplecar_dummy_sensors`
- `kitti_recorder`
- `gimbal_lift_bridge`

## 3. 目录职责

- Python 3 bridge runtime：
  - [sensor/bridge_runtime.py](/home/juanwang/project/simple-car/sensor/bridge_runtime.py)
- Python 2 ROS sidecar：
  - [ros_bridge_py2/gimbal_lift_bridge/scripts/gimbal_lift_bridge_node.py](/home/juanwang/project/simple-car/ros_bridge_py2/gimbal_lift_bridge/scripts/gimbal_lift_bridge_node.py)
- ROS recorder：
  - [/home/juanwang/project/code/src/kitti_recorder/src/kitti_recorder_updated.cpp](/home/juanwang/project/code/src/kitti_recorder/src/kitti_recorder_updated.cpp)

## 4. 启动方式

### 4.1 虚拟机调试

```bash
source /opt/ros/melodic/setup.bash
source /home/juanwang/project/code/devel/setup.bash
source /home/juanwang/miniconda3/bin/activate car

export SIMPLECAR_HARDWARE_MODE=simulation
export SIMPLECAR_SENSOR_PROFILE=dummy
export SIMPLECAR_SENSOR_WORKSPACE=/home/juanwang/project/code/src
export SIMPLECAR_SENSOR_BAG_PATH=/home/juanwang/project/code/kitti_data
export SIMPLECAR_RECORD_BRIDGE_ENABLED=1
export SIMPLECAR_PY2_EXECUTABLE=python2.7

python /home/juanwang/project/simple-car/main.py
```

行为：

- 点“启动传感器”后就会启动 bridge 并发布 `/simplecar/*`
- 点“开始录制”后才会：
  - 录 `rosbag`
  - 写 `simplecar_pose/*.txt`
  - 写原 KITTI 输出

### 4.2 工控机上机

推荐最小变量：

```bash
source /opt/ros/melodic/setup.bash
source /path/to/ros_ws/devel/setup.bash
source /path/to/conda/bin/activate car

export SIMPLECAR_HARDWARE_MODE=auto
export SIMPLECAR_SENSOR_PROFILE=real
export SIMPLECAR_SENSOR_WORKSPACE=/path/to/ros_ws/src
export SIMPLECAR_SENSOR_BAG_PATH=/data/kitti_data
export SIMPLECAR_RECORD_BRIDGE_ENABLED=1
export SIMPLECAR_PY2_EXECUTABLE=python2.7

python /path/to/simple-car/main.py
```

如果工控机没有 `python2.7` 这个名字，但有 `python2`，改成：

```bash
export SIMPLECAR_PY2_EXECUTABLE=python2
```

## 5. 录制输出

录制目录结构：

```text
<bag_path>/<timestamp>/
├── image_00/
├── image_02/
├── image_03/
├── oxts/
├── rosbag/
├── simplecar_pose/
├── timestamps.txt
└── velodyne_points/data/
```

### 5.1 ROS bag

包含：

- `/livox/lidar`
- `/camera_publisher/camera/image/compressed`
- `/left/compressed`
- `/right/compressed`
- `/sensorgps`
- `/simplecar/gimbal_attitude`
- `/simplecar/lift_height`

### 5.2 simplecar_pose

`simplecar_pose/000000xxxx.txt` 为逐帧文本，示例：

```txt
timestamp 1779942878.7538030148
yaw_deg -2.0000000000
pitch_deg 1.0000000000
roll_deg 0.2000000000
yaw_vel_deg_s 0.0000000000
pitch_vel_deg_s 0.0000000000
roll_vel_deg_s 0.0000000000
lift_mm 12.0000000000
lift_pulses 120000
```

注意：

- `simplecar_pose` 现在独立基于 `/simplecar/gimbal_attitude` 与 `/simplecar/lift_height` 两路同步
- 不再依赖 LiDAR / 相机 / GPS 五路 KITTI 同步

## 6. 跨平台处理

### 6.1 Linux

完整支持：

- Unix domain socket
- Python 2 ROS sidecar
- bridge 自动启动/停止
- `rosbag`
- `simplecar_pose` 落盘

### 6.2 Windows / macOS

不支持完整 ROS bridge 运行链路，原因：

- 当前 bridge 依赖 ROS1 Melodic Python 2 环境
- 当前主流程依赖 Linux ROS workspace 和 Unix socket 侧车

在 Windows / macOS 上建议：

- 保持 `SIMPLECAR_HARDWARE_MODE=simulation`
- 不启用 `SIMPLECAR_RECORD_BRIDGE_ENABLED`
- 只调试前后端和硬件仿真逻辑

### 6.3 虚拟机

支持，但建议：

- 只保留一套 `roscore`
- 不要手动 `roslaunch` 与后端 `sensor.start()` 混用

## 7. 稳定性现状

当前已补两点：

1. Py3 端 accept 线程持续运行，sidecar 断开后可再次接受新连接
2. sidecar 输出写入：
   - `log_file/sensor_processes/gimbal_lift_bridge_sidecar.log`

这意味着：

- sidecar 闪断后，只要它重连，Py3 端不会永久失效
- sidecar 启动失败时，有日志可查，不再是纯黑盒

## 8. 首先排障看哪里

### 8.1 bridge 没发布 `/simplecar/*`

先看：

```bash
rostopic list | rg simplecar
rosnode list | rg gimbal_lift_bridge
```

再看 sidecar 日志：

```bash
tail -n 100 log_file/sensor_processes/gimbal_lift_bridge_sidecar.log
```

### 8.2 sidecar 起不来

先确认：

```bash
which python2.7
source /opt/ros/melodic/setup.bash
source /path/to/ros_ws/devel/setup.bash
rospack find common_msgs
```

### 8.3 recorder 起了但没写 simplecar_pose

先确认：

```bash
rostopic echo -n 3 /simplecar/gimbal_attitude
rostopic echo -n 3 /simplecar/lift_height
```

再看：

```bash
tail -n 200 log_file/sensor_processes/kitti_recorder.log
```

## 9. 工控机端最小改动建议

如果桥接链路已经验证通过，工控机端通常只建议做这几类小改动：

1. 改 `SIMPLECAR_SENSOR_WORKSPACE`
2. 改 `SIMPLECAR_SENSOR_BAG_PATH`
3. 视系统实际情况改 `SIMPLECAR_PY2_EXECUTABLE`
4. 如果话题名变了，只改：
   - `SIMPLECAR_RECORD_GIMBAL_TOPIC`
   - `SIMPLECAR_RECORD_LIFT_TOPIC`
   - `recorder.launch` 里的 `bag_topic_list`

不建议改动：

1. Unix socket 协议格式
2. Py2/py3 职责边界
3. `common_msgs` 消息字段名
