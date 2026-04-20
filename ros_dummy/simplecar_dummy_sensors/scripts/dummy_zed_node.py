#!/usr/bin/env python
import rospy
from sensor_msgs.msg import CompressedImage


def build_msg(stamp, frame_id, marker):
    msg = CompressedImage()
    msg.header.stamp = stamp
    msg.header.frame_id = frame_id
    msg.format = "jpeg"
    msg.data = bytearray([0xFF, 0xD8, marker, 0xFF, 0xD9])
    return msg


def main():
    rospy.init_node("zed2")

    rate_hz = float(rospy.get_param("~publish_rate", 5.0))
    left_pub = rospy.Publisher("/left/compressed", CompressedImage, queue_size=10)
    right_pub = rospy.Publisher("/right/compressed", CompressedImage, queue_size=10)

    rate = rospy.Rate(rate_hz)
    seq = 0

    while not rospy.is_shutdown():
        stamp = rospy.Time.now()
        left_pub.publish(build_msg(stamp, "zed_left_frame", seq % 255))
        right_pub.publish(build_msg(stamp, "zed_right_frame", (seq + 64) % 255))
        seq += 1
        rate.sleep()


if __name__ == "__main__":
    main()
