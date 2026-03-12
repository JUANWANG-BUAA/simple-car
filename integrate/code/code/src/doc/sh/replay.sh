


gnome-terminal -- bash  -c  "xhost +"
sleep 2
gnome-terminal  -- bash  -c "rm -rf ~/.ros/"
source /opt/ros/melodic/setup.bash
source /home/nvidia/Documents/camera/devel/setup.bash
sleep 1
gnome-terminal -x bash  -c "roscore;exec bash"
sleep 1
gnome-terminal  -x bash  -c  "rqt_bag;exec bash"
sleep 1
gnome-terminal  -x bash  -c  "roslaunch livox_ros_driver2 show.launch;exec bash"


