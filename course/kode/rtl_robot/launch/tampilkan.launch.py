"""
Menampilkan model rtl_robot di RViz2 tanpa simulator (Modul 5).

    ros2 launch rtl_robot tampilkan.launch.py
Butuh: sudo apt install ros-jazzy-joint-state-publisher-gui
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.substitutions import Command
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    paket = get_package_share_directory('rtl_robot')
    deskripsi = ParameterValue(
        Command(['xacro ', os.path.join(paket, 'urdf', 'rtl_robot.urdf.xacro')]), value_type=str)
    return LaunchDescription([
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             parameters=[{'robot_description': deskripsi}]),
        Node(package='joint_state_publisher_gui', executable='joint_state_publisher_gui'),
        Node(package='rviz2', executable='rviz2',
             arguments=['-d', os.path.join(paket, 'rviz', 'rtl_robot.rviz'),
                        '-f', 'base_footprint']),
    ])
