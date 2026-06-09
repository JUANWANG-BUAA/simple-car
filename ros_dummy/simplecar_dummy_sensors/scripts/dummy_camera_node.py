#!/usr/bin/env python
from __future__ import annotations
from typing import Any
import rospy
from sensor_msgs.msg import CameraInfo, CompressedImage, Image


def main() -> None:
    rospy.init_node("camera_publisher")

    rate_hz = float(rospy.get_param("~publish_rate", 5.0))
    frame_id = rospy.get_param("~frame_id", "camera_frame")

    raw_pub = rospy.Publisher("/camera/image_raw", Image, queue_size=10)
    info_pub = rospy.Publisher("/camera/camera_info", CameraInfo, queue_size=10)
    compressed_pub = rospy.Publisher(
        "/camera_publisher/camera/image/compressed", CompressedImage, queue_size=10
    )

    rate = rospy.Rate(rate_hz)
    seq = 0

    while not rospy.is_shutdown():
        stamp = rospy.Time.now()

        raw = Image()
        raw.header.stamp = stamp
        raw.header.frame_id = frame_id
        raw.height = 480
        raw.width = 640
        raw.encoding = "rgb8"
        raw.step = raw.width * 3
        raw.data = [seq % 255] * (raw.height * raw.step)

        info = CameraInfo()
        info.header.stamp = stamp
        info.header.frame_id = frame_id
        info.height = raw.height
        info.width = raw.width
        info.distortion_model = "plumb_bob"
        info.K = [520.0, 0.0, 320.0, 0.0, 520.0, 240.0, 0.0, 0.0, 1.0]
        info.P = [520.0, 0.0, 320.0, 0.0, 0.0, 520.0, 240.0, 0.0, 0.0, 0.0, 1.0, 0.0]

        compressed = CompressedImage()
        compressed.header.stamp = stamp
        compressed.header.frame_id = frame_id
        compressed.format = "jpeg"
        compressed.data = [0xFF, 0xD8, seq % 255, 0xFF, 0xD9]

        raw_pub.publish(raw)
        info_pub.publish(info)
        compressed_pub.publish(compressed)

        seq += 1
        rate.sleep()


if __name__ == "__main__":
    main()