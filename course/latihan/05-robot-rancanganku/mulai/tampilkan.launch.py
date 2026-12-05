"""
Modul 5 — menampilkan model robot_saya di RViz2 (tanpa simulator).

    ros2 launch robot_saya tampilkan.launch.py              # dengan penggeser sendi roda
    ros2 launch robot_saya tampilkan.launch.py gui:=false   # semua sendi di posisi nol
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition, UnlessCondition
from launch.substitutions import Command, LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    paket = get_package_share_directory('robot_saya')
    model = os.path.join(paket, 'urdf', 'robot_saya.urdf.xacro')
    # xacro dijalankan saat launch; hasilnya (teks URDF) menjadi parameter robot_description
    deskripsi = ParameterValue(Command(['xacro ', model]), value_type=str)
    gui = LaunchConfiguration('gui')

    return LaunchDescription([
        DeclareLaunchArgument('gui', default_value='true',
                              description='true = jendela penggeser sendi'),
        # TODO 1: node robot_state_publisher dengan parameter robot_description = deskripsi
        # TODO 2: joint_state_publisher_gui jika gui true, joint_state_publisher jika false
        #         (petunjuk: IfCondition / UnlessCondition sudah di-import)
        Node(package='rviz2', executable='rviz2',
             arguments=['-d', os.path.join(paket, 'rviz', 'robot_saya.rviz'),
                        '-f', 'base_footprint']),
    ])
