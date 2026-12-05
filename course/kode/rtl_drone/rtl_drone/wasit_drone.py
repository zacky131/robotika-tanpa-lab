"""
Modul 11 — wasit terbang: menilai misi lepas landas → titik-titik → mendarat.

Titik diberikan dalam ENU relatif titik lepas landas (x timur, y utara), seperti peta ROS.
Wasit mencatat: ketinggian maksimum, titik yang dilewati berurutan (dalam `toleransi` m, pada
ketinggian minimal `tinggi_min`), waktu, dan apakah drone mendarat dan disarm di akhir.

    ros2 run rtl_drone wasit_drone --ros-args -p titik:="[4.0, 0.0, 4.0, 4.0, 0.0, 4.0, 0.0, 0.0]"
"""
import math

from px4_msgs.msg import VehicleLandDetected, VehicleLocalPosition, VehicleStatus
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rtl_drone.ned import ned_ke_enu
from rtl_drone.px4 import QOS_PX4, TOPIK


class WasitDrone(Node):
    def __init__(self):
        super().__init__('wasit_drone')
        self.declare_parameter('titik', [4.0, 0.0, 4.0, 4.0, 0.0, 4.0, 0.0, 0.0])
        self.declare_parameter('toleransi', 0.5)
        self.declare_parameter('tinggi_min', 1.5)
        datar = list(self.get_parameter('titik').value)
        self.titik = [(datar[i], datar[i + 1]) for i in range(0, len(datar) - 1, 2)]
        self.toleransi = self.get_parameter('toleransi').value
        self.tinggi_min = self.get_parameter('tinggi_min').value
        self.berikut = 0
        self.tinggi_maks = 0.0
        self.t_terbang = None
        self.armed = False
        self.selesai = False
        self.create_subscription(VehicleStatus, TOPIK['status'], self.terima_status, QOS_PX4)
        self.create_subscription(VehicleLocalPosition, TOPIK['posisi'], self.terima_posisi,
                                 QOS_PX4)
        self.create_subscription(VehicleLandDetected, TOPIK['mendarat'], self.terima_darat,
                                 QOS_PX4)
        self.get_logger().info(f'Wasit siap: {len(self.titik)} titik, toleransi '
                               f'{self.toleransi} m')

    def sekarang(self):
        return self.get_clock().now().nanoseconds * 1e-9

    def terima_status(self, msg):
        armed = msg.arming_state == VehicleStatus.ARMING_STATE_ARMED
        if armed and not self.armed and self.t_terbang is None:
            self.t_terbang = self.sekarang()
            self.get_logger().info('Drone arm: penilaian dimulai')
        self.armed = armed

    def terima_posisi(self, msg):
        if self.t_terbang is None or self.selesai:
            return
        x, y, z = ned_ke_enu(msg.x, msg.y, msg.z)
        self.tinggi_maks = max(self.tinggi_maks, z)
        if self.berikut < len(self.titik) and z >= self.tinggi_min:
            tx, ty = self.titik[self.berikut]
            if math.hypot(x - tx, y - ty) <= self.toleransi:
                self.berikut += 1
                self.get_logger().info(
                    f'Titik {self.berikut}/{len(self.titik)} ({tx:.1f}, {ty:.1f}) pada '
                    f'{self.sekarang() - self.t_terbang:.1f} s, tinggi {z:.2f} m')

    def terima_darat(self, msg):
        if self.t_terbang is None or self.selesai or not msg.landed or self.armed:
            return
        self.selesai = True
        lengkap = self.berikut == len(self.titik)
        self.get_logger().info(
            f'HASIL: {"BERHASIL" if lengkap else "BELUM LENGKAP"} | titik {self.berikut}/'
            f'{len(self.titik)} | waktu {self.sekarang() - self.t_terbang:.1f} s | tinggi maks '
            f'{self.tinggi_maks:.2f} m | mendarat dan disarm')


def main(args=None):
    try:
        rclpy.init(args=args)
        node = WasitDrone()
        while rclpy.ok() and not node.selesai:
            rclpy.spin_once(node, timeout_sec=0.1)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
