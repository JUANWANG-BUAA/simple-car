# Ubuntu 18.04 + ROS Melodic 全链路跑通 TODO 蓝图

> 目标：在 Ubuntu 18.04 实机上跑通“SimpleCar 进程内云台/升降状态 -> Python 2.7 `rospy` 发布 -> rosbag 录制 -> 按 LiDAR 帧生成逐帧 txt”。
>
> 范围口径：只做可运行 MVP，不做严格硬同步，不改 `kitti_recorder` 主同步链，不引入自定义 ROS 消息。

---

## 1. 本轮成功标准

- [ ] Ubuntu 18.04 + ROS Melodic 环境可稳定启动 `simple-car`、传感器节点、`kitti_recorder`
- [ ] 录制期间平台状态 topic 可持续发布
- [ ] 平台状态至少包含 `yaw`、`pitch`、`roll`、`lift`
- [ ] 发布频率达到首轮目标 `50Hz`
- [ ] `kitti_recorder` 可把平台状态 topic 录入 bag
- [ ] 录制后可用 `timestamps.txt` 生成逐帧 `txt`
- [ ] 可输出一次短录制的误差统计

---

## 2. 本轮不做

- [ ] 不做硬件级严格同步
- [ ] 不修改 `kitti_recorder` 的 `ApproximateTime` 五路同步结构
- [ ] 不新增自定义 `msg`
- [ ] 不做长期常驻后台桥接服务
- [ ] 不做前端控制面改造
- [ ] 不做录制以外的在线消费逻辑

---

## 3. 预检清单

### 3.1 环境

- [ ] 确认 Ubuntu 版本为 18.04
- [ ] 确认 ROS 版本为 Melodic
- [ ] 确认 `python2.7` 可用
- [ ] 确认 `python3` 可用
- [ ] 确认 `roscore` 可启动
- [ ] 确认 `rostopic`、`rosbag` 可用
- [ ] 确认 `simple-car` 工作区路径正确
- [ ] 确认 `integrate/code` 工作区路径正确

### 3.2 时钟与录制基线

- [ ] 确认 `use_sim_time=false`
- [ ] 确认系统时间正常
- [ ] 确认 `/livox/lidar` 正常发布
- [ ] 确认相机 topic 正常发布
- [ ] 确认 `/sensorgps` 正常发布
- [ ] 确认 `kitti_recorder` 能正常启动

### 3.3 现状核查

- [ ] 核查云台反馈值是否能从 CAN 缓存读取
- [ ] 核查升降位置是否能从 CAN 缓存读取
- [ ] 核查现有查询周期是否仍为 `0.5s`
- [ ] 核查 `recorder.launch` 的 `bag_topic_list`

验收：

- [ ] `rostopic list` 中可见 `/livox/lidar`
- [ ] `rosparam get use_sim_time` 返回 `false`
- [ ] `kitti_recorder` 能单独启动

---

## 4. 架构边界

### 4.1 运行策略

- [ ] 默认不启动 bridge
- [ ] 仅在 `record()` 成功后启动桥接会话
- [ ] `stop_record()` 时统一关闭桥接会话
- [ ] 异常停录时统一关闭桥接会话
- [ ] 主进程退出时强制清理桥接会话

### 4.2 最小链路

1. `simple-car` Python 3 读取云台/升降缓存
2. 录制会话内高频采样并打源时间戳
3. 通过本地 IPC 发给 Python 2.7 `rospy` sidecar
4. sidecar 发布单一 ROS topic
5. `kitti_recorder` 录入 bag
6. 录制结束后按 `timestamps.txt` 生成逐帧 `txt`

---

## 5. 文件改动清单

### 5.1 需要新增

- [ ] `simple-car` 侧桥接会话管理代码
- [ ] `simple-car` 侧平台状态采样代码
- [ ] `simple-car` 侧离线对齐脚本
- [ ] `integrate` 侧 Python 2.7 `rospy` 发布脚本
- [ ] `integrate` 侧启动脚本或 launch 包装

### 5.2 需要修改

- [ ] `integrate/code/src/kitti_recorder/launch/recorder.launch`
- [ ] 必要时补充 `bag_topic_list`
- [ ] 必要时修正 `rosbag_exec_path`
- [ ] 必要时修正 `output_path`

### 5.3 暂不修改

- [ ] `kitti_recorder` C++ 主同步逻辑
- [ ] 前端页面
- [ ] 序列执行主链

---

## 6. 实现阶段

## Phase 1：云台/升降查询频率

- [ ] 将云台反馈查询从 `0.5s` 提高到首轮目标频率
- [ ] 将升降反馈查询从 `0.5s` 提高到首轮目标频率
- [ ] 首轮目标定为 `50Hz`
- [ ] 预留 `100Hz` 开关
- [ ] 保证查询频率提升后不阻塞控制命令
- [ ] 保证查询频率提升后不引入明显日志风暴

验收：

- [ ] 云台缓存刷新稳定
- [ ] 升降缓存刷新稳定
- [ ] 控制动作仍正常

## Phase 2：录制会话策略

- [ ] 增加 `RecordingSession` 生命周期对象
- [ ] 增加 `NoopStrategy`
- [ ] 增加 `RosBridgeStrategy`
- [ ] `record()` 成功时实例化策略
- [ ] `stop_record()` 时销毁策略
- [ ] `close()` 时销毁策略
- [ ] 采样逻辑不直接依赖 bridge 存在与否

建议接口：

- [ ] `start()`
- [ ] `push_sample(sample)`
- [ ] `flush()`
- [ ] `close()`
- [ ] `status()`

## Phase 3：Python 3 侧采样

- [ ] 采样字段包含：
  - [ ] `sample_ts_wall`
  - [ ] `yaw`
  - [ ] `pitch`
  - [ ] `roll`
  - [ ] `lift_mm`
  - [ ] `yaw_rate`
  - [ ] `pitch_rate`
  - [ ] `roll_rate`
  - [ ] `lift_rate`
  - [ ] `spread_ms`
- [ ] 只从缓存读取，不直接发 CAN
- [ ] 采样线程与控制线程解耦
- [ ] 采样频率可配置
- [ ] 采样缓存有上限，避免无限增长
- [ ] 录制停止时强制 flush 缓存

验收：

- [ ] 样本流持续生成
- [ ] 样本字段完整
- [ ] 样本频率达到目标

## Phase 4：Python 2.7 `rospy` sidecar

- [ ] 新增极薄 sidecar
- [ ] sidecar 仅负责收包与发布
- [ ] 先使用标准消息类型 `sensor_msgs/JointState`
- [ ] `name = [yaw, pitch, roll, lift]`
- [ ] `position = [yaw_deg, pitch_deg, roll_deg, lift_mm]`
- [ ] `velocity = [yaw_rate, pitch_rate, roll_rate, lift_rate]`
- [ ] `header.stamp` 使用源时间戳转换后的 ROS 时间
- [ ] sidecar 支持父进程断开自动退出
- [ ] sidecar 支持日志输出

验收：

- [ ] `rostopic hz /simplecar/platform_state`
- [ ] `rostopic echo -n 1 /simplecar/platform_state`
- [ ] sidecar 可正常启动/退出

## Phase 5：录制接入

- [ ] 把 `/simplecar/platform_state` 加入 `bag_topic_list`
- [ ] 保持 `kitti_recorder` 现有同步链不变
- [ ] 先验证 bag 中能录到平台状态 topic
- [ ] 录制期间桥接会话与 recorder 生命周期一致
- [ ] 录制停止后桥接立即停止

验收：

- [ ] `rosbag info <bag>` 能看到 `/simplecar/platform_state`
- [ ] 录制前不发布
- [ ] 录制中持续发布
- [ ] 录制后停止发布

## Phase 6：逐帧 txt 生成

- [ ] 读取 `timestamps.txt`
- [ ] 读取平台状态样本文件
- [ ] 以 LiDAR 帧时间为准做最近邻匹配
- [ ] 如误差偏大则切线性插值
- [ ] 生成每帧一个 `txt`
- [ ] 文件名与帧号一致
- [ ] 输出目录固定且可重复生成

建议逐帧 txt 字段：

- [ ] `frame_ts`
- [ ] `sample_ts`
- [ ] `delta_ms`
- [ ] `yaw`
- [ ] `pitch`
- [ ] `roll`
- [ ] `lift_mm`
- [ ] `yaw_rate`
- [ ] `pitch_rate`
- [ ] `roll_rate`
- [ ] `lift_rate`

验收：

- [ ] `txt` 数量与 `timestamps.txt` 行数一致
- [ ] 每帧都能找到匹配样本
- [ ] `delta_ms` 可统计

## Phase 7：联调与误差评估

- [ ] 录制 10-30 秒短样本
- [ ] 统计平台样本与 LiDAR 帧时间差
- [ ] 判断是否存在稳定 offset
- [ ] 若存在稳定 offset，记录并补偿
- [ ] 若 `50Hz` 不够，再切 `100Hz`
- [ ] 如仍不够，再考虑仅在录制窗口内做更密采样

验收指标：

- [ ] `|delta_ms|` 中位数可接受
- [ ] `|delta_ms|` P95 可接受
- [ ] 连续运动下逐帧变化连续

---

## 7. 异常处理

### 7.1 启动阶段

- [ ] ROS 环境未 source：直接失败
- [ ] Python 2.7 不可用：直接失败
- [ ] bridge 启动失败：录制请求失败
- [ ] `kitti_recorder` 未启动：录制请求失败

### 7.2 运行阶段

- [ ] 单次采样失败：记警告并跳过
- [ ] sidecar 短暂读写失败：累计失败计数
- [ ] 连续失败超阈值：切 `degraded`
- [ ] bridge 不可恢复：按配置自动停录或标记缺失
- [ ] 缓存满：丢最旧或停写，避免拖垮主进程

### 7.3 关闭阶段

- [ ] `stop_record()` 必须执行 `flush + close`
- [ ] 父进程退出时 sidecar 随 IPC 断开自动退出
- [ ] 关闭异常不阻塞主进程退出

---

## 8. 验证命令

- [ ] `roscore`
- [ ] `rostopic list`
- [ ] `rostopic hz /livox/lidar`
- [ ] `rostopic echo -n 1 /livox/lidar/header`
- [ ] `rostopic hz /simplecar/platform_state`
- [ ] `rosbag info <bag>`
- [ ] `rosparam get use_sim_time`
- [ ] `python2.7 --version`
- [ ] `python3 --version`

---

## 9. 建议执行顺序

1. 修正 Ubuntu 18.04 / Melodic 运行基线
2. 提升云台/升降查询频率
3. 实现录制会话策略
4. 实现 Python 3 采样线程
5. 实现 Python 2.7 `rospy` sidecar
6. 接入 `bag_topic_list`
7. 实现逐帧 `txt` 后处理
8. 做短录制联调
9. 视误差决定是否提升到 `100Hz`

---

## 10. 一上午可交付范围

- [ ] 能启动录制时 bridge
- [ ] 能发布 `/simplecar/platform_state`
- [ ] 能录入 bag
- [ ] 能从 `timestamps.txt` 生成逐帧 `txt`
- [ ] 能给出一版 `delta_ms` 统计

不要求：

- [ ] 不要求当日上午完成长期生产化
- [ ] 不要求改 C++ recorder 主逻辑
- [ ] 不要求证明严格同步

---

## 11. 最终交付物

- [ ] Python 3 侧录制会话与采样代码
- [ ] Python 2.7 `rospy` sidecar
- [ ] 更新后的 recorder launch 配置
- [ ] 逐帧 `txt` 生成脚本
- [ ] 一份短录制联调结果与误差记录
- [ ] 一份回滚说明

---

## 12. 回滚方案

- [ ] 保留原 `recorder.launch`
- [ ] 保留桥接 topic 开关
- [ ] 保留离线对齐脚本
- [ ] 录制失败时可直接关闭 bridge 回到原链路
- [ ] 新增代码不影响原有传感器与 recorder 启动
