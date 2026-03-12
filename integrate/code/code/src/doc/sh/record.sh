
sleep 10

sleep 2
gnome-terminal -- bash  -c  "xhost +"
sleep 2
gnome-terminal  -- bash  -c "rm -rf ~/.ros/"
source /opt/ros/melodic/setup.bash
source /home/nvidia/Documents/camera/devel/setup.bash
sleep 3
gnome-terminal -x bash  -c "roscore;exec bash"
sleep 3
gnome-terminal  -x bash  -c "roslaunch sensorgpsstar sensorgps.launch;exec bash"
sleep 2
gnome-terminal -x bash  -c  "roslaunch opencv_camera_publisher camera_publisher.launch;exec bash"
sleep 3
gnome-terminal  -x bash  -c  "roslaunch zed_wrapper zed2.launch;exec bash"
sleep 2
gnome-terminal  -x bash  -c "roslaunch opencv_camera_publisher camera_compress.launch;exec bash"
sleep 2
gnome-terminal -x bash  -c  "roslaunch livox_ros_driver2 rviz_HAP.launch;exec bash"
sleep 5
gnome-terminal  -x bash  -c  "roslaunch kitti_recorder recorder.launch;exec bash"



