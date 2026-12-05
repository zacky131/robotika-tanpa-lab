"""
Menjalankan Gazebo + rtl_robot + jembatan ROS 2 dalam satu perintah.

    ros2 launch rtl_robot simulasi.launch.py                      # dunia arena
    ros2 launch rtl_robot simulasi.launch.py dunia:=lorong_kampus
    ros2 launch rtl_robot simulasi.launch.py dunia:=gudang rviz:=true
    ros2 launch rtl_robot simulasi.launch.py gui:=false           # tanpa jendela Gazebo (hemat)
    ros2 launch rtl_robot simulasi.launch.py penjaga:=false       # robot TIDAK berhenti sendiri

Perintah gerak lewat penjaga_gerak (/cmd_vel -> /cmd_vel_aman -> Gazebo): robot berhenti sendiri
1 detik setelah perintah terakhir, jadi tombol teleop harus DITAHAN.

Argumen x, y, yaw mengganti posisi awal robot (bawaan: titik awal tiap dunia).
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, LaunchConfiguration, PythonExpression
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue

# Titik awal robot di tiap dunia: (x, y, yaw)
TITIK_AWAL = {
    'arena': (0.0, 0.0, 0.0),
    'lorong_kampus': (1.0, 0.0, 0.0),
    'gudang': (0.0, 0.0, 0.0),
    'lintasan': (0.0, 0.0, 0.0),
}


def siapkan(context):
    dunia = LaunchConfiguration('dunia').perform(context)
    if dunia not in TITIK_AWAL:
        raise RuntimeError(f"Dunia '{dunia}' tidak dikenal. Pilihan: {', '.join(TITIK_AWAL)}")
    awal = TITIK_AWAL[dunia]
    x, y, yaw = (LaunchConfiguration(n).perform(context) or str(v)
                 for n, v in zip(('x', 'y', 'yaw'), awal))

    berkas_dunia = os.path.join(get_package_share_directory('rtl_dunia'), 'worlds', f'{dunia}.sdf')
    opsi_gz = f'-r {berkas_dunia}'
    if LaunchConfiguration('gui').perform(context).lower() in ('false', '0'):
        # Tanpa jendela Gazebo. --headless-rendering (EGL) hanya jika tidak ada layar sama sekali
        # (misalnya lewat SSH): di WSL2 cara itu gagal membuka /dev/dri dan Gazebo mati begitu
        # sensor mulai. Jika ada layar (termasuk WSLg), -s saja: sensor digambar tanpa jendela.
        layar = os.environ.get('DISPLAY') or os.environ.get('WAYLAND_DISPLAY')
        opsi_gz = f"-s {'' if layar else '--headless-rendering '}{opsi_gz}"

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(
            get_package_share_directory('ros_gz_sim'), 'launch', 'gz_sim.launch.py')),
        launch_arguments={'gz_args': opsi_gz, 'on_exit_shutdown': 'true'}.items())

    munculkan = Node(
        package='ros_gz_sim', executable='create', output='screen',
        arguments=['-topic', 'robot_description', '-name', 'rtl_robot',
                   '-x', x, '-y', y, '-z', '0.01', '-Y', yaw])
    return [gazebo, munculkan]


def generate_launch_description():
    paket = get_package_share_directory('rtl_robot')
    deskripsi = ParameterValue(
        Command(['xacro ', os.path.join(paket, 'urdf', 'rtl_robot.urdf.xacro')]), value_type=str)

    return LaunchDescription([
        DeclareLaunchArgument('dunia', default_value='arena',
                              description='arena | lorong_kampus | gudang | lintasan'),
        DeclareLaunchArgument('gui', default_value='true', description='Tampilkan jendela Gazebo'),
        DeclareLaunchArgument('rviz', default_value='false', description='Buka RViz2'),
        DeclareLaunchArgument('x', default_value='', description='Posisi awal x (m)'),
        DeclareLaunchArgument('y', default_value='', description='Posisi awal y (m)'),
        DeclareLaunchArgument('yaw', default_value='', description='Arah awal (rad)'),
        DeclareLaunchArgument('penjaga', default_value='true',
                              description='Hentikan robot 1 s setelah perintah terakhir'),

        Node(package='robot_state_publisher', executable='robot_state_publisher',
             parameters=[{'robot_description': deskripsi, 'use_sim_time': True}]),
        OpaqueFunction(function=siapkan),
        Node(package='ros_gz_bridge', executable='parameter_bridge', name='jembatan',
             parameters=[{'config_file': os.path.join(paket, 'config', 'jembatan.yaml'),
                          'use_sim_time': True}]),
        Node(package='rtl_robot', executable='penjaga_gerak', output='screen',
             parameters=[{'use_sim_time': True,
                          'batas_diam': PythonExpression(
                              ["1.0 if '", LaunchConfiguration('penjaga'),
                               "'.lower() in ('true', '1') else 0.0"])}]),
        Node(package='rviz2', executable='rviz2',
             arguments=['-d', os.path.join(paket, 'rviz', 'rtl_robot.rviz')],
             parameters=[{'use_sim_time': True}],
             condition=IfCondition(LaunchConfiguration('rviz'))),
    ])
