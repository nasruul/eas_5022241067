#!/usr/bin/env python3
import math
import rosbag
import yaml
import numpy as np
import matplotlib.pyplot as plt
from PIL import Image
from tf.transformations import euler_from_quaternion

BAG_PATH = "/home/nasrul/catkin_ws/src/eas_5022241067/bags/mission.bag"
MAP_YAML = "/home/nasrul/catkin_ws/src/eas_5022241067/maps/map.yaml"
MAP_PGM = "/home/nasrul/catkin_ws/src/eas_5022241067/maps/map.pgm"
OUT_PNG = "/home/nasrul/catkin_ws/src/eas_5022241067/pose_plot.png"

odom_x, odom_y, odom_yaw, odom_t, odom_qz, odom_qw = [], [], [], [], [], []
amcl_x, amcl_y, amcl_yaw = [], [], []

t0 = None
with rosbag.Bag(BAG_PATH, "r") as bag:
    for topic, msg, t in bag.read_messages(topics=["/odom", "/amcl_pose"]):
        if t0 is None:
            t0 = t.to_sec()
        if topic == "/odom":
            q = msg.pose.pose.orientation
            _, _, yaw_tf = euler_from_quaternion([q.x, q.y, q.z, q.w])
            odom_t.append(t.to_sec() - t0)
            odom_x.append(msg.pose.pose.position.x)
            odom_y.append(msg.pose.pose.position.y)
            odom_yaw.append(yaw_tf)
            odom_qz.append(q.z)
            odom_qw.append(q.w)
        elif topic == "/amcl_pose":
            q = msg.pose.pose.orientation
            _, _, yaw_tf = euler_from_quaternion([q.x, q.y, q.z, q.w])
            amcl_x.append(msg.pose.pose.position.x)
            amcl_y.append(msg.pose.pose.position.y)
            amcl_yaw.append(yaw_tf)

print("=== TABEL PERBANDINGAN YAW MANUAL vs TF (/odom) ===")
print(f"{'t (s)':>8} | {'qz':>9} | {'qw':>9} | {'yaw_manual':>10} | {'yaw_tf':>10} | {'selisih':>10}")
indices = [0, len(odom_t) // 3, (2 * len(odom_t)) // 3, len(odom_t) - 1]
for i in indices:
    qz, qw = odom_qz[i], odom_qw[i]
    yaw_manual = math.atan2(2.0 * (qw * qz), 1.0 - 2.0 * (qz * qz))
    yaw_tf = odom_yaw[i]
    diff = abs(yaw_manual - yaw_tf)
    print(f"{odom_t[i]:8.2f} | {qz:9.5f} | {qw:9.5f} | {yaw_manual:10.5f} | {yaw_tf:10.5f} | {diff:10.2e}")

with open(MAP_YAML, "r") as f:
    map_info = yaml.safe_load(f)
res = map_info["resolution"]
ox, oy, _ = map_info["origin"]
img = np.array(Image.open(MAP_PGM))
h, w = img.shape

plt.figure(figsize=(8, 8))
plt.imshow(img, cmap="gray", origin="upper", extent=[ox, ox + w * res, oy, oy + h * res])
plt.plot(odom_x, odom_y, label="/odom", color="tab:orange", linewidth=1.5, alpha=0.8)
plt.plot(amcl_x, amcl_y, label="/amcl_pose", color="tab:blue", linewidth=1.8)

step_amcl = max(1, len(amcl_x) // 15)
plt.quiver(amcl_x[::step_amcl], amcl_y[::step_amcl],
           np.cos(amcl_yaw[::step_amcl]), np.sin(amcl_yaw[::step_amcl]),
           color="tab:blue", scale=20, width=0.004)

plt.xlabel("X (m)")
plt.ylabel("Y (m)")
plt.title("Perbandingan Lintasan /odom dan /amcl_pose di Atas Peta")
plt.legend()
plt.axis("equal")
plt.tight_layout()
plt.savefig(OUT_PNG, dpi=150)
print(f"\nPlot disimpan ke: {OUT_PNG}")
