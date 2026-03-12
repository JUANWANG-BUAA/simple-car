#include "kitti_recorder_updated.h"
#include <common_msgs/sensorgps.h>
#include <rosbag/stream.h>
#include <chrono>
#include <sstream>
#include <ctime>
#include <thread>
#include <system_error>
#include <sensor_msgs/PointCloud2.h>
#include <sensor_msgs/CompressedImage.h>
#include <boost/algorithm/string.hpp>
#include <boost/filesystem.hpp>
#include <boost/process.hpp>

namespace fs = boost::filesystem;
namespace bp = boost::process;

KittiRecorderUpdated::KittiRecorderUpdated(ros::NodeHandle& nh, ros::NodeHandle& private_nh)
    : nh_(nh), 
      private_nh_(private_nh),
      frame_count_(0), 
      is_recording_(false),
      is_bag_running_(false),
      is_storage_running_(false),
      has_new_data_(false),
      bag_file_prefix_("kitti_data_"),
      rosbag_exec_path_("/opt/ros/noetic/bin/rosbag"),
      bag_split_size_(1024) {  // 默认分割大小1024MB
    
    // 1. 读取配置参数
    private_nh_.param<std::string>("output_path", output_path_, "./kitti_data");
    private_nh_.param<double>("max_time_diff", max_time_diff_, 0.05);
    private_nh_.param<std::string>("bag_topic_list", bag_topic_list_, 
                                  "/livox/lidar,/camera_publisher/camera/image/compressed,"
                                  "/left/compressed,/right/compressed,/sensorgps");
    private_nh_.param<std::string>("bag_file_prefix", bag_file_prefix_, "kitti_data_");
    private_nh_.param<std::string>("rosbag_exec_path", rosbag_exec_path_, "/opt/ros/noetic/bin/rosbag");
    private_nh_.param<int>("bag_split_size", bag_split_size_, 1024);  // 新增：分割大小参数（MB）

    // 2. 验证rosbag可执行文件是否存在
    if (!fs::exists(rosbag_exec_path_)) {
        ROS_ERROR("Critical error: rosbag executable not found at path: %s", rosbag_exec_path_.c_str());
        ROS_ERROR("Solution 1: Check if ROS is properly installed (run 'source /opt/ros/noetic/setup.bash')");
        ROS_ERROR("Solution 2: Specify correct path via 'rosbag_exec_path' parameter in launch file");
        throw std::runtime_error("rosbag executable missing - check installation or path");
    }

    // 3. 创建目录结构（含KITTI和rosbag子目录）
    createDirectoryStructure();
    
    // 4. 初始化传感器订阅器
    lidar_sub_.subscribe(nh_, "/livox/lidar", 10);
    mono_image_sub_.subscribe(nh_, "/camera_publisher/camera/image/compressed", 10);
    left_image_sub_.subscribe(nh_, "/left/compressed", 10);
    right_image_sub_.subscribe(nh_, "/right/compressed", 10);
    navigation_sub_.subscribe(nh_, "/sensorgps", 10);

    // 5. 初始化近似时间同步器
    sync_.reset(new message_filters::Synchronizer<SyncPolicy>(
        SyncPolicy(100),  // 同步队列大小
        lidar_sub_, 
        mono_image_sub_, 
        left_image_sub_, 
        right_image_sub_, 
        navigation_sub_
    ));
    sync_->setMaxIntervalDuration(ros::Duration(max_time_diff_));
    sync_->registerCallback(boost::bind(&KittiRecorderUpdated::syncCallback, this,
                                       _1, _2, _3, _4, _5));

    // 6. 启动存储线程
    startStorageThread();
}

KittiRecorderUpdated::~KittiRecorderUpdated() {
    // 停止所有录制流程
    stopRecording();
    
    // 唤醒并等待存储线程退出
    is_storage_running_ = false;
    has_new_data_ = true;
    if (storage_thread_.joinable()) {
        storage_thread_.join();
    }

    // 确保rosbag子进程停止
    if (is_bag_running_ && bag_child_process_.running()) {
        stopBagRecording();
    }

    ROS_INFO("KittiRecorder destroyed. Total KITTI frames processed: %lu", frame_count_);
}

void KittiRecorderUpdated::createDirectoryStructure() {
    // 生成带时间戳的总目录（格式：年-月-日_时-分）
    auto now = std::chrono::system_clock::now();
    std::time_t now_time = std::chrono::system_clock::to_time_t(now);
    std::tm local_tm;
    localtime_r(&now_time, &local_tm);  // 线程安全的时间转换
    char time_buf[32];
    strftime(time_buf, sizeof(time_buf), "%Y-%m-%d_%H-%M", &local_tm);

    // 拼接总输出目录路径
    std::string timestamp_dir = output_path_ + "/" + std::string(time_buf);
    output_path_ = timestamp_dir;

    // 创建KITTI标准子目录
    fs::create_directories(output_path_ + "/image_00");    // 单目图像
    fs::create_directories(output_path_ + "/image_02");    // 左目立体
    fs::create_directories(output_path_ + "/image_03");    // 右目立体
    fs::create_directories(output_path_ + "/velodyne_points/data");  // 点云
    fs::create_directories(output_path_ + "/oxts");        // 导航数据
    
    // 创建rosbag专属存储目录
    bag_save_dir_ = output_path_ + "/rosbag";
    fs::create_directories(bag_save_dir_);

    ROS_INFO("Successfully created directory structure:");
    ROS_INFO("Total output dir: %s", output_path_.c_str());
    ROS_INFO("Rosbag save dir: %s", bag_save_dir_.c_str());
}

// 核心修改：实现按时间命名和自动分割
void KittiRecorderUpdated::startBagRecording() {
    std::lock_guard<std::mutex> lock(bag_process_mutex_);
    if (is_bag_running_) {
        ROS_WARN("rosbag record is already active - no need to restart");
        return;
    }

    try {
        // 1. 生成带详细时间戳的bag文件名前缀（精确到秒）
        auto now = std::chrono::system_clock::now();
        std::time_t now_time = std::chrono::system_clock::to_time_t(now);
        std::tm local_tm;
        localtime_r(&now_time, &local_tm);
        char bag_time_buf[32];
        // 格式：年-月-日_时-分-秒（确保唯一性）
        strftime(bag_time_buf, sizeof(bag_time_buf), "%Y-%m-%d_%H-%M-%S", &local_tm);
        
        // 完整前缀：目录 + 自定义前缀 + 时间戳
        std::string bag_full_prefix = bag_save_dir_ + "/" + bag_file_prefix_ + std::string(bag_time_buf);
        boost::algorithm::replace_all(bag_full_prefix, "//", "/");  // 清理路径中的双斜杠

        // 2. 解析话题列表
        std::vector<std::string> target_topics;
        std::stringstream topic_ss(bag_topic_list_);
        std::string single_topic;
        while (std::getline(topic_ss, single_topic, ',')) {
            boost::algorithm::trim(single_topic);
            if (!single_topic.empty()) {
                target_topics.push_back(single_topic);
            }
        }

        // 3. 检查话题列表有效性
        if (target_topics.empty()) {
            ROS_ERROR("Failed to start rosbag: no valid topics in 'bag_topic_list'");
            ROS_ERROR("Check launch file parameter - example: '/topic1,/topic2'");
            return;
        }

        // 4. 构造rosbag record指令参数（增加--split和--size）
        std::vector<std::string> cmd_args;
        cmd_args.push_back("record");
        cmd_args.push_back("-O");              // 指定输出前缀
        cmd_args.push_back(bag_full_prefix);   // 带时间戳的前缀
        cmd_args.push_back("--split");         // 新增：启用分割功能
        cmd_args.push_back("--size=" + std::to_string(bag_split_size_));  // 新增：分割大小（MB）
        cmd_args.insert(cmd_args.end(), target_topics.begin(), target_topics.end());

        // 5. 打印完整执行指令
        std::string cmd_display = rosbag_exec_path_ + " " + boost::algorithm::join(cmd_args, " ");
        ROS_INFO("Starting rosbag record with command:");
        ROS_INFO("%s", cmd_display.c_str());

        // 6. 启动rosbag子进程
        bag_child_process_ = bp::child(rosbag_exec_path_, cmd_args);

        // 7. 验证进程启动状态
        std::this_thread::sleep_for(std::chrono::milliseconds(1000));
        if (bag_child_process_.running()) {
            is_bag_running_ = true;
            ROS_INFO("rosbag record started successfully!");
            ROS_INFO("Recording topics: %s", boost::algorithm::join(target_topics, ", ").c_str());
            ROS_INFO("Bag files will be split when reaching %d MB", bag_split_size_);
        } else {
            ROS_ERROR("rosbag process started but immediately exited - possible issues:");
            ROS_ERROR("1. Topics do not exist (run 'rostopic list' to check)");
            ROS_ERROR("2. No permission to write to rosbag dir: %s", bag_save_dir_.c_str());
            ROS_ERROR("3. rosbag executable is corrupted (reinstall ros-noetic-rosbag)");
        }
    } catch (const bp::process_error& e) {
        ROS_ERROR("Process error when starting rosbag: %s", e.what());
        if (e.code() == std::errc::permission_denied) {
            ROS_ERROR("Suggestion: Run 'sudo chmod +x %s' to grant execution permission", rosbag_exec_path_.c_str());
        } else if (e.code() == std::errc::no_such_file_or_directory) {
            ROS_ERROR("Suggestion: Verify rosbag path - current path: %s", rosbag_exec_path_.c_str());
        }
    } catch (const std::exception& e) {
        ROS_ERROR("Unexpected error starting rosbag: %s", e.what());
    }
}

void KittiRecorderUpdated::stopBagRecording() {
    std::lock_guard<std::mutex> lock(bag_process_mutex_);
    if (!is_bag_running_ || !bag_child_process_.running()) {
        ROS_WARN("rosbag record is not running - no need to stop");
        return;
    }

    try {
        ROS_INFO("Stopping rosbag record...");
        // 发送SIGINT信号（模拟Ctrl+C）
        bag_child_process_.terminate();
        // 等待进程完全退出（最多等待5秒）
        auto exit_status = bag_child_process_.wait_for(std::chrono::seconds(5));
        if (exit_status) {
            ROS_INFO("rosbag record stopped normally");
        } else {
            ROS_WARN("rosbag did not exit within 5 seconds - force stopping");
            bag_child_process_.terminate();
        }
        is_bag_running_ = false;
    } catch (const std::exception& e) {
        ROS_ERROR("Error stopping rosbag record: %s", e.what());
    }
}

void KittiRecorderUpdated::startStorageThread() {
    if (is_storage_running_) {
        ROS_WARN("Storage thread is already running - no need to restart");
        return;
    }

    is_storage_running_ = true;
    storage_thread_ = std::thread(&KittiRecorderUpdated::storageThreadLoop, this);
    ROS_INFO("Storage thread initialized (handles KITTI format saving)");
}

void KittiRecorderUpdated::storageThreadLoop() {
    while (is_storage_running_) {
        // 等待新数据
        while (!has_new_data_ && is_storage_running_) {
            std::this_thread::sleep_for(std::chrono::milliseconds(10));
        }

        // 检查退出信号
        if (!is_storage_running_) {
            break;
        }

        // 批量处理队列中的所有数据
        while (true) {
            std::unique_lock<std::mutex> lock(storage_queue_mutex_);
            if (storage_queue_.empty()) {
                has_new_data_ = false;
                break;
            }

            // 取出同步后的数据
            SyncedFrameData data = storage_queue_.front();
            storage_queue_.pop();
            lock.unlock();

            // 保存为KITTI格式
            try {
                savePointCloud(data.lidar_msg, data.frame_id);
                saveMonoImage(data.mono_img, data.frame_id);
                saveStereoImage(data.left_img, data.right_img, data.frame_id);
                saveNavigationData(data.nav_msg, data.frame_id);
                saveTimestamps(data.frame_id, data.sync_stamp);

                // 每10帧打印一次进度
                if (data.frame_id % 10 == 0) {
                    ROS_INFO("Processed KITTI frame %lu (sync time: %.3f)", 
                            data.frame_id, data.sync_stamp.toSec());
                }
            } catch (const std::exception& e) {
                ROS_ERROR("Failed to process KITTI frame %lu: %s", data.frame_id, e.what());
            }
        }
    }

    ROS_INFO("Storage thread stopped. Total KITTI frames saved: %lu", frame_count_);
    is_storage_running_ = false;
}

void KittiRecorderUpdated::startRecording() {
    if (is_recording_) {
        ROS_WARN("Recording is already active - no need to start again");
        return;
    }

    // 启动双流程：KITTI存储 + rosbag录制
    is_recording_ = true;
    startBagRecording();

    ROS_INFO("=");
    ROS_INFO("Recording started!");
    ROS_INFO("KITTI data saved to: %s", output_path_.c_str());
    ROS_INFO("Rosbag data saved to: %s", bag_save_dir_.c_str());
    ROS_INFO("=");
}

void KittiRecorderUpdated::stopRecording() {
    if (!is_recording_) {
        ROS_WARN("Recording is not running - no need to stop");
        return;
    }

    // 1. 停止新数据进入队列
    is_recording_ = false;

    // 2. 停止rosbag录制
    stopBagRecording();

    // 3. 等待存储队列处理完成
    ROS_INFO("Waiting for remaining KITTI frames to be saved...");
    while (true) {
        std::lock_guard<std::mutex> lock(storage_queue_mutex_);
        if (storage_queue_.empty()) {
            break;
        }
        ROS_INFO("Remaining KITTI frames: %lu (waiting...)", storage_queue_.size());
        std::this_thread::sleep_for(std::chrono::seconds(1));
    }

    ROS_INFO("=");
    ROS_INFO("Recording stopped completely");
    ROS_INFO("Total KITTI frames saved: %lu", frame_count_);
    ROS_INFO("Rosbag saved to: %s", bag_save_dir_.c_str());
    ROS_INFO("=");
}

void KittiRecorderUpdated::syncCallback(const sensor_msgs::PointCloud2ConstPtr& lidar_msg,
                                       const sensor_msgs::CompressedImageConstPtr& mono_img,
                                       const sensor_msgs::CompressedImageConstPtr& left_img,
                                       const sensor_msgs::CompressedImageConstPtr& right_img,
                                       const common_msgs::sensorgpsConstPtr& nav_msg) {
    // 录制未启动则跳过
    if (!is_recording_) {
        return;
    }

    // 分配帧ID
    uint64_t current_frame_id = frame_count_++;
    
    // 封装同步后的数据
    SyncedFrameData data;
    data.frame_id = current_frame_id;
    data.sync_stamp = lidar_msg->header.stamp;
    data.lidar_msg = lidar_msg;
    data.mono_img = mono_img;
    data.left_img = left_img;
    data.right_img = right_img;
    data.nav_msg = nav_msg;

    // 将数据加入存储队列
    {
        std::lock_guard<std::mutex> lock(storage_queue_mutex_);
        storage_queue_.push(data);
        has_new_data_ = true;
    }

    ROS_DEBUG("Synced frame %lu - LiDAR time: %.3f",
             current_frame_id, lidar_msg->header.stamp.toSec());
}

// 以下KITTI格式保存函数保持不变
void KittiRecorderUpdated::saveMonoImage(const sensor_msgs::CompressedImageConstPtr& img, uint64_t frame_id) {
    try {
        cv::Mat mono_image = cv::imdecode(cv::Mat(img->data), cv::IMREAD_COLOR);
        if (mono_image.empty()) {
            ROS_ERROR("Failed to decode mono image (frame %lu) - empty data", frame_id);
            return;
        }

        std::string img_path = output_path_ + "/image_00/" + 
                              boost::str(boost::format("%010lu.png") % frame_id);
        
        if (!cv::imwrite(img_path, mono_image)) {
            ROS_ERROR("Failed to save mono image to: %s (frame %lu)", img_path.c_str(), frame_id);
            return;
        }
    } catch (const cv_bridge::Exception& e) {
        ROS_ERROR("Mono image processing error (frame %lu): %s", frame_id, e.what());
    }
}

void KittiRecorderUpdated::saveStereoImage(const sensor_msgs::CompressedImageConstPtr& left_img, 
                                         const sensor_msgs::CompressedImageConstPtr& right_img, 
                                         uint64_t frame_id) {
    try {
        // 处理左目图像
        cv::Mat left_image = cv::imdecode(cv::Mat(left_img->data), cv::IMREAD_COLOR);
        if (left_image.empty()) {
            ROS_ERROR("Failed to decode left stereo image (frame %lu)", frame_id);
            return;
        }
        std::string left_path = output_path_ + "/image_02/" + 
                               boost::str(boost::format("%010lu.png") % frame_id);
        if (!cv::imwrite(left_path, left_image)) {
            ROS_ERROR("Failed to save left stereo image to: %s", left_path.c_str());
            return;
        }

        // 处理右目图像
        cv::Mat right_image = cv::imdecode(cv::Mat(right_img->data), cv::IMREAD_COLOR);
        if (right_image.empty()) {
            ROS_ERROR("Failed to decode right stereo image (frame %lu)", frame_id);
            return;
        }
        std::string right_path = output_path_ + "/image_03/" + 
                                boost::str(boost::format("%010lu.png") % frame_id);
        if (!cv::imwrite(right_path, right_image)) {
            ROS_ERROR("Failed to save right stereo image to: %s", right_path.c_str());
            return;
        }
    } catch (const cv_bridge::Exception& e) {
        ROS_ERROR("Stereo image processing error (frame %lu): %s", frame_id, e.what());
    }
}

void KittiRecorderUpdated::savePointCloud(const sensor_msgs::PointCloud2ConstPtr& cloud_msg, uint64_t frame_id) {
    try {
        pcl::PointCloud<pcl::PointXYZI> pcl_cloud;
        pcl::fromROSMsg(*cloud_msg, pcl_cloud);

        if (pcl_cloud.empty()) {
            ROS_ERROR("Empty point cloud received (frame %lu)", frame_id);
            return;
        }

        std::string pcd_path = output_path_ + "/velodyne_points/data/" + 
                              boost::str(boost::format("%010lu.bin") % frame_id);
        
        std::ofstream outfile(pcd_path, std::ios::binary);
        if (!outfile.is_open()) {
            ROS_ERROR("Failed to open point cloud file: %s", pcd_path.c_str());
            return;
        }

        for (const auto& point : pcl_cloud.points) {
            float point_data[4] = {point.x, point.y, point.z, point.intensity};
            outfile.write(reinterpret_cast<const char*>(point_data), sizeof(point_data));
        }
        outfile.close();
    } catch (const pcl::PCLException& e) {
        ROS_ERROR("Point cloud conversion error (frame %lu): %s", frame_id, e.what());
    }
}

void KittiRecorderUpdated::saveNavigationData(const common_msgs::sensorgpsConstPtr& nav_msg, uint64_t frame_id) {
    std::string oxts_path = output_path_ + "/oxts/" + 
                           boost::str(boost::format("%010lu.txt") % frame_id);
    
    std::ofstream outfile(oxts_path);
    if (!outfile.is_open()) {
        ROS_ERROR("Failed to open OXTS file: %s", oxts_path.c_str());
        return;
    }

    outfile << std::fixed << std::setprecision(10);
    outfile << nav_msg->lat << " "                  // 纬度
            << nav_msg->lon << " "                  // 经度
            << nav_msg->alt << " "                  // 海拔
            << nav_msg->roll << " "                 // 横滚角
            << nav_msg->pitch << " "                // 俯仰角
            << nav_msg->heading << " "              // 航向角
            << 0.0 << " " << 0.0 << " "             // 横向/纵向速度
            << nav_msg->velocity << " "             // 前进速度
            << 0.0 << " " << 0.0 << " "             // 侧向/垂直速度
            << nav_msg->linear_acceleration_x << " " << nav_msg->linear_acceleration_y << " " << nav_msg->linear_acceleration_z << " "  // 加速度
            << nav_msg->accx << " " << nav_msg->accy << " " << nav_msg->accz << " "  // 加速度（重复）
            << nav_msg->angular_velocity_x << " " << nav_msg->angular_velocity_y << " " << nav_msg->angular_velocity_z << " "  // 角速度
            << nav_msg->rollrate << " " << nav_msg->pitchrate << " " << nav_msg->yawrate << " "  // 角速度（重复）
            << 0.1 << " " << 0.1 << " "             // 位置/速度精度
            << static_cast<int>(nav_msg->status) << " "  // 导航状态
            << static_cast<int>(nav_msg->satenum) << " "  // 卫星数量
            << (nav_msg->isvalid ? 3 : 0) << " "     // 定位模式
            << (nav_msg->isvalid ? 3 : 0) << " "     // 速度模式
            << (nav_msg->isvalid ? 3 : 0);           // 方向模式

    outfile.close();
}

void KittiRecorderUpdated::saveTimestamps(uint64_t frame_id, const ros::Time& sync_stamp) {
    std::string ts_path = output_path_ + "/timestamps.txt";
    std::ofstream outfile(ts_path, std::ios::app);
    if (!outfile.is_open()) {
        ROS_ERROR("Failed to open timestamps file: %s", ts_path.c_str());
        return;
    }

    outfile << std::fixed << std::setprecision(6) << sync_stamp.toSec() << std::endl;
    outfile.close();
}
