#include <ros/ros.h>
#include <sensor_msgs/CompressedImage.h>
#include <cv_bridge/cv_bridge.h>
#include <opencv2/opencv.hpp>
#include <sensor_msgs/image_encodings.h>

class ZEDCompressedSplitter {
private:
    ros::NodeHandle nh_;
    ros::NodeHandle private_nh_;
    ros::Publisher left_compressed_pub_;   // 左目压缩图像发布者
    ros::Publisher right_compressed_pub_;  // 右目压缩图像发布者
    cv::VideoCapture cap_;                 // OpenCV相机捕获对象

    // 配置参数（从launch文件读取）
    int cam_id_;                  // 相机设备ID
    int total_width_;             // 拼接图像总宽度
    int total_height_;            // 拼接图像总高度
    std::string frame_id_;        // 坐标系ID
    std::string left_topic_;      // 左目发布话题
    std::string right_topic_;     // 右目发布话题
    std::string compression_format_; // 压缩格式（如"jpeg"、"png"）

public:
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
        cap_.set(cv::CAP_PROP_FPS, 15);

        // 验证实际分辨率
        int actual_w = static_cast<int>(cap_.get(cv::CAP_PROP_FRAME_WIDTH));
        int actual_h = static_cast<int>(cap_.get(cv::CAP_PROP_FRAME_HEIGHT));
        if (actual_w != total_width_ || actual_h != total_height_) {
            ROS_WARN("not support，actual display: %dx%d", actual_w, actual_h);
            total_width_ = actual_w;
            total_height_ = actual_h;
        }

        // 确保总宽度为偶数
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

    ~ZEDCompressedSplitter() {
        if (cap_.isOpened()) {
            cap_.release();
            ROS_INFO("相机已关闭");
        }
    }

    // 主循环：读取→拆分→压缩→发布
    void run() {
        cv::Mat merged_img;
        ros::Rate rate(30);

        while (ros::ok() && cap_.isOpened()) {
            cap_.read(merged_img);
            if (merged_img.empty()) {
                ROS_WARN_THROTTLE(1.0, "image empty");
                rate.sleep();
                continue;
            }

            splitAndPublishCompressed(merged_img);
            rate.sleep();
            ros::spinOnce();
        }
    }

    // 拆分图像并发布压缩格式
    void splitAndPublishCompressed(const cv::Mat& merged_img) {
        int single_w = total_width_ / 2;
        int single_h = total_height_;

        // 左右拆分
        cv::Mat left_img = merged_img(cv::Rect(0, 0, single_w, single_h));
        cv::Mat right_img = merged_img(cv::Rect(single_w, 0, single_w, single_h));

        // 构造头信息
        std_msgs::Header header;
        header.stamp = ros::Time::now();
        header.frame_id = frame_id_;

        // 发布压缩图像
        publishCompressedImage(left_img, left_compressed_pub_, header);
        publishCompressedImage(right_img, right_compressed_pub_, header);
    }

    // 压缩图像并发布为sensor_msgs::CompressedImage
    void publishCompressedImage(const cv::Mat& img, ros::Publisher& pub, const std_msgs::Header& header) {
        sensor_msgs::CompressedImage msg;
        msg.header = header;
        msg.format = compression_format_;

        // 压缩图像（根据指定格式）
      /*  std::vector<int> compression_params;
        if (compression_format_ == "jpg") {
            msg.format += "; jpeg quality=90";  // 添加质量参数
            compression_params = {cv::IMWRITE_JPEG_QUALITY, 90};
        } else if (compression_format_ == "png") {
            msg.format += "; png compression=3"; // PNG压缩等级（0-9）
            compression_params = {cv::IMWRITE_PNG_COMPRESSION, 3};
        } else {
            ROS_WARN_THROTTLE(1.0, "不支持的压缩格式: %s，使用默认jpeg", compression_format_.c_str());
            msg.format = "jpeg; jpeg quality=90";
            compression_params = {cv::IMWRITE_JPEG_QUALITY, 90};
        }*/


        std::vector<int> params;
        params.push_back(cv::IMWRITE_JPEG_QUALITY);
        params.push_back(90);

        // 编码为压缩数据
        cv::imencode(".jpg", img, msg.data, params);

        pub.publish(msg);
    }
};

int main(int argc, char**argv) {
    ros::init(argc, argv, "zed_compressed_splitter");
    ZEDCompressedSplitter splitter;
    splitter.run();
    return 0;
}
