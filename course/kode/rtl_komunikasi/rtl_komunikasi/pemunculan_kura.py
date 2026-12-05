"""
Modul 3 — klien service: memunculkan beberapa kura-kura sekaligus.

Node ini memanggil service `spawn` milik turtlesim beberapa kali, menyusun
kura-kura baru melingkar di tengah layar, lalu selesai.

    ros2 run turtlesim turtlesim_node
    ros2 run rtl_komunikasi pemunculan_kura --ros-args -p jumlah:=5
"""
import math

import rclpy
from rclpy.node import Node
from turtlesim.srv import Spawn

PUSAT = 5.544   # titik tengah layar turtlesim


class PemunculanKura(Node):
    def __init__(self):
        super().__init__('pemunculan_kura')
        self.declare_parameter('jumlah', 3)
        self.declare_parameter('jari_jari', 3.0)
        self.klien = self.create_client(Spawn, 'spawn')

    def munculkan_semua(self):
        if not self.klien.wait_for_service(timeout_sec=5.0):
            self.get_logger().error('Service "spawn" tidak ditemukan. Sudahkah turtlesim jalan?')
            return
        jumlah = self.get_parameter('jumlah').value
        r = self.get_parameter('jari_jari').value
        for i in range(jumlah):
            sudut = 2 * math.pi * i / jumlah
            permintaan = Spawn.Request()
            permintaan.x = PUSAT + r * math.cos(sudut)
            permintaan.y = PUSAT + r * math.sin(sudut)
            permintaan.theta = sudut + math.pi / 2          # menghadap searah lingkaran
            permintaan.name = f'kura_{i + 1}'

            masa_depan = self.klien.call_async(permintaan)   # 1. kirim permintaan
            rclpy.spin_until_future_complete(self, masa_depan, timeout_sec=5.0)  # 2. tunggu
            jawaban = masa_depan.result()                     # 3. ambil jawaban
            if jawaban is None:
                self.get_logger().error(f'Gagal memunculkan {permintaan.name}')
            else:
                self.get_logger().info(f'Muncul: {jawaban.name}')


def main(args=None):
    rclpy.init(args=args)
    node = PemunculanKura()
    try:
        node.munculkan_semua()
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
