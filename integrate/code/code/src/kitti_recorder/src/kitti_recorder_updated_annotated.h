/**
 * @file kitti_recorder_updated_annotated.h
 * @brief KITTI格式数据采集器头文件 - 支持多传感器时间戳同步
 * 
 * 【系统架构说明】
 * 本模块是数据采集车的核心录制模块，负责：
 * 1. 接收多个传感器的数据（LiDAR、相机、GPS/IMU）
 * 2. 使用ROS message_filters实现多传感器时间戳同步
 * 3. 同时输出两种格式：KITTI格式（用于深度学习训练）和rosbag格式（用于ROS回放）
 * 
 * 【时间戳同步机制】
 * - 使用ROS的ApproximateTime同步策略（近似时间同步）
 * - 允许各传感器数据到达时间有微小差异（默认50ms容差）
 * - 当所有传感器数据的时间戳在容差范围内时，触发同步回调
 * - 以LiDAR时间戳作为同步基准时间戳
 * 
 * 【数据流】
 * 传感器发布数据 → message_filters缓存 → 时间同步器匹配 → 同步回调 → 存储队列 → 文件写入
 */

#ifndef KITTI_RECORDER_UPDATED_H
#define KITTI_RECORDER_UPDATED_H

#include <ros/ros.h>
#include <thread>
#include <atomic>
#include <queue>
#include <message_filters/subscriber.h>
#include <message_filters/synchronizer.h>
#include <message_filters/sync_policies/approximate_time.h>

#include <sensor_msgs/CompressedImage.h>
#include <sensor_msgs/PointCloud2.h>
#include "common_msgs/sensorgps.h"

#include <opencv2/opencv.hpp>
#include <cv_bridge/cv_bridge.h>
#include <pcl/point_cloud.h>
#include <pcl/point_types.h>
#include <pcl_conversions/pcl_conversions.h>

#include <fstream>
#include <iomanip>
#include <string>
#include <mutex>
#include <boost/filesystem.hpp>
#include <boost/format.hpp>
#include <boost/process.hpp>  // 用于调用rosbag record子进程

namespace fs = boost::filesystem;
namespace bp = boost::process;

/**
 * @struct SyncedFrameData
 * @brief 同步后的帧数据结构
 * 
 * 【设计目的】
 * 当多个传感器数据被时间同步器匹配成功后，将数据封装到此结构中，
 * 通过线程安全的队列传递给存储线程，实现解耦（采集与存储分离）
 * 
 * 【时间戳说明】
 * - sync_stamp: 同步后的统一时间戳（使用LiDAR时间戳作为基准）
 * - 所有传感器数据在此帧中被认为是同一时刻采集的
 */
struct SyncedFrameData {
    uint64_t frame_id;                          // 帧序号（从0递增）
    ros::Time sync_stamp;                       // 同步后的时间戳（基准时间）
    sensor_msgs::PointCloud2ConstPtr lidar_msg; // LiDAR点云数据（共享指针，避免拷贝）
    sensor_msgs::CompressedImageConstPtr mono_img;  // 单目相机压缩图像
    sensor_msgs::CompressedImageConstPtr left_img;  // 立体相机左目图像
    sensor_msgs::CompressedImageConstPtr right_img; // 立体相机右目图像
    common_msgs::sensorgpsConstPtr nav_msg;     // GPS/IMU导航数据
};

/**
 * @class KittiRecorderUpdated
 * @brief KITTI格式数据采集器主类
 * 
 * 【核心功能】
 * 1. 多传感器数据订阅：LiDAR、单目相机、立体相机、GPS/IMU
 * 2. 时间戳同步：使用ROS message_filters的ApproximateTime策略
 * 3. 双格式输出：KITTI格式（训练用）+ rosbag格式（回放用）
 * 4. 自动文件分割：rosbag按大小自动分割，防止单文件过大
 * 
 * 【线程模型】
 * - 主线程：ROS spin，处理回调
 * - 同步回调线程：message_filters触发，将数据加入队列
 * - 存储线程：从队列取数据，写入磁盘（避免阻塞回调）
 * - rosbag子进程：独立进程录制原始ROS话题
 */
class KittiRecorderUpdated {
public:
    /**
     * @brief 构造函数
     * @param nh ROS公共节点句柄（用于订阅话题）
     * @param private_nh 私有节点句柄（用于读取参数）
     * 
     * 【初始化流程】
     * 1. 从参数服务器读取配置（输出路径、时间容差、话题列表等）
     * 2. 验证rosbag可执行文件路径
     * 3. 创建输出目录结构（KITTI子目录 + rosbag子目录）
     * 4. 初始化传感器订阅器
     * 5. 初始化时间同步器（关键：设置最大时间间隔）
     * 6. 启动存储线程
     */
    KittiRecorderUpdated(ros::NodeHandle& nh, ros::NodeHandle& private_nh);
    
    /**
     * @brief 析构函数
     * 
     * 【清理流程】
     * 1. 停止录制流程
     * 2. 唤醒并等待存储线程退出
     * 3. 确保rosbag子进程停止（发送SIGINT信号）
     */
    ~KittiRecorderUpdated();

    /**
     * @brief 开始录制
     * 
     * 【启动流程】
     * 1. 设置录制标志位
     * 2. 启动rosbag子进程录制
     * 3. 此后同步回调接收到的数据会被处理
     */
    void startRecording();
    
    /**
     * @brief 停止录制
     * 
     * 【停止流程】
     * 1. 清除录制标志位（新数据不再入队）
     * 2. 停止rosbag子进程
     * 3. 等待存储队列处理完成（确保所有数据落盘）
     */
    void stopRecording();

private:
    /**
     * @brief 传感器数据同步回调函数（核心）
     * 
     * 【触发条件】
     * 当message_filters检测到所有传感器数据的时间戳在max_time_diff_范围内时触发
     * 
     * 【参数说明】
     * @param lidar_msg LiDAR点云消息（时间戳基准）
     * @param mono_img 单目相机压缩图像
     * @param left_img 立体相机左目图像
     * @param right_img 立体相机右目图像
     * @param nav_msg GPS/IMU导航数据
     * 
     * 【处理流程】
     * 1. 检查录制标志位
     * 2. 分配帧ID
     * 3. 封装数据到SyncedFrameData结构
     * 4. 加入存储队列（线程安全）
     * 5. 通知存储线程
     */
    void syncCallback(const sensor_msgs::PointCloud2ConstPtr& lidar_msg,
                     const sensor_msgs::CompressedImageConstPtr& mono_img,
                     const sensor_msgs::CompressedImageConstPtr& left_img,
                     const sensor_msgs::CompressedImageConstPtr& right_img,
                     const common_msgs::sensorgpsConstPtr& nav_msg);

    // ==================== KITTI格式数据保存函数 ====================
    
    /**
     * @brief 保存单目图像为KITTI格式（image_00）
     * @param img 压缩图像消息
     * @param frame_id 帧序号（用于生成文件名）
     * 
     * 【文件名格式】%010lu.png（10位数字，前补零）
     * 【示例】0000000000.png, 0000000001.png, ...
     */
    void saveMonoImage(const sensor_msgs::CompressedImageConstPtr& img, uint64_t frame_id);
    
    /**
     * @brief 保存立体图像为KITTI格式（image_02左目, image_03右目）
     * @param left_img 左目压缩图像
     * @param right_img 右目压缩图像
     * @param frame_id 帧序号
     */
    void saveStereoImage(const sensor_msgs::CompressedImageConstPtr& left_img, 
                        const sensor_msgs::CompressedImageConstPtr& right_img, 
                        uint64_t frame_id);
    
    /**
     * @brief 保存点云为KITTI二进制格式（velodyne_points/data）
     * @param cloud_msg 点云消息
     * @param frame_id 帧序号
     * 
     * 【文件格式】
     * 每个点占16字节：float32 x, float32 y, float32 z, float32 intensity
     * 二进制格式，无文件头
     */
    void savePointCloud(const sensor_msgs::PointCloud2ConstPtr& cloud_msg, uint64_t frame_id);
    
    /**
     * @brief 保存导航数据为KITTI OXTS格式
     * @param nav_msg GPS/IMU消息
     * @param frame_id 帧序号
     * 
     * 【OXTS格式】
     * 包含：经纬度、海拔、姿态角、速度、加速度、角速度等30个字段
     * 空格分隔的文本文件
     */
    void saveNavigationData(const common_msgs::sensorgpsConstPtr& nav_msg, uint64_t frame_id);
    
    /**
     * @brief 保存时间戳文件
     * @param frame_id 帧序号
     * @param sync_stamp 同步时间戳
     * 
     * 【文件位置】timestamps.txt
     * 【格式】每行一个时间戳（秒，浮点数，6位小数）
     */
    void saveTimestamps(uint64_t frame_id, const ros::Time& sync_stamp);

    // ==================== 目录与进程管理 ====================
    
    /**
     * @brief 创建输出目录结构
     * 
     * 【目录结构】
     * output_path_/
     *   ├── image_00/          # 单目图像
     *   ├── image_02/          # 立体左目
     *   ├── image_03/          # 立体右目
     *   ├── velodyne_points/data/  # 点云数据
     *   ├── oxts/              # 导航数据
     *   └── rosbag/            # rosbag文件
     */
    void createDirectoryStructure();

    /**
     * @brief 启动rosbag录制子进程
     * 
     * 【实现方式】
     * 使用boost::process启动rosbag record命令作为子进程
     * 支持自动分割（--split --size）
     * 文件名包含时间戳前缀
     */
    void startBagRecording();
    
    /**
     * @brief 停止rosbag录制子进程
     * 
     * 【实现方式】
     * 发送SIGINT信号（模拟Ctrl+C）优雅停止
     * 超时5秒后强制终止
     */
    void stopBagRecording();

    // ==================== 存储线程 ====================
    
    /**
     * @brief 启动存储线程
     * 
     * 【设计目的】
     * 将磁盘IO操作从回调线程分离，避免阻塞传感器数据接收
     */
    void startStorageThread();
    
    /**
     * @brief 存储线程主循环
     * 
     * 【工作流程】
     * 1. 等待新数据标志（has_new_data_）
     * 2. 从队列取出SyncedFrameData
     * 3. 依次调用各保存函数
     * 4. 每10帧打印进度日志
     */
    void storageThreadLoop();

    // ==================== 成员变量 ====================

    // ROS节点句柄
    ros::NodeHandle nh_;            // 公共节点句柄（用于订阅）
    ros::NodeHandle private_nh_;    // 私有节点句柄（用于读取参数）

    // ==================== 时间同步相关（核心） ====================
    /**
     * 【message_filters订阅器】
     * 这些订阅器不直接回调，而是将数据送入同步器
     * 支持任意顺序到达的数据缓存
     */
    message_filters::Subscriber<sensor_msgs::PointCloud2> lidar_sub_;           // LiDAR订阅器
    message_filters::Subscriber<sensor_msgs::CompressedImage> mono_image_sub_;  // 单目相机订阅器
    message_filters::Subscriber<sensor_msgs::CompressedImage> left_image_sub_;  // 左目相机订阅器
    message_filters::Subscriber<sensor_msgs::CompressedImage> right_image_sub_; // 右目相机订阅器
    message_filters::Subscriber<common_msgs::sensorgps> navigation_sub_;        // GPS/IMU订阅器

    /**
     * 【同步策略定义】
     * ApproximateTime策略：允许各消息时间戳有微小差异
     * 模板参数：所有需要同步的消息类型
     */
    typedef message_filters::sync_policies::ApproximateTime<
        sensor_msgs::PointCloud2,       // 第1个：LiDAR
        sensor_msgs::CompressedImage,   // 第2个：单目相机
        sensor_msgs::CompressedImage,   // 第3个：左目相机
        sensor_msgs::CompressedImage,   // 第4个：右目相机
        common_msgs::sensorgps          // 第5个：GPS/IMU
    > SyncPolicy;
    
    /**
     * 【同步器智能指针】
     * 使用boost::shared_ptr管理，支持动态配置
     * 队列大小100：最多缓存100组未匹配的数据
     */
    boost::shared_ptr<message_filters::Synchronizer<SyncPolicy>> sync_;

    // ==================== 配置参数 ====================
    double max_time_diff_;          // 传感器同步最大时间差（秒），默认0.05（50ms）
    std::string output_path_;       // 总输出目录路径
    std::string bag_save_dir_;      // rosbag专属存储目录（output_path_/rosbag）
    std::string bag_topic_list_;    // 需要录制的话题列表（逗号分隔）
    std::string bag_file_prefix_;   // rosbag文件名前缀

    // ==================== 状态与计数 ====================
    uint64_t frame_count_;              // KITTI格式录制总帧数
    std::atomic<bool> is_recording_;    // 整体录制开关（原子操作，线程安全）
    std::atomic<bool> is_bag_running_;  // rosbag录制状态

    // ==================== 存储线程相关 ====================
    std::thread storage_thread_;            // 存储线程对象
    std::atomic<bool> is_storage_running_;  // 存储线程运行标志
    std::queue<SyncedFrameData> storage_queue_;  // 数据存储队列
    std::mutex storage_queue_mutex_;        // 队列互斥锁（保护线程安全）
    std::atomic<bool> has_new_data_;        // 新数据标志（用于唤醒存储线程）

    // ==================== rosbag子进程相关 ====================
    bp::child bag_child_process_;   // rosbag record子进程句柄
    std::mutex bag_process_mutex_;  // 子进程操作互斥锁
    std::string rosbag_exec_path_;  // rosbag可执行文件完整路径
    int bag_split_size_;            // rosbag分割大小（MB），默认1024

};

#endif // KITTI_RECORDER_UPDATED_H
