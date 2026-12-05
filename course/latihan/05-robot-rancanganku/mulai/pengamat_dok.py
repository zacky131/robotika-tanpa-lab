"""
Modul 5 — pengamat dok: memakai TF untuk tahu di mana dok pengisian dilihat dari robot.

Setiap `periode` detik node ini mencari transform base_link -> dok. Jika jaraknya kurang dari
`jarak_isi`, ia memanggil service `isi_daya` (std_srvs/srv/SetBool) untuk mulai mengisi;
jika robot menjauh lagi, pengisian dihentikan.

    ros2 run robot_saya pengamat_dok
"""
import math

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.time import Time
from std_srvs.srv import SetBool
from tf2_ros import Buffer, TransformException, TransformListener

CELAH = 0.05   # m; histeresis agar tidak bolak-balik mulai/berhenti di batas jarak


class PengamatDok(Node):
    def __init__(self):
        super().__init__('pengamat_dok')
        self.declare_parameter('frame_robot', 'base_link')
        self.declare_parameter('frame_dok', 'dok')
        self.declare_parameter('jarak_isi', 0.3)     # m
        self.declare_parameter('periode', 0.2)       # s
        self.declare_parameter('periode_lapor', 2.0)  # s

        self.buffer = Buffer()
        self.listener = TransformListener(self.buffer, self)
        self.klien_isi = self.create_client(SetBool, 'isi_daya')
        self.di_dok = False
        self.waktu_lapor = self.get_clock().now()
        self.create_timer(self.get_parameter('periode').value, self.amati)

    def amati(self):
        robot = self.get_parameter('frame_robot').value
        dok = self.get_parameter('frame_dok').value
        # TODO 1: cari transform `robot` -> `dok` (transform terbaru: Time()).
        #   Jika gagal (TransformException), beri peringatan dan keluar dari fungsi.
        #   Petunjuk: lihat pengamat_tf.py di paket rtl_tf.
        # TODO 2: dari translasinya hitung `jarak` (m) dan `arah` (derajat, + = kiri),
        #   lalu panggil self.lapor(jarak, arah).
        # TODO 3: jika belum di dok dan jarak < jarak_isi: tandai di dok, minta_isi(True).
        #   Jika sudah di dok dan jarak > jarak_isi + CELAH: tandai pergi, minta_isi(False).
        #   Kenapa perlu CELAH? Coba tanpa CELAH, berhenti tepat di batas, dan lihat log-nya.

    def lapor(self, jarak, arah):
        sekarang = self.get_clock().now()
        if (sekarang - self.waktu_lapor).nanoseconds * 1e-9 < self.get_parameter(
                'periode_lapor').value:
            return
        self.waktu_lapor = sekarang
        if abs(arah) < 5:
            arah_teks = 'lurus di depan'
        else:
            arah_teks = f"{abs(arah):.0f}° ke {'kiri' if arah > 0 else 'kanan'}"
        self.get_logger().info(f'Dok: {jarak:.2f} m, {arah_teks}')

    def minta_isi(self, nyalakan):
        if not self.klien_isi.service_is_ready():
            self.get_logger().warn('Service isi_daya belum tersedia (simulator_baterai mati?)')
            return
        # Tidak menunggu jawaban di sini: callback timer harus selesai cepat
        masa_depan = self.klien_isi.call_async(SetBool.Request(data=nyalakan))
        masa_depan.add_done_callback(
            lambda f: self.get_logger().info(f'isi_daya: {f.result().message}'))


def main(args=None):
    try:
        rclpy.init(args=args)
        rclpy.spin(PengamatDok())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
