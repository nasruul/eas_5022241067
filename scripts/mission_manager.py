#!/usr/bin/env python3
import rospy
import actionlib
from move_base_msgs.msg import MoveBaseAction, MoveBaseGoal
from geometry_msgs.msg import Quaternion
from std_srvs.srv import Empty
from tf.transformations import quaternion_from_euler
from eas_5022241067.srv import SetMode, SetModeResponse

class MissionManager:
    def __init__(self):
        rospy.init_node("mission_manager")
        self.waypoints = rospy.get_param("~waypoints", [])
        self.mode = "running"

        self.client = actionlib.SimpleActionClient("move_base", MoveBaseAction)
        self.clear_costmap_srv = None
        rospy.Service("/set_mode", SetMode, self.handle_set_mode)

        rospy.loginfo("Menunggu server move_base...")
        self.client.wait_for_server()
        try:
            rospy.wait_for_service("/move_base/clear_costmaps", timeout=3.0)
            self.clear_costmap_srv = rospy.ServiceProxy("/move_base/clear_costmaps", Empty)
        except rospy.ROSException:
            rospy.logwarn("Service /move_base/clear_costmaps tidak tersedia.")

    def handle_set_mode(self, req):
        m = req.mode.strip().lower()
        if m in ["running", "start", "resume"]:
            self.mode = "running"
            return SetModeResponse(True, "Mode patroli: running")
        elif m == "pause":
            self.mode = "pause"
            self.client.cancel_all_goals()
            return SetModeResponse(True, "Mode patroli: paused")
        elif m == "stop":
            self.mode = "stop"
            self.client.cancel_all_goals()
            return SetModeResponse(True, "Mode patroli: stopped")
        return SetModeResponse(False, f"Mode tidak dikenal: {m}")

    def create_goal(self, x, y, yaw=0.0):
        goal = MoveBaseGoal()
        goal.target_pose.header.frame_id = "map"
        goal.target_pose.header.stamp = rospy.Time.now()
        goal.target_pose.pose.position.x = float(x)
        goal.target_pose.pose.position.y = float(y)
        goal.target_pose.pose.position.z = 0.0
        q = quaternion_from_euler(0.0, 0.0, float(yaw))
        goal.target_pose.pose.orientation = Quaternion(*q)
        return goal

    def run(self):
        if not self.waypoints:
            rospy.logerr("Parameter ~waypoints kosong! Pastikan waypoints.yaml sudah di-load.")
            return

        rospy.loginfo("Memulai misi patroli (%d titik).", len(self.waypoints))
        for i, wp in enumerate(self.waypoints):
            while self.mode == "pause" and not rospy.is_shutdown():
                rospy.sleep(0.5)
            if self.mode == "stop" or rospy.is_shutdown():
                break

            name = wp.get("name", f"WP_{i+1}")
            x = float(wp["x"])
            y = float(wp["y"])
            yaw = float(wp.get("yaw", 0.0))

            if self.clear_costmap_srv:
                try:
                    self.clear_costmap_srv()
                except rospy.ServiceException:
                    pass

            rospy.loginfo("[%d/%d] Menuju %s (x=%.2f, y=%.2f, yaw=%.2f)",
                          i + 1, len(self.waypoints), name, x, y, yaw)
            goal = self.create_goal(x, y, yaw)
            self.client.send_goal(goal)
            self.client.wait_for_result()

            state = self.client.get_state()
            if state == actionlib.GoalStatus.SUCCEEDED:
                rospy.loginfo("Berhasil mencapai %s!", name)
            else:
                rospy.logwarn("Gagal/dibatalkan menuju %s (state=%d)", name, state)
            rospy.sleep(1.0)

        rospy.loginfo("Misi patroli selesai.")

if __name__ == "__main__":
    manager = MissionManager()
    manager.run()
