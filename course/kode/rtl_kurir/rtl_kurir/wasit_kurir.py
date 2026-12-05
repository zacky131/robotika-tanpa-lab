"""
Proyek akhir — wasit Robot Kurir Kampus.

1. Mengirim pesanan acak ke /pesanan (rtl_antarmuka/msg/Pesanan, QoS transient local): `jumlah`
   ruang berbeda dari 101-105.
2. Mendengar laporan di /status_antar (rtl_antarmuka/msg/StatusAntar). Laporan TERKIRIM dinilai
   BENAR jika saat itu robot (posisi sebenarnya, /odom_benar) ada DI DALAM ruang itu dan
   `id_penanda` = ruang - 100. Hanya laporan akhir pertama (TERKIRIM/GAGAL) per ruang yang
   dihitung.
3. Seperti wasit Modul 7: jam mulai saat robot bergerak, tabrakan dihitung dari LiDAR, batas waktu
   `durasi`. Misi selesai saat semua ruang sudah dilaporkan, atau waktu habis.

Di akhir: tabel pengantaran dan nilai otomatis untuk kriteria Fungsi (35) dan Persepsi (20).

    ros2 launch rtl_kurir proyek.launch.py
"""
import random

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.qos import DurabilityPolicy, QoSProfile
from rtl_antarmuka.msg import Pesanan, StatusAntar
from rtl_kendali.wasit import Wasit
from rtl_kurir.gedung import RUANG, ruang_di

PENALTI_TABRAKAN = 5.0


def nilai_otomatis(hasil, jumlah, tabrakan):
    """
    Nilai (fungsi dari 35, persepsi dari 20).

    hasil: {ruang: (status_akhir, id_penanda, ruang_sebenarnya)}.
    Fungsi = 35 x pengantaran BENAR / jumlah, dikurangi 5 per tabrakan (minimal 0).
    Persepsi = 20 x ruang yang dilaporkan dengan id penanda yang benar / jumlah.
    """
    benar = sum(1 for r, (s, _, _) in hasil.items() if s == 'BENAR')
    penanda_benar = sum(1 for r, (_, i, _) in hasil.items() if i == r - 100)
    fungsi = max(0.0, 35.0 * benar / jumlah - PENALTI_TABRAKAN * tabrakan)
    return fungsi, 20.0 * penanda_benar / jumlah


def periksa_laporan(ruang, status, id_penanda, x, y):
    """Status akhir satu laporan: BENAR, SALAH_RUANG, PENANDA_SALAH, atau GAGAL."""
    if status == StatusAntar.GAGAL:
        return 'GAGAL'
    if ruang_di(x, y) != ruang:
        return 'SALAH_RUANG'
    if id_penanda != ruang - 100:
        return 'PENANDA_SALAH'
    return 'BENAR'


class WasitKurir(Wasit):
    def __init__(self):
        super().__init__('wasit_kurir')
        self.declare_parameter('jumlah', 3)
        self.declare_parameter('benih', -1)                 # -1 = acak setiap kali
        benih = self.get_parameter('benih').value
        acak = random.Random(None if benih < 0 else benih)
        self.ruang = acak.sample(sorted(RUANG), self.get_parameter('jumlah').value)
        self.id_pesanan = f'P-{acak.randint(0, 9999):04d}'
        self.hasil = {}                                     # ruang -> (status, id, ruang_di)
        qos = QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL)
        self.pub_pesanan = self.create_publisher(Pesanan, 'pesanan', qos)
        self.pub_pesanan.publish(Pesanan(id_pesanan=self.id_pesanan, ruang=self.ruang))
        self.create_subscription(StatusAntar, 'status_antar', self.terima_laporan, 10)
        self.get_logger().info(f'Pesanan {self.id_pesanan}: ruang {self.ruang}')

    def terima_laporan(self, msg):
        nama = {StatusAntar.BERANGKAT: 'BERANGKAT', StatusAntar.TERKIRIM: 'TERKIRIM',
                StatusAntar.GAGAL: 'GAGAL'}.get(msg.status, f'status {msg.status}')
        if self.selesai:
            return
        if msg.id_pesanan != self.id_pesanan or msg.ruang not in self.ruang:
            self.get_logger().warn(f'Laporan diabaikan: pesanan {msg.id_pesanan!r}, '
                                   f'ruang {msg.ruang} bukan bagian dari {self.id_pesanan}')
            return
        if msg.status == StatusAntar.BERANGKAT or msg.ruang in self.hasil:
            self.get_logger().info(f'Laporan ruang {msg.ruang}: {nama}')
            return
        x, y = self.pose if self.pose else (float('nan'), float('nan'))
        status = periksa_laporan(msg.ruang, msg.status, msg.id_penanda, x, y)
        self.hasil[msg.ruang] = (status, msg.id_penanda, ruang_di(x, y))
        self.get_logger().info(
            f'Laporan ruang {msg.ruang}: {nama} (penanda {msg.id_penanda}) -> {status} | robot '
            f'di ({x:.2f}, {y:.2f}) = {ruang_di(x, y) or "lorong"} | {self.waktu():.1f} s')
        if len(self.hasil) == len(self.ruang):
            self.akhiri('SELESAI')

    def akhiri(self, alasan):
        super().akhiri(alasan)
        tabel = []
        for r in self.ruang:
            status, id_, di = self.hasil.get(r, ('TIDAK DILAPORKAN', -1, None))
            tabel.append(f'ruang {r}: {status} (penanda {id_}, robot di {di or "-"})')
        fungsi, persepsi = nilai_otomatis(self.hasil, len(self.ruang), self.tabrakan)
        for baris in tabel:
            self.get_logger().info(baris)
        ringkas = (f'NILAI OTOMATIS: fungsi {fungsi:.1f}/35, persepsi {persepsi:.1f}/20 '
                   f'(pesanan {self.id_pesanan}, {len(self.ruang)} ruang)')
        self.get_logger().info(ringkas)
        if self.berkas:
            with open(self.berkas, 'a') as f:
                f.writelines(b + '\n' for b in tabel + [ringkas])


def main(args=None):
    try:
        rclpy.init(args=args)
        rclpy.spin(WasitKurir())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
