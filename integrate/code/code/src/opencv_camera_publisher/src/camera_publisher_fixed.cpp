/**
 * @file camera_publisher_fixed.cpp
 * @brief 修复版本 - 从头文件移过来的实现
 * 
 * 修改内容：
 * 1. 将 camera_publisher.h 中的实现移到这里
 * 2. 统一使用修复后的成员变量名
 */

#include "camera_publisher_fixed.h"
#include <sensor_msgs/CompressedImage.h>
#include <opencv2/imgcodecs.hpp>

CameraPublisher::CameraPublisher(ros::NodeHandle& nh, const std::string& topic_name) 
    : nh_(nh), it_(nh), camera_index_(0), publish_rate_(30.0), 
      backend_(AUTO), raw_image_(0), api_preference_(cv::CAP_ANY), encoding_("bgr8"),
      jpeg_quality_(95), is_show_(0), camera_count_(0) {
    
    // Get parameters from ROS parameter server
    nh_.param("camera_index", camera_index_, 0);
    nh_.param("video_source", video_source_, std::string());
    nh_.param("publish_rate", publish_rate_, 30.0);
    nh_.param("jpeg_quality", jpeg_quality_, 95);
    nh_.param("raw_image", raw_image_, 0);
    nh_.param("is_show", is_show_, 0);

    nh_.param<std::string>("pixel_format", pixel_format_, "uyvy");
    
    int backend_int;
    nh_.param("backend", backend_int, 0);
    backend_ = static_cast<CaptureBackend>(backend_int);
    
    // Set API preference based on backend
    switch(backend_) {
        case FFMPEG:
            api_preference_ = cv::CAP_FFMPEG;
            break;
        case GSTREAMER:
            api_preference_ = cv::CAP_GSTREAMER;
            break;
        case OPENCV:
            api_preference_ = cv::CAP_V4L2;
            break;
        case AUTO:
        default:
            api_preference_ = cv::CAP_ANY;
    }
    
    // Initialize publisher for compressed images
    if(raw_image_ == 0)
        compressed_pub_ = nh_.advertise<sensor_msgs::CompressedImage>(topic_name + "/compressed", 1);
    else 
        pub_ = it_.advertise(topic_name, 1);

    if (!initializeCamera()) {
        ROS_ERROR("Failed to initialize camera");
        ros::shutdown();
    }
}

CameraPublisher::~CameraPublisher() {
    if (cap_.isOpened()) {
        cap_.release();
    }
}

bool CameraPublisher::initializeCamera() {
    if (!video_source_.empty()) {
        cap_.open(video_source_, api_preference_);
        ROS_INFO("Opening video source: %s with backend: %s", 
                 video_source_.c_str(), getBackendString().c_str());
    } else {
        cap_.open(camera_index_, api_preference_);
        ROS_INFO("Opening camera device %d with backend: %s", 
                 camera_index_, getBackendString().c_str());
    }
    
    if (!cap_.set(cv::CAP_PROP_FOURCC, cv::VideoWriter::fourcc('U','Y','V','Y'))) {
        ROS_WARN("Failed to set UYVY format, using default");
    }
    
    width_ = 1920;
    height_ = 1080;
    fps_ = 30;
    cap_.set(cv::CAP_PROP_CONVERT_RGB, 0);
        
    if (!cap_.isOpened()) {
        ROS_ERROR("Failed to open video source with backend %s", getBackendString().c_str());
        return false;
    }
        
    double actual_width = cap_.get(cv::CAP_PROP_FRAME_WIDTH);
    double actual_height = cap_.get(cv::CAP_PROP_FRAME_HEIGHT);
    double actual_fps = cap_.get(cv::CAP_PROP_FPS);
    int fourcc = cap_.get(cv::CAP_PROP_FOURCC);
    
    ROS_INFO("Actual: %.0fx%.0f @ %.2f fps", actual_width, actual_height, actual_fps);
    
    char fourcc_str[5];
    fourcc_str[0] = fourcc & 0xFF;
    fourcc_str[1] = (fourcc >> 8) & 0xFF;
    fourcc_str[2] = (fourcc >> 16) & 0xFF;
    fourcc_str[3] = (fourcc >> 24) & 0xFF;
    fourcc_str[4] = '\0';
    
    ROS_INFO("Pixel format: %s", fourcc_str);
    return true;
}

std::string CameraPublisher::getBackendString() const {
    switch(backend_) {
        case FFMPEG: return "FFmpeg";
        case GSTREAMER: return "GStreamer";
        case OPENCV: return "OpenCV";
        case AUTO: return "Auto";
        default: return "Unknown";
    }
}

void CameraPublisher::run() {
    ros::Rate rate(publish_rate_);
    while (ros::ok()) {
        publishImage();
        ros::spinOnce();
        rate.sleep();
    }
}

void CameraPublisher::publishImage() {
    cv::Mat frame;
    cap_ >> frame;
    
    if (frame.empty()) {
        ROS_WARN("Empty frame received from camera");
        return;
    }
    
    std::cout << " get cameracnt : " << camera_count_++ << std::endl;
    
    fixGreenImage(frame);

    if(is_show_) {
        cv::imshow("Camera Preview", frame);
        int key = cv::waitKey(1);
        if (key == 's' || key == 'S') {          
            std::string filename = "/home/lgh/" + std::to_string(camera_count_) + ".jpg";       
            cv::imwrite(filename, frame);
        }
    }

    if(raw_image_ == 0) {
        sensor_msgs::CompressedImagePtr msg(new sensor_msgs::CompressedImage);
        msg->header.stamp = ros::Time::now();
        msg->format = "jpeg";
        
        std::vector<int> params;
        params.push_back(cv::IMWRITE_JPEG_QUALITY);
        params.push_back(jpeg_quality_);
        
        if (!cv::imencode(".jpg", frame, msg->data, params)) {
            ROS_ERROR("Failed to compress image");
            return;
        }
        
        compressed_pub_.publish(msg);
    } else {
        sensor_msgs::ImagePtr msg = cv_bridge::CvImage(std_msgs::Header(), "bgr8", frame).toImageMsg();
        pub_.publish(msg);
    }
}

// ==================== 图像处理函数实现 ====================

void CameraPublisher::fixGreenImage(cv::Mat& frame) {
    int type = frame.type();
    int channels = frame.channels();
    size_t data_size = frame.total() * frame.elemSize();
    size_t expected_size = width_ * height_ * 2;
    
    ROS_DEBUG("Frame type: %d, channels: %d, data size: %zu, expected: %zu", 
             type, channels, data_size, expected_size);
    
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
        if (data_size == expected_size) {
            processUYVY(frame);
        } else {
            ROS_ERROR("Cannot determine pixel format. Data size mismatch.");
        }
    }
}

void CameraPublisher::processUYVY(cv::Mat& frame) {
    cv::Mat uyvy;
    
    if (frame.channels() == 3 && frame.total() * frame.elemSize() == width_ * height_ * 2) {
        uyvy = cv::Mat(height_, width_, CV_8UC2, frame.data);
    } else if (frame.channels() == 2) {
        uyvy = frame;
    } else {
        ROS_ERROR("Invalid frame format for UYVY processing");
        return;
    }
    
    cv::cvtColor(uyvy, frame, cv::COLOR_YUV2BGR_UYVY);
}

void CameraPublisher::processYUYV(cv::Mat& frame) {
    cv::Mat yuyv;
    
    if (frame.channels() == 3 && frame.total() * frame.elemSize() == width_ * height_ * 2) {
        yuyv = cv::Mat(height_, width_, CV_8UC2, frame.data);
    } else if (frame.channels() == 2) {
        yuyv = frame;
    } else {
        ROS_ERROR("Invalid frame format for YUYV processing");
        return;
    }
    
    cv::cvtColor(yuyv, frame, cv::COLOR_YUV2BGR_YUYV);
}

void CameraPublisher::processYVYU(cv::Mat& frame) {
    cv::Mat yvyu;
    
    if (frame.channels() == 3 && frame.total() * frame.elemSize() == width_ * height_ * 2) {
        yvyu = cv::Mat(height_, width_, CV_8UC2, frame.data);
    } else if (frame.channels() == 2) {
        yvyu = frame;
    } else {
        ROS_ERROR("Invalid frame format for YVYU processing");
        return;
    }
    
    cv::Mat yuyv(yvyu.size(), CV_8UC2);
    
    for (int i = 0; i < yvyu.rows; i++) {
        const uint8_t* src = yvyu.ptr<uint8_t>(i);
        uint8_t* dst = yuyv.ptr<uint8_t>(i);
        
        for (int j = 0; j < yvyu.cols * 2; j += 4) {
            dst[j]   = src[j];
            dst[j+1] = src[j+3];
            dst[j+2] = src[j+2];
            dst[j+3] = src[j+1];
        }
    }
    
    cv::cvtColor(yuyv, frame, cv::COLOR_YUV2BGR_YUYV);
}

void CameraPublisher::processVYUY(cv::Mat& frame) {
    cv::Mat vyuy;
    
    if (frame.channels() == 3 && frame.total() * frame.elemSize() == width_ * height_ * 2) {
        vyuy = cv::Mat(height_, width_, CV_8UC2, frame.data);
    } else if (frame.channels() == 2) {
        vyuy = frame;
    } else {
        ROS_ERROR("Invalid frame format for VYUY processing");
        return;
    }
    
    cv::Mat uyvy(vyuy.size(), CV_8UC2);
    
    for (int i = 0; i < vyuy.rows; i++) {
        const uint8_t* src = vyuy.ptr<uint8_t>(i);
        uint8_t* dst = uyvy.ptr<uint8_t>(i);
        
        for (int j = 0; j < vyuy.cols * 2; j += 4) {
            dst[j]   = src[j+2];
            dst[j+1] = src[j+1];
            dst[j+2] = src[j];
            dst[j+3] = src[j+3];
        }
    }
    
    cv::cvtColor(uyvy, frame, cv::COLOR_YUV2BGR_UYVY);
}

int main(int argc, char** argv) {
    ros::init(argc, argv, "camera_publisher_node");
    ros::NodeHandle nh("~");
    
    std::string topic_name;
    nh.param<std::string>("topic_name", topic_name, "camera/image");
    
    CameraPublisher publisher(nh, topic_name);
    publisher.run();
    
    return 0;
}
