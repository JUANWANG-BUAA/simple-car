#!/usr/bin/env python3
"""Shutdown a ROS node via SimpleCar sensor XML-RPC helper."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sensor.ros_query import RosQueryManager


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Shutdown a ROS node via SimpleCar sensor XML-RPC helper."
    )
    parser.add_argument("node_name", help="ROS node name, e.g. /camera_compress")
    parser.add_argument(
        "--reason",
        default="manual validation",
        help="Reason sent to ROS node shutdown API.",
    )
    parser.add_argument(
        "--ros-path",
        default=os.environ.get(
            "SIMPLECAR_SENSOR_ROS_PATH", "/opt/ros/melodic/setup.bash"
        ),
        help="Path to ROS setup.bash used by RosQueryManager.",
    )
    args = parser.parse_args()

    try:
        query = RosQueryManager(args.ros_path)
        print("before =", sorted(query.list_node_names()))
        shutdown_ok = query.shutdown_node(args.node_name, args.reason)
        print("shutdown =", shutdown_ok)
        print("after =", sorted(query.list_node_names()))
        if not shutdown_ok:
            print(f"error: failed to shutdown {args.node_name}", file=sys.stderr)
            sys.exit(1)
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
