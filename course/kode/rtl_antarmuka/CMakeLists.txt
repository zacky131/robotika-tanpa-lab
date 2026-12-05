cmake_minimum_required(VERSION 3.8)
project(rtl_antarmuka)

find_package(ament_cmake REQUIRED)
find_package(rosidl_default_generators REQUIRED)
find_package(std_msgs REQUIRED)

rosidl_generate_interfaces(${PROJECT_NAME}
  "action/PergiKeTitik.action"
  "msg/Penanda.msg"
  "msg/Pesanan.msg"
  "msg/StatusAntar.msg"
  DEPENDENCIES std_msgs
)

ament_export_dependencies(rosidl_default_runtime)
ament_package()
