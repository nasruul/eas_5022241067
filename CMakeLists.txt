cmake_minimum_required(VERSION 3.0.2)
project(eas_5022241067)

find_package(catkin REQUIRED COMPONENTS
  rospy
  std_msgs
  std_srvs
  sensor_msgs
  geometry_msgs
  nav_msgs
  actionlib
  move_base_msgs
  tf
  message_generation
)

add_message_files(
  FILES
  ObstacleStatus.msg
)

add_service_files(
  FILES
  SetMode.srv
)

generate_messages(
  DEPENDENCIES
  std_msgs
)

catkin_package(
  CATKIN_DEPENDS rospy std_msgs std_srvs sensor_msgs geometry_msgs nav_msgs actionlib move_base_msgs tf message_runtime
)

catkin_install_python(PROGRAMS
  scripts/mission_manager.py
  scripts/safety_monitor.py
  scripts/metrics_logger.py
  DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION}
)
