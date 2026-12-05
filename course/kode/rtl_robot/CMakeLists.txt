cmake_minimum_required(VERSION 3.8)
project(rtl_robot)

find_package(ament_cmake REQUIRED)

install(DIRECTORY urdf launch config rviz DESTINATION share/${PROJECT_NAME})
install(PROGRAMS scripts/penjaga_gerak.py DESTINATION lib/${PROJECT_NAME} RENAME penjaga_gerak)

if(BUILD_TESTING)
  find_package(ament_lint_auto REQUIRED)
  ament_lint_auto_find_test_dependencies()
endif()

ament_package()
