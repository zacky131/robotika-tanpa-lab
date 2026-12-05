"""
Latihan 04 — TITIK AWAL: simulator baterai. Lengkapi bagian TODO.

Mensimulasikan baterai robot: makin cepat robot bergerak (dari topic cmd_vel), makin
cepat baterai habis. Status dikirim berkala ke topic `status_baterai` dengan pesan kustom
`robot_saya_antarmuka/msg/StatusBaterai`. Pengisian dinyalakan/dimatikan lewat service
`isi_daya` (std_srvs/srv/SetBool).

    ros2 run robot_saya simulator_baterai
    ros2 service call /isi_daya std_srvs/srv/SetBool "{data: true}"
"""
from geometry_msgs.msg import Twist
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from robot_saya.model_baterai import arus_dari_gerak, ModelBaterai
from robot_saya_antarmuka.msg import StatusBaterai

PERIODE_HITUNG = 0.1   # detik


class SimulatorBaterai(Node):
    def __init__(self):
        super().__init__('simulator_baterai')
        self.declare_parameter('kapasitas_ah', 2.2)
        self.declare_parameter('persen_awal', 100.0)
        self.declare_parameter('batas_rendah', 20.0)
        self.declare_parameter('batas_kritis', 10.0)
        self.declare_parameter('arus_isi', 2.0)             # ampere saat mengisi
        self.declare_parameter('percepatan_waktu', 60.0)    # 60 = 1 detik nyata = 1 menit baterai
        self.declare_parameter('periode_kirim', 1.0)        # detik

        p = self.get_parameter
        self.baterai = ModelBaterai(
            kapasitas_ah=p('kapasitas_ah').value, persen_awal=p('persen_awal').value,
            batas_rendah=p('batas_rendah').value, batas_kritis=p('batas_kritis').value)
        self.sedang_diisi = False
        self.arus = 0.0
        self.perintah = Twist()

        # TODO 1: buat publisher StatusBaterai ke 'status_baterai' (simpan di self.penerbit),
        #         subscription Twist dari 'cmd_vel' (-> self.terima_perintah), dan
        #         service SetBool bernama 'isi_daya' (-> self.layani_isi_daya).
        #         Jangan lupa: from std_srvs.srv import SetBool
        self.create_timer(PERIODE_HITUNG, self.hitung)
        self.create_timer(p('periode_kirim').value, self.kirim_status)

    def terima_perintah(self, perintah):
        # Seperti Gazebo, robot dianggap terus menjalankan perintah terakhir
        self.perintah = perintah

    def layani_isi_daya(self, permintaan, jawaban):
        # TODO 2: simpan permintaan.data ke self.sedang_diisi, isi jawaban, kembalikan jawaban
        return jawaban

    def hitung(self):
        self.arus = arus_dari_gerak(self.perintah.linear.x, self.perintah.angular.z)
        if self.sedang_diisi:
            self.arus -= self.get_parameter('arus_isi').value
        dt = PERIODE_HITUNG * self.get_parameter('percepatan_waktu').value
        self.baterai.langkah(dt, self.arus)

    def kirim_status(self):
        status = StatusBaterai()
        status.header.stamp = self.get_clock().now().to_msg()
        status.header.frame_id = 'base_link'
        # TODO 3: isi tegangan, arus, persen, tingkat, dan sedang_diisi dari
        #         self.baterai dan self.arus, lalu kirim lewat self.penerbit


def main(args=None):
    try:
        rclpy.init(args=args)
        rclpy.spin(SimulatorBaterai())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
