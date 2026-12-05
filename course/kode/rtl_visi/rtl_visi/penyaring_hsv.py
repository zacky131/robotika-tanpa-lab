"""
Modul 8 — alat penyetel warna HSV.

Menyaring gambar kamera dengan rentang HSV dan menandai gumpalan terbesar. Rentang bisa diubah
saat node berjalan (penggeser di rqt_reconfigure).

    ros2 run rtl_visi penyaring_hsv --ros-args -p use_sim_time:=true
    ros2 run rqt_image_view rqt_image_view /visi/anotasi      # atau /visi/topeng
    ros2 run rqt_reconfigure rqt_reconfigure                  # pilih /penyaring_hsv

Bawaan: merah (H 170 s.d. 10, melingkar melewati 0).
"""
import cv2
from cv_bridge import CvBridge
from rcl_interfaces.msg import IntegerRange, ParameterDescriptor
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from rtl_visi.warna import bersihkan, gumpalan_terbesar, topeng_hsv
from sensor_msgs.msg import Image

RENTANG = {'h_min': (170, 179), 'h_maks': (10, 179), 's_min': (120, 255), 's_maks': (255, 255),
           'v_min': (40, 255), 'v_maks': (255, 255)}   # nama: (bawaan, batas atas)


class PenyaringHsv(Node):
    def __init__(self):
        super().__init__('penyaring_hsv')
        for nama, (bawaan, maks) in RENTANG.items():
            self.declare_parameter(nama, bawaan, ParameterDescriptor(integer_range=[
                IntegerRange(from_value=0, to_value=maks, step=1)]))
        self.declare_parameter('luas_min', 20.0)
        self.bridge = CvBridge()
        self.pub_topeng = self.create_publisher(Image, 'visi/topeng', 1)
        self.pub_anotasi = self.create_publisher(Image, 'visi/anotasi', 1)
        self.create_subscription(Image, 'camera/image_raw', self.terima_gambar,
                                 qos_profile_sensor_data)

    def terima_gambar(self, msg):
        bgr = self.bridge.imgmsg_to_cv2(msg, 'bgr8')
        p = {nama: self.get_parameter(nama).value for nama in RENTANG}
        topeng = bersihkan(topeng_hsv(bgr, (p['h_min'], p['s_min'], p['v_min']),
                                      (p['h_maks'], p['s_maks'], p['v_maks'])))
        g = gumpalan_terbesar(topeng, self.get_parameter('luas_min').value)
        if g:
            self.get_logger().info(
                f'gumpalan: pusat ({g.cx:.0f}, {g.cy:.0f}) px, jari-jari {g.jari_jari:.1f} px, '
                f'luas {g.luas:.0f} px2', throttle_duration_sec=1.0)

        # Gambar hanya dibuat jika ada yang melihat (menghemat CPU)
        if self.pub_topeng.get_subscription_count():
            keluar = self.bridge.cv2_to_imgmsg(topeng, 'mono8')
            keluar.header = msg.header
            self.pub_topeng.publish(keluar)
        if self.pub_anotasi.get_subscription_count():
            kontur, _ = cv2.findContours(topeng, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            cv2.drawContours(bgr, kontur, -1, (0, 255, 0), 1)
            if g:
                cv2.circle(bgr, (int(g.cx), int(g.cy)), int(g.jari_jari), (255, 255, 0), 1)
                cv2.drawMarker(bgr, (int(g.cx), int(g.cy)), (255, 255, 0), cv2.MARKER_CROSS, 8)
            keluar = self.bridge.cv2_to_imgmsg(bgr, 'bgr8')
            keluar.header = msg.header
            self.pub_anotasi.publish(keluar)


def main(args=None):
    try:
        rclpy.init(args=args)
        rclpy.spin(PenyaringHsv())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
