#!/usr/bin/env python
from __future__ import annotations
from typing import Any
import math

import rospy
from common_msgs.msg import sensorgps
from geometry_msgs.msg import TwistStamped
from sensor_msgs.msg import NavSatFix, NavSatStatus


def main() -> None:
    rospy.init_node("sensorgps")

    rate_hz = float(rospy.get_param("~publish_rate", 5.0))
    frame_id = rospy.get_param("~frame_id", "gps_link")

    fix_pub = rospy.Publisher("/gps/fix", NavSatFix, queue_size=10)
    vel_pub = rospy.Publisher("/gps/vel", TwistStamped, queue_size=10)
    navsat_pub = rospy.Publisher("/gps/navsat", NavSatFix, queue_size=10)
    legacy_pub = rospy.Publisher("/sensorgps", sensorgps, queue_size=10)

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

        legacy = sensorgps()
        legacy.header.stamp = stamp
        legacy.header.frame_id = frame_id
        legacy.lon = fix.longitude
        legacy.lat = fix.latitude
        legacy.alt = fix.altitude
        legacy.heading = (tick * 3.0) % 360.0
        legacy.pitch = math.sin(tick / 8.0) * 2.0
        legacy.roll = math.cos(tick / 10.0) * 1.0
        legacy.pitchrate = 0.05
        legacy.rollrate = 0.03
        legacy.yawrate = 0.08
        legacy.accx = 0.1
        legacy.accy = 0.0
        legacy.accz = 9.8
        legacy.vnspeed = vel.twist.linear.x
        legacy.vespeed = vel.twist.linear.y
        legacy.velocity = vel.twist.linear.x
        legacy.status = 1
        legacy.rawstatus = 1
        legacy.satenum = 12
        legacy.gpstime = int(stamp.to_sec())
        legacy.isvalid = 1
        legacy.timestamp = int(stamp.to_nsec())
        legacy.angular_velocity_x = 0.0
        legacy.angular_velocity_y = 0.0
        legacy.angular_velocity_z = legacy.yawrate
        legacy.linear_acceleration_x = legacy.accx
        legacy.linear_acceleration_y = legacy.accy
        legacy.linear_acceleration_z = legacy.accz

        fix_pub.publish(fix)
        navsat_pub.publish(fix)
        vel_pub.publish(vel)
        legacy_pub.publish(legacy)

        tick += 1
        rate.sleep()


if __name__ == "__main__":
    main()