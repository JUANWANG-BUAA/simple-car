# Ubuntu 18.04 + ROS Melodic 全链路蓝图归档

更新日期：`2026-05-28`

这份文档保留为原始蓝图归档。
其中大量“待做”项已经被实际实现替代，当前请优先以：

- [../ROS_BRIDGE_DEPLOYMENT.md](../ROS_BRIDGE_DEPLOYMENT.md)
- [ROS_BRIDGE_MIN_DEPLOYMENT.md](./ROS_BRIDGE_MIN_DEPLOYMENT.md)

为准。

## 1. 最终落地结果

实际落地后的链路是：

1. `simple-car` Python 3 采样云台/升降状态
2. 通过 Unix domain socket 发给 Python 2.7 `rospy` sidecar
3. sidecar 发布：
   - `/simplecar/gimbal_attitude`
   - `/simplecar/lift_height`
4. `kitti_recorder` 录入这两路 topic
5. 外部 `kitti_recorder` 额外生成 `simplecar_pose/*.txt`

## 2. 和原蓝图相比的关键变化

原蓝图里一些假设已经被当前实现替换：

- 不再是“只在录制时启动 bridge”
  - 现在是 `sensor.start()` 即启动 bridge，方便调试
- 不再使用单一 `/simplecar/platform_state`
  - 现在拆成两路：
    - `/simplecar/gimbal_attitude`
    - `/simplecar/lift_height`
- 不再把 `simplecar_pose` 绑定到 KITTI 五路同步器
  - 现在允许它独立根据 simplecar 两路话题落盘
- 不再把工控机的 `kitti_recorder` 代码并入本仓库
  - 现在明确保留在外部 ROS workspace

## 3. 当前已经验证的范围

截至 `2026-05-28`，已完成的范围是：

- 虚拟机中 dummy ROS 图可启动
- 后端可启动 bridge
- `/simplecar/gimbal_attitude` 与 `/simplecar/lift_height` 可发布
- 录制后可生成：
  - `rosbag/`
  - `simplecar_pose/`

## 4. 仍然保留的工程边界

当前依旧没有追求这些目标：

- 硬件级严格同步
- 重写 `kitti_recorder` 原主同步链
- 在 `simple-car` 内集成外部 catkin workspace 源码

## 5. 后续使用方式

现在不建议再按这份旧 TODO 执行新改动。
如果要继续上机或迁移，只看当前文档和脚本即可。
