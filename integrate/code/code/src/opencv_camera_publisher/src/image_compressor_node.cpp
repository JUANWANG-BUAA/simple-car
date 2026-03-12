#include <ros/ros.h>
#include <image_transport/image_transport.h>
#include <sensor_msgs/Image.h>
#include <sensor_msgs/CompressedImage.h>
#include <cv_bridge/cv_bridge.h>
#include <opencv2/opencv.hpp>
#include <vector>

class ImageCompressor {
private:
    ros::NodeHandle nh_;
    image_transport::ImageTransport it_;
    image_transport::Subscriber sub_;
    ros::Publisher compressed_pub_;
    image_transport::Publisher pub_;
    bool use_compressed_;

    std::string m_node_name;
    long cameracnt;

public:
    ImageCompressor() : it_(nh_) {
        // Get node name to create scoped parameters
        std::string node_name = ros::this_node::getName();
        m_node_name = node_name;
        cameracnt = 0;
        
        // Get topic names from parameter server with node name scope
        std::string sub_topic, pub_topic;
        bool param_success = true;
        
        if (!nh_.getParam(node_name + "/sub_topic", sub_topic)) {
            ROS_ERROR("Parameter %s/sub_topic not set in launch file", node_name.c_str());
            param_success = false;
        }
        
        if (!nh_.getParam(node_name + "/pub_topic", pub_topic)) {
            ROS_ERROR("Parameter %s/pub_topic not set in launch file", node_name.c_str());
            param_success = false;
        }
        
        // Get compression flag with default value true if not specified
        nh_.param<bool>(node_name + "/use_compressed", use_compressed_, true);

        // Shutdown if required parameters are missing
        if (!param_success) {
            ros::shutdown();
            return;
        }

        // Advertise appropriate topic based on compression setting
        if (use_compressed_) {
            compressed_pub_ = nh_.advertise<sensor_msgs::CompressedImage>(pub_topic, 1);
            ROS_INFO("Publishing compressed images to topic: %s", pub_topic.c_str());
        } else {
            pub_ = it_.advertise(pub_topic, 1);
            ROS_INFO("Publishing raw images to topic: %s", pub_topic.c_str());
        }

        // Subscribe to the input image topic
        sub_ = it_.subscribe(sub_topic, 1, &ImageCompressor::imageCallback, this);
        ROS_INFO("Subscribed to image topic: %s", sub_topic.c_str());
    }

    void imageCallback(const sensor_msgs::ImageConstPtr& msg) {

        cameracnt ++;
        std::cout << m_node_name << "  get " << cameracnt << std::endl;
        try {
            // Convert ROS image message to OpenCV format
            cv_bridge::CvImageConstPtr cv_ptr = cv_bridge::toCvShare(msg);
            cv::Mat image = cv_ptr->image;

            if (use_compressed_) {
                // Publish compressed image
                sensor_msgs::CompressedImage compressed_msg;
                compressed_msg.header = msg->header;
                
                // Configure compression parameters (JPEG format with 90% quality)
                std::vector<int> params;
                params.push_back(cv::IMWRITE_JPEG_QUALITY);
                params.push_back(90);
                
                cv::imencode(".jpg", image, compressed_msg.data, params);
                compressed_pub_.publish(compressed_msg);
            } else {
                // Publish raw image (simple forwarding in this implementation)
                pub_.publish(msg);
            }
        } catch (cv_bridge::Exception& e) {
            ROS_ERROR("cv_bridge exception: %s", e.what());
        } catch (cv::Exception& e) {
            ROS_ERROR("OpenCV exception: %s", e.what());
        }
    }
};

int main(int argc, char**argv) {
    ros::init(argc, argv, "image_compressor_node");
    ImageCompressor compressor;
    ros::spin();
    return 0;
}
