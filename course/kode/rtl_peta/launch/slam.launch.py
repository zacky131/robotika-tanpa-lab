"""
Modul 9 — SLAM dengan slam_toolbox (online async) + RViz.

    ros2 launch rtl_robot simulasi.launch.py dunia:=gudang       # terminal 1
    ros2 launch rtl_peta slam.launch.py                           # terminal 2
    ros2 run nav2_map_server map_saver_cli -f ~/peta/gudang       # simpan peta (.pgm + .yaml)

Melanjutkan peta yang pernah diserialisasi (layanan /slam_toolbox/serialize_map):
    ros2 launch rtl_peta slam.launch.py lanjutkan:=$HOME/peta/gudang
Robot harus dimunculkan di pose awal yang sama seperti saat peta itu mulai dibuat.

Robot fisik (robotika-tanpa-lab-hardware): tambahkan sim:=false agar node memakai jam komputer,
bukan jam simulasi Gazebo.

slam_toolbox adalah *lifecycle node*: launch ini mengonfigurasi lalu mengaktifkannya.
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, EmitEvent, OpaqueFunction, RegisterEventHandler
from launch.conditions import IfCondition
from launch.events import matches_action
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import LifecycleNode, Node
from launch_ros.event_handlers import OnStateTransition
from launch_ros.events.lifecycle import ChangeState
from launch_ros.parameter_descriptions import ParameterValue
from lifecycle_msgs.msg import Transition


def slam(context):
    sim = LaunchConfiguration('sim').perform(context).lower() == 'true'
    parameter = [LaunchConfiguration('parameter').perform(context), {'use_sim_time': sim}]
    lanjutkan = LaunchConfiguration('lanjutkan').perform(context)
    if lanjutkan:
        parameter.append({'map_file_name': lanjutkan, 'map_start_pose': [0.0, 0.0, 0.0]})
    node = LifecycleNode(package='slam_toolbox', executable='async_slam_toolbox_node',
                         name='slam_toolbox', namespace='', output='screen',
                         parameters=parameter)
    konfigurasi = EmitEvent(event=ChangeState(lifecycle_node_matcher=matches_action(node),
                                              transition_id=Transition.TRANSITION_CONFIGURE))
    aktifkan = RegisterEventHandler(OnStateTransition(
        target_lifecycle_node=node, start_state='configuring', goal_state='inactive',
        entities=[EmitEvent(event=ChangeState(lifecycle_node_matcher=matches_action(node),
                                              transition_id=Transition.TRANSITION_ACTIVATE))]))
    return [node, aktifkan, konfigurasi]


def generate_launch_description():
    paket = get_package_share_directory('rtl_peta')
    return LaunchDescription([
        DeclareLaunchArgument('parameter',
                              default_value=os.path.join(paket, 'config', 'slam.yaml'),
                              description='Berkas parameter slam_toolbox'),
        DeclareLaunchArgument('lanjutkan', default_value='',
                              description='Peta serialisasi (tanpa ekstensi) untuk dilanjutkan'),
        DeclareLaunchArgument('rviz', default_value='true', description='Buka RViz2'),
        DeclareLaunchArgument('sim', default_value='true',
                              description='true = jam simulasi Gazebo, false = robot fisik'),
        OpaqueFunction(function=slam),
        Node(package='rviz2', executable='rviz2', output='log',
             arguments=['-d', os.path.join(paket, 'rviz', 'slam.rviz')],
             parameters=[{'use_sim_time': ParameterValue(LaunchConfiguration('sim'),
                                                          value_type=bool)}],
             condition=IfCondition(LaunchConfiguration('rviz'))),
    ])
