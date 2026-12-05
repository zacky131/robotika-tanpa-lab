"""
Modul 7 — wasit lomba: mencatat waktu tempuh, jarak tempuh, dan jumlah tabrakan.

Posisi diambil dari /odom_benar (posisi sebenarnya dari Gazebo), bukan /odom, agar penilaian
tidak tertipu galat odometri. Tabrakan dihitung dari /scan: jika ada pantulan LiDAR yang jatuh
dalam jarak `celah` dari badan robot, robot dianggap menabrak (satu kali per sentuhan).

Dua jenis lomba:
- titik_periksa diisi [x1, y1, x2, y2, ...]: robot harus melewati titik-titik itu berurutan
  (dalam radius `radius_periksa`); titik terakhir = finis. Contoh: lintasan penyusur dinding.
- titik_periksa kosong: robot bebas menjelajah selama `durasi` detik; skor = luas jelajah
  (jumlah petak 0,5 x 0,5 m yang pernah dilewati) dan jarak tempuh.

Biasanya dijalankan lewat:  ros2 launch rtl_kendali wasit.launch.py lomba:=dinding
"""
import math

from nav_msgs.msg import Odometry
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from rtl_kendali.geometri import pose_2d
from rtl_kendali.lidar import bacaan_sah
from sensor_msgs.msg import LaserScan

AMBANG_MULAI = 0.05     # m: lomba (dan jam) mulai saat robot bergeser sejauh ini
PETAK = 0.5             # m: ukuran petak untuk menghitung luas jelajah


class Wasit(Node):
    def __init__(self, nama='wasit'):
        super().__init__(nama)
        self.declare_parameter('titik_periksa', [0.0])    # [0.0] = kosong (ROS butuh contoh tipe)
        self.declare_parameter('radius_periksa', 0.8)
        self.declare_parameter('durasi', 0.0)             # s waktu simulasi; 0 = tanpa batas
        self.declare_parameter('jari_jari', 0.0)          # robot bulat: > 0
        self.declare_parameter('setengah_panjang', 0.15)  # robot kotak (bawaan: rtl_robot)
        self.declare_parameter('setengah_lebar', 0.12)
        self.declare_parameter('lidar_x', 0.0)            # letak LiDAR di depan pusat badan
        self.declare_parameter('celah', 0.03)
        self.declare_parameter('berkas_hasil', '')
        p = lambda nama: self.get_parameter(nama).value  # noqa: E731
        datar = list(p('titik_periksa'))
        self.titik = [(datar[i], datar[i + 1]) for i in range(0, len(datar) - 1, 2)]
        self.radius = p('radius_periksa')
        self.durasi = p('durasi')
        self.jari_jari, self.lidar_x, self.celah = p('jari_jari'), p('lidar_x'), p('celah')
        self.setengah = (p('setengah_panjang'), p('setengah_lebar'))
        self.berkas = p('berkas_hasil')

        self.pose_awal = self.pose = None
        self.t_mulai = None
        self.jarak = 0.0
        self.petak = set()
        self.berikut = 0                 # indeks titik periksa berikutnya
        self.tabrakan = 0
        self.menempel = False
        self.selesai = False
        self.create_subscription(Odometry, 'odom_benar', self.terima_pose, 10)
        self.create_subscription(LaserScan, 'scan', self.terima_scan, qos_profile_sensor_data)
        self.create_timer(10.0, self.lapor_berkala)
        self.create_timer(0.1, self.periksa_waktu)
        jenis = (f'{len(self.titik)} titik periksa' if self.titik
                 else f'jelajah {self.durasi:.0f} s')
        self.get_logger().info(f'Wasit siap ({jenis}). Lomba mulai saat robot bergerak.')

    def sekarang(self):
        return self.get_clock().now().nanoseconds * 1e-9

    def waktu(self):
        return 0.0 if self.t_mulai is None else self.sekarang() - self.t_mulai

    # ---------------------------------------------------------------- posisi & titik periksa
    def terima_pose(self, msg):
        if self.selesai:
            return
        x, y, _ = pose_2d(msg)
        if self.pose_awal is None:
            self.pose_awal = self.pose = (x, y)
        if self.t_mulai is None:
            if math.dist((x, y), self.pose_awal) < AMBANG_MULAI:
                return
            self.t_mulai = self.sekarang()
            self.get_logger().info('MULAI!')
        self.jarak += math.dist((x, y), self.pose)
        self.petak.add((math.floor(x / PETAK), math.floor(y / PETAK)))
        self.pose = (x, y)
        if self.titik and math.dist((x, y), self.titik[self.berikut]) < self.radius:
            self.berikut += 1
            self.get_logger().info(
                f'Titik periksa {self.berikut}/{len(self.titik)} pada {self.waktu():.1f} s')
            if self.berikut == len(self.titik):
                self.akhiri('FINIS')

    def periksa_waktu(self):
        if self.selesai or self.t_mulai is None or self.durasi <= 0:
            return
        if self.waktu() >= self.durasi:
            self.akhiri('WAKTU HABIS')

    # ---------------------------------------------------------------- tabrakan
    def di_dalam_badan(self, r, sudut, celah):
        px = self.lidar_x + r * math.cos(sudut)
        py = r * math.sin(sudut)
        if self.jari_jari > 0:
            return math.hypot(px, py) <= self.jari_jari + celah
        return abs(px) <= self.setengah[0] + celah and abs(py) <= self.setengah[1] + celah

    def terima_scan(self, scan):
        if self.selesai or self.t_mulai is None:
            return
        dekat = jauh = 0
        for i, r in enumerate(scan.ranges):
            if not bacaan_sah(scan, r):
                continue
            sudut = scan.angle_min + i * scan.angle_increment
            if self.di_dalam_badan(r, sudut, self.celah):
                dekat += 1
            if self.di_dalam_badan(r, sudut, self.celah + 0.03):
                jauh += 1
        # Histeresis: tabrakan baru dihitung lagi setelah robot benar-benar menjauh.
        if not self.menempel and dekat >= 2:
            self.menempel = True
            self.tabrakan += 1
            self.get_logger().warn(f'TABRAKAN #{self.tabrakan} pada {self.waktu():.1f} s')
        elif self.menempel and jauh == 0:
            self.menempel = False

    # ---------------------------------------------------------------- laporan
    def lapor_berkala(self):
        if self.t_mulai is not None and not self.selesai:
            self.get_logger().info(f'{self.waktu():.0f} s, tempuh {self.jarak:.1f} m, '
                                   f'jelajah {self.luas():.2f} m2, tabrakan {self.tabrakan}')

    def luas(self):
        return len(self.petak) * PETAK * PETAK

    def akhiri(self, alasan):
        self.selesai = True
        hasil = {'hasil': alasan, 'waktu_s': round(self.waktu(), 1),
                 'jarak_m': round(self.jarak, 2), 'jelajah_m2': self.luas(),
                 'tabrakan': self.tabrakan,
                 'titik_periksa': f'{self.berikut}/{len(self.titik)}'}
        self.get_logger().info('=' * 50)
        for k, v in hasil.items():
            self.get_logger().info(f'{k:>14}: {v}')
        self.get_logger().info('=' * 50)
        if self.berkas:
            with open(self.berkas, 'w') as f:
                f.writelines(f'{k}: {v}\n' for k, v in hasil.items())


def main(args=None):
    try:
        rclpy.init(args=args)
        rclpy.spin(Wasit())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
