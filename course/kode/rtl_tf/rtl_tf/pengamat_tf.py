"""
Modul 5 — pendengar TF: posisi sebuah frame dilihat dari frame lain.

Setiap `periode` detik node ini bertanya ke TF2: "di mana `frame_target` jika dilihat dari
`frame_acuan`?", lalu mencetak posisi dan sudut yaw-nya.

    ros2 run rtl_tf pengamat_tf
    ros2 run rtl_tf pengamat_tf --ros-args -p frame_acuan:=base_link -p frame_target:=camera_link
"""
import math

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.time import Time
from tf2_ros import Buffer, TransformException, TransformListener


def yaw_dari_quaternion(q):
    return math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y * q.y + q.z * q.z))


class PengamatTf(Node):
    def __init__(self):
        super().__init__('pengamat_tf')
        self.declare_parameter('frame_acuan', 'odom')
        self.declare_parameter('frame_target', 'lidar_link')
        self.declare_parameter('periode', 1.0)
        # Buffer menyimpan semua TF yang lewat (bawaan 10 detik terakhir);
        # listener mengisinya dari /tf dan /tf_static di latar belakang.
        self.buffer = Buffer()
        self.listener = TransformListener(self.buffer, self)
        self.create_timer(self.get_parameter('periode').value, self.amati)

    def amati(self):
        acuan = self.get_parameter('frame_acuan').value
        target = self.get_parameter('frame_target').value
        try:
            # Time() = "transform terbaru yang tersedia"
            t = self.buffer.lookup_transform(acuan, target, Time())
        except TransformException as galat:
            self.get_logger().warn(f'Belum bisa: {galat}')
            return
        p = t.transform.translation
        yaw = math.degrees(yaw_dari_quaternion(t.transform.rotation))
        self.get_logger().info(
            f'{target} dilihat dari {acuan}: x={p.x:+.3f} y={p.y:+.3f} z={p.z:+.3f} m, '
            f'yaw={yaw:+.1f}°')


def main(args=None):
    try:
        rclpy.init(args=args)
        rclpy.spin(PengamatTf())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
