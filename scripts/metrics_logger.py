#!/usr/bin/env python3
import math
import rospy
from nav_msgs.msg import Odometry
from geometry_msgs.msg import PoseWithCovarianceStamped
from eas_5022241067.msg import ObstacleStatus

class MetricsLogger:
    def __init__(self):
        rospy.init_node("metrics_logger")
        self.prev_odom = None
        self.total_distance = 0.0
        self.danger_count = 0
        self.last_amcl = None

        rospy.Subscriber("/odom", Odometry, self.odom_cb)
        rospy.Subscriber("/amcl_pose", PoseWithCovarianceStamped, self.amcl_cb)
        rospy.Subscriber("/obstacle_status", ObstacleStatus, self.obstacle_cb)
        rospy.Timer(rospy.Duration(5.0), self.report_cb)
        rospy.loginfo("metrics_logger aktif.")

    def odom_cb(self, msg):
        x = msg.pose.pose.position.x
        y = msg.pose.pose.position.y
        if self.prev_odom is not None:
            dx = x - self.prev_odom[0]
            dy = y - self.prev_odom[1]
            self.total_distance += math.hypot(dx, dy)
        self.prev_odom = (x, y)

    def amcl_cb(self, msg):
        self.last_amcl = (msg.pose.pose.position.x, msg.pose.pose.position.y)

    def obstacle_cb(self, msg):
        if msg.is_danger:
            self.danger_count += 1

    def report_cb(self, event):
        if self.last_amcl:
            rospy.loginfo("[METRIK] Jarak odom=%.2f m | Posisi AMCL=(%.2f, %.2f) | Peringatan bahaya=%d",
                          self.total_distance, self.last_amcl[0], self.last_amcl[1], self.danger_count)

if __name__ == "__main__":
    MetricsLogger()
    rospy.spin()
