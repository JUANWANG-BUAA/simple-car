#!/usr/bin/env python3
from __future__ import annotations
from typing import Any
import argparse

from sensor.ros_query import RosQueryManager


def main() -> None:
    parser = argparse.ArgumentParser(description="Shutdown a ROS node via SimpleCar sensor XML-RPC helper.")
    parser.add_argument("node_name", help="ROS node name, e.g. /camera_compress")
    parser.add_argument(
        "--reason",
        default="manual validation",
        help="Reason sent to ROS node shutdown API.",
    )
    parser.add_argument(
        "--ros-path",
        default="/opt/ros/melodic/setup.bash",
        help="Path to ROS setup.bash used by RosQueryManager.",
    )
    args = parser.parse_args()

    query = RosQueryManager(args.ros_path)
    print("before =", sorted(query.list_node_names()))
    print("shutdown =", query.shutdown_node(args.node_name, args.reason))
    print("after =", sorted(query.list_node_names()))


if __name__ == "__main__":
    main()