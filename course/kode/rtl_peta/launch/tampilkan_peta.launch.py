"""
Modul 9 — memuat peta tersimpan dengan nav2 map_server dan menampilkannya di RViz.

    ros2 launch rtl_peta tampilkan_peta.launch.py peta:=$HOME/peta/gudang.yaml

map_server adalah *lifecycle node*; lifecycle_manager menyalakannya (configure + activate).
Peta dikirim sekali ke /map dengan QoS transient local.
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    paket = get_package_share_directory('rtl_peta')
    return LaunchDescription([
        DeclareLaunchArgument('peta', description='Berkas .yaml dari map_saver_cli'),
        DeclareLaunchArgument('rviz', default_value='true', description='Buka RViz2'),
        Node(package='nav2_map_server', executable='map_server', name='map_server',
             output='screen', parameters=[{'yaml_filename': LaunchConfiguration('peta')}]),
        Node(package='nav2_lifecycle_manager', executable='lifecycle_manager',
             name='lifecycle_manager_peta', output='screen',
             parameters=[{'autostart': True, 'node_names': ['map_server']}]),
        Node(package='rviz2', executable='rviz2', output='log',
             arguments=['-d', os.path.join(paket, 'rviz', 'peta.rviz')],
             condition=IfCondition(LaunchConfiguration('rviz'))),
    ])
