"""
Modul 8 — deteksi objek dengan model pralatih SSD MobileNet v2 (COCO, 80 kelas) di CPU.

    ros2 run rtl_visi unduh_model                  # sekali saja
    ros2 run rtl_visi detektor_objek --ros-args -p use_sim_time:=true
    ros2 run rqt_image_view rqt_image_view /visi/objek

Model berjalan lewat modul DNN bawaan OpenCV (tanpa PyTorch/TensorFlow). Node tidak memproses
setiap gambar: timer mengambil gambar TERBARU setiap `periode` detik, sehingga laptop pelan tidak
menumpuk antrean gambar lama.
"""
import os
import sys
import time

import cv2
from cv_bridge import CvBridge
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from rtl_visi.coco import nama_kelas
from rtl_visi.unduh_model import FOLDER_BAWAAN, NAMA, sudah_ada
from sensor_msgs.msg import Image


class DetektorObjek(Node):
    def __init__(self):
        super().__init__('detektor_objek')
        self.declare_parameter('folder_model', FOLDER_BAWAAN)
        self.declare_parameter('ambang', 0.4)        # keyakinan minimum (0-1)
        self.declare_parameter('periode', 0.5)       # s antar-deteksi
        folder = self.get_parameter('folder_model').value
        if not sudah_ada(folder):
            raise FileNotFoundError(f'Model tidak ada di {folder}. '
                                    'Jalankan dulu: ros2 run rtl_visi unduh_model')
        self.net = cv2.dnn.readNetFromTensorflow(os.path.join(folder, f'{NAMA}.pb'),
                                                 os.path.join(folder, f'{NAMA}.pbtxt'))
        self.bridge = CvBridge()
        self.terbaru = None
        self.pub = self.create_publisher(Image, 'visi/objek', 1)
        self.create_subscription(Image, 'camera/image_raw', self.terima_gambar,
                                 qos_profile_sensor_data)
        self.create_timer(self.get_parameter('periode').value, self.deteksi)
        self.get_logger().info('Model siap.')

    def terima_gambar(self, msg):
        self.terbaru = msg

    def deteksi(self):
        if self.terbaru is None:
            return
        msg, self.terbaru = self.terbaru, None
        bgr = self.bridge.imgmsg_to_cv2(msg, 'bgr8')
        tinggi, lebar = bgr.shape[:2]
        mulai = time.perf_counter()
        # Model dilatih dengan gambar RGB 300x300: ubah ukuran dan tukar urutan kanal
        self.net.setInput(cv2.dnn.blobFromImage(bgr, size=(300, 300), swapRB=True))
        keluaran = self.net.forward()[0, 0]          # baris: [_, kelas, yakin, x1, y1, x2, y2]
        ms = (time.perf_counter() - mulai) * 1000

        ambang = self.get_parameter('ambang').value
        hasil = []
        for _, kelas, yakin, x1, y1, x2, y2 in keluaran:
            if yakin < ambang:
                continue
            nama = nama_kelas(kelas)
            hasil.append(f'{nama} {yakin:.2f}')
            kiri_atas = (int(x1 * lebar), int(y1 * tinggi))
            cv2.rectangle(bgr, kiri_atas, (int(x2 * lebar), int(y2 * tinggi)), (0, 255, 255), 1)
            cv2.putText(bgr, f'{nama} {yakin:.2f}', (kiri_atas[0], max(10, kiri_atas[1] - 3)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)
        self.get_logger().info(f'{ms:.0f} ms: ' + (', '.join(hasil) or '(tidak ada)'))
        keluar = self.bridge.cv2_to_imgmsg(bgr, 'bgr8')
        keluar.header = msg.header
        self.pub.publish(keluar)


def main(args=None):
    try:
        rclpy.init(args=args)
        rclpy.spin(DetektorObjek())
    except FileNotFoundError as e:
        print(e, file=sys.stderr)
        return 1
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
