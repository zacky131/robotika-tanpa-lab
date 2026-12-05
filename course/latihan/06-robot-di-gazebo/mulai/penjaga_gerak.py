"""
Modul 6 — penjaga gerak: robot berhenti sendiri jika perintah berhenti datang.

Gazebo (dan banyak driver motor) terus menjalankan perintah TERAKHIR. Jika node yang mengirim
/cmd_vel mati atau macet, robot melaju terus. Node ini duduk di antara semua pengirim perintah
dan robot:

    teleop / node-mu / Nav2 ──/cmd_vel──► [penjaga_gerak] ──/cmd_vel_aman──► jembatan ─► Gazebo

- Perintah diteruskan langsung, dibatasi `kecepatan_maks` dan `belok_maks`.
- Jika tidak ada perintah baru selama `batas_diam` detik, penjaga mengirim nol.

    ros2 run robot_saya penjaga_gerak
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
        self.declare_parameter('kecepatan_maks', 0.4)   # m/s
        self.declare_parameter('belok_maks', 2.0)       # rad/s
        self.pub = self.create_publisher(Twist, 'cmd_vel_aman', 10)
        self.create_subscription(Twist, 'cmd_vel', self.terima, 10)
        self.waktu_terakhir = None
        self.berhenti = True
        self.create_timer(0.1, self.periksa)

    def terima(self, perintah):
        # TODO 1: buat Twist baru berisi linear.x dan angular.z yang sudah dibatasi
        #   (fungsi batasi), kirim ke cmd_vel_aman, lalu catat waktu terima dan berhenti = False.
        pass

    def periksa(self):
        if self.waktu_terakhir is None:
            return
        # TODO 2: hitung berapa detik sejak perintah terakhir. Jika lebih dari batas_diam,
        #   kirim Twist() (nol) — setiap kali, bukan sekali saja. Beri peringatan di log hanya
        #   saat robot BARU berhenti (pakai self.berhenti), agar log tidak banjir.


def main(args=None):
    try:
        rclpy.init(args=args)
        rclpy.spin(PenjagaGerak())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
