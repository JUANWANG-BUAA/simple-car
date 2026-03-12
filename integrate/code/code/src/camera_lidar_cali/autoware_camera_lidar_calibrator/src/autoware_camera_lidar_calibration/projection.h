#pragma once
 
#include <vector>
#include <deque>
 
#include "ros/ros.h"
#include <sensor_msgs/PointCloud2.h>
 
#include <image_transport/image_transport.h>
#include "opencv2/opencv.hpp"
#include <cv_bridge/cv_bridge.h>
 
#include <pcl/point_types.h>//支持点类型头文件
#include <pcl/point_cloud.h> //支持点类型头文件
#include <pcl_conversions/pcl_conversions.h>
#include <pcl/filters/passthrough.h>
#include <pcl/common/transforms.h>
 #include <sensor_msgs/PointCloud2.h>
#include <pcl/point_types.h>
#include <pcl_ros/point_cloud.h>
using namespace std;
 
class ILProjection {
    private:
        // 节点句柄
        ros::NodeHandle nh;
        // 图像订阅发布
        image_transport::ImageTransport it;
        // 图像订阅者
        image_transport::Subscriber image_sub;
        // 雷达订阅者
        ros::Subscriber laser_sub;
        // 图像发布者
        image_transport::Publisher image_pub;
        // 雷达发布者
        ros::Publisher laser_pub;
        // 图像融合显示订阅者
        image_transport::Subscriber imageShow_sub;
 
        //使用队列实现同步
        std::deque<sensor_msgs::ImageConstPtr> imageDeque;
        std::deque<sensor_msgs::PointCloud2ConstPtr> laserDeque;
 
 
        cv::Mat extrinsic_mat;  // 外参矩阵
        cv::Mat camera_mat;     // 内参矩阵
        cv::Mat dist_coeff;     // 畸变矩阵
        cv::Mat rotate_mat;     // 旋转矩阵
        cv::Mat transform_vec;  // 平移向量
 
        Eigen::Matrix4d laserToImageTransform; // 坐标变化矩阵
 
        int color[21][3] = 
        {
            {255, 0, 0}, {255, 69, 0}, {255, 99, 71}, 
            {255, 140, 0}, {255, 165, 0}, {238, 173, 14},
            {255, 193, 37}, {255, 255, 0}, {255, 236, 139},
            {202, 255, 112}, {0, 255, 0}, {84, 255, 159},
            {127, 255, 212}, {0, 229, 238}, {152, 245, 255},
            {178, 223, 238}, {126, 192, 238}, {28, 134, 238},
            {0, 0, 255}, {72, 118, 255}, {122, 103, 238} 
        };
        float color_distance;   //根据平面距离对激光雷达点进行着色的步长(z)
        
        std::string param_path;          // 相机参数文件路径
        std::string image_sub_topic;     // 图像订阅topic
        std::string laser_sub_topic;     // 激光订阅topic
        std::string image_pub_topic;     // 图像发布topic
        std::string laser_pub_topic;     // 激光发布topic
        std::string image_show_topic;    // 显示图像订阅topic   
    public:
        bool save_enabled_   ;
        std::string save_dir_;
    public:
        ILProjection();
        ~ILProjection();
        void imageCb(const sensor_msgs::ImageConstPtr &msg);
        void laserCb(const sensor_msgs::PointCloud2ConstPtr &msg);
        void saveCurrentFrame(const cv::Mat& image, const pcl::PointCloud<pcl::PointXYZI>::Ptr& cloud);
        // 加载相机参数
        //加载相机参数
        void loadProjectionParam();
        // 判断是否能进行映射
        void doProjection();
        // 实现映射
        void projection(pcl::PointCloud<pcl::PointXYZI>::Ptr&ccloud,cv::Mat&img);
        // 激光雷达滤波
        void filterCloudPoint(pcl::PointCloud<pcl::PointXYZI>::Ptr& cloud_in,pcl::PointCloud<pcl::PointXYZI>::Ptr& cloud_out);
        //openCV显示图像
        void imageShowCb(const sensor_msgs::ImageConstPtr &msg);
        void imageShow();
};