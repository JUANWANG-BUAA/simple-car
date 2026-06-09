#!/usr/bin/env python2
# -*- coding: utf-8 -*-
"""Unix socket to ROS bridge for gimbal attitude and lift height."""

from __future__ import print_function
from typing import Any

import json
import os
import socket
import sys
import time

import rospy
from common_msgs.msg import GimbalAttitude, LiftHeight


class BridgeNode(object):
    def __init__(self) -> None:
        self.socket_path = rospy.get_param(
            "~socket_path",
            os.environ.get(
                "SIMPLECAR_BRIDGE_SOCKET_PATH",
                "/tmp/simplecar_gimbal_lift_bridge.sock",
            ),
        )
        self.gimbal_topic = rospy.get_param(
            "~gimbal_topic",
            os.environ.get(
                "SIMPLECAR_BRIDGE_GIMBAL_TOPIC",
                "/simplecar/gimbal_attitude",
            ),
        )
        self.lift_topic = rospy.get_param(
            "~lift_topic",
            os.environ.get(
                "SIMPLECAR_BRIDGE_LIFT_TOPIC",
                "/simplecar/lift_height",
            ),
        )

        self.gimbal_pub = rospy.Publisher(
            self.gimbal_topic, GimbalAttitude, queue_size=20
        )
        self.lift_pub = rospy.Publisher(
            self.lift_topic, LiftHeight, queue_size=20
        )

        self._socket = None
        self._buffer = ""

    def run(self) -> None:
        while not rospy.is_shutdown():
            rospy.loginfo("Waiting for bridge socket: %s", self.socket_path)
            self._connect_with_retry()
            rospy.loginfo("Connected to bridge socket")

            while not rospy.is_shutdown():
                try:
                    chunk = self._socket.recv(8192)
                except socket.timeout:
                    continue
                except socket.error as exc:
                    rospy.logerr("Bridge socket recv failed: %s", exc)
                    break

                if not chunk:
                    rospy.logwarn("Bridge socket closed by peer")
                    break

                self._buffer += chunk
                while "\n" in self._buffer:
                    line, self._buffer = self._buffer.split("\n", 1)
                    if not line:
                        continue
                    self._handle_line(line)

            self._close_socket()
            self._buffer = ""
            if not rospy.is_shutdown():
                time.sleep(0.25)

    def _connect_with_retry(self) -> None:
        deadline = time.time() + 30.0
        while not rospy.is_shutdown():
            if time.time() > deadline:
                raise RuntimeError(
                    "Timed out waiting for bridge socket: %s" % self.socket_path
                )
            try:
                sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
                sock.settimeout(1.0)
                sock.connect(self.socket_path)
                self._socket = sock
                return
            except socket.error:
                time.sleep(0.25)

    def _handle_line(self, line: str) -> None:
        try:
            payload = json.loads(line)
        except ValueError as exc:
            rospy.logwarn("Invalid bridge JSON: %s", exc)
            return

        gimbal = GimbalAttitude()
        lift = LiftHeight()
        stamp = rospy.Time.from_sec(float(payload.get("sample_ts_wall", time.time())))

        gimbal.header.stamp = stamp
        gimbal.header.frame_id = "simplecar_gimbal"
        gimbal.yaw_deg = float(payload.get("yaw_deg", 0.0))
        gimbal.pitch_deg = float(payload.get("pitch_deg", 0.0))
        gimbal.roll_deg = float(payload.get("roll_deg", 0.0))
        gimbal.yaw_vel_deg_s = float(payload.get("yaw_vel_deg_s", 0.0))
        gimbal.pitch_vel_deg_s = float(payload.get("pitch_vel_deg_s", 0.0))
        gimbal.roll_vel_deg_s = float(payload.get("roll_vel_deg_s", 0.0))

        lift.header.stamp = stamp
        lift.header.frame_id = "simplecar_lift"
        lift.position_mm = float(payload.get("lift_mm", 0.0))
        lift.position_pulses = int(payload.get("lift_pulses", 0))

        self.gimbal_pub.publish(gimbal)
        self.lift_pub.publish(lift)

    def _close_socket(self) -> None:
        if self._socket is not None:
            try:
                self._socket.close()
            except socket.error:
                pass
            self._socket = None


def main() -> int:
    rospy.init_node("gimbal_lift_bridge")
    node = BridgeNode()
    try:
        node.run()
    except Exception as exc:
        rospy.logerr("gimbal_lift_bridge failed: %s", exc)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())