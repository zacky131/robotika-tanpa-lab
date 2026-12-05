"""
Modul 5 — robot semu di RViz: model URDF + robot_state_publisher + robot_semu.

    ros2 launch rtl_tf robot_semu.launch.py
    ros2 launch rtl_tf robot_semu.launch.py model:=<berkas .urdf.xacro> \
        jari_jari_roda:=0.04 jarak_roda:=0.22

Gerakkan dengan teleop dari terminal lain:
    ros2 run teleop_twist_keyboard teleop_twist_keyboard
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import Command, LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    model_bawaan = os.path.join(
        get_package_share_directory('rtl_robot'), 'urdf', 'rtl_robot.urdf.xacro')
    rviz = os.path.join(get_package_share_directory('rtl_tf'), 'rviz', 'robot_semu.rviz')
    deskripsi = ParameterValue(Command(['xacro ', LaunchConfiguration('model')]), value_type=str)

    return LaunchDescription([
        DeclareLaunchArgument('model', default_value=model_bawaan,
                              description='Berkas URDF/xacro robot'),
        DeclareLaunchArgument('jari_jari_roda', default_value='0.05'),
        DeclareLaunchArgument('jarak_roda', default_value='0.27'),
        DeclareLaunchArgument('rviz', default_value='true'),
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             parameters=[{'robot_description': deskripsi}]),
        Node(package='rtl_tf', executable='robot_semu',
             parameters=[{'jari_jari_roda': LaunchConfiguration('jari_jari_roda'),
                          'jarak_roda': LaunchConfiguration('jarak_roda')}]),
        Node(package='rviz2', executable='rviz2', arguments=['-d', rviz],
             condition=IfCondition(LaunchConfiguration('rviz'))),
    ])
