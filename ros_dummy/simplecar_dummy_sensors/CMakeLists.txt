cmake_minimum_required(VERSION 3.0.2)
project(simplecar_dummy_sensors)

find_package(catkin REQUIRED)

catkin_package()

catkin_install_python(PROGRAMS
  scripts/dummy_camera_node.py
  scripts/dummy_camera_compress_node.py
  scripts/dummy_gps_node.py
  scripts/dummy_health_node.py
  scripts/dummy_livox_node.py
  scripts/dummy_zed_node.py
  DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION}
)

install(DIRECTORY launch/
  DESTINATION ${CATKIN_PACKAGE_SHARE_DESTINATION}/launch
)
