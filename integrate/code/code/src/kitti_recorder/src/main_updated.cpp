#include "kitti_recorder_updated.h"
#include <ros/ros.h>
#include <signal.h>

std::unique_ptr<KittiRecorderUpdated> recorder;

void signalHandler(int sig) {
    if (recorder) {
        recorder->stopRecording();
    }
    ros::shutdown();
}

int main(int argc, char** argv) {
    ros::init(argc, argv, "kitti_recorder_updated_node");
    ros::NodeHandle nh;
    ros::NodeHandle private_nh("~");
    
    signal(SIGINT, signalHandler);
    
    try {
        recorder = std::make_unique<KittiRecorderUpdated>(nh, private_nh);
        recorder->startRecording();
        
        ROS_INFO("Updated KITTI Recorder (LiDAR Sync) node started");
        ros::spin();
        
    } catch (const std::exception& e) {
        ROS_ERROR("Exception in KITTI Recorder: %s", e.what());
        return 1;
    }
    
    return 0;
}