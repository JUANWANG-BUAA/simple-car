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
    void run();

 void fixGreenImage(cv::Mat& frame) {
        int type = frame.type();
        int channels = frame.channels();
        size_t data_size = frame.total() * frame.elemSize();
        size_t expected_size = width_ * height_ * 2; // UYVY/YUYV是每个像素2字节
        
        ROS_DEBUG("Frame type: %d, channels: %d, data size: %zu, expected: %zu", 
                 type, channels, data_size, expected_size);
        
        // 根据像素格式选择处理方法
        if (pixel_format_ == "uyvy") {
            processUYVY(frame);
        } else if (pixel_format_ == "yuyv") {
            processYUYV(frame);
        } else if (pixel_format_ == "yvyu") {
            processYVYU(frame);
        } else if (pixel_format_ == "vyuy") {
            processVYUY(frame);
        } else {
            ROS_WARN("Unsupported pixel format: %s", pixel_format_.c_str());
            // 尝试自动检测
            if (data_size == expected_size) {
                processUYVY(frame);
            } else {
                ROS_ERROR("Cannot determine pixel format. Data size mismatch.");
            }
        }
        
        // 应用后处理增强
       // applyPostProcessing(frame);
    }
    
    void processUYVY(cv::Mat& frame) {
        cv::Mat uyvy;
        
        if (frame.channels() == 3 && frame.total() * frame.elemSize() == width_ * height_ * 2) {
            // OpenCV错误解释为3通道，但实际数据量是2通道
            uyvy = cv::Mat(height_, width_, CV_8UC2, frame.data);
        } else if (frame.channels() == 2) {
            uyvy = frame;
        } else {
            ROS_ERROR("Invalid frame format for UYVY processing");
            return;
        }
        
        // 转换为BGR
        cv::cvtColor(uyvy, frame, cv::COLOR_YUV2BGR_UYVY);
    }
    
    void processYUYV(cv::Mat& frame) {
        cv::Mat yuyv;
        
        if (frame.channels() == 3 && frame.total() * frame.elemSize() == width_ * height_ * 2) {
            // OpenCV错误解释为3通道，但实际数据量是2通道
            yuyv = cv::Mat(height_, width_, CV_8UC2, frame.data);
        } else if (frame.channels() == 2) {
            yuyv = frame;
        } else {
            ROS_ERROR("Invalid frame format for YUYV processing");
            return;
        }
        
        // 转换为BGR
        cv::cvtColor(yuyv, frame, cv::COLOR_YUV2BGR_YUYV);
    }
    
    void processYVYU(cv::Mat& frame) {
        // YVYU格式: Y0 V Y1 U
        cv::Mat yvyu;
        
        if (frame.channels() == 3 && frame.total() * frame.elemSize() == width_ * height_ * 2) {
            yvyu = cv::Mat(height_, width_, CV_8UC2, frame.data);
        } else if (frame.channels() == 2) {
            yvyu = frame;
        } else {
            ROS_ERROR("Invalid frame format for YVYU processing");
            return;
        }
        
        // 转换为YUYV (交换U和V)
        cv::Mat yuyv(yvyu.size(), CV_8UC2);
        
        for (int i = 0; i < yvyu.rows; i++) {
            const uint8_t* src = yvyu.ptr<uint8_t>(i);
            uint8_t* dst = yuyv.ptr<uint8_t>(i);
            
            for (int j = 0; j < yvyu.cols * 2; j += 4) {
                // YVYU: [Y0, V, Y1, U] -> YUYV: [Y0, U, Y1, V]
                dst[j]   = src[j];     // Y0
                dst[j+1] = src[j+3];   // U
                dst[j+2] = src[j+2];   // Y1
                dst[j+3] = src[j+1];   // V
            }
        }
        
        // 转换为BGR
        cv::cvtColor(yuyv, frame, cv::COLOR_YUV2BGR_YUYV);
    }
    
    void processVYUY(cv::Mat& frame) {
        // VYUY格式: V Y0 U Y1
        cv::Mat vyuy;
        
        if (frame.channels() == 3 && frame.total() * frame.elemSize() == width_ * height_ * 2) {
            vyuy = cv::Mat(height_, width_, CV_8UC2, frame.data);
        } else if (frame.channels() == 2) {
            vyuy = frame;
        } else {
            ROS_ERROR("Invalid frame format for VYUY processing");
            return;
        }
        
        // 转换为UYVY (重新排列)
        cv::Mat uyvy(vyuy.size(), CV_8UC2);
        
        for (int i = 0; i < vyuy.rows; i++) {
            const uint8_t* src = vyuy.ptr<uint8_t>(i);
            uint8_t* dst = uyvy.ptr<uint8_t>(i);
            
            for (int j = 0; j < vyuy.cols * 2; j += 4) {
                // VYUY: [V, Y0, U, Y1] -> UYVY: [U, Y0, V, Y1]
                dst[j]   = src[j+2];   // U
                dst[j+1] = src[j+1];   // Y0
                dst[j+2] = src[j];     // V
                dst[j+3] = src[j+3];   // Y1
            }
        }
        
        // 转换为BGR
        cv::cvtColor(uyvy, frame, cv::COLOR_YUV2BGR_UYVY);
    }


private:
    void publishImage();
    bool initializeCamera();
    std::string getBackendString() const;
    
    ros::NodeHandle nh_;
    image_transport::ImageTransport it_;
    image_transport::Publisher pub_;
    ros::Publisher compressed_pub_;
    cv::VideoCapture cap_;
    
    // Parameters
    int camera_index_;
    std::string video_source_;
    double publish_rate_;
    CaptureBackend backend_;
    int api_preference_;
    std::string encoding_,pixel_format_;
    int jpeg_quality_;
    int raw_image;
    int width_, height_;
    double fps_;
    int is_show;
    long cameracnt = 0;
};

#endif // CAMERA_PUBLISHER_H