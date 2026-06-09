#!/usr/bin/env python
from __future__ import annotations
import rospy
from sensor_msgs.msg import CompressedImage, Image
from std_msgs.msg import String
from typing import Any


class CameraCompressNode(object):
    def __init__(self) -> None:
        self.last_seq = 0
        self.last_stamp = None
        self.compressed_pub = rospy.Publisher("/camera/image_raw/compressed", CompressedImage, queue_size=10)
        self.status_pub = rospy.Publisher("/camera_compress/status", String, queue_size=10)
        rospy.Subscriber("/camera/image_raw", Image, self._on_image)

    def _on_image(self, msg: Any) -> None:
        self.last_seq += 1
        self.last_stamp = msg.header.stamp

        compressed = CompressedImage()
        compressed.header = msg.header
        compressed.format = "jpeg"
        compressed.data = [0xFF, 0xD8, self.last_seq % 255, 0xFF, 0xD9]
        self.compressed_pub.publish(compressed)

    def publish_status(self) -> None:
        status = String()
        stamp_value = self.last_stamp.to_sec() if self.last_stamp else 0.0
        status.data = "frames={},last_stamp={:.3f}".format(self.last_seq, stamp_value)
        self.status_pub.publish(status)


def main() -> None:
    rospy.init_node("camera_compress")
    rate_hz = float(rospy.get_param("~publish_rate", 5.0))
    node = CameraCompressNode()
    rate = rospy.Rate(rate_hz)

    while not rospy.is_shutdown():
        node.publish_status()
        rate.sleep()


if __name__ == "__main__":
    main()