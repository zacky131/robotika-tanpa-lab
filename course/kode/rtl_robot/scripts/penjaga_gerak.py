#!/usr/bin/env python3
"""
Penjaga gerak rtl_robot: robot berhenti sendiri jika perintah berhenti datang.

Plugin DiffDrive di Gazebo menjalankan perintah TERAKHIR selamanya. Node ini duduk di antara
semua pengirim perintah dan robot:

    teleop / node-mu / Nav2 ──/cmd_vel──► [penjaga_gerak] ──/cmd_vel_aman──► jembatan ─► Gazebo

- Perintah diteruskan langsung, dibatasi `kecepatan_maks` dan `belok_maks`.
- Jika tidak ada perintah baru selama `batas_diam` detik, penjaga mengirim nol.
  `batas_diam` <= 0 mematikan penjagaan (perintah hanya diteruskan).

Dijalankan otomatis oleh simulasi.launch.py (matikan dengan penjaga:=false).
"""
from geometry_msgs.msg import Twist
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node


def batasi(nilai, maks):
    return max(-maks, min(maks, nilai))


class PenjagaGerak(Node):
    def __init__(self):
        super().__init__('penjaga_gerak')
        self.declare_parameter('batas_diam', 1.0)       # s tanpa perintah -> berhenti
        self.declare_parameter('kecepatan_maks', 0.5)   # m/s
        self.declare_parameter('belok_maks', 2.0)       # rad/s
        self.pub = self.create_publisher(Twist, 'cmd_vel_aman', 10)
        self.create_subscription(Twist, 'cmd_vel', self.terima, 10)
        self.waktu_terakhir = None
        self.berhenti = True
        self.create_timer(0.1, self.periksa)

    def terima(self, perintah):
        aman = Twist()
        aman.linear.x = batasi(perintah.linear.x, self.get_parameter('kecepatan_maks').value)
        aman.angular.z = batasi(perintah.angular.z, self.get_parameter('belok_maks').value)
        self.pub.publish(aman)
        self.waktu_terakhir = self.get_clock().now()
        self.berhenti = False

    def periksa(self):
        batas = self.get_parameter('batas_diam').value
        if self.waktu_terakhir is None or batas <= 0:
            return
        diam = (self.get_clock().now() - self.waktu_terakhir).nanoseconds * 1e-9
        if diam > batas:
            # Kirim nol berulang (bukan sekali) agar pasti sampai walau satu pesan hilang
            self.pub.publish(Twist())
            if not self.berhenti:
                self.berhenti = True
                self.get_logger().warn(
                    f'Tidak ada perintah selama {diam:.1f} s — robot dihentikan')


def main(args=None):
    try:
        rclpy.init(args=args)
        rclpy.spin(PenjagaGerak())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
