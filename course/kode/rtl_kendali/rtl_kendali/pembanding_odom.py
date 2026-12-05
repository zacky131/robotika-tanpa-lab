"""
Modul 7 — seberapa salah odometri? Membandingkan /odom dengan /odom_benar.

/odom dihitung dari putaran roda (seperti robot sungguhan). /odom_benar adalah posisi
sebenarnya dari Gazebo — hanya ada di simulasi. Keduanya dinyatakan relatif terhadap posisi
awal robot, lalu selisihnya dicetak setiap `periode` detik.

    ros2 run rtl_kendali pembanding_odom --ros-args -p use_sim_time:=true
"""
import math

from nav_msgs.msg import Odometry
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rtl_kendali.geometri import pose_2d
from rtl_kendali.lidar import normalisasi_sudut


def relatif(pose, awal):
    """Pose (x, y, yaw) dilihat dari pose awal."""
    dx, dy = pose[0] - awal[0], pose[1] - awal[1]
    c, s = math.cos(-awal[2]), math.sin(-awal[2])
    return c * dx - s * dy, s * dx + c * dy, normalisasi_sudut(pose[2] - awal[2])


class PembandingOdom(Node):
    def __init__(self):
        super().__init__('pembanding_odom')
        self.declare_parameter('periode', 1.0)
        self.odom = None
        self.benar = None
        self.benar_awal = None
        self.jarak = 0.0
        self.belok_benar = 0.0   # total sudut berbelok (rad, mutlak) menurut /odom_benar
        self.belok_odom = 0.0    # ... dan menurut /odom
        self.create_subscription(Odometry, 'odom', self.terima_odom, 10)
        self.create_subscription(Odometry, 'odom_benar', self.terima_benar, 10)
        self.create_timer(self.get_parameter('periode').value, self.cetak)

    def terima_odom(self, msg):
        baru = pose_2d(msg)
        if self.odom is not None:
            self.belok_odom += abs(normalisasi_sudut(baru[2] - self.odom[2]))
        self.odom = baru

    def terima_benar(self, msg):
        pose = pose_2d(msg)
        if self.benar_awal is None:
            self.benar_awal = pose
        baru = relatif(pose, self.benar_awal)
        if self.benar is not None:
            self.jarak += math.hypot(baru[0] - self.benar[0], baru[1] - self.benar[1])
            self.belok_benar += abs(normalisasi_sudut(baru[2] - self.benar[2]))
        self.benar = baru

    def cetak(self):
        if self.odom is None or self.benar is None:
            self.get_logger().info('Menunggu /odom dan /odom_benar ...',
                                   throttle_duration_sec=5.0)
            return
        o, b = self.odom, self.benar
        galat = math.hypot(o[0] - b[0], o[1] - b[1])
        galat_yaw = math.degrees(normalisasi_sudut(o[2] - b[2]))
        self.get_logger().info(
            f'odom ({o[0]:6.2f}, {o[1]:6.2f}, {math.degrees(o[2]):6.1f} deg)  '
            f'benar ({b[0]:6.2f}, {b[1]:6.2f}, {math.degrees(b[2]):6.1f} deg)  '
            f'galat {galat:.3f} m, {galat_yaw:+.1f} deg  '
            f'| tempuh {self.jarak:.1f} m, belok benar {math.degrees(self.belok_benar):.0f} '
            f'deg, odom {math.degrees(self.belok_odom):.0f} deg')


def main(args=None):
    try:
        rclpy.init(args=args)
        rclpy.spin(PembandingOdom())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
