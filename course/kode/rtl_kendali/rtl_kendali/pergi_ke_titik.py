"""
Modul 7 — kontrol P dan mesin keadaan: pergi ke titik (x, y) di frame odom.

    PUTAR ──(menghadap target)──► MAJU ──(sampai)──► SELESAI
      ▲                             │
      └──(arah meleset jauh)────────┘

    ros2 run rtl_kendali pergi_ke_titik --ros-args -p use_sim_time:=true -p x:=1.5 -p y:=1.0

Node mengirim /cmd_vel 20 kali per detik (bukan sekali), mengirim nol saat selesai, lalu keluar.
"""
from enum import Enum
import math

from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rtl_kendali.geometri import pose_2d
from rtl_kendali.lidar import normalisasi_sudut


class Keadaan(Enum):
    PUTAR = 1
    MAJU = 2
    SELESAI = 3


def batasi(nilai, maks):
    return max(-maks, min(maks, nilai))


class PergiKeTitik(Node):
    def __init__(self):
        super().__init__('pergi_ke_titik')
        for nama, nilai in (('x', 1.0), ('y', 0.0), ('toleransi', 0.05),
                            ('kp_jarak', 0.8), ('kp_sudut', 2.0),
                            ('kecepatan_maks', 0.3), ('belok_maks', 1.0),
                            ('sudut_mulai_maju', 0.1), ('sudut_berhenti_maju', 0.6)):
            self.declare_parameter(nama, nilai)
        self.p = lambda nama: self.get_parameter(nama).value
        self.pub = self.create_publisher(Twist, 'cmd_vel', 10)
        self.create_subscription(Odometry, 'odom', self.terima_odom, 10)
        self.pose = None
        self.keadaan = Keadaan.PUTAR
        self.create_timer(0.05, self.langkah)
        self.get_logger().info(f'Target ({self.p("x")}, {self.p("y")}) di frame odom')

    def terima_odom(self, msg):
        self.pose = pose_2d(msg)

    def ganti(self, baru):
        self.get_logger().info(f'{self.keadaan.name} -> {baru.name}')
        self.keadaan = baru

    def langkah(self):
        if self.pose is None or self.keadaan == Keadaan.SELESAI:
            return
        x, y, yaw = self.pose
        dx, dy = self.p('x') - x, self.p('y') - y
        jarak = math.hypot(dx, dy)
        galat_sudut = normalisasi_sudut(math.atan2(dy, dx) - yaw)

        # --- Transisi keadaan (dengan histeresis: ambang masuk != ambang keluar) ---
        if jarak < self.p('toleransi'):
            self.ganti(Keadaan.SELESAI)
            self.pub.publish(Twist())
            self.get_logger().info(f'Sampai: ({x:.3f}, {y:.3f}), meleset {jarak:.3f} m')
            return
        if self.keadaan == Keadaan.PUTAR and abs(galat_sudut) < self.p('sudut_mulai_maju'):
            self.ganti(Keadaan.MAJU)
        elif self.keadaan == Keadaan.MAJU and abs(galat_sudut) > self.p('sudut_berhenti_maju'):
            self.ganti(Keadaan.PUTAR)

        # --- Aksi tiap keadaan: kontrol P (perintah sebanding dengan galat) ---
        cmd = Twist()
        cmd.angular.z = batasi(self.p('kp_sudut') * galat_sudut, self.p('belok_maks'))
        if self.keadaan == Keadaan.MAJU:
            cmd.linear.x = batasi(self.p('kp_jarak') * jarak, self.p('kecepatan_maks'))
        self.pub.publish(cmd)


def main(args=None):
    try:
        rclpy.init(args=args)
        node = PergiKeTitik()
        while rclpy.ok() and node.keadaan != Keadaan.SELESAI:
            rclpy.spin_once(node, timeout_sec=0.1)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
