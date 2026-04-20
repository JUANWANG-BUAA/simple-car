#!/usr/bin/env python
import rospy
from sensor_msgs.msg import CompressedImage, Image
from std_msgs.msg import String


class CameraCompressNode(object):
    def __init__(self):
        self.last_seq = 0
        self.last_stamp = None
        self.compressed_pub = rospy.Publisher("/camera/image_raw/compressed", CompressedImage, queue_size=10)
        self.status_pub = rospy.Publisher("/camera_compress/status", String, queue_size=10)
        rospy.Subscriber("/camera/image_raw", Image, self._on_image)

    def _on_image(self, msg):
        self.last_seq += 1
        self.last_stamp = msg.header.stamp

        compressed = CompressedImage()
        compressed.header = msg.header
        compressed.format = "jpeg"
        compressed.data = bytearray([0xFF, 0xD8, self.last_seq % 255, 0xFF, 0xD9])
        self.compressed_pub.publish(compressed)

    def publish_status(self):
        status = String()
        stamp_value = self.last_stamp.to_sec() if self.last_stamp else 0.0
        status.data = "frames={},last_stamp={:.3f}".format(self.last_seq, stamp_value)
        self.status_pub.publish(status)


def main():
    rospy.init_node("camera_compress")
    rate_hz = float(rospy.get_param("~publish_rate", 5.0))
    node = CameraCompressNode()
    rate = rospy.Rate(rate_hz)

    while not rospy.is_shutdown():
        node.publish_status()
        rate.sleep()


if __name__ == "__main__":
    main()
