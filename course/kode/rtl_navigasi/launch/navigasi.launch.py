"""
Modul 10 — Nav2: lokalisasi dan navigasi + RViz.

Lokalisasi: map_server + AMCL. Navigasi: planner, controller, behavior, BT navigator, waypoint
follower, velocity smoother.

    ros2 launch rtl_robot simulasi.launch.py dunia:=gudang         # terminal 1
    ros2 launch rtl_navigasi navigasi.launch.py                     # terminal 2
    ros2 launch rtl_navigasi navigasi.launch.py peta:=$HOME/peta/gudang.yaml jari_jari:=0.11
    ros2 launch rtl_navigasi navigasi.launch.py slam:=true      # memetakan sambil bernavigasi

Dengan slam:=true, map_server dan AMCL tidak dijalankan; slam_toolbox (rtl_peta) yang mengirim
/map dan TF map -> odom, dan Nav2 merencanakan jalur di peta yang sedang tumbuh (sel tak diketahui
boleh dilewati). Tujuan di luar peta yang sudah ada ditolak ("outside bounds"): kirim tujuan
bertahap ke tempat yang sudah terlihat. Simpan petanya dengan map_saver_cli seperti di Modul 9.

Alur perintah gerak:
    controller_server / behavior_server ──/cmd_vel_nav──► velocity_smoother ──/cmd_vel──►
    penjaga_gerak ──/cmd_vel_aman──► Gazebo
Robot fisik (robotika-tanpa-lab-hardware): tambahkan sim:=false (jam komputer, bukan jam
Gazebo) dan jari_jari yang sesuai robotmu. Di robot fisik /cmd_vel langsung ke jembatan Arduino.

Semua server Nav2 adalah lifecycle node. lifecycle_manager_lokalisasi menyalakan map_server dan
AMCL; 5 detik kemudian lifecycle_manager_navigasi menyalakan server lainnya.
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, TimerAction
from launch.conditions import IfCondition, UnlessCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node, SetParameter
from launch_ros.descriptions import ParameterFile
from launch_ros.parameter_descriptions import ParameterValue
from nav2_common.launch import RewrittenYaml

LOKALISASI = ['map_server', 'amcl']
NAVIGASI = ['controller_server', 'planner_server', 'behavior_server', 'bt_navigator',
            'waypoint_follower', 'velocity_smoother']


def generate_launch_description():
    paket = get_package_share_directory('rtl_navigasi')
    arg = LaunchConfiguration
    parameter = ParameterFile(RewrittenYaml(
        source_file=arg('parameter'),
        param_rewrites={'yaml_filename': arg('peta'),
                        'robot_radius': arg('jari_jari')},
        convert_types=True), allow_substs=True)
    ke_smoother = [('cmd_vel', 'cmd_vel_nav')]

    tanpa_slam = UnlessCondition(arg('slam'))

    def server(paket_nav, nama, remap=(), kondisi=None):
        return Node(package=paket_nav, executable=nama, name=nama, output='screen',
                    parameters=[parameter], remappings=list(remap), condition=kondisi)

    return LaunchDescription([
        DeclareLaunchArgument('peta', default_value=os.path.join(paket, 'peta', 'gudang.yaml'),
                              description='Peta .yaml (dari map_saver_cli)'),
        DeclareLaunchArgument('parameter',
                              default_value=os.path.join(paket, 'config', 'nav2.yaml'),
                              description='Berkas parameter Nav2'),
        DeclareLaunchArgument('jari_jari', default_value='0.20',
                              description='Jari-jari robot untuk costmap (m)'),
        DeclareLaunchArgument('rviz', default_value='true', description='Buka RViz2'),
        DeclareLaunchArgument('slam', default_value='false',
                              description='true = slam_toolbox, bukan map_server + AMCL'),
        DeclareLaunchArgument('sim', default_value='true',
                              description='true = jam simulasi Gazebo, false = robot fisik'),
        # semua node (termasuk costmap) memakai jam yang sama: simulasi atau komputer
        SetParameter('use_sim_time', ParameterValue(arg('sim'), value_type=bool)),

        server('nav2_map_server', 'map_server', kondisi=tanpa_slam),
        server('nav2_amcl', 'amcl', kondisi=tanpa_slam),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(
                get_package_share_directory('rtl_peta'), 'launch', 'slam.launch.py')),
            launch_arguments={'rviz': 'false', 'sim': arg('sim')}.items(),
            condition=IfCondition(arg('slam'))),
        server('nav2_controller', 'controller_server', ke_smoother),
        server('nav2_planner', 'planner_server'),
        server('nav2_behaviors', 'behavior_server', ke_smoother),
        server('nav2_bt_navigator', 'bt_navigator'),
        server('nav2_waypoint_follower', 'waypoint_follower'),
        server('nav2_velocity_smoother', 'velocity_smoother',
               [('cmd_vel', 'cmd_vel_nav'), ('cmd_vel_smoothed', 'cmd_vel')]),
        Node(package='nav2_lifecycle_manager', executable='lifecycle_manager',
             name='lifecycle_manager_lokalisasi', output='screen',
             parameters=[{'autostart': True, 'node_names': LOKALISASI}], condition=tanpa_slam),
        # Costmap global butuh TF map -> odom dari AMCL saat diaktifkan: beri AMCL waktu
        # memproses scan pertamanya sebelum server navigasi dinyalakan.
        TimerAction(period=5.0, actions=[Node(
            package='nav2_lifecycle_manager', executable='lifecycle_manager',
            name='lifecycle_manager_navigasi', output='screen',
            parameters=[{'autostart': True, 'node_names': NAVIGASI}])]),
        Node(package='rviz2', executable='rviz2', output='log',
             arguments=['-d', os.path.join(paket, 'rviz', 'navigasi.rviz')],
             condition=IfCondition(arg('rviz'))),
    ])
