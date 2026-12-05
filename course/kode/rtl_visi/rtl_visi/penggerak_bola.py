"""
Modul 8 — penggerak bola + wasit pengikut bola.

Memindahkan model `bola_merah` di Gazebo menyusuri lingkaran (berhenti sejenak tiap seperempat
putaran), lewat service /world/<dunia>/set_pose. Sekaligus menilai robot pengikut: berapa persen
waktu robot berada pada jarak ikut yang baik dari bola, dan berapa kali robot menyentuh bola.
Posisi robot diambil dari /odom_benar (posisi sebenarnya dari Gazebo).

Bola mulai bergerak saat robot bergeser 5 cm. Biasanya dijalankan lewat:
    ros2 launch rtl_visi bola_bergerak.launch.py
"""
import math

from geometry_msgs.msg import Pose
from nav_msgs.msg import Odometry
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from ros_gz_interfaces.msg import Entity
from ros_gz_interfaces.srv import SetEntityPose

AMBANG_MULAI = 0.05     # m


class PenggerakBola(Node):
    def __init__(self):
        super().__init__('penggerak_bola')
        for nama, nilai in (('dunia', 'arena'), ('nama_bola', 'bola_merah'),
                            ('pusat_x', 0.6), ('pusat_y', 0.4), ('jari_jari', 1.08),
                            ('sudut_awal', 0.588), ('kecepatan', 0.15), ('jeda', 4.0),
                            ('durasi', 120.0), ('jarak_dekat', 0.4), ('jarak_jauh', 1.2),
                            ('jarak_sentuh', 0.3)):
            self.declare_parameter(nama, nilai)
        self.p = lambda nama: self.get_parameter(nama).value
        self.klien = self.create_client(SetEntityPose,
                                        f'/world/{self.p("dunia")}/set_pose')
        self.permintaan = None
        self.sudut = self.p('sudut_awal')
        self.tempuh = 0.0                    # rad yang sudah ditempuh sejak jeda terakhir
        self.sisa_jeda = 0.0
        self.robot = self.robot_awal = None
        self.t_mulai = self.t_lalu = None
        self.hitung = {'baik': 0, 'dekat': 0, 'jauh': 0}
        self.sentuhan = 0
        self.menempel = False
        self.jarak_total = 0.0
        self.selesai = False
        self.create_subscription(Odometry, 'odom_benar', self.terima_robot, 10)
        self.create_timer(0.05, self.langkah)
        self.create_timer(10.0, self.lapor_berkala)
        self.get_logger().info(f'Menunggu service {self.klien.srv_name} ...')

    def sekarang(self):
        return self.get_clock().now().nanoseconds * 1e-9

    def posisi_bola(self):
        return (self.p('pusat_x') + self.p('jari_jari') * math.cos(self.sudut),
                self.p('pusat_y') + self.p('jari_jari') * math.sin(self.sudut))

    def terima_robot(self, msg):
        p = msg.pose.pose.position
        self.robot = (p.x, p.y)
        if self.robot_awal is None:
            self.robot_awal = self.robot
        if self.t_mulai is None and math.dist(self.robot, self.robot_awal) > AMBANG_MULAI:
            self.t_mulai = self.t_lalu = self.sekarang()
            self.get_logger().info('Robot bergerak: bola mulai jalan, penilaian dimulai.')

    def kirim_pose(self):
        if not self.klien.service_is_ready() or (self.permintaan and not self.permintaan.done()):
            return                           # jangan menumpuk permintaan
        x, y = self.posisi_bola()
        req = SetEntityPose.Request(entity=Entity(name=self.p('nama_bola'), type=Entity.MODEL),
                                    pose=Pose())
        req.pose.position.x, req.pose.position.y = x, y
        self.permintaan = self.klien.call_async(req)

    def langkah(self):
        if self.selesai:
            return
        if self.t_mulai is None:
            self.kirim_pose()                # tahan bola di titik awal
            return
        t = self.sekarang()
        dt, self.t_lalu = t - self.t_lalu, t
        if self.sisa_jeda > 0:
            self.sisa_jeda -= dt
        else:
            langkah = self.p('kecepatan') * dt / self.p('jari_jari')
            self.sudut += langkah
            self.tempuh += langkah
            self.jarak_total += self.p('kecepatan') * dt
            if self.tempuh >= math.pi / 2:
                self.tempuh -= math.pi / 2
                self.sisa_jeda = self.p('jeda')
        self.kirim_pose()
        self.nilai(dt)
        if t - self.t_mulai >= self.p('durasi'):
            self.akhiri()

    def nilai(self, dt):
        jarak = math.dist(self.robot, self.posisi_bola())
        if jarak < self.p('jarak_dekat'):
            self.hitung['dekat'] += dt
        elif jarak > self.p('jarak_jauh'):
            self.hitung['jauh'] += dt
        else:
            self.hitung['baik'] += dt
        if not self.menempel and jarak < self.p('jarak_sentuh'):
            self.menempel = True
            self.sentuhan += 1
            self.get_logger().warn(f'Robot menyentuh bola! (ke-{self.sentuhan})')
        elif self.menempel and jarak > self.p('jarak_sentuh') + 0.05:
            self.menempel = False

    def persen(self):
        total = sum(self.hitung.values()) or 1.0
        return {k: 100.0 * v / total for k, v in self.hitung.items()}

    def lapor_berkala(self):
        if self.t_mulai is None or self.selesai:
            return
        p = self.persen()
        self.get_logger().info(
            f't = {self.sekarang() - self.t_mulai:.0f} s | jarak ikut baik {p["baik"]:.0f} % '
            f'(terlalu dekat {p["dekat"]:.0f} %, tertinggal {p["jauh"]:.0f} %) | '
            f'sentuhan {self.sentuhan}')

    def akhiri(self):
        self.selesai = True
        p = self.persen()
        self.get_logger().info(
            f'HASIL: durasi {self.p("durasi"):.0f} s, bola menempuh {self.jarak_total:.1f} m | '
            f'jarak ikut baik ({self.p("jarak_dekat")}-{self.p("jarak_jauh")} m) '
            f'{p["baik"]:.0f} % | terlalu dekat {p["dekat"]:.0f} % | '
            f'tertinggal {p["jauh"]:.0f} % | sentuhan {self.sentuhan}')


def main(args=None):
    try:
        rclpy.init(args=args)
        node = PenggerakBola()
        while rclpy.ok() and not node.selesai:
            rclpy.spin_once(node, timeout_sec=0.1)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
