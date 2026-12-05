"""
Modul 7 — membaca LaserScan: jarak terdekat di empat sektor dan titik terdekat.

    ros2 run rtl_kendali pembaca_scan --ros-args -p use_sim_time:=true
"""
import math

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from rtl_kendali.lidar import bacaan_sah, jarak_sektor, titik_terdekat
from sensor_msgs.msg import LaserScan

SEKTOR = {'depan': 0.0, 'kiri': math.pi / 2, 'belakang': math.pi, 'kanan': -math.pi / 2}


class PembacaScan(Node):
    def __init__(self):
        super().__init__('pembaca_scan')
        self.declare_parameter('lebar_sektor', 60.0)   # derajat
        self.declare_parameter('periode', 0.5)         # s antar-cetakan
        self.scan = None
        # Profil "sensor data" (best effort): cocok dengan pengirim reliable (jembatan Gazebo)
        # maupun best effort (driver LiDAR sungguhan).
        self.create_subscription(LaserScan, 'scan', self.terima, qos_profile_sensor_data)
        self.create_timer(self.get_parameter('periode').value, self.cetak)
        self.sudah_info = False

    def terima(self, scan):
        self.scan = scan
        if not self.sudah_info:
            self.sudah_info = True
            sah = sum(bacaan_sah(scan, r) for r in scan.ranges)
            self.get_logger().info(
                f'frame {scan.header.frame_id}: {len(scan.ranges)} bacaan, sudut '
                f'{math.degrees(scan.angle_min):.0f}..{math.degrees(scan.angle_max):.0f} deg '
                f'tiap {math.degrees(scan.angle_increment):.2f} deg, jangkauan '
                f'{scan.range_min}..{scan.range_max} m, {sah} bacaan sah')

    def cetak(self):
        if self.scan is None:
            self.get_logger().info('Menunggu /scan ...', throttle_duration_sec=5.0)
            return
        lebar = math.radians(self.get_parameter('lebar_sektor').value)
        teks = '  '.join(f'{nama} {jarak_sektor(self.scan, sudut, lebar):5.2f}'
                         for nama, sudut in SEKTOR.items())
        r, a = titik_terdekat(self.scan)
        self.get_logger().info(f'{teks}  | terdekat {r:.2f} m di {math.degrees(a):+.0f} deg')


def main(args=None):
    try:
        rclpy.init(args=args)
        rclpy.spin(PembacaScan())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
