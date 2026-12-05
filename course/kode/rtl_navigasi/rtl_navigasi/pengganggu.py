"""
Modul 10 — pengganggu: memunculkan rintangan "tiba-tiba" di jalur robot.

Setiap kejadian berupa teks "picu_x,picu_y,radius,model,x,y": saat robot (posisi sebenarnya dari
/odom_benar) pertama kali masuk lingkaran picu, model Gazebo `model` dipindahkan ke (x, y) lewat
service /world/<dunia>/set_pose. Rintangan itu tidak ada di peta, jadi hanya terlihat oleh LiDAR.

Biasanya dijalankan lewat:  ros2 launch rtl_navigasi misi.launch.py
"""
import math

from geometry_msgs.msg import Pose
from nav_msgs.msg import Odometry
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from ros_gz_interfaces.msg import Entity
from ros_gz_interfaces.srv import SetEntityPose


def baca_kejadian(teks):
    """'1.0,2.0,0.8,palet,3.5,-1.3' -> (1.0, 2.0, 0.8, 'palet', 3.5, -1.3)."""
    px, py, r, model, x, y = (b.strip() for b in teks.split(','))
    return float(px), float(py), float(r), model, float(x), float(y)


class Pengganggu(Node):
    def __init__(self):
        super().__init__('pengganggu')
        self.declare_parameter('dunia', 'gudang')
        self.declare_parameter('kejadian', [''])
        self.kejadian = [baca_kejadian(k) for k in self.get_parameter('kejadian').value if k]
        self.sudah = set()
        self.klien = self.create_client(
            SetEntityPose, f'/world/{self.get_parameter("dunia").value}/set_pose')
        self.create_subscription(Odometry, 'odom_benar', self.terima, 10)
        self.get_logger().info(f'{len(self.kejadian)} rintangan menunggu robot.')

    def terima(self, msg):
        p = msg.pose.pose.position
        for i, (px, py, r, model, x, y) in enumerate(self.kejadian):
            if i in self.sudah or math.hypot(p.x - px, p.y - py) > r:
                continue
            if not self.klien.service_is_ready():
                self.get_logger().warn('Service set_pose belum siap', throttle_duration_sec=5.0)
                return
            self.sudah.add(i)
            req = SetEntityPose.Request(entity=Entity(name=model, type=Entity.MODEL), pose=Pose())
            req.pose.position.x, req.pose.position.y = x, y
            self.klien.call_async(req)
            self.get_logger().warn(f'Rintangan "{model}" muncul di ({x:.1f}, {y:.1f})!')


def main(args=None):
    try:
        rclpy.init(args=args)
        rclpy.spin(Pengganggu())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
