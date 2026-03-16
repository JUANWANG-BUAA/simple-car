/**
 * @file main_updated_fixed.cpp
 * @brief 修复版本 - 解决信号安全问题
 * 
 * 修改内容：
 * 1. 使用原子标志替代全局智能指针
 * 2. 信号处理函数只设置标志，不执行复杂操作
 */

#include "kitti_recorder_updated.h"
#include <ros/ros.h>
#include <signal.h>
#include <atomic>
#include <memory>

// ★★★ 修复：使用原子标志替代全局智能指针 ★★★
std::atomic<bool> g_shutdown_requested{false};
std::unique_ptr<KittiRecorderUpdated> g_recorder;

void signalHandler(int sig) {
    // ★★★ 修复：信号处理函数只设置标志 ★★★
    // 不执行任何非异步安全操作
    g_shutdown_requested.store(true);
}

int main(int argc, char** argv) {
    ros::init(argc, argv, "kitti_recorder_updated_node");
    ros::NodeHandle nh;
    ros::NodeHandle private_nh("~");
    
    // 注册信号处理
    signal(SIGINT, signalHandler);
    
    try {
        g_recorder = std::make_unique<KittiRecorderUpdated>(nh, private_nh);
        g_recorder->startRecording();
        
        ROS_INFO("Updated KITTI Recorder (LiDAR Sync) node started");
        
        // ★★★ 修复：在主循环中检查标志 ★★★
        ros::Rate rate(10);  // 10Hz 检查
        while (ros::ok() && !g_shutdown_requested.load()) {
            ros::spinOnce();
            rate.sleep();
        }
        
        // 优雅停止
        ROS_INFO("Shutdown requested, stopping recorder...");
        g_recorder->stopRecording();
        
    } catch (const std::exception& e) {
        ROS_ERROR("Exception in KITTI Recorder: %s", e.what());
        return 1;
    }
    
    // 确保清理
    g_recorder.reset();
    
    return 0;
}
