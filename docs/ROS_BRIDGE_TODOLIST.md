# ROS Bridge TODO / Closeout

更新日期：`2026-05-28`

这份文件不再是待办列表，而是本轮 bridge 收口后的归档说明。

主说明请看：

- [../ROS_BRIDGE_DEPLOYMENT.md](../ROS_BRIDGE_DEPLOYMENT.md)
- [ROS_BRIDGE_MIN_DEPLOYMENT.md](./ROS_BRIDGE_MIN_DEPLOYMENT.md)

## 已收口

本轮已经完成：

- `simple-car` 内置 Python 3 bridge runtime
- `simple-car` 内置 Python 2.7 `rospy` sidecar
- `sensor.start()` 即启动 bridge 发布：
  - `/simplecar/gimbal_attitude`
  - `/simplecar/lift_height`
- `sensor.record()` 只启动 `kitti_recorder`
- sidecar 断线后可自动重连
- Py3 端 accept loop 可持续接入新连接
- sidecar 输出写入：
  - `log_file/sensor_processes/gimbal_lift_bridge_sidecar.log`

## 本仓库不再做的事

以下内容明确留在外部 ROS workspace，而不是继续并入 `simple-car`：

- `kitti_recorder` C++ 源码
- `recorder.launch`
- 工控机上的 catkin workspace 编译产物

## 当前运行口径

- 主程序：`conda car`
- ROS sidecar：ROS Melodic 环境里的 `python2.7`
- 虚拟机调试：`SIMPLECAR_HARDWARE_MODE=simulation`
- dummy 图：`SIMPLECAR_SENSOR_PROFILE=dummy`
- bridge：`SIMPLECAR_RECORD_BRIDGE_ENABLED=1`

## 如果还要继续推进

后续不建议再改协议边界，优先只做：

1. 工控机现有 `kitti_recorder` 的最小差异补丁
2. 现场部署脚本整理
3. 录制结果抽检
