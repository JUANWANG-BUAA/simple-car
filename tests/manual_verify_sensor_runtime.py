#!/usr/bin/env python3
"""Manual runtime verification for sensor start/stop behavior."""

from __future__ import annotations

import argparse
import json
import subprocess
import time
from typing import Any, Dict

from sensor.core import SensorManagerV2


PROCESS_GREP = (
    r"roscore|roslaunch|rosbag|sensorgps|zed|livox|camera_publisher|kitti_recorder"
)


def run_shell(command: str) -> Dict[str, Any]:
    result = subprocess.run(
        ["bash", "-lc", command],
        capture_output=True,
        text=True,
        timeout=15,
    )
    return {
        "returncode": result.returncode,
        "stdout": result.stdout.strip(),
        "stderr": result.stderr.strip(),
    }


def print_section(title: str, payload: Any) -> None:
    print(f"\n=== {title} ===")
    if isinstance(payload, (dict, list)):
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        print(payload)


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify sensor runtime start/stop behavior")
    parser.add_argument("--workspace", default="/home/nvidia/Documents/camera/src")
    parser.add_argument("--bag-path", default="/home/nvidia/Documents/camera/kitti_data")
    parser.add_argument("--ros-path", default="/opt/ros/melodic/setup.bash")
    parser.add_argument("--start-wait", type=float, default=8.0)
    parser.add_argument("--stop-wait", type=float, default=5.0)
    args = parser.parse_args()

    mgr = SensorManagerV2(
        workspace=args.workspace,
        bag_path=args.bag_path,
        ros_path=args.ros_path,
    )

    print_section("CONFIG", vars(args))
    print_section("MODE", {"mode": mgr.mode, "available": mgr.available})

    try:
        started = mgr.start()
        print_section("START_RESULT", {"start": started})

        time.sleep(args.start_wait)
        started_state = mgr.status().to_dict()
        print_section(
            "STATUS_AFTER_START",
            {
                "roscore": started_state["roscore"],
                "record_status": started_state["record_status"],
                "ros_nodes_count": len(started_state.get("ros_nodes", [])),
                "ros_topics_count": len(started_state.get("ros_topics", [])),
                "error_message": started_state.get("error_message"),
            },
        )

        stopped = mgr.stop()
        print_section("STOP_RESULT", {"stop": stopped})

        time.sleep(args.stop_wait)
        stopped_state = mgr.status().to_dict()
        print_section(
            "STATUS_AFTER_STOP",
            {
                "roscore": stopped_state["roscore"],
                "record_status": stopped_state["record_status"],
                "ros_nodes_count": len(stopped_state.get("ros_nodes", [])),
                "ros_topics_count": len(stopped_state.get("ros_topics", [])),
                "error_message": stopped_state.get("error_message"),
            },
        )

        print_section("ROSNODE_LIST_AFTER_STOP", run_shell("rosnode list"))
        print_section(
            "PROCESS_CHECK_AFTER_STOP",
            run_shell(
                f'ps -ef | grep -E "{PROCESS_GREP}" | grep -v grep'
            ),
        )
        return 0
    finally:
        mgr.close()


if __name__ == "__main__":
    raise SystemExit(main())
