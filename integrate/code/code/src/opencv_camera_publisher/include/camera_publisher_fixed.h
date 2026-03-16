/**
 * @file camera_publisher_fixed.h
 * @brief 修复版本 - 分离实现，统一命名风格
 * 
 * 修改内容：
 * 1. 将函数实现移到 .cpp 文件
 * 2. 统一成员变量命名风格
 * 3. 添加缺失的初始化
 */

#ifndef CAMERA_PUBLISHER_H
#define CAMERA_PUBLISHER_H

#include <ros/ros.h>
#include <image_transport/image_transport.h>
#include <cv_bridge/cv_bridge.h>
#include <sensor_msgs/image_encodings.h>
#include <sensor_msgs/CompressedImage.h>
#include <opencv2/opencv.hpp>

class CameraPublisher {
public:
    enum CaptureBackend {
        AUTO = 0,
        OPENCV = 1,
        FFMPEG = 2,
        GSTREAMER = 3
    };

    CameraPublisher(ros::NodeHandle& nh, const std::string& topic_name);
    ~CameraPublisher();
    
    void run();
    
    // 图像处理函数声明（实现移到 .cpp）
    void fixGreenImage(cv::Mat& frame);
    void processUYVY(cv::Mat& frame);
    void processYUYV(cv::Mat& frame);
    void processYVYU(cv::Mat& frame);
    void processVYUY(cv::Mat& frame);

private:
    void publishImage();
    bool initializeCamera();
    std::string getBackendString() const;
    
    ros::NodeHandle nh_;
    image_transport::ImageTransport it_;
    image_transport::Publisher pub_;
    ros::Publisher compressed_pub_;
    cv::VideoCapture cap_;
    
    // 参数 - 统一使用 snake_case_ 后缀风格
    int camera_index_{0};
    std::string video_source_;
    double publish_rate_{30.0};
    CaptureBackend backend_{AUTO};
    int api_preference_{cv::CAP_ANY};
    std::string encoding_{"bgr8"};
    std::string pixel_format_{"uyvy"};
    int jpeg_quality_{95};
    int raw_image_{0};
    int width_{1920};
    int height_{1080};
    double fps_{30.0};
    int is_show_{0};
    long camera_count_{0};  // ★★★ 修复：重命名 cameracnt -> camera_count_
};

#endif // CAMERA_PUBLISHER_H
