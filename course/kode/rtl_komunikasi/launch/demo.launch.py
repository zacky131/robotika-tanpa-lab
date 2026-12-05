"""
Modul 3 — menjalankan turtlesim + pencatat_jarak + server_putar sekaligus.

    ros2 launch rtl_komunikasi demo.launch.py
    ros2 launch rtl_komunikasi demo.launch.py namespace:=kura_a kecepatan:=2.0
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    berkas_param = os.path.join(
        get_package_share_directory('rtl_komunikasi'), 'config', 'demo.yaml')
    namespace = LaunchConfiguration('namespace')
    kecepatan = LaunchConfiguration('kecepatan')

    return LaunchDescription([
        # 1. Argumen yang bisa diisi dari baris perintah: nama:=nilai
        DeclareLaunchArgument('namespace', default_value='',
                              description='Namespace untuk semua node'),
        DeclareLaunchArgument('kecepatan', default_value='0.8',
                              description='Kecepatan putar maksimum server_putar (rad/s)'),

        # 2. Node-node yang dijalankan
        Node(package='turtlesim', executable='turtlesim_node', name='turtlesim',
             namespace=namespace, parameters=[berkas_param]),
        Node(package='rtl_komunikasi', executable='pencatat_jarak', name='pencatat_jarak',
             namespace=namespace, parameters=[berkas_param]),
        Node(package='rtl_komunikasi', executable='server_putar', name='server_putar',
             namespace=namespace, output='screen',
             # Daftar parameter dibaca berurutan: nilai terakhir menimpa nilai dari YAML.
             parameters=[berkas_param, {'kecepatan_belok_maks': kecepatan}]),
    ])
