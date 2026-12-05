"""
Modul 10 — misi gudang: wasit (5 titik berurutan, waktu, tabrakan) + rintangan tiba-tiba.

    ros2 launch rtl_robot simulasi.launch.py dunia:=gudang
    ros2 launch rtl_navigasi navigasi.launch.py
    ros2 launch rtl_navigasi misi.launch.py                         # terminal ketiga
    M=$(ros2 pkg prefix rtl_navigasi)/share/rtl_navigasi/config/misi.yaml
    ros2 run <paketmu> patroli --ros-args -p use_sim_time:=true --params-file $M

Tanpa rintangan: pengganggu:=false. Robot bulat: jari_jari:=0.11.
Titik misi dan rintangan ada di config/misi.yaml.
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    misi = os.path.join(get_package_share_directory('rtl_navigasi'), 'config', 'misi.yaml')
    arg = LaunchConfiguration
    angka = lambda nama: ParameterValue(arg(nama), value_type=float)  # noqa: E731
    pakai_pengganggu = IfCondition(arg('pengganggu'))
    return LaunchDescription([
        DeclareLaunchArgument('pengganggu', default_value='true',
                              description='Munculkan rintangan tiba-tiba'),
        DeclareLaunchArgument('durasi', default_value='300.0',
                              description='Batas waktu misi (s waktu simulasi)'),
        DeclareLaunchArgument('jari_jari', default_value='0.0',
                              description='Jari-jari robot bulat (0 = kotak rtl_robot)'),
        DeclareLaunchArgument('berkas_hasil', default_value='',
                              description='Simpan hasil wasit ke berkas ini (opsional)'),
        Node(package='rtl_kendali', executable='wasit', name='wasit', output='screen',
             parameters=[misi, {'use_sim_time': True, 'durasi': angka('durasi'),
                                'jari_jari': angka('jari_jari'),
                                'berkas_hasil': arg('berkas_hasil')}]),
        Node(package='ros_gz_bridge', executable='parameter_bridge', name='jembatan_set_pose',
             arguments=['/world/gudang/set_pose@ros_gz_interfaces/srv/SetEntityPose'],
             condition=pakai_pengganggu),
        Node(package='rtl_navigasi', executable='pengganggu', name='pengganggu', output='screen',
             parameters=[misi, {'use_sim_time': True}], condition=pakai_pengganggu),
    ])
