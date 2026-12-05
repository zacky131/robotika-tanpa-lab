"""
Modul 7 — penyusur dinding kanan dengan PID.

    IKUTI ──(depan < jarak_depan)────► BELOK_KIRI ──(depan lega)──► IKUTI
      │  ▲
      │  └──(dinding kanan ketemu lagi)──┐
      └──(dinding kanan hilang)──► CARI ─┘

IKUTI: PID menjaga jarak ke dinding kanan = `jarak_dinding`. Galat = jarak_dinding - jarak
terukur: terlalu dekat -> galat positif -> belok kiri (angular.z positif).
BELOK_KIRI: ada dinding di depan (sudut dalam): putar di tempat ke kiri.
CARI: dinding kanan hilang (sudut luar, pintu): melengkung ke kanan sampai ketemu lagi.

    ros2 run robot_saya penyusur_dinding --ros-args -p use_sim_time:=true
"""
from enum import Enum
import math

from geometry_msgs.msg import Twist
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from robot_saya.lidar import jarak_sektor
from robot_saya.pid import Pid
from sensor_msgs.msg import LaserScan


class Keadaan(Enum):
    IKUTI = 1
    BELOK_KIRI = 2
    CARI = 3


class PenyusurDinding(Node):
    def __init__(self):
        super().__init__('penyusur_dinding')
        for nama, nilai in (('jarak_dinding', 0.4), ('kecepatan', 0.3), ('belok_maks', 1.5),
                            ('kp', 3.0), ('ki', 0.0), ('kd', 0.5),
                            ('jarak_depan', 0.45), ('batas_hilang', 0.9)):
            self.declare_parameter(nama, nilai)
        self.p = lambda nama: self.get_parameter(nama).value
        self.pid = Pid(self.p('kp'), self.p('ki'), self.p('kd'), batas=self.p('belok_maks'),
                       batas_integral=0.5)
        self.pub = self.create_publisher(Twist, 'cmd_vel', 10)
        self.create_subscription(LaserScan, 'scan', self.terima, qos_profile_sensor_data)
        self.scan = None
        self.keadaan = Keadaan.IKUTI
        self.waktu_lalu = None
        self.create_timer(0.05, self.langkah)

    def terima(self, scan):
        self.scan = scan

    def ganti(self, baru, alasan):
        self.get_logger().info(f'{self.keadaan.name} -> {baru.name} ({alasan})')
        self.keadaan = baru
        self.pid.reset()

    def langkah(self):
        sekarang = self.get_clock().now().nanoseconds * 1e-9
        dt = 0.05 if self.waktu_lalu is None else sekarang - self.waktu_lalu
        self.waktu_lalu = sekarang
        if self.scan is None or dt <= 0:
            return
        rad = math.radians
        depan = jarak_sektor(self.scan, 0.0, rad(60))
        # Jarak tegak lurus ke dinding kanan: sinar kanan (-90 deg) atau sinar serong
        # kanan-depan (-45 deg) dikali cos 45 deg — yang serong melihat tikungan lebih awal.
        kanan = min(jarak_sektor(self.scan, rad(-90), rad(30)),
                    jarak_sektor(self.scan, rad(-45), rad(20)) * math.cos(rad(45)))
        target = self.p('jarak_dinding')

        # TODO 1 (transisi), diperiksa berurutan:
        #   - dari keadaan mana pun: depan < jarak_depan -> BELOK_KIRI
        #   - BELOK_KIRI -> IKUTI jika depan > jarak_depan + 0.15
        #   - IKUTI -> CARI jika kanan > batas_hilang
        #   - CARI -> IKUTI jika kanan < target + 0.15
        #   Pakai self.ganti(baru, alasan): ia juga me-reset PID.

        cmd = Twist()
        v = self.p('kecepatan')
        if self.keadaan == Keadaan.IKUTI:
            # TODO 2: angular.z dari PID. Galat = target - kanan (terlalu dekat -> galat positif
            #         -> belok kiri). linear.x = v, dikurangi saat belok tajam, misalnya
            #         v * (1 - 0.6 * |angular.z| / belok_maks).
            pass
        elif self.keadaan == Keadaan.BELOK_KIRI:
            # TODO 3: putar di tempat ke kiri, misalnya angular.z = 0.6 * belok_maks.
            pass
        else:
            # TODO 4 (CARI): melengkung ke kanan dengan jari-jari = target:
            #         linear.x = 0.6 * v, angular.z = -linear.x / target.
            pass
        del dt, depan, kanan, target, v   # hapus baris ini setelah TODO selesai
        self.pub.publish(cmd)


def main(args=None):
    try:
        rclpy.init(args=args)
        rclpy.spin(PenyusurDinding())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
