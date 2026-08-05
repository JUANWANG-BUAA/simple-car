#!/usr/bin/env python3
"""Query ROS sensor graph via SimpleCar sensor module."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sensor.ros_query import RosQueryManager


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Query ROS sensor graph via SimpleCar sensor module."
    )
    parser.add_argument(
        "--ros-path",
        default=os.environ.get(
            "SIMPLECAR_SENSOR_ROS_PATH", "/opt/ros/melodic/setup.bash"
        ),
        help="Path to ROS setup.bash used by RosQueryManager.",
    )
    args = parser.parse_args()

    query = RosQueryManager(args.ros_path)
    nodes = query.query_ros_nodes()
    topics = query.query_ros_topics()

    print("nodes_count =", len(nodes))
    print("topics_count =", len(topics))
    print("node_names =", sorted(node["name"] for node in nodes))
    print("topic_names =", sorted(topic["name"] for topic in topics))


if __name__ == "__main__":
    main()
