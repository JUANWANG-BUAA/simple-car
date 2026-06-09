#!/usr/bin/env python
from __future__ import annotations
from typing import Any
import rospy
from sensor_msgs.msg import Imu, PointCloud2, PointField


def main() -> None:
    rospy.init_node("livox")

    rate_hz = float(rospy.get_param("~publish_rate", 5.0))
    lidar_pub = rospy.Publisher("/livox/lidar", PointCloud2, queue_size=10)
    imu_pub = rospy.Publisher("/livox/imu", Imu, queue_size=10)

    rate = rospy.Rate(rate_hz)
    seq = 0

    while not rospy.is_shutdown():
        stamp = rospy.Time.now()

        cloud = PointCloud2()
        cloud.header.stamp = stamp
        cloud.header.frame_id = "livox_frame"
        cloud.height = 1
        cloud.width = 4
        cloud.fields = [
            PointField(name="x", offset=0, datatype=PointField.FLOAT32, count=1),
            PointField(name="y", offset=4, datatype=PointField.FLOAT32, count=1),
            PointField(name="z", offset=8, datatype=PointField.FLOAT32, count=1),
        ]
        cloud.is_bigendian = False
        cloud.point_step = 12
        cloud.row_step = cloud.width * cloud.point_step
        cloud.is_dense = True
        cloud.data = [0] * cloud.row_step

        imu = Imu()
        imu.header.stamp = stamp
        imu.header.frame_id = "livox_imu_frame"
        imu.orientation.w = 1.0
        imu.angular_velocity.z = 0.01 * seq
        imu.linear_acceleration.x = 0.1

        lidar_pub.publish(cloud)
        imu_pub.publish(imu)

        seq += 1
        rate.sleep()


if __name__ == "__main__":
    main()