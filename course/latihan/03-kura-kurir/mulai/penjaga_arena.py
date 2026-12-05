"""
Latihan 03 — TITIK AWAL: service `reset_arena`.

Lengkapi bagian TODO. Satu panggilan service harus mengembalikan arena ke keadaan awal:
pena diangkat, kura-kura dipindah ke titik awal, pena diturunkan, layar dibersihkan.

    ros2 run kura_saya penjaga_arena
    ros2 service call /reset_arena std_srvs/srv/Trigger
"""
import rclpy
from rclpy.callback_groups import MutuallyExclusiveCallbackGroup
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from std_srvs.srv import Empty, Trigger
from turtlesim.srv import SetPen, TeleportAbsolute


class PenjagaArena(Node):
    def __init__(self):
        super().__init__('penjaga_arena')
        self.declare_parameter('titik_awal_x', 5.544)
        self.declare_parameter('titik_awal_y', 5.544)
        self.declare_parameter('titik_awal_theta', 0.0)

        # Klien untuk service milik turtlesim. Nama relatif (tanpa "/" di depan)
        # agar ikut namespace. Callback group sendiri: lihat Modul 3, Bagian C.
        grup = MutuallyExclusiveCallbackGroup()
        self.klien_pena = self.create_client(SetPen, 'turtle1/set_pen', callback_group=grup)
        self.klien_teleport = self.create_client(
            TeleportAbsolute, 'turtle1/teleport_absolute', callback_group=grup)
        self.klien_bersihkan = self.create_client(Empty, 'clear', callback_group=grup)

        # TODO 1: buat server service bertipe Trigger bernama 'reset_arena'
        #         yang memanggil self.layani_reset

    async def layani_reset(self, permintaan, jawaban):
        # TODO 2: jika salah satu service turtlesim belum siap (service_is_ready()),
        #         isi jawaban.success = False dan jawaban.message, lalu kembalikan jawaban.

        # TODO 3: angkat pena:  await self.klien_pena.call_async(SetPen.Request(off=1))

        # TODO 4: teleport ke titik awal (baca dari parameter titik_awal_x/y/theta)

        # TODO 5: turunkan pena lagi (warna bawaan turtlesim: r=179, g=184, b=255, width=3)

        # TODO 6: bersihkan layar dengan service 'clear' (tipe Empty)

        jawaban.success = True
        jawaban.message = 'Arena direset'
        return jawaban


def main(args=None):
    try:
        rclpy.init(args=args)
        rclpy.spin(PenjagaArena())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
