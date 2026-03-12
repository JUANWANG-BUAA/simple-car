#include <ros/ros.h>
#include <sensor_msgs/CompressedImage.h>
#include <sensor_msgs/Image.h>
#include <cv_bridge/cv_bridge.h>


ros::Publisher pub;

void compressedImageCallback(const sensor_msgs::CompressedImageConstPtr& msg)
{
    cv_bridge::CvImagePtr cv_ptr;
    try
    {
        cv_ptr = cv_bridge::toCvCopy(msg, sensor_msgs::image_encodings::BGR8);
    }
    catch (cv_bridge::Exception& e)
    {
        ROS_ERROR("cv_bridge exception: %s", e.what());
        return;
    }

    sensor_msgs::ImagePtr image_msg = cv_ptr->toImageMsg();
    image_msg->header = msg->header;

    pub.publish(image_msg);
}

int main(int argc, char** argv)
{
    ros::init(argc, argv, "compressed_to_image");
    ros::NodeHandle nh;

    std::string node_name = ros::this_node::getName(); //获取节点名称 

    std::string subtopic = "/gmsl_camera/dev/video2/";
    std::string pubtopic = "/usb_cam0/image_raw";
	nh.param(node_name+"/subtopic",subtopic,subtopic); 
    nh.param(node_name+"/pubtopic",pubtopic,pubtopic); 

    ros::Subscriber sub = nh.subscribe(subtopic, 1, compressedImageCallback);
    pub = nh.advertise<sensor_msgs::Image>(pubtopic, 1);

    ros::spin();

    return 0;
}

