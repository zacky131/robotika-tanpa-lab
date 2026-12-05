"""
Modul 8 — pengikut bola merah dengan kamera.

    CARI ──(bola terlihat)──► IKUTI
      ▲                         │
      └──(bola hilang > batas_hilang)

Gambar: HSV -> topeng -> gumpalan terbesar -> arah bola (dari kolom piksel) dan jarak bola (dari
jari-jari gumpalan, model pinhole). Timer 20 Hz memakai pengukuran terbaru:
IKUTI: kontrol P -- belok ke arah bola, maju/mundur agar jarak = `jarak_ikut`.
CARI: putar di tempat ke sisi tempat bola terakhir terlihat.

    ros2 run robot_saya pengikut_bola --ros-args -p use_sim_time:=true
    ros2 run rqt_image_view rqt_image_view /visi/anotasi
"""
from enum import Enum
import math

import cv2
from cv_bridge import CvBridge
from geometry_msgs.msg import Twist
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from robot_saya.warna import bersihkan, gumpalan_terbesar, topeng_hsv
from sensor_msgs.msg import CameraInfo, Image


class Keadaan(Enum):
    CARI = 1
    IKUTI = 2


def batasi(nilai, bawah, atas):
    return max(bawah, min(atas, nilai))


class PengikutBola(Node):
    def __init__(self):
        super().__init__('pengikut_bola')
        for nama, nilai in (('h_min', 170), ('h_maks', 10), ('s_min', 120), ('s_maks', 255),
                            ('v_min', 40), ('v_maks', 255), ('luas_min', 20.0),
                            ('diameter_bola', 0.20), ('jarak_ikut', 0.6),
                            ('kp_sudut', 2.0), ('kp_jarak', 0.8),
                            ('kecepatan_maks', 0.3), ('belok_maks', 1.2),
                            ('kecepatan_cari', 0.6), ('batas_hilang', 0.5)):
            self.declare_parameter(nama, nilai)
        self.p = lambda nama: self.get_parameter(nama).value
        self.bridge = CvBridge()
        self.fx = self.cx = None
        self.bola = None                     # (sudut, jarak, waktu) pengukuran terakhir
        self.arah_cari = 1.0                 # +1 = putar ke kiri, -1 = ke kanan
        self.keadaan = Keadaan.CARI
        self.pub = self.create_publisher(Twist, 'cmd_vel', 10)
        self.pub_anotasi = self.create_publisher(Image, 'visi/anotasi', 1)
        self.create_subscription(CameraInfo, 'camera/camera_info', self.terima_info,
                                 qos_profile_sensor_data)
        self.create_subscription(Image, 'camera/image_raw', self.terima_gambar,
                                 qos_profile_sensor_data)
        self.create_timer(0.05, self.langkah)

    def sekarang(self):
        return self.get_clock().now().nanoseconds * 1e-9

    def terima_info(self, msg):
        self.fx, self.cx = msg.k[0], msg.k[2]

    def terima_gambar(self, msg):
        if self.fx is None:
            return
        bgr = self.bridge.imgmsg_to_cv2(msg, 'bgr8')
        topeng = bersihkan(topeng_hsv(bgr, (self.p('h_min'), self.p('s_min'), self.p('v_min')),
                                      (self.p('h_maks'), self.p('s_maks'), self.p('v_maks'))))
        g = gumpalan_terbesar(topeng, self.p('luas_min'))
        if g:
            # TODO 1: impor sudut_dari_piksel dan jarak_dari_ukuran dari robot_saya.warna, lalu:
            #   sudut = arah bola dari g.cx (pakai self.cx dan self.fx)
            #   jarak = jarak bola dari diameternya di gambar (2 * g.jari_jari piksel) dan
            #           diameter sebenarnya (parameter diameter_bola)
            #   self.bola = (sudut, jarak, self.sekarang())
            #   self.arah_cari = +1.0 jika sudut > 0 (bola terakhir di kiri), selain itu -1.0
            pass
        if self.pub_anotasi.get_subscription_count():
            if g:
                cv2.circle(bgr, (int(g.cx), int(g.cy)), int(g.jari_jari), (255, 255, 0), 1)
            if self.bola:
                cv2.putText(bgr, f'{self.bola[1]:.2f} m {math.degrees(self.bola[0]):+.0f} deg',
                            (5, 15), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 0), 1)
            cv2.putText(bgr, self.keadaan.name, (5, bgr.shape[0] - 6),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 255), 1)
            keluar = self.bridge.cv2_to_imgmsg(bgr, 'bgr8')
            keluar.header = msg.header
            self.pub_anotasi.publish(keluar)

    def ganti(self, baru):
        self.get_logger().info(f'{self.keadaan.name} -> {baru.name}')
        self.keadaan = baru

    def langkah(self):
        terlihat = self.bola is not None and \
            self.sekarang() - self.bola[2] < self.p('batas_hilang')
        # TODO 2 (transisi): CARI -> IKUTI jika terlihat; IKUTI -> CARI jika tidak terlihat.
        #         Pakai self.ganti(baru) agar perpindahan tercatat di log.
        del terlihat                 # hapus baris ini setelah TODO 2 selesai

        cmd = Twist()
        if self.keadaan == Keadaan.IKUTI:
            # TODO 3 (kontrol P): sudut, jarak, _ = self.bola
            #   angular.z = kp_sudut * sudut, dibatasi ke [-belok_maks, belok_maks]
            #   maju = kp_jarak * (jarak - jarak_ikut), dikali max(0, cos(2 * sudut)) agar robot
            #   belok dulu saat bola jauh di samping; linear.x = maju dibatasi ke
            #   [-0.1, kecepatan_maks] (boleh mundur pelan jika bola terlalu dekat).
            pass
        else:
            cmd.angular.z = self.arah_cari * self.p('kecepatan_cari')
        self.pub.publish(cmd)


def main(args=None):
    try:
        rclpy.init(args=args)
        rclpy.spin(PengikutBola())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
