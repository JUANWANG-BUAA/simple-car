/**
 * @file kitti_recorder_updated_fixed.h
 * @brief 修复版本 - 解决线程安全问题
 * 
 * 修改内容：
 * 1. frame_count_ 改为 std::atomic<uint64_t>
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
#include <boost/process.hpp>

namespace fs = boost::filesystem;
namespace bp = boost::process;

// 同步后的数据结构，用于线程间传递
struct SyncedFrameData {
    uint64_t frame_id;
    ros::Time sync_stamp;
    sensor_msgs::PointCloud2ConstPtr lidar_msg;
    sensor_msgs::CompressedImageConstPtr mono_img;
    sensor_msgs::CompressedImageConstPtr left_img;
    sensor_msgs::CompressedImageConstPtr right_img;
    common_msgs::sensorgpsConstPtr nav_msg;
};

class KittiRecorderUpdated {
public:
    KittiRecorderUpdated(ros::NodeHandle& nh, ros::NodeHandle& private_nh);
    ~KittiRecorderUpdated();

    void startRecording();
    void stopRecording();

private:
    // 传感器数据同步回调函数
    void syncCallback(const sensor_msgs::PointCloud2ConstPtr& lidar_msg,
                     const sensor_msgs::CompressedImageConstPtr& mono_img,
                     const sensor_msgs::CompressedImageConstPtr& left_img,
                     const sensor_msgs::CompressedImageConstPtr& right_img,
                     const common_msgs::sensorgpsConstPtr& nav_msg);

    // 数据保存函数（仅KITTI格式）
    void saveMonoImage(const sensor_msgs::CompressedImageConstPtr& img, uint64_t frame_id);
    void saveStereoImage(const sensor_msgs::CompressedImageConstPtr& left_img, 
                        const sensor_msgs::CompressedImageConstPtr& right_img, 
                        uint64_t frame_id);
    void savePointCloud(const sensor_msgs::PointCloud2ConstPtr& cloud_msg, uint64_t frame_id);
    void saveNavigationData(const common_msgs::sensorgpsConstPtr& nav_msg, uint64_t frame_id);
    void saveTimestamps(uint64_t frame_id, const ros::Time& sync_stamp);

    // 创建目录结构（含rosbag存储目录）
    void createDirectoryStructure();

    // rosbag录制线程：启动/停止rosbag record子进程
    void startBagRecording();
    void stopBagRecording();

    // 存储线程：处理KITTI格式写入
    void startStorageThread();
    void storageThreadLoop();

    // ROS节点
    ros::NodeHandle nh_;
    ros::NodeHandle private_nh_;

    // 同步相关 - 使用ROS的message_filters
    message_filters::Subscriber<sensor_msgs::PointCloud2> lidar_sub_;
    message_filters::Subscriber<sensor_msgs::CompressedImage> mono_image_sub_;
    message_filters::Subscriber<sensor_msgs::CompressedImage> left_image_sub_;
    message_filters::Subscriber<sensor_msgs::CompressedImage> right_image_sub_;
    message_filters::Subscriber<common_msgs::sensorgps> navigation_sub_;

    // 近似时间同步策略
    typedef message_filters::sync_policies::ApproximateTime<
        sensor_msgs::PointCloud2,
        sensor_msgs::CompressedImage,
        sensor_msgs::CompressedImage,
        sensor_msgs::CompressedImage,
        common_msgs::sensorgps
    > SyncPolicy;
    boost::shared_ptr<message_filters::Synchronizer<SyncPolicy>> sync_;

    // 配置参数
    double max_time_diff_;          // 传感器同步最大时间差（秒）
    std::string output_path_;       // 总输出目录（含KITTI和rosbag子目录）
    std::string bag_save_dir_;      // rosbag专属存储目录（output_path_/rosbag）
    std::string bag_topic_list_;    // 需要录制的话题列表（逗号分隔）
    std::string bag_file_prefix_;   // rosbag文件名前缀（默认"kitti_data_"）

    // 状态与计数
    std::atomic<uint64_t> frame_count_{0};  // ★★★ 修复：使用原子类型
    std::atomic<bool> is_recording_{false}; // ★★★ 修复：使用原子类型
    std::atomic<bool> is_bag_running_{false}; // ★★★ 修复：使用原子类型

    // 存储线程相关
    std::thread storage_thread_;
    std::atomic<bool> is_storage_running_{false};
    std::queue<SyncedFrameData> storage_queue_;
    std::mutex storage_queue_mutex_;
    std::atomic<bool> has_new_data_{false};

    // rosbag子进程相关（核心新增）
    bp::child bag_child_process_;   // rosbag record子进程句柄
    std::mutex bag_process_mutex_;  // 保护子进程操作的互斥锁

    // 核心修复：rosbag可执行文件完整路径
    std::string rosbag_exec_path_;  // 如：/opt/ros/noetic/bin/rosbag
    // 新增：rosbag分割相关参数
    int bag_split_size_{1024};  // 分割大小（MB），默认1024    
};

#endif // KITTI_RECORDER_UPDATED_H
