# ROS 时间戳对齐数据采集系统详解

## 目录
1. [系统概述](#系统概述)
2. [时间戳对齐原理](#时间戳对齐原理)
3. [代码架构分析](#代码架构分析)
4. [数据流详解](#数据流详解)
5. [关键实现细节](#关键实现细节)
6. [配置与调优](#配置与调优)

---

## 系统概述

### 系统架构图

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           数据采集车传感器系统                                │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐                  │
│  │   LiDAR      │    │    相机      │    │  GPS/IMU     │                  │
│  │  (10Hz)      │    │   (30Hz)     │    │  (100Hz)     │                  │
│  └──────┬───────┘    └──────┬───────┘    └──────┬───────┘                  │
│         │                   │                   │                          │
│         │ /livox/lidar      │ /camera/...       │ /sensorgps               │
│         │ (PointCloud2)     │ (CompressedImage) │ (sensorgps)              │
│         │                   │                   │                          │
│         └───────────────────┴───────────────────┘                          │
│                             │                                               │
│                             ▼                                               │
│              ┌──────────────────────────────┐                              │
│              │   message_filters::Synchronizer │                           │
│              │   (ApproximateTime Policy)      │                           │
│              │                                 │                           │
│              │   • 缓存各传感器数据队列         │                           │
│              │   • 匹配时间戳相近的数据         │                           │
│              │   • 触发同步回调                 │                           │
│              └──────────────┬──────────────────┘                           │
│                             │                                               │
│                             ▼                                               │
│              ┌──────────────────────────────┐                              │
│              │      syncCallback()          │                              │
│              │   (时间对齐后的数据处理)       │                              │
│              └──────────────┬──────────────────┘                           │
│                             │                                               │
│              ┌──────────────┼──────────────┐                               │
│              │              │              │                                │
│              ▼              ▼              ▼                                │
│       ┌──────────┐   ┌──────────┐   ┌──────────┐                           │
│       │  KITTI   │   │ rosbag   │   │ timestamps.txt │                      │
│       │  format  │   │ record   │   │                │                      │
│       └──────────┘   └──────────┘   └──────────┘                           │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 传感器配置

| 传感器 | 型号/类型 | 频率 | ROS话题 | 消息类型 |
|--------|----------|------|---------|----------|
| LiDAR | Livox | 10Hz | `/livox/lidar` | `sensor_msgs/PointCloud2` |
| 单目相机 | USB Camera | 30Hz | `/camera_publisher/camera/image/compressed` | `sensor_msgs/CompressedImage` |
| 立体相机 | ZED2 | 15/30Hz | `/left/compressed`, `/right/compressed` | `sensor_msgs/CompressedImage` |
| GPS/IMU | 组合导航 | 100Hz | `/sensorgps` | `common_msgs/sensorgps` |

---

## 时间戳对齐原理

### 为什么需要时间戳对齐？

在多传感器数据采集中，不同传感器：
1. **时钟不同步**：每个传感器有自己的时钟源
2. **触发时刻不同**：即使硬件同步，软件层接收时间也有差异
3. **处理延迟不同**：不同传感器的驱动处理时间不同
4. **网络传输延迟**：ROS话题发布/订阅存在延迟

**目标**：找到"同一时刻"采集的数据，建立关联关系。

### ROS ApproximateTime 同步策略

```
时间轴示意（单位：秒）：

LiDAR:    |----L0----|----L1----|----L2----|----L3----|  (10Hz, 100ms周期)
               ↑
Camera:   |--C0--|--C1--|--C2--|--C3--|--C4--|--C5--|  (30Hz, 33ms周期)
               ↑
GPS:      |-G0-|-G1-|-G2-|-G3-|-G4-|-G5-|-G6-|-G7-|    (100Hz, 10ms周期)
               ↑

同步窗口（max_time_diff = 50ms）：
          [==========]
          L0: 1.000s
          C2: 1.015s  (差15ms < 50ms ✓)
          G10: 1.010s (差10ms < 50ms ✓)
          
匹配结果：Frame 0 = (L0, C2, G10)
```

### 同步算法工作流程

```
┌─────────────────────────────────────────────────────────────┐
│                  message_filters::Synchronizer               │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  1. 数据接收                                                  │
│     ┌─────────┐  ┌─────────┐  ┌─────────┐                  │
│     │ LiDAR   │  │ Camera  │  │  GPS    │                  │
│     │ Queue   │  │ Queue   │  │ Queue   │                  │
│     │ [L0,L1] │  │[C0,C1..]│  │[G0,G1..]│                  │
│     └────┬────┘  └────┬────┘  └────┬────┘                  │
│          └─────────────┴─────────────┘                      │
│                    │                                         │
│                    ▼                                         │
│  2. 时间戳匹配                                                │
│     对于每个LiDAR数据Li：                                      │
│       在Camera队列中找到时间戳最接近的Cj                      │
│       在GPS队列中找到时间戳最接近的Gk                         │
│       计算 max(|Li-Cj|, |Li-Gk|, |Cj-Gk|)                    │
│       如果最大值 < max_time_diff → 匹配成功                   │
│                                                              │
│                    │                                         │
│                    ▼                                         │
│  3. 触发回调                                                  │
│     调用 syncCallback(Li, Cj, Gk, ...)                      │
│     这些消息的时间戳可能略有不同，但被认为是"同步的"           │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

---

## 代码架构分析

### 1. 传感器驱动层

#### 1.1 LiDAR 驱动（外部节点）
- **节点**: `livox_ros_driver`
- **输出话题**: `/livox/lidar`
- **时间戳来源**: LiDAR硬件时钟（通过PTP或NTP同步）

#### 1.2 单目相机驱动 (`camera_publisher.cpp`)

```cpp
// 关键代码：时间戳设置
void CameraPublisher::publishImage() {
    // ... 捕获图像 ...
    
    sensor_msgs::CompressedImagePtr msg(new sensor_msgs::CompressedImage);
    
    // ★★★ 关键：设置ROS时间戳 ★★★
    msg->header.stamp = ros::Time::now();
    
    // ... 压缩并发布 ...
    compressed_pub_.publish(msg);
}
```

**时间戳说明**：
- 使用 `ros::Time::now()` 获取当前ROS时间
- 这个时间戳表示图像被捕获并处理的完成时刻
- 与LiDAR时间戳可能存在系统时钟偏差

#### 1.3 立体相机驱动 (`zed2.cpp`)

```cpp
void ZEDCompressedSplitter::splitAndPublishCompressed(const cv::Mat& merged_img) {
    // 拆分左右目图像...
    
    // ★★★ 关键：左右目使用相同时间戳 ★★★
    std_msgs::Header header;
    header.stamp = ros::Time::now();  // 统一时间戳
    header.frame_id = frame_id_;
    
    // 左右目使用相同的header
    publishCompressedImage(left_img, left_compressed_pub_, header);
    publishCompressedImage(right_img, right_compressed_pub_, header);
}
```

**立体同步说明**：
- ZED2相机硬件同步左右目曝光
- 软件层左右目使用完全相同的ROS时间戳
- 确保立体匹配算法获得时间一致的图像对

#### 1.4 GPS/IMU 驱动 (`gpsparse.cpp`)

```cpp
void gpsparse::publishMsg(const sGpsPoint& gps_data, const ImuData& imu_data) {
    // 获取当前ROS时间
    ros::Time current_time = ros::Time::now();
    
    // 所有消息使用相同时间戳
    common_msgs::sensorgps msg;
    msg.header.stamp = current_time;
    
    sensor_msgs::NavSatFix fix_msg;
    fix_msg.header.stamp = current_time;
    
    sensor_msgs::Imu imu_msg;
    imu_msg.header.stamp = current_time;
    
    // 发布消息...
}
```

**GPS时间说明**：
- GPS设备提供高精度GPS时间（周内秒）
- 但ROS消息仍使用 `ros::Time::now()`
- 原因：ROS系统内部统一使用ROS时间，便于多节点协作

### 2. 时间同步层 (`kitti_recorder_updated.cpp`)

#### 2.1 同步器初始化

```cpp
KittiRecorderUpdated::KittiRecorderUpdated(ros::NodeHandle& nh, ros::NodeHandle& private_nh) {
    // ... 参数读取 ...
    
    // 1. 创建message_filters订阅器（不直接回调，数据送入同步器）
    lidar_sub_.subscribe(nh_, "/livox/lidar", 10);
    mono_image_sub_.subscribe(nh_, "/camera_publisher/camera/image/compressed", 10);
    left_image_sub_.subscribe(nh_, "/left/compressed", 10);
    right_image_sub_.subscribe(nh_, "/right/compressed", 10);
    navigation_sub_.subscribe(nh_, "/sensorgps", 10);

    // 2. 创建同步器（ApproximateTime策略）
    sync_.reset(new message_filters::Synchronizer<SyncPolicy>(
        SyncPolicy(100),      // 同步队列大小
        lidar_sub_,           // LiDAR
        mono_image_sub_,      // 单目相机
        left_image_sub_,      // 左目相机
        right_image_sub_,     // 右目相机
        navigation_sub_       // GPS/IMU
    ));
    
    // ★★★ 关键：设置最大时间差阈值 ★★★
    // 只有组内最大时间差小于此值，才认为匹配成功
    sync_->setMaxIntervalDuration(ros::Duration(max_time_diff_));
    
    // 注册同步回调函数
    sync_->registerCallback(boost::bind(&KittiRecorderUpdated::syncCallback, this,
                                       _1, _2, _3, _4, _5));
}
```

#### 2.2 同步回调处理

```cpp
void KittiRecorderUpdated::syncCallback(
    const sensor_msgs::PointCloud2ConstPtr& lidar_msg,
    const sensor_msgs::CompressedImageConstPtr& mono_img,
    const sensor_msgs::CompressedImageConstPtr& left_img,
    const sensor_msgs::CompressedImageConstPtr& right_img,
    const common_msgs::sensorgpsConstPtr& nav_msg) 
{
    // 此回调只在所有传感器数据时间戳匹配成功时触发
    
    uint64_t current_frame_id = frame_count_++;
    
    // 封装同步数据
    SyncedFrameData data;
    data.frame_id = current_frame_id;
    
    // ★★★ 关键：以LiDAR时间戳作为同步基准 ★★★
    data.sync_stamp = lidar_msg->header.stamp;
    
    data.lidar_msg = lidar_msg;
    data.mono_img = mono_img;
    data.left_img = left_img;
    data.right_img = right_img;
    data.nav_msg = nav_msg;

    // 加入存储队列（生产者-消费者模式）
    {
        std::lock_guard<std::mutex> lock(storage_queue_mutex_);
        storage_queue_.push(data);
        has_new_data_ = true;
    }
}
```

**时间戳选择说明**：
- 以LiDAR时间戳为基准（`sync_stamp = lidar_msg->header.stamp`）
- 原因：
  1. LiDAR通常是主传感器，频率最低（10Hz）
  2. LiDAR数据量最大，作为基准便于数据管理
  3. KITTI数据集也以LiDAR为基准

### 3. 数据存储层

#### 3.1 KITTI格式存储

```cpp
void KittiRecorderUpdated::storageThreadLoop() {
    while (is_storage_running_) {
        // 等待新数据...
        
        // 取出同步数据
        SyncedFrameData data = storage_queue_.front();
        storage_queue_.pop();
        
        // 使用统一的时间戳保存各类数据
        savePointCloud(data.lidar_msg, data.frame_id);
        saveMonoImage(data.mono_img, data.frame_id);
        saveStereoImage(data.left_img, data.right_img, data.frame_id);
        saveNavigationData(data.nav_msg, data.frame_id);
        
        // ★★★ 保存同步时间戳 ★★★
        saveTimestamps(data.frame_id, data.sync_stamp);
    }
}
```

**时间戳文件格式** (`timestamps.txt`)：
```
1234567890.123456
1234567890.223456
1234567890.323456
...
```
- 每行对应一帧数据的同步时间戳
- 使用LiDAR时间戳作为统一时间基准
- 精度：微秒级（6位小数）

---

## 数据流详解

### 完整数据流图

```
时间 →

[LiDAR驱动]        [相机驱动]          [GPS驱动]
     │                  │                  │
     │ 1.000s           │ 1.015s           │ 1.010s
     │ PointCloud2      │ CompressedImage  │ sensorgps
     ▼                  ▼                  ▼
┌─────────────────────────────────────────────────────┐
│              ROS Topic Transport                      │
│         (TCP/UDP传输，可能引入延迟抖动)                 │
└─────────────────────────────────────────────────────┘
     │                  │                  │
     ▼                  ▼                  ▼
┌─────────────────────────────────────────────────────┐
│         message_filters::Synchronizer                │
│                                                      │
│   队列状态：                                          │
│   LiDAR: [L0(1.000), L1(1.100)]                     │
│   Camera: [C0(0.980), C1(1.015), C2(1.048)]         │
│   GPS: [G8(0.990), G9(1.010), G10(1.030)]           │
│                                                      │
│   匹配计算：                                          │
│   L0(1.000) vs C1(1.015) = 15ms ✓                   │
│   L0(1.000) vs G9(1.010) = 10ms ✓                   │
│   max_diff = 25ms < 50ms ✓ → 匹配成功                │
│                                                      │
│   输出：SyncSet(L0, C1, G9)                          │
└─────────────────────────────────────────────────────┘
     │
     ▼
┌─────────────────────────────────────────────────────┐
│              syncCallback()                          │
│                                                      │
│   创建 SyncedFrameData:                              │
│   {                                                  │
│     frame_id: 0,                                     │
│     sync_stamp: 1.000s (LiDAR时间),                  │
│     lidar_msg: L0,                                   │
│     mono_img: C1,                                    │
│     nav_msg: G9                                      │
│   }                                                  │
└─────────────────────────────────────────────────────┘
     │
     ▼
┌─────────────────────────────────────────────────────┐
│              Storage Queue                           │
│         (生产者-消费者解耦，避免阻塞)                  │
└─────────────────────────────────────────────────────┘
     │
     ▼
┌─────────────────────────────────────────────────────┐
│           Storage Thread (消费者)                     │
│                                                      │
│   保存数据：                                          │
│   • velodyne_points/data/0000000000.bin (L0点云)    │
│   • image_00/0000000000.png (C1单目图像)            │
│   • oxts/0000000000.txt (G9导航数据)                │
│   • timestamps.txt: 1.000000 (同步时间戳)            │
└─────────────────────────────────────────────────────┘
```

### 时间戳映射关系

```
传感器原始时间戳 → 同步后统一时间戳

LiDAR:    1.000s ───────────────────────┐
                                        ├──→ 统一时间戳: 1.000s
Camera:   1.015s ───────┐               │
                        ├──→ 匹配成功 ──┘
GPS:      1.010s ───────┘

实际保存：
• 点云文件：使用LiDAR原始数据（时间戳1.000s）
• 图像文件：使用相机原始数据（时间戳1.015s）
• 导航文件：使用GPS原始数据（时间戳1.010s）
• 时间戳文件：记录1.000000（LiDAR时间作为基准）
```

---

## 关键实现细节

### 1. 为什么选择 ApproximateTime 策略？

ROS message_filters 提供多种同步策略：

| 策略 | 适用场景 | 特点 |
|------|----------|------|
| **ExactTime** | 硬件同步的系统 | 要求时间戳完全一致，过于严格 |
| **ApproximateTime** | 软件时间戳的系统 | 允许微小差异，实际应用最广泛 |
| **Cache** | 需要查找历史数据 | 不按时间对齐，只缓存 |

**ApproximateTime 优势**：
1. 容错性强：适应网络延迟、处理延迟
2. 实现简单：不需要硬件同步
3. 精度可控：通过 `max_time_diff` 参数调整

### 2. 同步精度分析

```
时间误差来源：

1. 时钟偏差
   LiDAR时钟 vs 系统时钟 vs GPS时钟
   典型偏差：1-10ms（如果使用NTP同步）
   
2. 传输延迟
   ROS话题发布到订阅的延迟
   本地：~0.1ms
   网络：1-10ms
   
3. 处理延迟
   驱动程序处理时间
   相机：5-20ms（压缩JPEG）
   LiDAR：1-5ms
   GPS：<1ms

总误差估算：10-50ms

配置建议：
max_time_diff = 0.05s (50ms) - 默认值
max_time_diff = 0.10s (100ms) - 网络环境较差
max_time_diff = 0.02s (20ms) - 硬件同步良好
```

### 3. 队列大小设计

```cpp
// 订阅器队列大小
lidar_sub_.subscribe(nh_, "/livox/lidar", 10);

// 同步器队列大小
SyncPolicy(100)
```

**设计考虑**：
- 订阅器队列（10）：缓存短暂的数据突发
- 同步器队列（100）：允许更长时间的时间戳不匹配搜索

**计算公式**：
```
队列大小 = 传感器频率 × 最大容忍延迟

LiDAR队列：10Hz × 1s = 10帧
同步器队列：考虑所有传感器，100帧足够覆盖10秒
```

### 4. 生产者-消费者模式

```cpp
// 生产者线程（同步回调）
void syncCallback(...) {
    std::lock_guard<std::mutex> lock(storage_queue_mutex_);
    storage_queue_.push(data);    // 生产数据
    has_new_data_ = true;          // 通知消费者
}

// 消费者线程（存储线程）
void storageThreadLoop() {
    while (is_storage_running_) {
        std::unique_lock<std::mutex> lock(storage_queue_mutex_);
        SyncedFrameData data = storage_queue_.front();
        storage_queue_.pop();        // 消费数据
        lock.unlock();
        
        saveData(data);              // 耗时IO操作
    }
}
```

**优势**：
1. 解耦采集与存储：回调快速返回，不阻塞传感器数据接收
2. 平滑IO峰值：磁盘写入速度波动不影响数据采集
3. 批量处理：可以批量写入，提高效率

---

## 配置与调优

### Launch文件配置

```xml
<launch>
    <node pkg="kitti_recorder" type="kitti_recorder_updated_node" 
          name="kitti_recorder_updated_node" output="screen">
        
        <!-- 输出路径 -->
        <param name="output_path" value="/home/user/kitti_data" type="string"/>
        
        <!-- ★★★ 关键参数：最大时间差 ★★★ -->
        <!-- 单位：秒 -->
        <!-- 默认值：0.05 (50ms) -->
        <!-- 调大：提高匹配成功率，但降低同步精度 -->
        <!-- 调小：提高同步精度，但可能丢帧 -->
        <param name="max_time_diff" value="0.1" type="double"/>
        
        <!-- rosbag录制话题列表 -->
        <param name="bag_topic_list" 
               value="/livox/lidar,/camera_publisher/camera/image/compressed,/left/compressed,/right/compressed,/sensorgps"/>
        
        <!-- rosbag自动分割大小（MB） -->
        <param name="bag_split_size" value="1024"/>
        
    </node>
</launch>
```

### 调优建议

#### 场景1：本地采集（所有节点在同一台机器）
```yaml
max_time_diff: 0.05  # 50ms
预期同步精度: ~20ms
```

#### 场景2：分布式采集（传感器节点通过网络连接）
```yaml
max_time_diff: 0.10  # 100ms
预期同步精度: ~50ms
```

#### 场景3：高精度要求（使用硬件同步）
```yaml
max_time_diff: 0.02  # 20ms
预期同步精度: ~10ms
注意: 可能需要硬件触发线连接各传感器
```

### 监控与诊断

```bash
# 1. 检查话题时间戳
rostopic echo /livox/lidar/header/stamp
rostopic echo /camera_publisher/camera/image/compressed/header/stamp
rostopic echo /sensorgps/header/stamp

# 2. 检查同步状态（看日志）
tail -f ~/.ros/log/latest/kitti_recorder_updated_node-*.log

# 3. 检查丢帧情况
# 正常日志："Processed KITTI frame 100 (sync time: 1234567890.123)"
# 如果帧号不连续，说明有丢帧

# 4. 时间戳差异分析
# 保存的timestamps.txt中时间戳应该是连续的
# 如果间隔不均匀，说明同步有问题
```

---

## 总结

### 核心设计要点

1. **时间戳来源统一**
   - 所有传感器驱动使用 `ros::Time::now()`
   - 确保ROS系统内部时间一致性

2. **ApproximateTime同步策略**
   - 允许传感器间时间戳有微小差异
   - 通过 `max_time_diff` 参数控制精度

3. **LiDAR作为时间基准**
   - 同步后的数据以LiDAR时间戳为准
   - 符合KITTI数据集规范

4. **生产者-消费者架构**
   - 解耦数据采集与磁盘IO
   - 避免阻塞传感器数据流

### 文件清单

| 文件 | 功能 | 关键代码行 |
|------|------|-----------|
| `kitti_recorder_updated.h` | 同步器定义 | SyncPolicy定义 (92-99行) |
| `kitti_recorder_updated.cpp` | 同步实现 | setMaxIntervalDuration (67行) |
| `camera_publisher.cpp` | 相机时间戳 | header.stamp = ros::Time::now() (163行) |
| `zed2.cpp` | 立体相机时间戳 | header.stamp = ros::Time::now() (113行) |
| `gpsparse.cpp` | GPS时间戳 | msg.header.stamp = current_time (389行) |

---

*文档版本: 1.0*
*最后更新: 2026-03-16*
