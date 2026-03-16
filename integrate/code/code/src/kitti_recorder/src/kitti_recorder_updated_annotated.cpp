/**
 * @file kitti_recorder_updated_annotated.cpp
 * @brief KITTI格式数据采集器实现 - 详细中文注释版
 * 
 * 【模块功能】
 * 本模块实现了一个多传感器数据采集系统，核心特点是：
 * 1. 使用ROS message_filters实现多传感器时间戳同步
 * 2. 同时输出KITTI格式（用于AI训练）和rosbag格式（用于ROS回放）
 * 3. 采用生产者-消费者模式，解耦数据采集与磁盘IO
 * 
 * 【时间戳同步原理详解】
 * 
 * 1. 问题背景：
 *    - 不同传感器（LiDAR、相机、GPS）有独立的时钟和触发机制
 *    - 数据到达时间存在差异（网络延迟、处理延迟）
 *    - 需要找到"同一时刻"采集的数据进行关联
 * 
 * 2. ROS ApproximateTime同步策略：
 *    - 维护每个传感器的消息队列（默认队列长度100）
 *    - 当收到新消息时，尝试在所有队列中找到时间戳最接近的一组消息
 *    - 条件：组内最大时间差 < max_time_diff_（默认50ms）
 *    - 匹配成功后，调用syncCallback，传入这组同步的消息
 * 
 * 3. 时间戳基准：
 *    - 以LiDAR时间戳作为同步基准（sync_stamp = lidar_msg->header.stamp）
 *    - 原因：LiDAR通常是数据采集的主传感器，频率较低（10Hz）
 *    - 相机（30Hz）和GPS（最高100Hz）数据会被匹配到最近的LiDAR帧
 */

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

/**
 * @brief 构造函数 - 初始化整个录制系统
 * 
 * 【初始化流程详解】
 */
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
    
    // ==================== 步骤1：读取配置参数 ====================
    /**
     * 从ROS参数服务器读取配置，支持通过launch文件修改
     * 
     * output_path: KITTI数据输出根目录
     * max_time_diff: 传感器同步最大时间差（秒），越小要求越严格
     * bag_topic_list: 需要录制到rosbag的话题列表，逗号分隔
     * bag_file_prefix: rosbag文件名前缀
     * rosbag_exec_path: rosbag可执行文件路径（适配不同ROS版本）
     * bag_split_size: rosbag自动分割大小（MB）
     */
    private_nh_.param<std::string>("output_path", output_path_, "./kitti_data");
    private_nh_.param<double>("max_time_diff", max_time_diff_, 0.05);
    private_nh_.param<std::string>("bag_topic_list", bag_topic_list_, 
                                  "/livox/lidar,/camera_publisher/camera/image/compressed,"
                                  "/left/compressed,/right/compressed,/sensorgps");
    private_nh_.param<std::string>("bag_file_prefix", bag_file_prefix_, "kitti_data_");
    private_nh_.param<std::string>("rosbag_exec_path", rosbag_exec_path_, "/opt/ros/noetic/bin/rosbag");
    private_nh_.param<int>("bag_split_size", bag_split_size_, 1024);

    // ==================== 步骤2：验证rosbag可执行文件 ====================
    /**
     * 检查rosbag命令是否存在，这是录制rosbag的必要条件
     * 如果不存在，抛出异常终止程序（避免运行时才发现问题）
     */
    if (!fs::exists(rosbag_exec_path_)) {
        ROS_ERROR("Critical error: rosbag executable not found at path: %s", rosbag_exec_path_.c_str());
        ROS_ERROR("Solution 1: Check if ROS is properly installed (run 'source /opt/ros/noetic/setup.bash')");
        ROS_ERROR("Solution 2: Specify correct path via 'rosbag_exec_path' parameter in launch file");
        throw std::runtime_error("rosbag executable missing - check installation or path");
    }

    // ==================== 步骤3：创建目录结构 ====================
    /**
     * 创建KITTI标准目录结构 + rosbag子目录
     * 目录名包含时间戳，避免覆盖历史数据
     */
    createDirectoryStructure();
    
    // ==================== 步骤4：初始化传感器订阅器 ====================
    /**
     * message_filters::Subscriber与普通ros::Subscriber的区别：
     * - 普通Subscriber：直接回调处理函数
     * - message_filters::Subscriber：将数据送入同步器，不直接回调
     * 
     * 队列大小10：每个订阅器最多缓存10条未处理消息
     */
    lidar_sub_.subscribe(nh_, "/livox/lidar", 10);                          // LiDAR点云
    mono_image_sub_.subscribe(nh_, "/camera_publisher/camera/image/compressed", 10);  // 单目相机
    left_image_sub_.subscribe(nh_, "/left/compressed", 10);                 // 立体左目
    right_image_sub_.subscribe(nh_, "/right/compressed", 10);               // 立体右目
    navigation_sub_.subscribe(nh_, "/sensorgps", 10);                       // GPS/IMU

    // ==================== 步骤5：初始化近似时间同步器（核心） ====================
    /**
     * 【同步器工作原理】
     * 
     * 1. 创建Synchronizer对象，绑定同步策略和订阅器
     * 2. SyncPolicy(100)：同步队列大小100，最多缓存100组候选匹配
     * 3. setMaxIntervalDuration：设置最大时间间隔阈值
     *    - 如果一组消息中最早和最晚的时间差超过此值，不匹配
     *    - 这是实现"近似同步"的关键参数
     * 4. registerCallback：注册同步回调函数
     *    - 当找到满足条件的消息组时，调用syncCallback
     * 
     * 【示例】
     * 假设max_time_diff_=0.05（50ms）
     * LiDAR(t=1.00s), Camera(t=1.02s), GPS(t=1.01s) → 时间差0.02s < 0.05s → 匹配成功
     * LiDAR(t=1.00s), Camera(t=1.10s), GPS(t=1.01s) → 时间差0.10s > 0.05s → 匹配失败
     */
    sync_.reset(new message_filters::Synchronizer<SyncPolicy>(
        SyncPolicy(100),  // 同步队列大小
        lidar_sub_,       // 第1个订阅器
        mono_image_sub_,  // 第2个订阅器
        left_image_sub_,  // 第3个订阅器
        right_image_sub_, // 第4个订阅器
        navigation_sub_   // 第5个订阅器
    ));
    sync_->setMaxIntervalDuration(ros::Duration(max_time_diff_));
    sync_->registerCallback(boost::bind(&KittiRecorderUpdated::syncCallback, this,
                                       _1, _2, _3, _4, _5));

    // ==================== 步骤6：启动存储线程 ====================
    /**
     * 存储线程独立运行，负责将队列中的数据写入磁盘
     * 这样syncCallback可以快速返回，不阻塞传感器数据接收
     */
    startStorageThread();
}

/**
 * @brief 析构函数 - 清理资源
 */
KittiRecorderUpdated::~KittiRecorderUpdated() {
    // 停止所有录制流程
    stopRecording();
    
    // 唤醒并等待存储线程退出
    is_storage_running_ = false;
    has_new_data_ = true;  // 唤醒可能正在等待的存储线程
    if (storage_thread_.joinable()) {
        storage_thread_.join();
    }

    // 确保rosbag子进程停止
    if (is_bag_running_ && bag_child_process_.running()) {
        stopBagRecording();
    }

    ROS_INFO("KittiRecorder destroyed. Total KITTI frames processed: %lu", frame_count_);
}

/**
 * @brief 创建输出目录结构
 * 
 * 【目录结构说明】
 * 生成的目录名格式：YYYY-MM-DD_HH-MM（年-月-日_时-分）
 * 
 * output_path_/
 *   ├── image_00/              # 单目相机图像（PNG格式）
 *   ├── image_02/              # 立体相机左目图像（PNG格式）
 *   ├── image_03/              # 立体相机右目图像（PNG格式）
 *   ├── velodyne_points/data/  # LiDAR点云（二进制.bin格式）
 *   ├── oxts/                  # GPS/IMU导航数据（文本.txt格式）
 *   ├── timestamps.txt         # 时间戳文件
 *   └── rosbag/                # rosbag文件存储目录
 */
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

/**
 * @brief 启动rosbag录制子进程
 * 
 * 【实现原理】
 * 使用boost::process库启动rosbag record命令作为独立子进程
 * 这样rosbag录制与主程序并行运行，互不影响
 * 
 * 【rosbag命令示例】
 * rosbag record -O /path/to/kitti_data_2024-01-01_12-00-00 
 *               --split --size=1024
 *               /livox/lidar /camera_publisher/camera/image/compressed ...
 * 
 * 【分割功能】
 * --split：启用自动分割
 * --size=1024：当文件达到1024MB时自动创建新文件
 * 文件名会自动添加序号：kitti_data_2024-01-01_12-00-00_000.bag
 */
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

        // 2. 解析话题列表（逗号分隔）
        std::vector<std::string> target_topics;
        std::stringstream topic_ss(bag_topic_list_);
        std::string single_topic;
        while (std::getline(topic_ss, single_topic, ',')) {
            boost::algorithm::trim(single_topic);  // 去除空白字符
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

        // 4. 构造rosbag record指令参数
        std::vector<std::string> cmd_args;
        cmd_args.push_back("record");
        cmd_args.push_back("-O");              // 指定输出前缀
        cmd_args.push_back(bag_full_prefix);   // 带时间戳的前缀
        cmd_args.push_back("--split");         // 启用分割功能
        cmd_args.push_back("--size=" + std::to_string(bag_split_size_));  // 分割大小（MB）
        cmd_args.insert(cmd_args.end(), target_topics.begin(), target_topics.end());

        // 5. 打印完整执行指令（便于调试）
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
            ROS_ERROR("Suggestion: Run 'sudo chmod +x %s' to grant execution permission", 
                     rosbag_exec_path_.c_str());
        } else if (e.code() == std::errc::no_such_file_or_directory) {
            ROS_ERROR("Suggestion: Verify rosbag path - current path: %s", rosbag_exec_path_.c_str());
        }
    } catch (const std::exception& e) {
        ROS_ERROR("Unexpected error starting rosbag: %s", e.what());
    }
}

/**
 * @brief 停止rosbag录制子进程
 * 
 * 【实现方式】
 * 发送SIGINT信号（相当于Ctrl+C）优雅地停止rosbag
 * rosbag收到SIGINT后会正常关闭当前bag文件，确保数据完整性
 * 如果5秒内未退出，则强制终止
 */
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

/**
 * @brief 启动存储线程
 * 
 * 【生产者-消费者模式】
 * 生产者：syncCallback（将同步数据加入队列）
 * 消费者：storageThreadLoop（从队列取出数据写入磁盘）
 * 队列：storage_queue_（线程安全队列）
 * 同步机制：has_new_data_标志 + storage_queue_mutex_互斥锁
 */
void KittiRecorderUpdated::startStorageThread() {
    if (is_storage_running_) {
        ROS_WARN("Storage thread is already running - no need to restart");
        return;
    }

    is_storage_running_ = true;
    storage_thread_ = std::thread(&KittiRecorderUpdated::storageThreadLoop, this);
    ROS_INFO("Storage thread initialized (handles KITTI format saving)");
}

/**
 * @brief 存储线程主循环 - 消费者线程
 * 
 * 【工作流程】
 * 1. 等待新数据标志（has_new_data_）
 * 2. 从队列取出所有待处理数据
 * 3. 对每个SyncedFrameData：
 *    - 保存点云 → velodyne_points/data/
 *    - 保存单目图像 → image_00/
 *    - 保存立体图像 → image_02/和image_03/
 *    - 保存导航数据 → oxts/
 *    - 保存时间戳 → timestamps.txt
 * 4. 每10帧打印进度
 */
void KittiRecorderUpdated::storageThreadLoop() {
    while (is_storage_running_) {
        // 等待新数据（轮询方式，每10ms检查一次）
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
                has_new_data_ = false;  // 队列为空，清除标志
                break;
            }

            // 取出同步后的数据（使用移动语义避免拷贝）
            SyncedFrameData data = storage_queue_.front();
            storage_queue_.pop();
            lock.unlock();  // 尽快释放锁，允许其他线程入队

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

/**
 * @brief 开始录制
 * 
 * 【启动双流程】
 * 1. KITTI格式存储：通过存储线程异步写入
 * 2. rosbag录制：通过子进程并行录制
 */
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

/**
 * @brief 停止录制
 * 
 * 【优雅停止流程】
 * 1. 停止新数据进入队列（清除is_recording_标志）
 * 2. 停止rosbag子进程
 * 3. 等待存储队列处理完成（确保所有数据落盘）
 */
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

/**
 * @brief 同步回调函数 - 核心处理逻辑
 * 
 * 【触发条件】
 * 当message_filters::Synchronizer找到一组时间戳匹配的消息时触发
 * 
 * 【参数说明】
 * 所有参数都是共享指针（ConstPtr），避免数据拷贝，提高效率
 * 
 * 【处理流程】
 * 1. 检查录制标志位（是否正在录制）
 * 2. 分配递增的帧ID
 * 3. 封装数据到SyncedFrameData结构
 * 4. 以LiDAR时间戳作为同步基准时间戳
 * 5. 加入存储队列（线程安全）
 * 6. 通知存储线程有新数据
 * 
 * 【时间戳对齐说明】
 * 虽然各传感器数据的时间戳可能略有差异（在max_time_diff_范围内），
 * 但在KITTI输出中，我们使用LiDAR时间戳作为这一帧的统一时间戳
 */
void KittiRecorderUpdated::syncCallback(const sensor_msgs::PointCloud2ConstPtr& lidar_msg,
                                       const sensor_msgs::CompressedImageConstPtr& mono_img,
                                       const sensor_msgs::CompressedImageConstPtr& left_img,
                                       const sensor_msgs::CompressedImageConstPtr& right_img,
                                       const common_msgs::sensorgpsConstPtr& nav_msg) {
    // 录制未启动则跳过
    if (!is_recording_) {
        return;
    }

    // 分配帧ID（原子递增，线程安全）
    uint64_t current_frame_id = frame_count_++;
    
    // 封装同步后的数据
    SyncedFrameData data;
    data.frame_id = current_frame_id;
    data.sync_stamp = lidar_msg->header.stamp;  // 以LiDAR时间戳为基准
    data.lidar_msg = lidar_msg;
    data.mono_img = mono_img;
    data.left_img = left_img;
    data.right_img = right_img;
    data.nav_msg = nav_msg;

    // 将数据加入存储队列（使用互斥锁保证线程安全）
    {
        std::lock_guard<std::mutex> lock(storage_queue_mutex_);
        storage_queue_.push(data);
        has_new_data_ = true;  // 设置新数据标志，唤醒存储线程
    }

    ROS_DEBUG("Synced frame %lu - LiDAR time: %.3f",
             current_frame_id, lidar_msg->header.stamp.toSec());
}

// ==================== KITTI格式保存函数实现 ====================

/**
 * @brief 保存单目图像
 * 
 * 【处理流程】
 * 1. 解压缩JPEG图像数据
 * 2. 保存为PNG格式（无损压缩，适合深度学习训练）
 * 
 * 【文件名格式】
 * %010lu.png - 10位数字，前补零，与KITTI数据集格式一致
 * 示例：0000000000.png, 0000000001.png, ...
 */
void KittiRecorderUpdated::saveMonoImage(const sensor_msgs::CompressedImageConstPtr& img, uint64_t frame_id) {
    try {
        // 解压缩JPEG图像
        cv::Mat mono_image = cv::imdecode(cv::Mat(img->data), cv::IMREAD_COLOR);
        if (mono_image.empty()) {
            ROS_ERROR("Failed to decode mono image (frame %lu) - empty data", frame_id);
            return;
        }

        // 构造文件路径
        std::string img_path = output_path_ + "/image_00/" + 
                              boost::str(boost::format("%010lu.png") % frame_id);
        
        // 保存图像
        if (!cv::imwrite(img_path, mono_image)) {
            ROS_ERROR("Failed to save mono image to: %s (frame %lu)", img_path.c_str(), frame_id);
            return;
        }
    } catch (const cv_bridge::Exception& e) {
        ROS_ERROR("Mono image processing error (frame %lu): %s", frame_id, e.what());
    }
}

/**
 * @brief 保存立体图像（左右目）
 * 
 * 【处理流程】
 * 1. 分别解压缩左右目JPEG图像
 * 2. 分别保存为PNG格式
 * 
 * 【目录对应关系】
 * image_02/ - 左目相机（KITTI标准命名）
 * image_03/ - 右目相机（KITTI标准命名）
 */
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

/**
 * @brief 保存点云为KITTI二进制格式
 * 
 * 【文件格式说明】
 * KITTI点云格式：每个点16字节（4个float32）
 * - x: 点的X坐标（米）
 * - y: 点的Y坐标（米）
 * - z: 点的Z坐标（米）
 * - intensity: 反射强度
 * 
 * 【文件结构】
 * 无文件头，直接存储点的二进制数据
 * 文件大小 = 点数 × 16字节
 */
void KittiRecorderUpdated::savePointCloud(const sensor_msgs::PointCloud2ConstPtr& cloud_msg, uint64_t frame_id) {
    try {
        // 将ROS PointCloud2消息转换为PCL点云
        pcl::PointCloud<pcl::PointXYZI> pcl_cloud;
        pcl::fromROSMsg(*cloud_msg, pcl_cloud);

        if (pcl_cloud.empty()) {
            ROS_ERROR("Empty point cloud received (frame %lu)", frame_id);
            return;
        }

        // 构造文件路径
        std::string pcd_path = output_path_ + "/velodyne_points/data/" +
                              boost::str(boost::format("%010lu.bin") % frame_id);
        
        // 以二进制模式打开文件
        std::ofstream outfile(pcd_path, std::ios::binary);
        if (!outfile.is_open()) {
            ROS_ERROR("Failed to open point cloud file: %s", pcd_path.c_str());
            return;
        }

        // 写入点云数据（每个点4个float）
        for (const auto& point : pcl_cloud.points) {
            float point_data[4] = {point.x, point.y, point.z, point.intensity};
            outfile.write(reinterpret_cast<const char*>(point_data), sizeof(point_data));
        }
        outfile.close();
    } catch (const pcl::PCLException& e) {
        ROS_ERROR("Point cloud conversion error (frame %lu): %s", frame_id, e.what());
    }
}

/**
 * @brief 保存导航数据为KITTI OXTS格式
 * 
 * 【OXTS格式说明】
 * OXTS（Oxford Technical Solutions）是KITTI数据集使用的导航数据格式
 * 每行包含30个字段，空格分隔：
 * 
 * 字段说明：
 * 1-3:  lat, lon, alt          - 纬度、经度、海拔
 * 4-6:  roll, pitch, heading   - 横滚、俯仰、航向角
 * 7-9:  vf, vl, vu             - 前、左、上速度
 * 10:   vel                    - 前进速度
 * 11-13: af, al, au            - 前、左、上加速度
 * 14-17: wx, wy, wz, wf        - 角速度
 * 18-20: pos_accuracy, vel_accuracy, ...
 * ...:  导航状态、卫星数量等
 * 
 * 【注意】
 * 部分字段（如位置精度）在本系统中不可用，填充为0或默认值
 */
void KittiRecorderUpdated::saveNavigationData(const common_msgs::sensorgpsConstPtr& nav_msg, uint64_t frame_id) {
    std::string oxts_path = output_path_ + "/oxts/" +
                           boost::str(boost::format("%010lu.txt") % frame_id);
    
    std::ofstream outfile(oxts_path);
    if (!outfile.is_open()) {
        ROS_ERROR("Failed to open OXTS file: %s", oxts_path.c_str());
        return;
    }

    outfile << std::fixed << std::setprecision(10);
    outfile << nav_msg->lat << " "                  // 1. 纬度
            << nav_msg->lon << " "                  // 2. 经度
            << nav_msg->alt << " "                  // 3. 海拔
            << nav_msg->roll << " "                 // 4. 横滚角
            << nav_msg->pitch << " "                // 5. 俯仰角
            << nav_msg->heading << " "              // 6. 航向角
            << 0.0 << " " << 0.0 << " "             // 7-8. 横向/纵向速度（不可用）
            << nav_msg->velocity << " "             // 9. 前进速度
            << 0.0 << " " << 0.0 << " "             // 10-11. 侧向/垂直速度（不可用）
            << nav_msg->linear_acceleration_x << " " << nav_msg->linear_acceleration_y << " " 
            << nav_msg->linear_acceleration_z << " "  // 12-14. 线性加速度
            << nav_msg->accx << " " << nav_msg->accy << " " << nav_msg->accz << " "  // 15-17. 加速度（重复）
            << nav_msg->angular_velocity_x << " " << nav_msg->angular_velocity_y << " " 
            << nav_msg->angular_velocity_z << " "  // 18-20. 角速度
            << nav_msg->rollrate << " " << nav_msg->pitchrate << " " << nav_msg->yawrate << " "  // 21-23. 角速度（重复）
            << 0.1 << " " << 0.1 << " "             // 24-25. 位置/速度精度（估计值）
            << static_cast<int>(nav_msg->status) << " "  // 26. 导航状态
            << static_cast<int>(nav_msg->satenum) << " "  // 27. 卫星数量
            << (nav_msg->isvalid ? 3 : 0) << " "     // 28. 定位模式
            << (nav_msg->isvalid ? 3 : 0) << " "     // 29. 速度模式
            << (nav_msg->isvalid ? 3 : 0);           // 30. 方向模式

    outfile.close();
}

/**
 * @brief 保存时间戳文件
 * 
 * 【文件格式】
 * 每行一个时间戳（秒，浮点数，6位小数）
 * 行号对应帧ID（从0开始）
 * 
 * 【用途】
 * 用于后续数据处理时精确知道每帧数据的采集时间
 * 可用于与其他传感器数据或真值数据进行时间对齐
 */
void KittiRecorderUpdated::saveTimestamps(uint64_t frame_id, const ros::Time& sync_stamp) {
    std::string ts_path = output_path_ + "/timestamps.txt";
    std::ofstream outfile(ts_path, std::ios::app);  // 追加模式
    if (!outfile.is_open()) {
        ROS_ERROR("Failed to open timestamps file: %s", ts_path.c_str());
        return;
    }

    outfile << std::fixed << std::setprecision(6) << sync_stamp.toSec() << std::endl;
    outfile.close();
}
