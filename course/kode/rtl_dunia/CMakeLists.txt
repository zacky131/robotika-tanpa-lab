cmake_minimum_required(VERSION 3.8)
project(rtl_dunia)

find_package(ament_cmake REQUIRED)

install(DIRECTORY worlds models DESTINATION share/${PROJECT_NAME})

# Saat workspace di-source, folder models/ otomatis masuk GZ_SIM_RESOURCE_PATH
# sehingga Gazebo bisa menemukan model://penanda_aruco_N dan model://bola_merah.
ament_environment_hooks("${CMAKE_CURRENT_SOURCE_DIR}/hooks/${PROJECT_NAME}.dsv.in")

ament_package()
