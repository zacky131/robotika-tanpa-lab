"""
Modul 8 — detektor penanda ArUco: id, jarak, dan arah setiap penanda yang terlihat kamera.

    ros2 run rtl_visi detektor_penanda --ros-args -p use_sim_time:=true
    ros2 topic echo /penanda
    ros2 run rqt_image_view rqt_image_view /visi/penanda

Butuh /camera/camera_info (matriks kamera K) untuk menghitung jarak. Ukuran penanda di dunia
rtl_dunia: sisi hitam 0,20 m (parameter `sisi`).
"""
import cv2
from cv_bridge import CvBridge
import numpy as np
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from rtl_antarmuka.msg import Penanda
from rtl_visi.penanda import deteksi_penanda, pose_penanda
from sensor_msgs.msg import CameraInfo, Image


class DetektorPenanda(Node):
    def __init__(self):
        super().__init__('detektor_penanda')
        self.declare_parameter('sisi', 0.20)
        self.bridge = CvBridge()
        self.K = self.D = None
        self.pub = self.create_publisher(Penanda, 'penanda', 10)
        self.pub_anotasi = self.create_publisher(Image, 'visi/penanda', 1)
        self.create_subscription(CameraInfo, 'camera/camera_info', self.terima_info,
                                 qos_profile_sensor_data)
        self.create_subscription(Image, 'camera/image_raw', self.terima_gambar,
                                 qos_profile_sensor_data)

    def terima_info(self, msg):
        if self.K is None:
            self.get_logger().info(f'Kamera {msg.width}x{msg.height}, fx = {msg.k[0]:.1f} px')
        self.K = np.array(msg.k).reshape(3, 3)
        self.D = np.array(msg.d)

    def terima_gambar(self, msg):
        if self.K is None:
            self.get_logger().warn('Menunggu /camera/camera_info ...', throttle_duration_sec=5.0)
            return
        bgr = self.bridge.imgmsg_to_cv2(msg, 'bgr8')
        semua = deteksi_penanda(cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY))
        teks = []
        for id_, pojok in sorted(semua.items()):
            pose = pose_penanda(pojok, self.get_parameter('sisi').value, self.K, self.D)
            if pose is None:
                continue
            p = Penanda(header=msg.header, id=id_, jarak=pose[0], sudut=pose[1])
            self.pub.publish(p)
            teks.append(f'id {id_}: {p.jarak:.2f} m, {np.degrees(p.sudut):+.0f} deg')
            cv2.polylines(bgr, [pojok.astype(np.int32)], True, (0, 255, 0), 1)
            kiri_atas = pojok[0].astype(int)
            cv2.putText(bgr, f'{id_} {p.jarak:.2f}m', (int(kiri_atas[0]), int(kiri_atas[1]) - 4),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 0), 1)
        if teks:
            self.get_logger().info(' | '.join(teks), throttle_duration_sec=1.0)
        if self.pub_anotasi.get_subscription_count():
            keluar = self.bridge.cv2_to_imgmsg(bgr, 'bgr8')
            keluar.header = msg.header
            self.pub_anotasi.publish(keluar)


def main(args=None):
    try:
        rclpy.init(args=args)
        rclpy.spin(DetektorPenanda())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
