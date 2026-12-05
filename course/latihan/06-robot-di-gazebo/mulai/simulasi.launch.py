"""
Modul 6 — robot_saya di Gazebo Harmonic.

    ros2 launch robot_saya simulasi.launch.py                       # dunia ruang_saya
    ros2 launch robot_saya simulasi.launch.py rviz:=true
    ros2 launch robot_saya simulasi.launch.py gui:=false            # tanpa jendela Gazebo
    D=$(ros2 pkg prefix rtl_dunia)/share/rtl_dunia/worlds
    ros2 launch robot_saya simulasi.launch.py dunia:=$D/arena.sdf

Gerakkan dari terminal lain (TAHAN tombolnya: penjaga_gerak menghentikan robot 1 detik
setelah perintah terakhir):
    ros2 run teleop_twist_keyboard teleop_twist_keyboard
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def gazebo(context):
    # Argumen gz sim: -r = langsung jalan; -s = server saja, tanpa jendela (sensor tetap jalan).
    # --headless-rendering hanya jika tidak ada layar (SSH); di WSL2 cara itu membuat Gazebo mati.
    opsi = '-r ' + LaunchConfiguration('dunia').perform(context)
    if LaunchConfiguration('gui').perform(context).lower() in ('false', '0'):
        layar = os.environ.get('DISPLAY') or os.environ.get('WAYLAND_DISPLAY')
        opsi = ('-s ' if layar else '-s --headless-rendering ') + opsi
    return [IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(
            get_package_share_directory('ros_gz_sim'), 'launch', 'gz_sim.launch.py')),
        launch_arguments={'gz_args': opsi, 'on_exit_shutdown': 'true'}.items())]


def generate_launch_description():
    paket = get_package_share_directory('robot_saya')
    deskripsi = ParameterValue(
        Command(['xacro ', os.path.join(paket, 'urdf', 'robot_saya.urdf.xacro')]), value_type=str)
    waktu_sim = {'use_sim_time': True}
    arg = LaunchConfiguration

    return LaunchDescription([
        DeclareLaunchArgument('dunia',
                              default_value=os.path.join(paket, 'worlds', 'ruang_saya.sdf'),
                              description='Berkas dunia .sdf'),
        DeclareLaunchArgument('gui', default_value='true', description='Tampilkan jendela Gazebo'),
        DeclareLaunchArgument('rviz', default_value='false', description='Buka RViz2'),
        DeclareLaunchArgument('x', default_value='0.0'),
        DeclareLaunchArgument('y', default_value='0.0'),
        DeclareLaunchArgument('yaw', default_value='0.0'),

        OpaqueFunction(function=gazebo),
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             parameters=[{'robot_description': deskripsi}, waktu_sim]),
        # TODO 1: munculkan robot: node `create` dari paket ros_gz_sim, dengan argumen
        #   -topic robot_description, -name robot_saya, -x/-y/-Y dari argumen launch, -z 0.01
        # TODO 2: jembatan: node `parameter_bridge` dari paket ros_gz_bridge, parameter
        #   config_file = config/jembatan.yaml paketmu, dan waktu_sim
        Node(package='robot_saya', executable='penjaga_gerak', parameters=[waktu_sim],
             output='screen'),
        Node(package='rviz2', executable='rviz2',
             arguments=['-d', os.path.join(paket, 'rviz', 'simulasi.rviz')],
             parameters=[waktu_sim], condition=IfCondition(arg('rviz'))),
    ])
