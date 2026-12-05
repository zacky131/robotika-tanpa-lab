"""
Modul 8 — cari penanda ArUco dengan id tertentu, dekati, berhenti, lalu laporkan.

    CARI ──(target terlihat)──► DEKATI ──(jarak <= jarak_berhenti)──► BERHENTI (+ laporan)
      ▲                           │
      └──(target hilang > batas_hilang)

CARI: putar di tempat; penanda lain diabaikan (dicatat sekali di log).
DEKATI: kontrol P -- belok ke arah penanda, maju sebanding dengan sisa jarak.
BERHENTI: kirim nol terus-menerus dan SATU laporan ke /laporan_penanda. Laporan memakai QoS
TRANSIENT_LOCAL, jadi `ros2 topic echo` yang baru dibuka belakangan pun tetap menerimanya.

    ros2 run robot_saya pencari_penanda --ros-args -p use_sim_time:=true -p id_target:=2
    ros2 topic echo /laporan_penanda
"""
from enum import Enum

import cv2
from cv_bridge import CvBridge
from geometry_msgs.msg import Twist
import numpy as np
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, qos_profile_sensor_data, QoSProfile
from robot_saya.penanda import deteksi_penanda
from robot_saya_antarmuka.msg import PenandaTerlihat
from sensor_msgs.msg import CameraInfo, Image


class Keadaan(Enum):
    CARI = 1
    DEKATI = 2
    BERHENTI = 3


def batasi(nilai, maks):
    return max(-maks, min(maks, nilai))


class PencariPenanda(Node):
    def __init__(self):
        super().__init__('pencari_penanda')
        for nama, nilai in (('id_target', 0), ('sisi', 0.20), ('jarak_berhenti', 0.8),
                            ('kp_sudut', 1.5), ('kp_jarak', 0.6),
                            ('kecepatan_maks', 0.25), ('belok_maks', 0.8),
                            ('kecepatan_cari', 0.4), ('batas_hilang', 1.0)):
            self.declare_parameter(nama, nilai)
        self.p = lambda nama: self.get_parameter(nama).value
        self.target = self.p('id_target')
        self.bridge = CvBridge()
        self.K = self.D = None
        self.ukur = None                     # (PenandaTerlihat, waktu) target terakhir
        self.terlihat_lain = set()
        self.keadaan = Keadaan.CARI
        self.pub = self.create_publisher(Twist, 'cmd_vel', 10)
        self.pub_laporan = self.create_publisher(
            PenandaTerlihat, 'laporan_penanda',
            QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL))
        self.create_subscription(CameraInfo, 'camera/camera_info', self.terima_info,
                                 qos_profile_sensor_data)
        self.create_subscription(Image, 'camera/image_raw', self.terima_gambar,
                                 qos_profile_sensor_data)
        self.create_timer(0.05, self.langkah)
        self.get_logger().info(f'Mencari penanda id {self.target}')

    def sekarang(self):
        return self.get_clock().now().nanoseconds * 1e-9

    def terima_info(self, msg):
        self.K = np.array(msg.k).reshape(3, 3)
        self.D = np.array(msg.d)

    def terima_gambar(self, msg):
        if self.K is None or self.keadaan == Keadaan.BERHENTI:
            return
        abu = cv2.cvtColor(self.bridge.imgmsg_to_cv2(msg, 'bgr8'), cv2.COLOR_BGR2GRAY)
        for id_, pojok in deteksi_penanda(abu).items():
            # TODO 1: impor pose_penanda dari robot_saya.penanda, lalu untuk setiap penanda:
            #   - id_ bukan self.target: catat di log SEKALI per id (simpan di
            #     self.terlihat_lain), lalu lewati (continue).
            #   - id_ == self.target: pose = pose_penanda(pojok, sisi, self.K, self.D). Jika
            #     berhasil: self.ukur = (PenandaTerlihat(header=msg.header, id=id_,
            #     jarak=pose[0], sudut=pose[1]), self.sekarang())
            pass

    def ganti(self, baru):
        self.get_logger().info(f'{self.keadaan.name} -> {baru.name}')
        self.keadaan = baru

    def langkah(self):
        cmd = Twist()
        if self.keadaan == Keadaan.BERHENTI:
            self.pub.publish(cmd)
            return
        terlihat = self.ukur is not None and \
            self.sekarang() - self.ukur[1] < self.p('batas_hilang')
        # TODO 2 (transisi): CARI -> DEKATI jika terlihat; DEKATI -> CARI jika tidak terlihat.
        del terlihat                 # hapus baris ini setelah TODO 2 selesai

        if self.keadaan == Keadaan.DEKATI:
            # TODO 3: laporan = self.ukur[0]; sisa = laporan.jarak - jarak_berhenti.
            #   - sisa <= 0: ganti ke BERHENTI, kirim Twist() nol, kirim laporan SEKALI ke
            #     self.pub_laporan, catat di log, lalu return.
            #   - selain itu: angular.z = kp_sudut * laporan.sudut (dibatasi belok_maks),
            #     linear.x = min(kp_jarak * sisa + 0.05, kecepatan_maks).
            pass
        else:
            cmd.angular.z = self.p('kecepatan_cari')
        self.pub.publish(cmd)


def main(args=None):
    try:
        rclpy.init(args=args)
        rclpy.spin(PencariPenanda())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
