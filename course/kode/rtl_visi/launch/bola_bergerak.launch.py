"""
Modul 8 — bola merah yang bergerak di arena, untuk menguji robot pengikut bola.

    ros2 launch rtl_visi bola_bergerak.launch.py                    # 120 s
    ros2 launch rtl_visi bola_bergerak.launch.py durasi:=60 kecepatan:=0.2

Jalankan setelah simulasi arena hidup. Bola mulai bergerak saat robot bergeser 5 cm; di akhir
`durasi`, penggerak_bola mencetak HASIL lalu berhenti (bola diam di tempat).
"""
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    arg = LaunchConfiguration
    return LaunchDescription([
        DeclareLaunchArgument('dunia', default_value='arena', description='Nama dunia Gazebo'),
        DeclareLaunchArgument('durasi', default_value='120.0', description='Lama penilaian (s)'),
        DeclareLaunchArgument('kecepatan', default_value='0.15',
                              description='Kecepatan bola (m/s)'),
        DeclareLaunchArgument('jarak_sentuh', default_value='0.3',
                              description='Jarak pusat robot-bola yang dihitung menyentuh (m)'),
        # Jembatan service Gazebo -> ROS untuk memindahkan model
        Node(package='ros_gz_bridge', executable='parameter_bridge', name='jembatan_set_pose',
             arguments=[['/world/', arg('dunia'),
                         '/set_pose@ros_gz_interfaces/srv/SetEntityPose']]),
        Node(package='rtl_visi', executable='penggerak_bola', output='screen',
             parameters=[{'use_sim_time': True,
                          'dunia': arg('dunia'),
                          'durasi': ParameterValue(arg('durasi'), value_type=float),
                          'kecepatan': ParameterValue(arg('kecepatan'), value_type=float),
                          'jarak_sentuh': ParameterValue(arg('jarak_sentuh'), value_type=float)}]),
    ])
