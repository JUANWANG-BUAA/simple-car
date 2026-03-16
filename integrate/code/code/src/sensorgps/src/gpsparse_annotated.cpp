/**
 * @file gpsparse_annotated.cpp
 * @brief GPS/IMU传感器驱动节点 - 解析串口数据并发布ROS消息
 * 
 * 【模块功能】
 * 本节点负责从串口读取GPS/IMU组合导航设备的数据，解析NMEA-like协议，
 * 发布自定义消息（common_msgs/sensorgps）和标准ROS消息（NavSatFix、Imu）。
 * 
 * 【数据协议说明】
 * 设备输出两种数据帧：
 * 1. $GHFPD帧：包含位置、速度、姿态信息（GPS周、时间、航向、俯仰、横滚、经纬度等）
 * 2. $GHIMU帧：包含原始IMU数据（陀螺仪、加速度计）
 * 
 * 【时间戳处理】
 * 使用ros::Time::now()作为消息时间戳，表示数据被解析的时刻。
 * 注意：这里不使用GPS时间作为ROS时间戳，因为：
 * 1. ROS系统通常使用本地系统时间
 * 2. GPS时间可能与系统时间有偏差
 * 3. 所有传感器统一使用ros::Time::now()便于时间对齐
 * 
 * 【在数据采集系统中的角色】
 * 1. 导航数据采集端
 * 2. 发布/sensorgps话题，被kitti_recorder订阅
 * 3. 同时发布标准ROS消息，兼容其他ROS导航包
 */

#include <ros/ros.h>
#include <serial/serial.h>
#include <sensor_msgs/NavSatFix.h>
#include <sensor_msgs/Imu.h>
#include <common_msgs/sensorgps.h>
#include <iostream>
#include <sstream>
#include <vector>
#include <cstring>
#include <stdexcept>
#include <algorithm>

// 全局变量（用于特定业务逻辑）
bool loopsave = false;
int last_roadattr = -1;
double mile = 0.0;

/**
 * @struct sGpsPoint
 * @brief GPS位置与姿态数据结构
 * 
 * 【数据字段】
 * 包含位置（经纬度海拔）、姿态（航向俯仰横滚）、
 * 速度、加速度、角速度等完整导航信息
 */
struct sGpsPoint {
    double lon = 0.0;        // 经度（度）
    double lat = 0.0;        // 纬度（度）
    double alt = 0.0;        // 海拔（米）
    int roadtype = 0;        // 道路类型
    int lanetype = 0;        // 车道类型
    double heading = 0.0;    // 航向角（度，0-360）
    double pitch = 0.0;      // 俯仰角（度）
    double roll = 0.0;       // 横滚角（度）
    double pitchrate = 0.0;  // 俯仰角速度（度/秒）
    double rollrate = 0.0;   // 横滚角速度（度/秒）
    double yawrate = 0.0;    // 偏航角速度（度/秒）
    double accx = 0.0;       // X轴加速度（m/s²）
    double accy = 0.0;       // Y轴加速度（m/s²）
    double accz = 0.0;       // Z轴加速度（m/s²）
    double vnspeed = 0.0;    // 北向速度（m/s）
    double vespeed = 0.0;    // 东向速度（m/s）
    double velocity = 0.0;   // 速度（km/h）
    int status = 0;          // RTK状态（0=无 fix，1=单点，2=DGPS，4=RTK固定解，5=RTK浮点解）
    int rawstatus = 0;       // 原始状态
    int satenum = 0;         // 卫星数量
    double gpstime = 0.0;    // GPS时间（周内秒）
    double timestamp = 0.0;  // 时间戳
    bool isvalid = false;    // 数据有效性
    double yaw = 0.0;        // 偏航角（与heading相同）
};

/**
 * @struct ImuData
 * @brief IMU原始数据结构
 * 
 * 【数据字段】
 * 包含原始陀螺仪和加速度计数据，以及温度信息
 */
struct ImuData {
    int gps_week = 0;        // GPS周数（从1980年1月6日开始计数）
    double gps_time = 0.0;   // GPS周内时间（秒）
    double gyro_x = 0.0;     // X轴角速度（rad/s）
    double gyro_y = 0.0;     // Y轴角速度（rad/s）
    double gyro_z = 0.0;     // Z轴角速度（rad/s）
    double acc_x = 0.0;      // X轴加速度（m/s²）
    double acc_y = 0.0;      // Y轴加速度（m/s²）
    double acc_z = 0.0;      // Z轴加速度（m/s²）
    double temperature = 0.0;// 温度（摄氏度）
};

/**
 * @struct AddAttr
 * @brief 附加属性结构（预留扩展）
 */
struct AddAttr {
    int dummy = 0;
};

/**
 * @struct Point2D
 * @brief 2D点结构（用于特定计算）
 */
struct Point2D {
    double x = 0.0;
    double y = 0.0;
    double lon = 0.0;
    double lat = 0.0;
};

/**
 * @class gpsparse
 * @brief GPS/IMU数据解析与发布类
 * 
 * 【工作流程】
 * 1. 初始化：打开串口，创建发布者
 * 2. 主循环：从串口读取数据 -> 帧分割 -> 解析 -> 发布
 * 3. 数据流：串口字节流 -> 帧缓存 -> 解析器 -> ROS消息
 * 
 * 【帧解析机制】
 * 使用状态机方式解析连续字节流：
 * - 查找帧头（$GHFPD或$GHIMU）
 * - 提取完整帧（到下一个帧头或校验符*）
 * - 根据帧类型调用对应解析函数
 * - 当两种帧都解析完成后，发布组合消息
 */
class gpsparse {
private:
    // ROS相关
    ros::NodeHandle nh_;              // 节点句柄
    serial::Serial ser_;              // 串口对象
    ros::Publisher pub_;              // 自定义sensorgps消息发布者
    ros::Publisher gps_pub_;          // 标准NavSatFix消息发布者
    ros::Publisher imu_pub_;          // 标准Imu消息发布者

    // 配置参数
    int baudrate_;                    // 串口波特率
    std::string serialport_;          // 串口设备路径（如/dev/ttyUSB0）
    int runningmode_ = 0;             // 运行模式（0-dpcar）
    int isSaveFile_ = 1;              // 是否保存文件
    int loopFrep_ = 10;               // 循环频率
    int isdebug_ = 1;                 // 调试模式
    bool bdebug_ = 1;                 // 调试标志
    std::string savePath_;            // 保存路径
    std::string updatelog_ = "null";  // 更新日志
    FILE* fp_ = NULL;                 // 文件指针

    // 数据解析相关
    sGpsPoint rp_;                    // GPS数据缓存
    ImuData imu_data_;                // IMU数据缓存
    sGpsPoint lastRp_;                // 上一帧GPS数据（用于计算）
    AddAttr addattr_;                 // 附加属性
    static const int TEMP_BUFFER_SIZE = 2048;  // 临时缓冲区大小
    unsigned char TempDataArray_[TEMP_BUFFER_SIZE];  // 帧数据缓冲区
    int ReceiverCurrentByteCount_ = 0;// 当前帧字节数
    int sendCount_ = 0;               // 发送计数器（控制发布频率）

    // 帧分割相关
    std::vector<unsigned char> data_buffer_;  // 全局数据缓存
    const std::string frame_header_ghfpd_ = "$GHFPD";  // GHFPD帧头
    const std::string frame_header_ghimu_ = "$GHIMU";  // GHIMU帧头
    size_t last_header_pos_ = std::string::npos;  // 上一帧头位置

public:
    /**
     * @brief 构造函数 - 初始化串口和发布者
     * 
     * 【初始化流程】
     * 1. 从ROS参数服务器读取串口配置
     * 2. 初始化数据缓存
     * 3. 创建ROS发布者
     * 4. 打开并配置串口
     */
    gpsparse(ros::NodeHandle nh) : nh_(nh) {
        // 读取参数（串口配置必须通过参数设置）
        std::string node_name = ros::this_node::getName();
        if (!nh_.getParam(node_name + "/baudrate", baudrate_)) {
            ROS_ERROR("Missing parameter: %s/baudrate", node_name.c_str());
            throw std::runtime_error("Baudrate parameter missing");
        }
        if (!nh_.getParam(node_name + "/serialport", serialport_)) {
            ROS_ERROR("Missing parameter: %s/serialport", node_name.c_str());
            throw std::runtime_error("Serialport parameter missing");
        }
        nh_.param(node_name + "/isdebug", isdebug_, 1);

        // 打印参数
        ROS_INFO("=== GPS Parser Parameters ===");
        ROS_INFO("Baudrate: %d", baudrate_);
        ROS_INFO("Serial Port: %s", serialport_.c_str());
        ROS_INFO("Debug Mode: %d", isdebug_);
        ROS_INFO("============================");

        // 初始化数据缓存
        memset(&rp_, 0, sizeof(rp_));
        memset(&lastRp_, 0, sizeof(lastRp_));
        memset(&imu_data_, 0, sizeof(imu_data_));
        memset(TempDataArray_, 0, sizeof(TempDataArray_));

        // 创建发布者
        /**
         * 【发布的话题】
         * 1. /sensorgps (common_msgs/sensorgps): 自定义组合消息
         *    包含完整的GPS+IMU数据，被kitti_recorder订阅
         * 
         * 2. /gps/fix (sensor_msgs/NavSatFix): 标准GPS消息
         *    兼容ROS导航栈，可被rviz等工具显示
         * 
         * 3. /imu/data (sensor_msgs/Imu): 标准IMU消息
         *    兼容ROS导航栈，可用于姿态估计、滤波等
         */
        pub_ = nh_.advertise<common_msgs::sensorgps>("/sensorgps", 1);
        gps_pub_ = nh_.advertise<sensor_msgs::NavSatFix>("/gps/fix", 10);
        imu_pub_ = nh_.advertise<sensor_msgs::Imu>("/imu/data", 10);

        // 初始化串口
        if (runningmode_ == 0) {
            try {
                ser_.setPort(serialport_);
                ser_.setBaudrate(baudrate_);
                serial::Timeout to = serial::Timeout::simpleTimeout(1000);
                ser_.setTimeout(to);
                ser_.open();
            } catch (serial::IOException& e) {
                ROS_FATAL("Failed to open serial port: %s", e.what());
                throw std::runtime_error("Serial port open failed");
            }
            if (ser_.isOpen()) {
                ROS_INFO("Serial port initialized: %s", serialport_.c_str());
            } else {
                ROS_FATAL("Serial port not open");
                throw std::runtime_error("Serial port not open");
            }
        }
    }

    /**
     * @brief 主循环 - 持续读取和解析串口数据
     * 
     * 【循环频率】200Hz
     * 高频循环确保不丢失串口数据（即使GPS输出频率只有10-100Hz）
     */
    void run() {
        ros::Rate rate(200);  // 200Hz循环
        while (ros::ok() && ser_.isOpen()) {
            ros::spinOnce();
            naviColKernel();  // 读取串口数据
            rate.sleep();
        }
    }

private:
    /**
     * @brief 串口数据读取
     * 
     * 【处理流程】
     * 1. 检查串口是否有可用数据
     * 2. 读取所有可用数据
     * 3. 传递给receiveData进行帧解析
     */
    void naviColKernel() {
        if (ser_.available() == 0) return;

        std::string recvstr = ser_.read(ser_.available());
        int len = recvstr.size();

        if (isdebug_) 
        {
            std::cout << "str: " << recvstr << std::endl;
        }

        const int bufsize = 1000;
        if (len > 0 && len < bufsize) {
            unsigned char revbuf[bufsize] = {0};
            memcpy(revbuf, recvstr.data(), len);
            receiveData(revbuf, len);
        }
    }

    /**
     * @brief 接收并解析串口数据
     * 
     * 【帧分割算法】
     * 1. 将新数据追加到全局缓存
     * 2. 在缓存中查找帧头（$GHFPD或$GHIMU）
     * 3. 当找到新帧头时，提取上一帧数据
     * 4. 根据帧头类型调用对应解析函数
     * 5. 清理已处理的缓存数据
     * 
     * 【示例数据流】
     * 输入：$GHFPD,1234,...*XX\r\n$GHIMU,5678,...*YY\r\n$GHFPD,...
     * 提取：[$GHFPD,1234,...*XX] -> 解析GHFPD
     *       [$GHIMU,5678,...*YY] -> 解析GHIMU
     */
    void receiveData(unsigned char* str, int len) {
        // 1. 追加新数据到全局缓存
        data_buffer_.insert(data_buffer_.end(), str, str + len);

        // 2. 循环查找并解析帧
        while (true) {
            // 查找帧头的起始位置（从上次处理的末尾开始）
            size_t search_start = (last_header_pos_ == std::string::npos) ? 0 : (last_header_pos_ + 1);
            if (search_start >= data_buffer_.size()) {
                break;  // 超出缓存范围，退出
            }

            // 查找$GHFPD帧头
            size_t pos_ghfpd = std::string::npos;
            auto it_ghfpd = std::search(
                data_buffer_.begin() + search_start,
                data_buffer_.end(),
                frame_header_ghfpd_.begin(),
                frame_header_ghfpd_.end()
            );
            if (it_ghfpd != data_buffer_.end()) {
                pos_ghfpd = std::distance(data_buffer_.begin(), it_ghfpd);
            }

            // 查找$GHIMU帧头
            size_t pos_ghimu = std::string::npos;
            auto it_ghimu = std::search(
                data_buffer_.begin() + search_start,
                data_buffer_.end(),
                frame_header_ghimu_.begin(),
                frame_header_ghimu_.end()
            );
            if (it_ghimu != data_buffer_.end()) {
                pos_ghimu = std::distance(data_buffer_.begin(), it_ghimu);
            }

            // 取最早出现的帧头
            size_t current_pos = std::min(pos_ghfpd, pos_ghimu);
            if (current_pos == std::string::npos) {
                // 清理冗余缓存（避免内存无限增长）
                if (data_buffer_.size() > TEMP_BUFFER_SIZE) {
                    data_buffer_.erase(data_buffer_.begin(), data_buffer_.begin() + search_start);
                }
                break;
            }

            // 3. 解析上一帧（如果存在有效帧）
            if (last_header_pos_ != std::string::npos) {
                // 帧长度 = 当前帧头位置 - 上一帧头位置
                size_t frame_len = current_pos - last_header_pos_;
                if (frame_len > 0 && frame_len < TEMP_BUFFER_SIZE) {
                    // 复制帧数据到临时缓冲区
                    memcpy(TempDataArray_, &data_buffer_[last_header_pos_], frame_len);
                    ReceiverCurrentByteCount_ = frame_len;

                    // 根据帧头解析
                    std::string header(reinterpret_cast<char*>(&data_buffer_[last_header_pos_]), 6);
                    if (header == frame_header_ghfpd_) {
                        parseGpfpd();
                        sendCount_ = (sendCount_ + 1) % 2;
                    } else if (header == frame_header_ghimu_) {
                        parseGhimu();
                        sendCount_ = (sendCount_ + 1) % 2;
                    }

                    // 当两种帧都解析完成后，发布消息
                    // sendCount_控制发布频率（每解析2帧发布1次）
                    if (sendCount_ == 1) {
                        publishMsg(rp_, imu_data_);
                    }
                }
            }

            // 4. 更新帧头位置，并删除已处理的缓存
            last_header_pos_ = current_pos;
            data_buffer_.erase(data_buffer_.begin(), data_buffer_.begin() + current_pos);
            last_header_pos_ = 0;  // 因为缓存已被截断，当前帧头位置变为0
        }
    }  

    /**
     * @brief 解析$GHFPD帧（GPS位置与姿态数据）
     * 
     * 【帧格式示例】
     * $GHFPD,week,time,heading,pitch,roll,lat,lon,alt,ve,vn,vu,baseline,status,satenum,*CS\r\n
     * 
     * 【字段说明】
     * week: GPS周数
     * time: GPS周内秒
     * heading: 航向角（度）
     * pitch: 俯仰角（度）
     * roll: 横滚角（度）
     * lat: 纬度（度）
     * lon: 经度（度）
     * alt: 海拔（米）
     * ve: 东向速度（m/s）
     * vn: 北向速度（m/s）
     * vu: 天向速度（m/s）
     * baseline: 基线长度
     * status: 定位状态
     * satenum: 卫星数量
     * CS: 校验和
     */
    void parseGpfpd() {
        int strnum = 0;
        std::string temp;
        double lon = 0, lat = 0, alt = 0;
        double eastspeed = 0, northspeed = 0;

        for (int i = 0; i < ReceiverCurrentByteCount_; ++i) {
            if (TempDataArray_[i] == ',') {
                strnum++;
                std::stringstream stream(temp);
                switch (strnum) {
                    case 4:  // 第4个逗号：heading
                        stream >> rp_.heading;
                        break;
                    case 5:  // 第5个逗号：pitch
                        stream >> rp_.pitch;
                        break;
                    case 6:  // 第6个逗号：roll
                        stream >> rp_.roll;
                        break;
                    case 7:  // 第7个逗号：lat
                        stream >> lat;
                        rp_.lat = lat;
                        break;
                    case 8:  // 第8个逗号：lon
                        stream >> lon;
                        rp_.lon = lon;
                        break;
                    case 9:  // 第9个逗号：alt
                        stream >> alt;
                        rp_.alt = alt;
                        break;
                    case 10: // 第10个逗号：eastspeed
                        stream >> eastspeed;
                        break;
                    case 11: // 第11个逗号：northspeed
                        stream >> northspeed;
                        // 计算合速度（km/h）
                        rp_.velocity = sqrt(eastspeed*eastspeed + northspeed*northspeed) * 3.6;
                        break;
                    case 14: // 第14个逗号：satenum
                        stream >> rp_.satenum;
                        break;
                    default:
                        break;
                }
                temp.clear();
            } else if (TempDataArray_[i] == '*') {
                // 解析状态（*前的字段）
                rp_.status = std::stoi(temp);
                temp.clear();
                break;  // 遇到*停止解析
            } else {
                temp += TempDataArray_[i];
            }
        }
    }

    /**
     * @brief 解析$GHIMU帧（IMU原始数据）
     * 
     * 【帧格式示例】
     * $GHIMU,week,time,gyro_x,gyro_y,gyro_z,acc_x,acc_y,acc_z,temperature,*CS\r\n
     * 
     * 【字段说明】
     * week: GPS周数
     * time: GPS周内秒
     * gyro_x/y/z: 陀螺仪三轴角速度（rad/s）
     * acc_x/y/z: 加速度计三轴加速度（m/s²）
     * temperature: 温度（摄氏度）
     */
    void parseGhimu() {
        int strnum = 0;
        std::string temp;
        std::stringstream stream;

        for (int i = 0; i < ReceiverCurrentByteCount_; ++i) {
            if (TempDataArray_[i] == ',' || TempDataArray_[i] == '*') {
                strnum++;
                stream.clear();
                stream.str(temp);
                switch (strnum) {
                    case 2:  // 第2个逗号：GPSWeek
                        stream >> imu_data_.gps_week;
                        break;
                    case 3:  // 第3个逗号：GPSTime
                        stream >> imu_data_.gps_time;
                        break;
                    case 4:  // 第4个逗号：GyroX
                        stream >> imu_data_.gyro_x;
                        break;
                    case 5:  // 第5个逗号：GyroY
                        stream >> imu_data_.gyro_y;
                        break;
                    case 6:  // 第6个逗号：GyroZ
                        stream >> imu_data_.gyro_z;
                        break;
                    case 7:  // 第7个逗号：AccX
                        stream >> imu_data_.acc_x;
                        break;
                    case 8:  // 第8个逗号：AccY
                        stream >> imu_data_.acc_y;
                        break;
                    case 9:  // 第9个逗号：AccZ
                        stream >> imu_data_.acc_z;
                        break;
                    case 10: // 第10个逗号：Temp
                        stream >> imu_data_.temperature;
                        break;
                    default:
                        break;
                }
                temp.clear();
                if (TempDataArray_[i] == '*') break;  // 遇到*停止
            } else {
                temp += TempDataArray_[i];
            }
        }
    }

    /**
     * @brief 发布ROS消息
     * 
     * 【发布的消息】
     * 1. common_msgs/sensorgps: 自定义组合消息
     *    包含完整的GPS+IMU数据，被kitti_recorder订阅用于KITTI格式保存
     * 
     * 2. sensor_msgs/NavSatFix: 标准GPS消息
     *    包含位置信息，兼容ROS导航栈
     * 
     * 3. sensor_msgs/Imu: 标准IMU消息
     *    包含姿态和加速度信息，兼容ROS导航栈
     * 
     * 【时间戳设置】
     * 所有消息使用相同的header.stamp = ros::Time::now()
     * 这确保了与其他传感器数据的时间对齐
     */
    void publishMsg(const sGpsPoint& gps_data, const ImuData& imu_data) {
        // 获取当前ROS时间作为消息时间戳
        ros::Time current_time = ros::Time::now();

        // 1. 发布自定义sensorgps消息
        common_msgs::sensorgps msg;
        msg.header.stamp = current_time;
        msg.header.frame_id = "fusion_sensor";

        // GPS数据
        msg.lon = gps_data.lon;
        msg.lat = gps_data.lat;
        msg.alt = gps_data.alt;
        msg.heading = gps_data.heading;
        msg.pitch = gps_data.pitch;
        msg.roll = gps_data.roll;
        msg.velocity = gps_data.velocity / 3.6;  // km/h -> m/s
        msg.status = gps_data.status;
        msg.satenum = gps_data.satenum;

        // IMU数据
        msg.angular_velocity_x = imu_data.gyro_x;
        msg.angular_velocity_y = imu_data.gyro_y;
        msg.angular_velocity_z = imu_data.gyro_z;
        msg.linear_acceleration_x = imu_data.acc_x;
        msg.linear_acceleration_y = imu_data.acc_y;
        msg.linear_acceleration_z = imu_data.acc_z;

        pub_.publish(msg);

        // 2. 发布标准NavSatFix消息
        sensor_msgs::NavSatFix fix_msg;
        fix_msg.header = msg.header;
        fix_msg.latitude = gps_data.lat;
        fix_msg.longitude = gps_data.lon;
        fix_msg.altitude = gps_data.alt;
        fix_msg.status.status = gps_data.status;
        gps_pub_.publish(fix_msg);

        // 3. 发布标准Imu消息
        sensor_msgs::Imu imu_msg;
        imu_msg.header = msg.header;
        imu_msg.angular_velocity.x = imu_data.gyro_x;
        imu_msg.angular_velocity.y = imu_data.gyro_y;
        imu_msg.angular_velocity.z = imu_data.gyro_z;
        imu_msg.linear_acceleration.x = imu_data.acc_x;
        imu_msg.linear_acceleration.y = imu_data.acc_y;
        imu_msg.linear_acceleration.z = imu_data.acc_z;
        imu_msg.orientation_covariance[0] = -1;  // 姿态未提供（使用协方差矩阵标记）
        imu_pub_.publish(imu_msg);

        // 打印调试信息
        ROS_INFO("Published: lon=%.6f, lat=%.6f, heading=%.1f, status=%d",
                 gps_data.lon, gps_data.lat, gps_data.heading, gps_data.status);
    }
};

/**
 * @brief 主函数 - GPS解析节点入口
 * 
 * 【节点名称】gps_parser
 * 【发布话题】
 * - /sensorgps (common_msgs/sensorgps) - 自定义组合消息
 * - /gps/fix (sensor_msgs/NavSatFix) - 标准GPS消息
 * - /imu/data (sensor_msgs/Imu) - 标准IMU消息
 * 
 * 【在数据采集系统中的位置】
 * 本节点与相机节点并行运行：
 * 
 * gpsparse -> /sensorgps  \
 *                          -> kitti_recorder (时间同步)
 * CameraPublisher -> /camera/...            -> KITTI格式保存
 */
int main(int argc, char**argv) {
    try {
        ros::init(argc, argv, "gps_parser");
        ros::NodeHandle nh("~");
        gpsparse parser(nh);
        parser.run();
    } catch (const std::exception& e) {
        ROS_FATAL("Error: %s", e.what());
        return 1;
    }
    return 0;
}
