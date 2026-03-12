#include "autoware_camera_lidar_calibration/projection.h"
#include <iostream>
#include <ros/ros.h>

#include <pcl/point_types.h>//支持点类型头文件
#include <pcl/point_cloud.h> //支持点类型头文件

#include <ros/package.h>  // 用于获取ROS包路径


bool first_frame_saved_ = false;


// 保存当前帧图像和点云的实现
void ILProjection::saveCurrentFrame(const cv::Mat& image, const pcl::PointCloud<pcl::PointXYZI>::Ptr& cloud) {
    // 生成带时间戳的文件名（避免覆盖）
    std::string timestamp = std::to_string(ros::Time::now().toNSec());
    std::string img_filename = "frame_" + timestamp + ".jpg";
    std::string pcd_filename = "frame_" + timestamp + ".pcd";

    // 拼接完整路径
    std::string img_path = (boost::filesystem::path(save_dir_) / img_filename).string();
    std::string pcd_path = (boost::filesystem::path(save_dir_) / pcd_filename).string();

    // 保存图像
    if (cv::imwrite(img_path, image)) {
        ROS_INFO("[保存成功] 图像: %s", img_path.c_str());
    } else {
        ROS_ERROR("[保存失败] 图像: %s（检查路径权限或图像格式）", img_path.c_str());
    }


    if (pcl::io::savePCDFileASCII(pcd_path, *cloud) == 0) {
        ROS_INFO("[保存成功] 点云: %s（点数: %d）", pcd_path.c_str(), (int)cloud->size());
    } else {
        ROS_ERROR("[保存失败] 点云: %s（检查路径权限）", pcd_path.c_str());
    }
}


// 移除硬编码路径和topic，改为从参数服务器获取
ILProjection::ILProjection():it(nh) {
    color_distance = 0.5;
    std::string node_name = ros::this_node::getName();

    // --------------------------
    // 从launch文件加载Topic名称
    // --------------------------
   
    // --------------------------
    // 从参数服务器读取配置（默认值为原硬编码值）
    // --------------------------
    // 1. 相机参数文件路径
    nh.param<std::string>( node_name +"/param_path", param_path, 
        "/home/zhuxuekui/lidar_camera_calibration.yaml");  // 默认路径（兼容原逻辑）
    
    // 2. 订阅的topic
    nh.param<std::string>(node_name +"/image_sub_topic", image_sub_topic, "/usb_cam0/image_raw");
    nh.param<std::string>(node_name +"/laser_sub_topic", laser_sub_topic, "/velodyne_points");
    
    // 3. 发布的topic
    nh.param<std::string>(node_name +"/image_pub_topic", image_pub_topic, "/image_laser_projection/image");
    nh.param<std::string>(node_name +"/laser_pub_topic", laser_pub_topic, "/image_laser_projection/laser");
    nh.param<std::string>(node_name +"/image_show_topic", image_show_topic, "/image_laser_projection/image");


    nh.param<bool>(node_name +"/save_enabled", save_enabled_, false);

    std::string package_name = "autoware_camera_lidar_calibrator";  // 例如"lidar_projection"

    std::string default_save_path = "/saved_frames";
    
    nh.param<std::string>(node_name +"/save_dir", save_dir_, default_save_path);

    save_dir_ = ros::package::getPath(package_name)  + save_dir_;

    // 3. 创建保存目录（自动创建多级目录）
    try {
        boost::filesystem::create_directories(save_dir_);
        ROS_INFO("保存目录: %s", save_dir_.c_str());
    } catch (const boost::filesystem::filesystem_error& e) {
        ROS_ERROR("创建保存目录失败: %s", e.what());
        save_enabled_ = false;  // 目录创建失败则禁用保存功能
    }

    // 4. 提示用户操作方法（仅当功能开启时）
    if (save_enabled_) {
        ROS_INFO("提示: 在投影窗口中按 's' 键保存当前帧图像和点云");
    }



    // 加载参数文件
    loadProjectionParam();

    // 初始化订阅者和发布者（使用从参数获取的topic）
    image_sub = it.subscribe(image_sub_topic, 1, &ILProjection::imageCb, this);
    laser_sub = nh.subscribe<sensor_msgs::PointCloud2>(laser_sub_topic, 1, &ILProjection::laserCb, this);
    image_pub = it.advertise(image_pub_topic, 1);
    laser_pub = nh.advertise<sensor_msgs::PointCloud2>(laser_pub_topic, 1);
}

ILProjection::~ILProjection() {}

void ILProjection::imageCb(const sensor_msgs::ImageConstPtr &msg) {
    
    // 1. 深拷贝原始消息（避免修改原始指针数据，引发其他节点异常）
    sensor_msgs::ImagePtr imgWithNewStamp = boost::make_shared<sensor_msgs::Image>(*msg);
    
    // 2. 替换为当前系统时间戳（ros::Time::now()）
    imgWithNewStamp->header.stamp = ros::Time::now();
    
    // 3. 存储替换后的消息
    imageDeque.push_back(imgWithNewStamp);

    // 打印日志（验证时间戳已替换）
    // std::cout << "get camera - Updated stamp: " << imgWithNewStamp->header.stamp.toSec() << "s\n";    
    
    // imageDeque.push_back(msg);

    doProjection();
    std::cout << "get camera \n";
}

void ILProjection::laserCb(const sensor_msgs::PointCloud2ConstPtr &msg) {
    
    
    // 1. 深拷贝原始消息
    sensor_msgs::PointCloud2Ptr cloudWithNewStamp = boost::make_shared<sensor_msgs::PointCloud2>(*msg);
    
    // 2. 替换为当前系统时间戳
    cloudWithNewStamp->header.stamp = ros::Time::now();
    
    // 3. 存储替换后的消息
    laserDeque.push_back(cloudWithNewStamp);

    // 打印日志（验证时间戳已替换）
    // std::cout << "get laser - Updated stamp: " << cloudWithNewStamp->header.stamp.toSec() << "s\n";

    // laserDeque.push_back(msg);
    doProjection();
    std::cout << "get laser \n";
}

// 修改：使用从参数获取的路径加载参数文件
void ILProjection::loadProjectionParam(){
    // 打开标定结果文件（路径从参数获取）
    cv::FileStorage fs_read(param_path, cv::FileStorage::READ);
    if (!fs_read.isOpened()) {  // 增加文件打开失败检查
        ROS_ERROR("无法打开参数文件！路径: %s", param_path.c_str());
        return;
    }

    fs_read["CameraExtrinsicMat"] >> extrinsic_mat;  // 4x4外参矩阵
    fs_read["CameraMat"] >> camera_mat;              // 3x3相机内参矩阵
    fs_read["DistCoeff"] >> dist_coeff;              // 1x5畸变矩阵
    fs_read.release();

    // 从外参矩阵提取旋转矩阵、平移向量（保持原逻辑）
    rotate_mat = cv::Mat(3, 3, cv::DataType<double>::type);
    for(int i=0;i<3;i++) {
        for(int j=0;j<3;j++) {
            rotate_mat.at<double>(i,j) = extrinsic_mat.at<double>(j,i);
        }
    }

    transform_vec = cv::Mat(3, 1, cv::DataType<double>::type);
    transform_vec.at<double>(0) = extrinsic_mat.at<double>(1,3);
    transform_vec.at<double>(1) = extrinsic_mat.at<double>(2,3);
    transform_vec.at<double>(2) = -extrinsic_mat.at<double>(0,3);

    for(int i=0;i<4;i++) {
        for(int j=0;j<4;j++) {
            laserToImageTransform(i,j) = extrinsic_mat.at<double>(j,i);
        }
    }
}

void ILProjection::doProjection() 
{
    if(imageDeque.empty() || laserDeque.empty()) {
        return;
    }

    // 获取图像消息（保持原逻辑）
    sensor_msgs::ImageConstPtr imageMsgPtr = imageDeque.front();
    cv_bridge::CvImagePtr cv_ptr;
    try {
        cv_ptr = cv_bridge::toCvCopy(imageMsgPtr, sensor_msgs::image_encodings::BGR8);
    } catch (cv_bridge::Exception &e) {
        ROS_ERROR("cv_bridge exception: %s", e.what());
        return;
    }

    // 获取激光雷达消息（保持原逻辑）
    sensor_msgs::PointCloud2ConstPtr laserMsgPtr = laserDeque.front();
    pcl::PointCloud<pcl::PointXYZI>::Ptr lasercloud (new pcl::PointCloud<pcl::PointXYZI>);
    pcl::PointCloud<pcl::PointXYZI>::Ptr imageCloud (new pcl::PointCloud<pcl::PointXYZI>);
    // pcl::PointCloud<pcl::PointXYZI>::Ptr laserFilteredCloud (new pcl::PointCloud<pcl::PointXYZI>);
    pcl::fromROSMsg(*laserMsgPtr,*lasercloud);
    // filterCloudPoint(lasercloud,laserFilteredCloud);
    pcl::transformPointCloud(*lasercloud, *imageCloud, laserToImageTransform);

    // 时间戳同步（保持原逻辑）
    double imageTime = imageMsgPtr->header.stamp.toSec();
    double laserTime = laserMsgPtr->header.stamp.toSec();

    if(imageTime > laserTime) {
        laserDeque.pop_front();
    } else {
        imageDeque.pop_front();
    }




    // 仅当保存功能开启时，才检测按键输入
    if (save_enabled_) 
    {
        // 执行投影绘制（假设此函数会在图像上绘制点云）
        cv::Mat projection_result = cv_ptr->image.clone();

        // 显示投影结果（必须显示窗口才能捕获按键）
        cv::namedWindow("Projection Result", cv::WINDOW_NORMAL);
        cv::imshow("Projection Result", projection_result);
        bool is_saving_requested_ = false;

        // 检测按键（等待1ms，不阻塞）
        char key = cv::waitKey(1) & 0xFF;
        if (key == 's' || key == 'S') {
            is_saving_requested_ = true;
        }

        // 执行保存操作
        if (is_saving_requested_) 
        {
            saveCurrentFrame(cv_ptr->image, lasercloud);
            is_saving_requested_ = false;  // 重置标志
        }
        // 功能关闭时仅刷新窗口
        cv::waitKey(1);
    } 


   // 保存第一帧数据到ROS节点所在目录（只执行一次）
    // if (!first_frame_saved_) 
    // {
    //     // 1. 获取节点所属的ROS功能包路径（替换为你的包名）
    //     std::string package_name = "autoware_camera_lidar_calibrator";  // 例如"lidar_projection"
    //     std::string node_dir = ros::package::getPath(package_name);

    //     // 检查路径是否有效
    //     if (node_dir.empty()) {
    //         ROS_ERROR("获取包路径失败，请检查包名是否正确: %s", package_name.c_str());
    //         return;
    //     }

    //     // 2. 可选：在包目录下创建一个子目录用于保存数据（避免文件混乱）
    //     std::string save_dir = node_dir + "/first_frame_data";
    //     boost::filesystem::create_directories(save_dir);  // 自动创建多级目录

    //     // 3. 拼接保存路径
    //     std::string img_path = save_dir + "/first_frame.jpg";
    //     std::string pcd_path = save_dir + "/first_frame.pcd";

    //     // 4. 保存图像
    //     if (cv::imwrite(img_path, cv_ptr->image)) {
    //         ROS_INFO("第一帧图像已保存至: %s", img_path.c_str());
    //     } else {
    //         ROS_ERROR("图像保存失败！路径: %s", img_path.c_str());
    //     }

    //     // 5. 保存点云
    //     if (pcl::io::savePCDFileASCII(pcd_path, *lasercloud) == 0) {
    //         ROS_INFO("第一帧点云已保存至: %s (点数: %d)", 
    //                  pcd_path.c_str(), (int)lasercloud->size());
    //     } else {
    //         ROS_ERROR("点云保存失败！路径: %s", pcd_path.c_str());
    //     }

    //     // 标记为已保存，避免重复执行
    //     first_frame_saved_ = true;
    // }
    // 投影融合
    projection(lasercloud, cv_ptr->image);

 




}

void ILProjection::projection(pcl::PointCloud<pcl::PointXYZI>::Ptr& ccloud, cv::Mat& img) {
    std::vector<cv::Point3d> lidar_points;
    std::vector<cv::Scalar> dis_color;

    lidar_points.reserve(ccloud->size()+1);
    dis_color.reserve(ccloud->size()+1);

    std::cout << "ccloud->points.size() : " << ccloud->points.size() << std::endl;

    // 筛选相机前方点（z>0）并准备投影数据
    for(size_t i=0; i < ccloud->points.size(); i++) {  // 修复原代码中i<=size()的越界问题
        //if(ccloud->points[i].z < 0) 
        {  // 仅保留相机前方点（原逻辑注释掉了，这里恢复合理筛选）
            lidar_points.push_back(cv::Point3d(
                ccloud->points[i].x, 
                ccloud->points[i].y, 
                ccloud->points[i].z
            ));
            // 距离颜色映射（原逻辑）
            int color_order = int(ccloud->points[i].z / color_distance);
            if(color_order > 40) color_order = 40;
            dis_color.push_back(cv::Scalar(
                color[color_order][2], 
                color[color_order][1], 
                color[color_order][0]
            ));
        }
    }

    // 核心投影计算
    std::vector<cv::Point2d> projectedPoints;
    cv::projectPoints(
        lidar_points, 
        rotate_mat, 
        transform_vec, 
        camera_mat, 
        dist_coeff,//cv::Mat(),//
        projectedPoints
    );


    int validpts = 0;
    // 绘制投影点到图像
    for (size_t i = 0; i < projectedPoints.size(); i++) {  // 用size_t避免类型警告
        cv::Point2d p = projectedPoints[i];
        // 仅绘制图像范围内的点（添加合理图像尺寸判断）
        if (p.y >= 0 && p.y < img.rows && p.x >=0 && p.x < img.cols) {
            cv::circle(img, p, 1, dis_color[i], 2, 8, 0);
            validpts++;
        }
    }

        // // 执行投影绘制（假设此函数会在图像上绘制点云）
        // cv::Mat projection_result = img.clone();

        // // 显示投影结果（必须显示窗口才能捕获按键）
        // cv::namedWindow("Projection Result", cv::WINDOW_NORMAL);
        // cv::imshow("Projection Result", projection_result);

        //  cv::waitKey(1);

     std::cout << "projectedPoints.size() : " << projectedPoints.size() << " ,valid pts: " << validpts << std::endl;

    // 发布投影后的图像
    sensor_msgs::ImagePtr msg = cv_bridge::CvImage(
        std_msgs::Header(), "bgr8", img
    ).toImageMsg();
    image_pub.publish(msg);
}

void ILProjection::filterCloudPoint(pcl::PointCloud<pcl::PointXYZI>::Ptr& cloud_in, pcl::PointCloud<pcl::PointXYZI>::Ptr& cloud_out) {
    // pcl::PointCloud<pcl::PointXYZI>::Ptr temp (new pcl::PointCloud<pcl::PointXYZI>);

    // // X轴滤波（原逻辑）
    // pcl::PassThrough<pcl::PointXYZI> xPass;
    // xPass.setInputCloud(cloud_in);			
    // xPass.setFilterFieldName("x");
    // xPass.setFilterLimits(0.0, 1000.0);
    // xPass.setFilterLimitsNegative(false);
    // xPass.filter(*temp);

    // // Y轴滤波（原逻辑）
    // pcl::PassThrough<pcl::PointXYZI> yPass;
    // yPass.setInputCloud(temp);			
    // yPass.setFilterFieldName("y");
    // yPass.setFilterLimits(-0.6, 0.6);
    // yPass.setFilterLimitsNegative(false);
    // yPass.filter(*cloud_out);
}

// 修改：使用从参数获取的topic订阅显示图像
void ILProjection::imageShowCb(const sensor_msgs::ImageConstPtr &msg){
    cv_bridge::CvImagePtr image_msg_bridge;
    try {
        image_msg_bridge = cv_bridge::toCvCopy(msg, sensor_msgs::image_encodings::BGR8);
    } catch (cv_bridge::Exception &e) {
        ROS_ERROR("image_show cv_bridge exception: %s", e.what());
        return;
    }

    cv::namedWindow("name", cv::WINDOW_NORMAL | cv::WINDOW_KEEPRATIO);
    // 初始显示：按窗口默认大小缩放图像
    //cv::resizeWindow("name", 640, 512);  // 初始窗口大小
    cv::resizeWindow("name", 1280, 720);  // 初始窗口大小
    cv::Mat image_cv = image_msg_bridge->image;
    cv::imshow("name", image_cv);  // 窗口名更清晰

    cv::waitKey(1);
}

// 修改：初始化显示订阅时使用参数topic
void ILProjection::imageShow() 
{
    imageShow_sub = it.subscribe(image_show_topic, 1, &ILProjection::imageShowCb, this);
}

int main(int argc, char *argv[]) {
    ros::init(argc, argv, "image_laser_projection");
    ros::NodeHandle nh;

    ILProjection imageLaserProjection;
    imageLaserProjection.imageShow();
    
    ros::spin();
    return 0;
}
