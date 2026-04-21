#!/usr/bin/env python
import math

import rospy
from geometry_msgs.msg import TwistStamped
from sensor_msgs.msg import NavSatFix, NavSatStatus
from std_msgs.msg import String


def main():
    rospy.init_node("sensorgps")

    rate_hz = float(rospy.get_param("~publish_rate", 5.0))
    frame_id = rospy.get_param("~frame_id", "gps_link")

    fix_pub = rospy.Publisher("/gps/fix", NavSatFix, queue_size=10)
    vel_pub = rospy.Publisher("/gps/vel", TwistStamped, queue_size=10)
    navsat_pub = rospy.Publisher("/gps/navsat", NavSatFix, queue_size=10)
    legacy_pub = rospy.Publisher("/sensorgps", String, queue_size=10)

    rate = rospy.Rate(rate_hz)
    tick = 0

    while not rospy.is_shutdown():
        stamp = rospy.Time.now()
        offset = math.sin(tick / 10.0) * 0.0001

        fix = NavSatFix()
        fix.header.stamp = stamp
        fix.header.frame_id = frame_id
        fix.status.status = NavSatStatus.STATUS_FIX
        fix.status.service = NavSatStatus.SERVICE_GPS
        fix.latitude = 31.2304 + offset
        fix.longitude = 121.4737 + offset
        fix.altitude = 4.2
        fix.position_covariance_type = NavSatFix.COVARIANCE_TYPE_APPROXIMATED
        fix.position_covariance = [0.5, 0.0, 0.0, 0.0, 0.5, 0.0, 0.0, 0.0, 1.0]

        vel = TwistStamped()
        vel.header.stamp = stamp
        vel.header.frame_id = frame_id
        vel.twist.linear.x = 2.5 + math.sin(tick / 5.0) * 0.3
        vel.twist.linear.y = 0.1
        vel.twist.linear.z = 0.0

        legacy = String()
        legacy.data = "lat={:.6f},lon={:.6f},speed={:.2f}".format(
            fix.latitude, fix.longitude, vel.twist.linear.x
        )

        fix_pub.publish(fix)
        navsat_pub.publish(fix)
        vel_pub.publish(vel)
        legacy_pub.publish(legacy)

        tick += 1
        rate.sleep()


if __name__ == "__main__":
    main()
