# EAS Sistem Robot Otonom — Robot Patroli Otonom TurtleBot3 (`eas_5022241067`)

- **Nama:** Nasrul
- **NRP:** 5022241067
- **Mata Kuliah:** Sistem Robot Otonom (Gasal 2026/2027)
- **Dosen:** Ardiar Diandra Putra Suharsono S.T., M.T.
- **Video Demo:** [Tautan YouTube](https://youtu.be/3YuUJ6PZT1M)
- **Berkas Rosbag (`mapping.bag` & `mission.bag`):** [Tautan Google Drive](https://drive.google.com/drive/folders/1nraZBnRKYcVEpxxiZu7R6d0aZOGH7UU4?usp=drive_link)

## Lingkungan Kerja
- **OS:** Ubuntu 20.04 LTS (WSL2)
- **ROS:** ROS 1 Noetic
- **Robot:** TurtleBot3 Burger (LDS-01 2D LiDAR)
- **Simulasi:** Gazebo (`turtlebot3_house`) & RViz
- **Navigasi & SLAM:** `gmapping`, `map_server`, `AMCL`, `move_base`

## Struktur Package
```text
eas_5022241067/
├── CMakeLists.txt
├── package.xml
├── config/
│   └── waypoints.yaml
├── launch/
│   └── eas_patrol.launch
├── maps/
│   ├── map.pgm
│   └── map.yaml
├── msg/
│   └── ObstacleStatus.msg
├── srv/
│   └── SetMode.srv
└── scripts/
    ├── mission_manager.py
    ├── safety_monitor.py
    ├── metrics_logger.py
    └── pose_analysis.py
