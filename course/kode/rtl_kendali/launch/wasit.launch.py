"""
Wasit lomba Modul 7.

    ros2 launch rtl_kendali wasit.launch.py lomba:=dinding     # satu putaran di dunia lintasan
    ros2 launch rtl_kendali wasit.launch.py lomba:=jelajah     # 180 s bebas di dunia mana pun

Untuk robot bulat (misalnya robot_saya): tambahkan jari_jari:=0.11 (dan lidar_x jika LiDAR
tidak di pusat badan). Bawaan: badan kotak 30 x 24 cm milik rtl_robot.
"""
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

# Titik periksa dunia `lintasan` (sama dengan LINTASAN_PERIKSA di rtl_dunia/scripts/buat_dunia.py)
LINTASAN = [5.5, 2.4, 1.0, 4.8, -1.5, 2.4, -0.8, 0.0]


def siapkan(context):
    nilai = {n: LaunchConfiguration(n).perform(context)
             for n in ('lomba', 'durasi', 'jari_jari', 'setengah_panjang', 'setengah_lebar',
                       'lidar_x', 'berkas_hasil')}
    lomba = nilai.pop('lomba')
    if lomba not in ('dinding', 'jelajah'):
        raise RuntimeError(f"lomba '{lomba}' tidak dikenal. Pilihan: dinding, jelajah")
    param = {k: float(v) for k, v in nilai.items() if k != 'berkas_hasil'}
    param['berkas_hasil'] = nilai['berkas_hasil']
    param['use_sim_time'] = True
    if lomba == 'dinding':
        param['titik_periksa'] = LINTASAN
        param['radius_periksa'] = 0.8
    return [Node(package='rtl_kendali', executable='wasit', output='screen',
                 parameters=[param])]


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('lomba', default_value='dinding', description='dinding | jelajah'),
        DeclareLaunchArgument('durasi', default_value='180.0',
                              description='Batas waktu (s waktu simulasi)'),
        DeclareLaunchArgument('jari_jari', default_value='0.0',
                              description='Jari-jari robot bulat (0 = kotak)'),
        DeclareLaunchArgument('setengah_panjang', default_value='0.15'),
        DeclareLaunchArgument('setengah_lebar', default_value='0.12'),
        DeclareLaunchArgument('lidar_x', default_value='0.0'),
        DeclareLaunchArgument('berkas_hasil', default_value='',
                              description='Simpan hasil ke berkas ini (opsional)'),
        OpaqueFunction(function=siapkan),
    ])
