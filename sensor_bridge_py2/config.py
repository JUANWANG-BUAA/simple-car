#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Runtime configuration for the Python 2 sensor bridge.
"""

import os


DEFAULT_WORKSPACE = "/home/nvidia/Documents/camera/src"
DEFAULT_BAG_PATH = "/home/nvidia/Documents/camera/kitti_data"
DEFAULT_ROS_PATH = "/opt/ros/melodic/setup.bash"


def load_bridge_config():
    return {
        "workspace": os.environ.get("SIMPLECAR_SENSOR_WORKSPACE", DEFAULT_WORKSPACE),
        "bag_path": os.environ.get("SIMPLECAR_SENSOR_BAG_PATH", DEFAULT_BAG_PATH),
        "ros_path": os.environ.get("SIMPLECAR_SENSOR_ROS_PATH", DEFAULT_ROS_PATH),
        "ros_master_uri": os.environ.get("ROS_MASTER_URI", "http://127.0.0.1:11311"),
    }
