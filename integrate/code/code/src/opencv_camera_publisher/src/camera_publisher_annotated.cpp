/**
 * @file camera_publisher_annotated.cpp
 * @brief 单目相机驱动节点 - 发布压缩图像话题
 * 
 * 【模块功能】
 * 本节点负责从USB相机或视频文件捕获图像，压缩为JPEG格式，
 * 通过ROS话题发布，供其他节点（如kitti_recorder）订阅使用。
 * 
 * 【时间戳处理】
 * 图像消息的时间戳在发布时生成（ros::Time::now()），
 * 这个时间戳将用于后续与其他传感器数据的时间对齐。
 * 
 * 【在数据采集系统中的角色】
 * 1. 相机数据采集端（生产者）
 * 2. 发布的话题被kitti_recorder的message_filters订阅
 * 3. 时间戳用于多传感器同步
 */

#include "camera_publisher.h"
#include <sensor_msgs/CompressedImage.h>
#include <opencv2/imgcodecs.hpp>

/**
 * @brief 构造函数 - 初始化相机和ROS发布者
 * 
 * 【初始化流程】
 * 1. 从ROS参数服务器读取配置
 * 2. 根据配置选择图像捕获后端（FFmpeg/GStreamer/OpenCV）
 * 3. 初始化压缩图像发布者
 * 4. 打开相机设备
 * 
 * 【参数说明】（通过launch文件或rosparam设置）
 * - camera_index: 相机设备索引（默认0，即/dev/video0）
 * - video_source: 视频文件路径（优先于camera_index）
 * - publish_rate: 发布频率（默认30Hz）
 * - jpeg_quality: JPEG压缩质量（默认95，范围0-100）
 * - raw_image: 是否发布原始图像（0=压缩，1=原始）
 * - is_show: 是否显示预览窗口
 * - pixel_format: 像素格式（默认uyvy）
 * - backend: 捕获后端（0=Auto, 1=FFmpeg, 2=GStreamer, 3=OpenCV）
 */
CameraPublisher::CameraPublisher(ros::NodeHandle& nh, const std::string& topic_name) 
    : nh_(nh), 
      it_(nh),                    // image_transport初始化
      camera_index_(0),           // 默认相机索引
      publish_rate_(30.0),        // 默认30fps
      backend_(AUTO),             // 默认自动选择后端
      raw_image(0),               // 默认发布压缩图像
      api_preference_(cv::CAP_ANY),  // OpenCV API偏好
      encoding_("bgr8"),          // 图像编码格式
      jpeg_quality_(95) {         // JPEG质量
    
    // ==================== 从ROS参数服务器读取配置 ====================
    nh_.param("camera_index", camera_index_, 0);
    nh_.param("video_source", video_source_, std::string());
    nh_.param("publish_rate", publish_rate_, 30.0);
    nh_.param("jpeg_quality", jpeg_quality_, 95);
    nh_.param("raw_image", raw_image, 0);
    nh_.param("is_show", is_show, 0);

    nh_.param<std::string>("pixel_format", pixel_format_, "uyvy");
    
    // 选择捕获后端
    int backend_int;
    nh_.param("backend", backend_int, 0);
    backend_ = static_cast<CaptureBackend>(backend_int);
    
    // 根据后端设置OpenCV API偏好
    switch(backend_) {
        case FFMPEG:
            api_preference_ = cv::CAP_FFMPEG;
            break;
        case GSTREAMER:
            api_preference_ = cv::CAP_GSTREAMER;
            break;
        case OPENCV:
            api_preference_ = cv::CAP_V4L2;  // Linux视频4Linux2接口
            break;
        case AUTO:
        default:
            api_preference_ = cv::CAP_ANY;   // 让OpenCV自动选择
    }
    
    // ==================== 初始化ROS发布者 ====================
    /**
     * 根据raw_image参数选择发布压缩图像或原始图像
     * 
     * 压缩图像（推荐用于远程传输）：
     * - 话题名：topic_name + "/compressed"
     * - 类型：sensor_msgs/CompressedImage
     * - 优点：数据量小，网络传输效率高
     * 
     * 原始图像：
     * - 话题名：topic_name
     * - 类型：sensor_msgs/Image
     * - 优点：无压缩损失
     */
    if(raw_image == 0)
        compressed_pub_ = nh_.advertise<sensor_msgs::CompressedImage>(topic_name + "/compressed", 1);
    else 
        pub_ = it_.advertise(topic_name, 1);

    // ==================== 初始化相机设备 ====================
    if (!initializeCamera()) {
        ROS_ERROR("Failed to initialize camera");
        ros::shutdown();
    }
}

/**
 * @brief 初始化相机设备
 * 
 * 【配置说明】
 * 本函数配置相机参数以获得最佳的图像质量和采集性能：
 * 
 * 1. 分辨率：1920x1080（Full HD）
 * 2. 帧率：30fps
 * 3. 像素格式：UYVY（YUV 4:2:2，未压缩，保留更多色彩信息）
 * 4. 禁用自动RGB转换（保留原始YUV数据）
 * 
 * 【UYVY格式说明】
 * UYVY是一种YUV 4:2:2采样格式，每两个像素共享一组UV色度值
 * 优点：
 * - 相比RGB24，数据量减少33%（每像素2字节 vs 3字节）
 * - 保留完整的亮度信息（Y），适合计算机视觉任务
 * - 大多数USB相机硬件直接支持，减少CPU转换开销
 */
bool CameraPublisher::initializeCamera() {
    if (!video_source_.empty()) {
        // 打开视频文件或网络流
        cap_.open(video_source_, api_preference_);
        ROS_INFO("Opening video source: %s with backend: %s", 
                 video_source_.c_str(), getBackendString().c_str());
    } else {
        // 打开相机设备
        cap_.open(camera_index_, api_preference_);
        ROS_INFO("Opening camera device %d with backend: %s", 
                 camera_index_, getBackendString().c_str());
    }
    
    // 设置像素格式为UYVY（如果相机支持）
    if (!cap_.set(cv::CAP_PROP_FOURCC, cv::VideoWriter::fourcc('U','Y','V','Y'))) 
    {
          ROS_WARN("Failed to set UYVY format, using default");
    }
   
    // 设置分辨率
    width_ = 1920;
    height_ = 1080;
    fps_ = 30;
    
    // 禁用自动RGB转换（保留原始YUV数据）
    cap_.set(cv::CAP_PROP_CONVERT_RGB, 0);
        
    if (!cap_.isOpened()) {
        ROS_ERROR("Failed to open video source with backend %s", getBackendString().c_str());
        return false;
    }
    
    // 获取实际配置的参数
    double actual_width = cap_.get(cv::CAP_PROP_FRAME_WIDTH);
    double actual_height = cap_.get(cv::CAP_PROP_FRAME_HEIGHT);
    double actual_fps = cap_.get(cv::CAP_PROP_FPS);
    int fourcc = cap_.get(cv::CAP_PROP_FOURCC);
    
    ROS_INFO("Actual: %.0fx%.0f @ %.2f fps", actual_width, actual_height, actual_fps);
    
    // 解码FOURCC代码为字符串（用于调试）
    char fourcc_str[5];
    fourcc_str[0] = fourcc & 0xFF;
    fourcc_str[1] = (fourcc >> 8) & 0xFF;
    fourcc_str[2] = (fourcc >> 16) & 0xFF;
    fourcc_str[3] = (fourcc >> 24) & 0xFF;
    fourcc_str[4] = '\0';
    
    ROS_INFO("Pixel format: %s", fourcc_str);
    return true;
}

/**
 * @brief 获取后端名称字符串（用于日志输出）
 */
std::string CameraPublisher::getBackendString() const {
    switch(backend_) {
        case FFMPEG: return "FFmpeg";
        case GSTREAMER: return "GStreamer";
        case OPENCV: return "OpenCV";
        case AUTO: return "Auto";
        default: return "Unknown";
    }
}

/**
 * @brief 主循环 - 持续捕获和发布图像
 * 
 * 【工作流程】
 * 1. 按publish_rate_频率循环
 * 2. 从相机捕获一帧图像
 * 3. 调用publishImage()处理和发布
 * 4. 处理ROS回调（如参数动态更新）
 * 
 * 【时间控制】
 * ros::Rate确保循环以固定频率运行（默认30Hz）
 * 如果处理时间超过周期，会打印警告
 */
void CameraPublisher::run() {
    ros::Rate rate(publish_rate_);
    while (ros::ok()) {
        publishImage();
        ros::spinOnce();  // 处理ROS回调
        rate.sleep();     // 等待以保持频率
    }
}

/**
 * @brief 捕获并发布单帧图像
 * 
 * 【处理流程】
 * 1. 从相机捕获图像
 * 2. 处理深绿色图像问题（fixGreenImage）
 * 3. 如果需要，显示预览窗口
 * 4. 压缩图像（JPEG）
 * 5. 设置消息时间戳并发布
 * 
 * 【时间戳设置】
 * msg->header.stamp = ros::Time::now()
 * 
 * 这个时间戳非常关键：
 * - 它标记了图像数据的采集时间
 * - kitti_recorder的message_filters使用这个时间戳进行多传感器同步
 * - 时间戳精度影响同步精度
 */
void CameraPublisher::publishImage() {
    cv::Mat frame;
    cap_ >> frame;  // 捕获图像
    
    if (frame.empty()) {
        ROS_WARN("Empty frame received from camera");
        return;
    }
    
    // 打印帧计数（用于调试）
    std::cout << " get cameracnt : " << cameracnt ++  << std::endl;
    
    // 处理深绿色图像问题（某些相机驱动问题导致）
    fixGreenImage(frame);

    // 显示预览窗口（如果启用）
    if(is_show)
    {
        cv::imshow("Camera Preview", frame);
        int key = cv::waitKey(1);
        if (key == 's' || key == 'S') 
        {          
            // 按S键保存当前帧
            std::string filename = "/home/lgh/" + std::to_string(cameracnt) + ".jpg";       
            cv::imwrite(filename, frame);
        }
    }

    // ==================== 发布压缩图像 ====================
    if(raw_image == 0)
    {
        // 创建压缩图像消息
        sensor_msgs::CompressedImagePtr msg(new sensor_msgs::CompressedImage);
        
        /**
         * 【关键：设置时间戳】
         * ros::Time::now()获取当前ROS时间
         * 这个时间戳将被用于与其他传感器数据的时间对齐
         */
        msg->header.stamp = ros::Time::now();
        msg->format = "jpeg";  // 压缩格式
        
        // 压缩图像参数
        std::vector<int> params;
        params.push_back(cv::IMWRITE_JPEG_QUALITY);
        params.push_back(jpeg_quality_);
        
        // 将OpenCV图像编码为JPEG格式
        if (!cv::imencode(".jpg", frame, msg->data, params)) {
            ROS_ERROR("Failed to compress image");
            return;
        }
        
        // 发布压缩图像消息
        compressed_pub_.publish(msg);
    }
    else 
    {
        // 发布原始图像（未压缩）
        sensor_msgs::ImagePtr msg = cv_bridge::CvImage(std_msgs::Header(), "bgr8", frame).toImageMsg();
        pub_.publish(msg);
    }
}

/**
 * @brief 主函数 - 节点入口
 * 
 * 【节点名称】camera_publisher_node
 * 【发布话题】
 * - ~/camera/image/compressed (sensor_msgs/CompressedImage)
 * 
 * 【在数据采集系统中的位置】
 * 本节点是数据流的起点之一：
 * CameraPublisher -> /camera_publisher/camera/image/compressed
 *                    -> kitti_recorder (message_filters订阅)
 *                      -> 时间同步 -> KITTI格式保存
 */
int main(int argc, char** argv) {
    // 初始化ROS节点
    ros::init(argc, argv, "camera_publisher_node");
    ros::NodeHandle nh("~");  // 使用私有命名空间
    
    // 获取话题名称参数
    std::string topic_name;
    nh.param<std::string>("topic_name", topic_name, "camera/image");
    
    // 创建并运行发布器
    CameraPublisher publisher(nh, topic_name);
    publisher.run();
    
    return 0;
}
