"""
Latihan 03 — TITIK AWAL: lomba dua kura-kura dengan parameter berbeda.

    ros2 launch kura_saya lomba.launch.py
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import GroupAction
from launch_ros.actions import Node, PushRosNamespace


def satu_peserta(namespace, berkas_param):
    # Semua node di dalam GroupAction ini mendapat namespace yang sama
    return GroupAction([
        PushRosNamespace(namespace),
        Node(package='turtlesim', executable='turtlesim_node', name='turtlesim',
             parameters=[berkas_param]),
        # TODO 1: tambahkan node penjaga_arena dan server_pergi dari paket kura_saya,
        #         keduanya dengan parameters=[berkas_param]
    ])


def generate_launch_description():
    berkas_param = os.path.join(
        get_package_share_directory('kura_saya'), 'config', 'lomba.yaml')
    return LaunchDescription([
        satu_peserta('kura_cepat', berkas_param),
        # TODO 2: tambahkan peserta kedua di namespace 'kura_lambat'
    ])
