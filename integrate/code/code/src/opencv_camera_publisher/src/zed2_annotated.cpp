/**
 * @file zed2_annotated.cpp
 * @brief ZED2立体相机驱动节点 - 发布左右目压缩图像
 * 
 * 【模块功能】
 * 本节点专门用于ZED2立体相机，通过UVC模式捕获拼接的左右目图像，
 * 拆分为左右目后分别压缩发布，供立体视觉算法使用。
 * 
 * 【ZED2相机特点】
 * - 通过UVC接口输出左右目拼接图像（左目在左，右目在右）
 * - 默认分辨率：2560x720（每目1280x720）或3840x1080（每目1920x1080）
 * - 支持硬件同步，左右目严格时间对齐
 * 
 * 【时间戳处理】
 * 左右目图像使用相同的时间戳（ros::Time::now()），
 * 确保kitti_recorder将它们识别为同一时刻的数据。
 * 
 * 【在数据采集系统中的角色】
 * 1. 立体相机数据采集端
 * 2. 发布/left/compressed和/right/compressed话题
 * 3. 与单目相机、LiDAR、GPS数据进行时间同步
 */

#include <ros/ros.h>
#include <sensor_msgs/CompressedImage.h>
#include <cv_bridge/cv_bridge.h>
#include <opencv2/opencv.hpp>
#include <sensor_msgs/image_encodings.h>

/**
 * @class ZEDCompressedSplitter
 * @brief ZED2相机图像捕获、拆分和压缩发布类
 * 
 * 【工作流程】
 * 1. 初始化：打开相机，设置分辨率，创建发布者
 * 2. 主循环：捕获拼接图像 -> 拆分左右目 -> 压缩 -> 发布
 * 3. 时间戳：左右目使用同一时间戳，确保同步
 */
class ZEDCompressedSplitter {
private:
    // ROS相关
    ros::NodeHandle nh_;                    // 公共节点句柄
    ros::NodeHandle private_nh_;            // 私有节点句柄（用于读取参数）
    ros::Publisher left_compressed_pub_;    // 左目压缩图像发布者
    ros::Publisher right_compressed_pub_;   // 右目压缩图像发布者
    cv::VideoCapture cap_;                  // OpenCV相机捕获对象

    // 配置参数（从launch文件读取）
    int cam_id_;                  // 相机设备ID（默认0）
    int total_width_;             // 拼接图像总宽度（默认2560）
    int total_height_;            // 拼接图像总高度（默认720）
    std::string frame_id_;        // 坐标系ID（用于TF变换）
    std::string left_topic_;      // 左目发布话题
    std::string right_topic_;     // 右目发布话题
    std::string compression_format_; // 压缩格式（"jpeg"或"png"）

public:
    /**
     * @brief 构造函数 - 初始化ZED2相机
     * 
     * 【初始化流程】
     * 1. 从ROS参数服务器读取配置
     * 2. 创建左右目压缩图像发布者
     * 3. 打开相机设备（UVC模式）
     * 4. 设置并验证分辨率
     */
    ZEDCompressedSplitter() : private_nh_("~") {
        // 从参数服务器读取配置（带默认值）
        private_nh_.param("cam_id", cam_id_, 0);
        private_nh_.param("total_width", total_width_, 2560);
        private_nh_.param("total_height", total_height_, 720);
        private_nh_.param("frame_id", frame_id_, std::string("zed_camera_frame"));
        private_nh_.param("left_topic", left_topic_, std::string("/left/image_raw/compressed"));
        private_nh_.param("right_topic", right_topic_, std::string("/right/image_raw/compressed"));
        private_nh_.param("compression_format", compression_format_, std::string("jpeg"));

        // 创建压缩图像发布者（话题名从参数获取）
        left_compressed_pub_ = nh_.advertise<sensor_msgs::CompressedImage>(left_topic_, 10);
        right_compressed_pub_ = nh_.advertise<sensor_msgs::CompressedImage>(right_topic_, 10);

        // 初始化相机（UVC模式）
        if (!cap_.open(cam_id_)) {
            ROS_FATAL("无法打开相机（ID: %d），请检查设备连接！", cam_id_);
            ros::shutdown();
            return;
        }

        // 设置相机分辨率
        cap_.set(cv::CAP_PROP_FRAME_WIDTH, total_width_);
        cap_.set(cv::CAP_PROP_FRAME_HEIGHT, total_height_);
        cap_.set(cv::CAP_PROP_FPS, 15);  // ZED2支持15/30/60/100fps（取决于分辨率）

        // 验证实际分辨率
        int actual_w = static_cast<int>(cap_.get(cv::CAP_PROP_FRAME_WIDTH));
        int actual_h = static_cast<int>(cap_.get(cv::CAP_PROP_FRAME_HEIGHT));
        if (actual_w != total_width_ || actual_h != total_height_) {
            ROS_WARN("分辨率不支持，实际使用: %dx%d", actual_w, actual_h);
            total_width_ = actual_w;
            total_height_ = actual_h;
        }

        // 确保总宽度为偶数（便于左右均分）
        if (total_width_ % 2 != 0) {
            ROS_WARN("总宽度为奇数，自动调整为: %d", total_width_ - 1);
            total_width_--;
        }

        // 打印初始化信息
        int single_w = total_width_ / 2;
        ROS_INFO("ZED2相机初始化成功（ID: %d）", cam_id_);
        ROS_INFO("拼接分辨率: %dx%d → 单目分辨率: %dx%d", 
                 total_width_, total_height_, single_w, total_height_);
        ROS_INFO("左目压缩图像话题: %s", left_topic_.c_str());
        ROS_INFO("右目压缩图像话题: %s", right_topic_.c_str());
        ROS_INFO("压缩格式: %s", compression_format_.c_str());
    }

    /**
     * @brief 析构函数 - 释放相机资源
     */
    ~ZEDCompressedSplitter() {
        if (cap_.isOpened()) {
            cap_.release();
            ROS_INFO("相机已关闭");
        }
    }

    /**
     * @brief 主循环：读取→拆分→压缩→发布
     * 
     * 【工作流程】
     * 1. 按30Hz频率循环
     * 2. 从相机读取拼接图像
     * 3. 调用splitAndPublishCompressed处理并发布
     * 4. 处理ROS回调
     */
    void run() {
        cv::Mat merged_img;
        ros::Rate rate(30);

        while (ros::ok() && cap_.isOpened()) {
            cap_.read(merged_img);
            if (merged_img.empty()) {
                ROS_WARN_THROTTLE(1.0, "图像为空");
                rate.sleep();
                continue;
            }

            splitAndPublishCompressed(merged_img);
            rate.sleep();
            ros::spinOnce();
        }
    }

    /**
     * @brief 拆分图像并发布压缩格式
     * 
     * 【处理流程】
     * 1. 计算单目分辨率（总宽度的一半）
     * 2. 使用cv::Rect从拼接图像中裁剪左右目
     * 3. 构造统一的消息头（关键：左右目使用相同时间戳）
     * 4. 分别压缩并发布左右目图像
     * 
     * 【时间戳对齐说明】
     * 左右目图像使用相同的header.stamp，这是立体视觉算法的基础。
     * 在kitti_recorder中，左右目时间戳会被视为同一帧的数据。
     * 
     * 【图像拆分示意】
     * 拼接图像（2560x720）：
     * +------------------------+------------------------+
     * |                        |                        |
     * |        左目            |         右目           |
     * |     (0,0,1280,720)     |    (1280,0,1280,720)   |
     * |                        |                        |
     * +------------------------+------------------------+
     */
    void splitAndPublishCompressed(const cv::Mat& merged_img) {
        int single_w = total_width_ / 2;
        int single_h = total_height_;

        // 左右拆分（使用ROI裁剪）
        cv::Mat left_img = merged_img(cv::Rect(0, 0, single_w, single_h));
        cv::Mat right_img = merged_img(cv::Rect(single_w, 0, single_w, single_h));

        // 构造统一的消息头
        /**
         * 【关键：时间戳设置】
         * 左右目使用相同的header，包括相同的stamp。
         * 这确保了：
         * 1. 立体匹配算法知道左右目是同一时刻采集的
         * 2. kitti_recorder的时间同步器能正确匹配左右目
         * 3. 与LiDAR、GPS等其他传感器的时间对齐
         */
        std_msgs::Header header;
        header.stamp = ros::Time::now();  // 统一的时间戳
        header.frame_id = frame_id_;      // 坐标系ID

        // 发布压缩图像
        publishCompressedImage(left_img, left_compressed_pub_, header);
        publishCompressedImage(right_img, right_compressed_pub_, header);
    }

    /**
     * @brief 压缩图像并发布为sensor_msgs::CompressedImage
     * 
     * 【参数说明】
     * @param img 输入图像（OpenCV Mat）
     * @param pub ROS发布者
     * @param header 消息头（包含时间戳和坐标系）
     * 
     * 【压缩参数】
     * - JPEG质量：90（平衡质量和大小）
     * - 格式：".jpg"
     * 
     * 【性能考虑】
     * JPEG压缩是CPU密集型操作，但相比原始图像，
     * 网络传输数据量减少约90%，整体效率更高。
     */
    void publishCompressedImage(const cv::Mat& img, ros::Publisher& pub, const std_msgs::Header& header) {
        sensor_msgs::CompressedImage msg;
        msg.header = header;           // 使用传入的头（包含时间戳）
        msg.format = compression_format_;

        // 压缩参数
        std::vector<int> params;
        params.push_back(cv::IMWRITE_JPEG_QUALITY);
        params.push_back(90);  // JPEG质量90

        // 编码为压缩数据
        cv::imencode(".jpg", img, msg.data, params);

        // 发布消息
        pub.publish(msg);
    }
};

/**
 * @brief 主函数 - ZED2相机节点入口
 * 
 * 【节点名称】zed_compressed_splitter
 * 【发布话题】
 * - /left/compressed (sensor_msgs/CompressedImage)
 * - /right/compressed (sensor_msgs/CompressedImage)
 * 
 * 【在数据采集系统中的位置】
 * 本节点与camera_publisher节点并行运行：
 * 
 * ZEDCompressedSplitter -> /left/compressed  \
 *                        -> /right/compressed -> kitti_recorder (时间同步)
 *                                                  -> KITTI格式保存
 * 
 * CameraPublisher -> /camera_publisher/camera/image/compressed  /
 */
int main(int argc, char**argv) {
    ros::init(argc, argv, "zed_compressed_splitter");
    ZEDCompressedSplitter splitter;
    splitter.run();
    return 0;
}
