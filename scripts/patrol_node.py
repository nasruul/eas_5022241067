#!/usr/bin/env python3
import rospy
import actionlib
from move_base_msgs.msg import MoveBaseAction, MoveBaseGoal
from geometry_msgs.msg import Quaternion
from tf.transformations import quaternion_from_euler

def create_goal(x, y, yaw=0.0):
    goal = MoveBaseGoal()
    goal.target_pose.header.frame_id = "map"
    goal.target_pose.header.stamp = rospy.Time.now()
    goal.target_pose.pose.position.x = x
    goal.target_pose.pose.position.y = y
    goal.target_pose.pose.position.z = 0.0
    q = quaternion_from_euler(0.0, 0.0, yaw)
    goal.target_pose.pose.orientation = Quaternion(*q)
    return goal

def main():
    rospy.init_node("patrol_node")
    waypoints = rospy.get_param("~waypoints", [])
    if not waypoints:
        rospy.logerr("Parameter ~waypoints kosong! Pastikan waypoints.yaml sudah di-load.")
        return

    client = actionlib.SimpleActionClient("move_base", MoveBaseAction)
    rospy.loginfo("Menunggu server move_base...")
    client.wait_for_server()
    rospy.loginfo("Terhubung ke move_base. Memulai patroli %d titik.", len(waypoints))

    for i, wp in enumerate(waypoints):
        if rospy.is_shutdown():
            break
        name = wp.get("name", f"WP_{i+1}")
        x = float(wp["x"])
        y = float(wp["y"])
        yaw = float(wp.get("yaw", 0.0))

        rospy.loginfo("[%d/%d] Menuju %s (x=%.2f, y=%.2f)", i+1, len(waypoints), name, x, y)
        goal = create_goal(x, y, yaw)
        client.send_goal(goal)
        client.wait_for_result()

        state = client.get_state()
        if state == actionlib.GoalStatus.SUCCEEDED:
            rospy.loginfo("Berhasil mencapai %s!", name)
        else:
            rospy.logwarn("Gagal/dibatalkan menuju %s (state=%d)", name, state)
        rospy.sleep(1.0)

    rospy.loginfo("Patroli selesai.")

if __name__ == "__main__":
    main()
