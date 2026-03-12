cmake_minimum_required(VERSION 3.0.2)
project(kitti_recorder)

# 设置C++14标准
set(CMAKE_CXX_STANDARD 14)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

find_package(catkin REQUIRED COMPONENTS
  roscpp
  rosbag
  message_filters
  sensor_msgs
  nav_msgs
  cv_bridge
  pcl_conversions
  pcl_ros
  tf2
  tf2_ros
  common_msgs  # 添加对common_msg的依赖
)

find_package(OpenCV REQUIRED)
find_package(PCL REQUIRED)

catkin_package(
  INCLUDE_DIRS include
  LIBRARIES kitti_recorder
  CATKIN_DEPENDS roscpp message_filters sensor_msgs nav_msgs cv_bridge pcl_conversions 
)

include_directories(
  include
  ${catkin_INCLUDE_DIRS}
  ${OpenCV_INCLUDE_DIRS}
  ${PCL_INCLUDE_DIRS}
)

# 添加新的可执行文件
add_executable(kitti_recorder_updated_node
  src/kitti_recorder_updated.cpp
  src/main_updated.cpp
)

add_dependencies(kitti_recorder_updated_node ${${PROJECT_NAME}_EXPORTED_TARGETS}   common_msgs_gencpp ${catkin_EXPORTED_TARGETS})


target_link_libraries(kitti_recorder_updated_node
  ${catkin_LIBRARIES}
  ${OpenCV_LIBRARIES}
  ${PCL_LIBRARIES}
  boost_system boost_filesystem
)

