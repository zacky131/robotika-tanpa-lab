"""
Modul 9 — penilai peta: membandingkan peta SLAM dengan peta sebenarnya dari berkas dunia.

Mode langsung (mendengar /map selama SLAM berjalan), dicatat tiap `periode` detik:
    ros2 run rtl_peta penilai_peta --ros-args -p use_sim_time:=true -p dunia:=gudang
Mode berkas (peta tersimpan), dinilai sekali lalu keluar:
    ros2 run rtl_peta penilai_peta --ros-args -p dunia:=gudang -p berkas_peta:=$HOME/peta/g.yaml

`dunia` = nama dunia rtl_dunia atau path berkas .sdf. `x`, `y`, `yaw` = pose awal robot saat
SLAM dimulai (frame map berpusat di sana); samakan dengan argumen launch simulasi.
`berkas_hasil` (CSV, opsional) mencatat waktu, cakupan, dinding tepat, galat, dan luas.
"""
import os
import sys

from ament_index_python.packages import get_package_share_directory
from nav_msgs.msg import OccupancyGrid
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile
from rtl_peta.penilaian import nilai_peta
from rtl_peta.peta import baca_peta, grid_ke_larik, hitung_luas
from rtl_peta.peta_benar import baca_benda, rasterisasi


def berkas_dunia(nama):
    if nama.endswith('.sdf'):
        return nama
    return os.path.join(get_package_share_directory('rtl_dunia'), 'worlds', nama + '.sdf')


def ringkas(hasil, luas):
    return (f'cakupan {hasil["cakupan"]:.1f} % | '
            f'dinding tepat {hasil["dinding_tepat"]:.1f} % | '
            f'galat dinding {hasil["galat_dinding_cm"]:.1f} cm | '
            f'luas bebas {luas["bebas"]:.1f} m2')


class PenilaiPeta(Node):
    def __init__(self):
        super().__init__('penilai_peta')
        for nama, nilai in (('dunia', 'gudang'), ('x', 0.0), ('y', 0.0), ('yaw', 0.0),
                            ('berkas_peta', ''), ('periode', 10.0), ('berkas_hasil', '')):
            self.declare_parameter(nama, nilai)
        p = lambda nama: self.get_parameter(nama).value  # noqa: E731
        self.pose_awal = (p('x'), p('y'), p('yaw'))
        self.benar, self.info_benar = rasterisasi(baca_benda(berkas_dunia(p('dunia'))))
        self.selesai = False
        if p('berkas_peta'):
            larik, info = baca_peta(p('berkas_peta'))
            luas = hitung_luas(larik, info.resolusi)
            self.get_logger().info(ringkas(self.nilai(larik, info), luas))
            self.selesai = True
            return
        self.csv = open(p('berkas_hasil'), 'w') if p('berkas_hasil') else None
        if self.csv:
            self.csv.write('t_s,cakupan,dinding_tepat,galat_dinding_cm,luas_bebas_m2\n')
        self.terakhir = None
        self.t_mulai = None
        qos = QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL)
        self.create_subscription(OccupancyGrid, 'map', self.terima_peta, qos)
        self.create_timer(p('periode'), self.lapor)
        self.get_logger().info(f'Menunggu /map ... (pose awal {self.pose_awal})')

    def nilai(self, larik, info):
        return nilai_peta(larik, info, self.benar, self.info_benar, self.pose_awal)

    def sekarang(self):
        return self.get_clock().now().nanoseconds * 1e-9

    def terima_peta(self, msg):
        if self.t_mulai is None:
            self.t_mulai = self.sekarang()
        larik, info = grid_ke_larik(msg)
        self.terakhir = (self.nilai(larik, info), hitung_luas(larik, info.resolusi))

    def lapor(self):
        if self.terakhir is None:
            return
        t = self.sekarang() - self.t_mulai
        hasil, luas = self.terakhir
        self.get_logger().info(f't = {t:.0f} s | ' + ringkas(hasil, luas))
        if self.csv:
            self.csv.write(f'{t:.1f},{hasil["cakupan"]:.2f},{hasil["dinding_tepat"]:.2f},'
                           f'{hasil["galat_dinding_cm"]:.2f},{luas["bebas"]:.2f}\n')
            self.csv.flush()


def main(args=None):
    try:
        rclpy.init(args=args)
        node = PenilaiPeta()
        if not node.selesai:              # mode berkas sudah selesai di __init__
            rclpy.spin(node)
    except FileNotFoundError as e:
        print(f'Berkas tidak ditemukan: {e}', file=sys.stderr)
        return 1
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
