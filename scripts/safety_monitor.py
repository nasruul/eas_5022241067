#!/usr/bin/env python3
import math
import rospy
from sensor_msgs.msg import LaserScan
from eas_5022241067.msg import ObstacleStatus

class SafetyMonitor:
    def __init__(self):
        rospy.init_node("safety_monitor")
        self.danger_threshold = rospy.get_param("~danger_threshold", 0.35)
        self.pub = rospy.Publisher("/obstacle_status", ObstacleStatus, queue_size=10)
        rospy.Subscriber("/scan", LaserScan, self.scan_callback)
        rospy.loginfo("safety_monitor aktif (ambang bahaya = %.2f m).", self.danger_threshold)

    def scan_callback(self, msg):
        min_dist = float("inf")
        min_idx = -1
        for idx, r in enumerate(msg.ranges):
            if not math.isnan(r) and not math.isinf(r) and msg.range_min < r < msg.range_max:
                if r < min_dist:
                    min_dist = r
                    min_idx = idx

        status = ObstacleStatus()
        if min_idx >= 0:
            status.min_distance = float(min_dist)
            status.angle_rad = float(msg.angle_min + min_idx * msg.angle_increment)
            status.is_danger = min_dist < self.danger_threshold
            status.status_text = "BAHAYA" if status.is_danger else "AMAN"
        else:
            status.min_distance = -1.0
            status.angle_rad = 0.0
            status.is_danger = False
            status.status_text = "TIDAK_ADA_DATA"

        self.pub.publish(status)

if __name__ == "__main__":
    SafetyMonitor()
    rospy.spin()
