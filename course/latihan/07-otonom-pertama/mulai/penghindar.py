"""
Modul 7 — penghindar rintangan: mesin keadaan dua keadaan.

    MAJU ──(depan < jarak_aman)──► BELOK ──(depan > jarak_aman + celah)──► MAJU

Saat mulai BELOK, robot memilih sisi yang lebih lega dan TIDAK berganti sisi sampai selesai
belok (tanpa itu robot bisa bergoyang kiri-kanan di depan sudut).

    ros2 run robot_saya penghindar --ros-args -p use_sim_time:=true
"""
from enum import Enum
import math

from geometry_msgs.msg import Twist
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from robot_saya.lidar import jarak_sektor
from sensor_msgs.msg import LaserScan


class Keadaan(Enum):
    MAJU = 1
    BELOK = 2


class Penghindar(Node):
    def __init__(self):
        super().__init__('penghindar')
        for nama, nilai in (('kecepatan', 0.3), ('kecepatan_belok', 1.2),
                            ('jarak_aman', 0.5), ('celah', 0.2), ('lebar_depan', 70.0)):
            self.declare_parameter(nama, nilai)
        self.p = lambda nama: self.get_parameter(nama).value
        self.pub = self.create_publisher(Twist, 'cmd_vel', 10)
        self.create_subscription(LaserScan, 'scan', self.terima, qos_profile_sensor_data)
        self.scan = None
        self.keadaan = Keadaan.MAJU
        self.arah = 1.0              # +1 belok kiri, -1 belok kanan
        self.create_timer(0.05, self.langkah)

    def terima(self, scan):
        self.scan = scan

    def ganti(self, baru, alasan):
        self.get_logger().info(f'{self.keadaan.name} -> {baru.name} ({alasan})')
        self.keadaan = baru

    def langkah(self):
        if self.scan is None:
            return
        depan = jarak_sektor(self.scan, 0.0, math.radians(self.p('lebar_depan')))
        kiri = jarak_sektor(self.scan, math.radians(60), math.radians(60))
        kanan = jarak_sektor(self.scan, math.radians(-60), math.radians(60))

        # TODO 1 (transisi): MAJU -> BELOK jika depan < jarak_aman. Saat itu pilih arah belok
        #         SEKALI: self.arah = +1.0 (kiri) jika kiri >= kanan, selain itu -1.0.
        #         Pakai self.ganti(baru, alasan) agar perpindahan tercatat di log.
        # TODO 2 (transisi): BELOK -> MAJU jika depan > jarak_aman + celah (histeresis).
        del depan, kiri, kanan   # hapus baris ini setelah TODO 1-2 selesai

        cmd = Twist()
        # TODO 3 (aksi): MAJU -> linear.x = kecepatan. BELOK -> angular.z = arah * kecepatan_belok
        #         (berputar di tempat).
        self.pub.publish(cmd)


def main(args=None):
    try:
        rclpy.init(args=args)
        rclpy.spin(Penghindar())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
