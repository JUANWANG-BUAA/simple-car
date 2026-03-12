cmake_minimum_required(VERSION 3.0.2)
project(opencv_camera_publisher)

find_package(catkin REQUIRED COMPONENTS
  roscpp
  std_msgs
  sensor_msgs
  image_transport
  cv_bridge
)

find_package(OpenCV REQUIRED)

catkin_package(
  INCLUDE_DIRS include
  LIBRARIES ${PROJECT_NAME}
  CATKIN_DEPENDS roscpp std_msgs sensor_msgs image_transport cv_bridge
)

include_directories(
  include
  ${catkin_INCLUDE_DIRS}
  ${OpenCV_INCLUDE_DIRS}
)

add_executable(camera_publisher_node src/camera_publisher.cpp)
target_link_libraries(camera_publisher_node
  ${catkin_LIBRARIES}
  ${OpenCV_LIBS}
)

install(TARGETS camera_publisher_node
  RUNTIME DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION}
)

install(DIRECTORY launch
  DESTINATION ${CATKIN_PACKAGE_SHARE_DESTINATION}
)


add_executable(camera_compress_node src/image_compressor_node.cpp)
target_link_libraries(camera_compress_node
  ${catkin_LIBRARIES}
  ${OpenCV_LIBS}
)

add_executable(zed_compressed_splitter src/zed2.cpp)
target_link_libraries(zed_compressed_splitter
  ${catkin_LIBRARIES}
  ${OpenCV_LIBS}
)