cmake_minimum_required(VERSION 2.8.3)
project(sensorgpsstar)

## Compile as C++11, supported in ROS Kinetic and newer
# add_compile_options(-std=c++11)

## Find catkin macros and libraries
## if COMPONENTS list like find_package(catkin REQUIRED COMPONENTS xyz)
## is used, also find other catkin packages
find_package(catkin REQUIRED COMPONENTS
  roscpp
  rospy
  std_msgs
  serial
  common_msgs
)


catkin_package(
#  INCLUDE_DIRS include
#  LIBRARIES sensorgpsstar
  CATKIN_DEPENDS roscpp rospy std_msgs
#  DEPENDS system_lib
serial
)

###########
## Build ##
###########

## Specify additional locations of header files
## Your package locations should be listed before other locations
include_directories(
  include ${catkin_INCLUDE_DIRS}
# include
  ${catkin_INCLUDE_DIRS}
)


add_executable(sensorgpsstar
  src/gpsparse.cpp
  #src/main.cpp
)
add_dependencies(sensorgpsstar ${${PROJECT_NAME}_EXPORTED_TARGETS}   common_msgs_gencpp ${catkin_EXPORTED_TARGETS})
target_link_libraries(sensorgpsstar
  ${catkin_LIBRARIES}
)