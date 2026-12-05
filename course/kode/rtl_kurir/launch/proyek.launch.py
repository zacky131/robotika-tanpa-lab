"""
Proyek akhir — Robot Kurir Kampus: wasit + orang lewat di dunia lorong_kampus.

    ros2 launch rtl_robot simulasi.launch.py dunia:=lorong_kampus     # atau robotmu, x:=1.0
    ros2 launch <paketmu> <navigasimu>.launch.py ...
    ros2 launch rtl_kurir proyek.launch.py                            # pesanan dikirim sekali
    ros2 launch rtl_kurir proyek.launch.py benih:=7 jari_jari:=0.11   # pesanan tetap, robot bulat

Argumen: jumlah (ruang per pesanan, 3), benih (-1 = acak), durasi (batas waktu, 600 s),
orang (true/false), jari_jari (0 = badan kotak rtl_robot), berkas_hasil.
"""
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    arg = LaunchConfiguration
    bulat = lambda n: ParameterValue(arg(n), value_type=int)  # noqa: E731
    pecahan = lambda n: ParameterValue(arg(n), value_type=float)  # noqa: E731
    pakai_orang = IfCondition(arg('orang'))
    return LaunchDescription([
        DeclareLaunchArgument('jumlah', default_value='3', description='Ruang per pesanan'),
        DeclareLaunchArgument('benih', default_value='-1',
                              description='Benih acak pesanan dan orang (-1 = acak)'),
        DeclareLaunchArgument('durasi', default_value='600.0', description='Batas waktu (s)'),
        DeclareLaunchArgument('orang', default_value='true', description='Orang lewat'),
        DeclareLaunchArgument('jari_jari', default_value='0.0',
                              description='Jari-jari robot bulat (0 = kotak rtl_robot)'),
        DeclareLaunchArgument('berkas_hasil', default_value='',
                              description='Simpan hasil ke berkas ini (opsional)'),
        Node(package='rtl_kurir', executable='wasit_kurir', output='screen',
             parameters=[{'use_sim_time': True, 'jumlah': bulat('jumlah'),
                          'benih': bulat('benih'), 'durasi': pecahan('durasi'),
                          'jari_jari': pecahan('jari_jari'),
                          'berkas_hasil': arg('berkas_hasil')}]),
        Node(package='ros_gz_bridge', executable='parameter_bridge', name='jembatan_set_pose',
             arguments=['/world/lorong_kampus/set_pose@ros_gz_interfaces/srv/SetEntityPose'],
             condition=pakai_orang),
        Node(package='rtl_kurir', executable='orang_lewat', output='screen',
             parameters=[{'use_sim_time': True, 'benih': bulat('benih')}],
             condition=pakai_orang),
    ])
