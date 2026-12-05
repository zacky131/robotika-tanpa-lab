"""
Modul 9 — pengamat peta: luas yang sudah terpetakan dan koreksi odometri oleh SLAM.

    map ──(koreksi, dari slam_toolbox)──► odom ──(odometri roda)──► base_footprint

Tiap `periode` detik node mencatat ukuran peta, luas bebas/terisi/belum diketahui, posisi robot
di frame map, dan transformasi map -> odom. Jika odometri sempurna, map -> odom tetap (0, 0, 0);
makin jauh dari nol, makin banyak galat odometri yang sudah dibetulkan SLAM.

    ros2 run robot_saya pengamat_peta --ros-args -p use_sim_time:=true
"""
import math

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.time import Time
from robot_saya.peta import grid_ke_larik, hitung_luas
from tf2_ros import Buffer, TransformException, TransformListener


def xy_yaw(transform):
    """(x, y, yaw) dari geometry_msgs/TransformStamped."""
    t, q = transform.transform.translation, transform.transform.rotation
    return t.x, t.y, math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y ** 2 + q.z ** 2))


class PengamatPeta(Node):
    def __init__(self):
        super().__init__('pengamat_peta')
        self.declare_parameter('periode', 5.0)
        self.peta = None              # (lebar_m, tinggi_m, luas)
        # TODO 1: impor OccupancyGrid (nav_msgs.msg) serta DurabilityPolicy dan QoSProfile
        #         (rclpy.qos), lalu berlangganan OccupancyGrid di topic 'map' dengan callback
        #         self.terima_peta.
        #         /map dikirim jarang dengan QoS transient local; pakai
        #         QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL).
        #         Coba juga dengan QoS biasa (10): kapan peta pertama diterima?
        self.tf = Buffer()
        TransformListener(self.tf, self)
        self.create_timer(self.get_parameter('periode').value, self.lapor)

    def terima_peta(self, msg):
        larik, info = grid_ke_larik(msg)
        self.peta = (msg.info.width * info.resolusi, msg.info.height * info.resolusi,
                     hitung_luas(larik, info.resolusi))

    def lapor(self):
        if self.peta is None:
            self.get_logger().info('Belum ada /map. Apakah slam_toolbox berjalan?')
            return
        lebar, tinggi, luas = self.peta
        teks = (f'peta {lebar:.1f} x {tinggi:.1f} m | bebas {luas["bebas"]:.1f} m2, '
                f'terisi {luas["terisi"]:.1f} m2, belum {luas["tak_diketahui"]:.1f} m2')
        try:
            # TODO 2: robot = xy_yaw(transformasi terbaru dari 'map' ke 'base_footprint')
            #         koreksi = xy_yaw(transformasi terbaru dari 'map' ke 'odom')
            #         Pakai self.tf.lookup_transform(frame_target, frame_sumber, Time()) (Modul 5).
            robot = koreksi = xy_yaw(self.tf.lookup_transform('odom', 'odom', Time()))
        except TransformException as e:
            self.get_logger().warn(f'{teks} | TF belum ada: {e}')
            return
        self.get_logger().info(
            f'{teks} | robot di map ({robot[0]:.2f}, {robot[1]:.2f}, '
            f'{math.degrees(robot[2]):.0f} deg) | map->odom ({koreksi[0]:+.3f}, '
            f'{koreksi[1]:+.3f}, {math.degrees(koreksi[2]):+.1f} deg)')


def main(args=None):
    try:
        rclpy.init(args=args)
        rclpy.spin(PengamatPeta())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
