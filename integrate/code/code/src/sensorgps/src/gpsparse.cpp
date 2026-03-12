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

#include <algorithm>  // 新增：包含算法库，提供std::find

// 全局变量（保持原始逻辑）
bool loopsave = false;
int last_roadattr = -1;
double mile = 0.0;

// 数据结构体定义
struct sGpsPoint {
    double lon = 0.0;        // 经度
    double lat = 0.0;        // 纬度
    double alt = 0.0;        // 高度
    int roadtype = 0;        // 道路类型
    int lanetype = 0;        // 车道类型
    double heading = 0.0;    // 航向角
    double pitch = 0.0;      // 俯仰角
    double roll = 0.0;       // 横滚角
    double pitchrate = 0.0;  // 俯仰角速度
    double rollrate = 0.0;   // 横滚角速度
    double yawrate = 0.0;    // 偏航角速度
    double accx = 0.0;       // X轴加速度
    double accy = 0.0;       // Y轴加速度
    double accz = 0.0;       // Z轴加速度
    double vnspeed = 0.0;    // 北向速度
    double vespeed = 0.0;    // 东向速度
    double velocity = 0.0;   // 速度 (km/h)
    int status = 0;          // RTK状态
    int rawstatus = 0;       // 原始状态
    int satenum = 0;         // 卫星数量
    double gpstime = 0.0;    // GPS时间
    double timestamp = 0.0;  // 时间戳
    bool isvalid = false;    // 数据有效性
    double yaw = 0.0;        // 偏航角
};

struct ImuData {
    int gps_week = 0;        // GPS周
    double gps_time = 0.0;   // GPS时间
    double gyro_x = 0.0;     // X轴角速度 (rad/s)
    double gyro_y = 0.0;     // Y轴角速度 (rad/s)
    double gyro_z = 0.0;     // Z轴角速度 (rad/s)
    double acc_x = 0.0;      // X轴加速度 (m/s²)
    double acc_y = 0.0;      // Y轴加速度 (m/s²)
    double acc_z = 0.0;      // Z轴加速度 (m/s²)
    double temperature = 0.0;// 温度
};

struct AddAttr {
    int dummy = 0;  // 预留附加属性
};

struct Point2D {
    double x = 0.0;
    double y = 0.0;
    double lon = 0.0;
    double lat = 0.0;
};

class gpsparse {
private:
    ros::NodeHandle nh_;
    serial::Serial ser_;              // 串口对象
    ros::Publisher pub_;              // 自定义消息发布者
    ros::Publisher gps_pub_;          // NavSatFix发布者
    ros::Publisher imu_pub_;          // Imu发布者

    // 配置参数
    int baudrate_;                    // 波特率
    std::string serialport_;          // 串口路径
    int runningmode_ = 0;             // 运行模式（0-dpcar）
    int isSaveFile_ = 1;              // 是否保存文件
    int loopFrep_ = 10;               // 循环频率
    int isdebug_ = 1;                 // 调试模式
    bool bdebug_ = 1;                 // 调试标志
    std::string savePath_;            // 保存路径
    std::string updatelog_ = "null";  // 更新日志
    FILE* fp_ = NULL;                 // 文件指针

    // 数据解析相关
    sGpsPoint rp_;                    // GPS数据
    ImuData imu_data_;                // IMU数据
    sGpsPoint lastRp_;                // 上一帧GPS数据
    AddAttr addattr_;                 // 附加属性
    static const int TEMP_BUFFER_SIZE = 2048;  // 增大临时缓冲区
    unsigned char TempDataArray_[TEMP_BUFFER_SIZE];  // 避免溢出
    int ReceiverCurrentByteCount_ = 0;// 缓存计数
    int sendCount_ = 0;               // 发送计数

    // 帧分割相关
    std::vector<unsigned char> data_buffer_;  // 全局缓存
    const std::string frame_header_ghfpd_ = "$GHFPD";  // GHFPD帧头
    const std::string frame_header_ghimu_ = "$GHIMU";  // GHIMU帧头
    size_t last_header_pos_ = std::string::npos;  // 上一帧头位置

public:
    gpsparse(ros::NodeHandle nh) : nh_(nh) {
        // 读取参数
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

        // 初始化数据
        memset(&rp_, 0, sizeof(rp_));
        memset(&lastRp_, 0, sizeof(lastRp_));
        memset(&imu_data_, 0, sizeof(imu_data_));
        memset(TempDataArray_, 0, sizeof(TempDataArray_));

        // 创建发布者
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

    void run() {
        ros::Rate rate(200);  // 200Hz循环
        while (ros::ok() && ser_.isOpen()) {
            ros::spinOnce();
            naviColKernel();
            rate.sleep();
        }
    }

private:
    // 串口数据读取
    void naviColKernel() {
        if (ser_.available() == 0) return;

        std::string recvstr = ser_.read(ser_.available());
        int len = recvstr.size();

       

        if (isdebug_) 
        {
            std::cout << "str: " << recvstr << std::endl;
            //ROS_DEBUG("Received data (len: %d): %s", len, recvstr.c_str());
        }

        const int bufsize = 1000;
        if (len > 0 && len < bufsize) {
            unsigned char revbuf[bufsize] = {0};
            memcpy(revbuf, recvstr.data(), len);
            receiveData(revbuf, len);
        }
    }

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
                // 清理冗余缓存（只保留未处理的数据，避免内存增长）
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

                    // 发布消息
                    if (sendCount_ == 1) {
                        publishMsg(rp_, imu_data_);
                    }
                }
            }

            // 4. 更新帧头位置，并删除已处理的缓存（关键修复）
            last_header_pos_ = current_pos;
            // 移除[0, current_pos)的已处理数据，减少后续查找负担
            data_buffer_.erase(data_buffer_.begin(), data_buffer_.begin() + current_pos);
            last_header_pos_ = 0;  // 因为缓存已被截断，当前帧头位置变为0
        }
    }  



    // 解析$GHFPD帧（保持原始逗号顺序）
    void parseGpfpd() {
        int strnum = 0;
        std::string temp;
        double lon = 0, lat = 0, alt = 0;
        double eastspeed = 0, northspeed = 0;
        //std::cout << " gpfpd, ReceiverCurrentByteCount_:  " << ReceiverCurrentByteCount_ <<std::endl;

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
               //// std::cout << "temp:  ------" << temp << std::endl;
                temp.clear();
                break;  // 遇到*停止解析
            } else {
                temp += TempDataArray_[i];
            }
        }
    }

    // 解析$GHIMU帧（保持原始逗号顺序）
    void parseGhimu() {
        int strnum = 0;
        std::string temp;
        std::stringstream stream;

        // std::cout << " ghimu, ReceiverCurrentByteCount_:  " << ReceiverCurrentByteCount_ <<std::endl;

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

    // 发布消息
    void publishMsg(const sGpsPoint& gps_data, const ImuData& imu_data) {
        common_msgs::sensorgps msg;
        msg.header.stamp = ros::Time::now();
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

        // 发布NavSatFix
        sensor_msgs::NavSatFix fix_msg;
        fix_msg.header = msg.header;
        fix_msg.latitude = gps_data.lat;
        fix_msg.longitude = gps_data.lon;
        fix_msg.altitude = gps_data.alt;
        fix_msg.status.status = gps_data.status;
        gps_pub_.publish(fix_msg);

        // 发布Imu
        sensor_msgs::Imu imu_msg;
        imu_msg.header = msg.header;
        imu_msg.angular_velocity.x = imu_data.gyro_x;
        imu_msg.angular_velocity.y = imu_data.gyro_y;
        imu_msg.angular_velocity.z = imu_data.gyro_z;
        imu_msg.linear_acceleration.x = imu_data.acc_x;
        imu_msg.linear_acceleration.y = imu_data.acc_y;
        imu_msg.linear_acceleration.z = imu_data.acc_z;
        imu_msg.orientation_covariance[0] = -1;  // 姿态未提供
        imu_pub_.publish(imu_msg);

        //if (isdebug_) 
        {
            ROS_INFO("Published: lon=%.6f, lat=%.6f, heading=%.1f, status=%d",
                     gps_data.lon, gps_data.lat, gps_data.heading, gps_data.status);
        }
    }
};

// 主函数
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