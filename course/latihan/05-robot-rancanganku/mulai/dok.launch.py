"""
Modul 5 — robot_saya mencari dok pengisian.

Menjalankan model robot_saya + robot semu (rtl_tf) + frame statis `dok` + simulator baterai
+ pengamat_dok. Kendarai robot ke dok dengan teleop; saat cukup dekat, baterai mulai diisi.

    ros2 launch robot_saya dok.launch.py
    ros2 launch robot_saya dok.launch.py dok_x:=-1.0 dok_y:=2.0 dok_yaw:=1.57
    ros2 run teleop_twist_keyboard teleop_twist_keyboard
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    paket = get_package_share_directory('robot_saya')
    model = os.path.join(paket, 'urdf', 'robot_saya.urdf.xacro')
    deskripsi = ParameterValue(Command(['xacro ', model]), value_type=str)
    arg = LaunchConfiguration

    return LaunchDescription([
        DeclareLaunchArgument('dok_x', default_value='1.5'),
        DeclareLaunchArgument('dok_y', default_value='1.0'),
        DeclareLaunchArgument('dok_yaw', default_value='0.0'),
        DeclareLaunchArgument('rviz', default_value='true'),
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             parameters=[{'robot_description': deskripsi}]),
        # TODO 1: ubah ukuran roda agar SAMA dengan URDF-mu, kalau tidak roda di RViz "selip"
        Node(package='rtl_tf', executable='robot_semu',
             parameters=[{'jari_jari_roda': 0.05, 'jarak_roda': 0.27}]),
        # TODO 2: static_transform_publisher (paket tf2_ros) yang menyiarkan frame `dok` sebagai
        #         anak `odom` di (dok_x, dok_y) dengan sudut dok_yaw. Beri nama node penanda_dok.
        # TODO 3: sertakan (include) baterai.launch.py dari Modul 4
        Node(package='robot_saya', executable='pengamat_dok', output='screen'),
        Node(package='rviz2', executable='rviz2',
             arguments=['-d', os.path.join(paket, 'rviz', 'dok.rviz')],
             condition=IfCondition(arg('rviz'))),
    ])
