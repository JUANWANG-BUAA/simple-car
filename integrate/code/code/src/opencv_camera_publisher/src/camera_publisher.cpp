#include "camera_publisher.h"
#include <sensor_msgs/CompressedImage.h>
#include <opencv2/imgcodecs.hpp>

CameraPublisher::CameraPublisher(ros::NodeHandle& nh, const std::string& topic_name) 
    : nh_(nh), it_(nh), camera_index_(0), publish_rate_(30.0), 
      backend_(AUTO), raw_image(0),api_preference_(cv::CAP_ANY), encoding_("bgr8"),
      jpeg_quality_(95) {
    
    // Get parameters from ROS parameter server
    nh_.param("camera_index", camera_index_, 0);
    nh_.param("video_source", video_source_, std::string());
    nh_.param("publish_rate", publish_rate_, 30.0);
    nh_.param("jpeg_quality", jpeg_quality_, 95);
    nh_.param("raw_image", raw_image, 0);
    nh_.param("is_show", is_show, 0);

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
            api_preference_ = cv::CAP_V4L2; // Or other OpenCV native API
            break;
        case AUTO:
        default:
            api_preference_ = cv::CAP_ANY;
    }
    
    // Initialize publisher for compressed images
    if(raw_image == 0)
    compressed_pub_ = nh_.advertise<sensor_msgs::CompressedImage>(topic_name + "/compressed", 1);
    else 
    pub_ = it_.advertise(topic_name, 1);

    if (!initializeCamera()) {
        ROS_ERROR("Failed to initialize camera");
        ros::shutdown();
    }
}

bool CameraPublisher::initializeCamera() {
    if (!video_source_.empty()) {
        // Open video file or stream
        cap_.open(video_source_, api_preference_);
        ROS_INFO("Opening video source: %s with backend: %s", 
                 video_source_.c_str(), getBackendString().c_str());
    } else {
        // Open camera device
        cap_.open(camera_index_, api_preference_);
        ROS_INFO("Opening camera device %d with backend: %s", 
                 camera_index_, getBackendString().c_str());
    }
    if (!cap_.set(cv::CAP_PROP_FOURCC, cv::VideoWriter::fourcc('U','Y','V','Y'))) 
    {
          ROS_WARN("Failed to set MJPG format, using default");
    }
   width_ = 1920;
   height_ = 1080;
   fps_ = 30;
    // 禁用自动 RGB 转换
   cap_.set(cv::CAP_PROP_CONVERT_RGB, 0);
        
    if (!cap_.isOpened()) {
        ROS_ERROR("Failed to open video source with backend %s", getBackendString().c_str());
        return false;
    }
        // 获取实际设置
    double actual_width = cap_.get(cv::CAP_PROP_FRAME_WIDTH);
    double actual_height = cap_.get(cv::CAP_PROP_FRAME_HEIGHT);
    double actual_fps = cap_.get(cv::CAP_PROP_FPS);
    int fourcc = cap_.get(cv::CAP_PROP_FOURCC);
    
    ROS_INFO("Actual: %.0fx%.0f @ %.2f fps", actual_width, actual_height, actual_fps);
    
    // 解码FOURCC代码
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
    
     std::cout << " get cameracnt : " << cameracnt ++  << std::endl;
    
     // 处理深绿色图像问题
    fixGreenImage(frame);

    if(is_show)
    {
            // 显示图像
        cv::imshow("Camera Preview", frame);
        int key = cv::waitKey(1);
        if (key == 's' || key == 'S') 
        {          
                // 生成文件名
                std::string filename = "/home/lgh/" + std::to_string(cameracnt) + ".jpg";       
                // 保存图像
                cv::imwrite(filename, frame);
        }


    }

    //cv::cvtColor(frame, frame, cv::COLOR_BGR2RGB);
    // if (frame.type() == CV_8UC2) 
    // {
    //    cv::cvtColor(frame, frame, cv::COLOR_YUV2BGR_YUYV);
    // }


    if(raw_image == 0)
    {
        // Create compressed image message
        sensor_msgs::CompressedImagePtr msg(new sensor_msgs::CompressedImage);
        msg->header.stamp = ros::Time::now();
        msg->format = "jpeg"; // You can also use "png" here
        
        // Compress the image
        std::vector<int> params;
        params.push_back(cv::IMWRITE_JPEG_QUALITY);
        params.push_back(jpeg_quality_);
        
        if (!cv::imencode(".jpg", frame, msg->data, params)) {
            ROS_ERROR("Failed to compress image");
            return;
        }
        
        // Publish the compressed message
        compressed_pub_.publish(msg);
    }
    else 
    {
        // Convert OpenCV image to ROS message
        sensor_msgs::ImagePtr msg = cv_bridge::CvImage(std_msgs::Header(), "bgr8", frame).toImageMsg();
        
        // Publish the message
        pub_.publish(msg);
    }

}

int main(int argc, char** argv) {
    ros::init(argc, argv, "camera_publisher_node");
    ros::NodeHandle nh("~");
    
    // Get the topic name parameter (default to "camera/image")
    std::string topic_name;
    nh.param<std::string>("topic_name", topic_name, "camera/image");
    
    CameraPublisher publisher(nh, topic_name);
    publisher.run();
    
    return 0;
}