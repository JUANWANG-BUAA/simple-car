#!/usr/bin/env python
from __future__ import annotations
import rospy
from geometry_msgs.msg import TwistStamped
from sensor_msgs.msg import CompressedImage, Imu, NavSatFix, PointCloud2
from std_msgs.msg import String
from typing import Any


class HealthNode(object):
    def __init__(self) -> None:
        self.gps_fix = 0
        self.gps_vel = 0
        self.camera = 0
        self.zed_left = 0
        self.zed_right = 0
        self.lidar = 0
        self.imu = 0

        self.pub = rospy.Publisher("/sensor_health", String, queue_size=10)

        rospy.Subscriber("/gps/fix", NavSatFix, self._on_gps_fix)
        rospy.Subscriber("/gps/vel", TwistStamped, self._on_gps_vel)
        rospy.Subscriber("/camera_publisher/camera/image/compressed", CompressedImage, self._on_camera)
        rospy.Subscriber("/left/compressed", CompressedImage, self._on_left)
        rospy.Subscriber("/right/compressed", CompressedImage, self._on_right)
        rospy.Subscriber("/livox/lidar", PointCloud2, self._on_lidar)
        rospy.Subscriber("/livox/imu", Imu, self._on_imu)

    def _on_gps_fix(self, _msg: Any) -> None:
        self.gps_fix += 1

    def _on_gps_vel(self, _msg: Any) -> None:
        self.gps_vel += 1

    def _on_camera(self, _msg: Any) -> None:
        self.camera += 1

    def _on_left(self, _msg: Any) -> None:
        self.zed_left += 1

    def _on_right(self, _msg: Any) -> None:
        self.zed_right += 1

    def _on_lidar(self, _msg: Any) -> None:
        self.lidar += 1

    def _on_imu(self, _msg: Any) -> None:
        self.imu += 1

    def publish(self) -> None:
        msg = String()
        msg.data = (
            "gps_fix={gps_fix},gps_vel={gps_vel},camera={camera},"
            "zed_left={zed_left},zed_right={zed_right},lidar={lidar},imu={imu}"
        ).format(
            gps_fix=self.gps_fix,
            gps_vel=self.gps_vel,
            camera=self.camera,
            zed_left=self.zed_left,
            zed_right=self.zed_right,
            lidar=self.lidar,
            imu=self.imu,
        )
        self.pub.publish(msg)


def main() -> None:
    rospy.init_node("sensor_health")
    rate_hz = float(rospy.get_param("~publish_rate", 2.0))
    node = HealthNode()
    rate = rospy.Rate(rate_hz)

    while not rospy.is_shutdown():
        node.publish()
        rate.sleep()


if __name__ == "__main__":
    main()