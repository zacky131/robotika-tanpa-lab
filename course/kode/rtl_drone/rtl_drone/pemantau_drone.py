"""
Modul 11 — pemantau drone: mode terbang, status arming, dan posisi dari PX4, sekali per detik.

    ros2 run rtl_drone pemantau_drone
"""
import math

from px4_msgs.msg import VehicleLandDetected, VehicleLocalPosition, VehicleStatus
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rtl_drone.ned import ned_ke_enu
from rtl_drone.px4 import nama_mode, QOS_PX4, TOPIK


class PemantauDrone(Node):
    def __init__(self):
        super().__init__('pemantau_drone')
        self.status = self.posisi = self.darat = None
        self.create_subscription(VehicleStatus, TOPIK['status'],
                                 lambda m: setattr(self, 'status', m), QOS_PX4)
        self.create_subscription(VehicleLocalPosition, TOPIK['posisi'],
                                 lambda m: setattr(self, 'posisi', m), QOS_PX4)
        self.create_subscription(VehicleLandDetected, TOPIK['mendarat'],
                                 lambda m: setattr(self, 'darat', m), QOS_PX4)
        self.create_timer(1.0, self.lapor)

    def lapor(self):
        if self.status is None or self.posisi is None:
            self.get_logger().info('Menunggu PX4 ... (MicroXRCEAgent jalan? PX4 SITL jalan?)')
            return
        s, p = self.status, self.posisi
        armed = 'ARMED' if s.arming_state == VehicleStatus.ARMING_STATE_ARMED else 'disarmed'
        x, y, z = ned_ke_enu(p.x, p.y, p.z)
        teks = (f'{nama_mode(s.nav_state)} | {armed} | NED ({p.x:+.2f}, {p.y:+.2f}, {p.z:+.2f}) '
                f'= ENU ({x:+.2f}, {y:+.2f}, {z:+.2f}) | arah {math.degrees(p.heading):+.0f} deg')
        if self.darat is not None and self.darat.landed:
            teks += ' | di darat'
        if s.failsafe:
            teks += ' | FAILSAFE!'
        self.get_logger().info(teks)


def main(args=None):
    try:
        rclpy.init(args=args)
        rclpy.spin(PemantauDrone())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
