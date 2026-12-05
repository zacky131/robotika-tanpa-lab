"""
Proyek akhir — orang lewat: rintangan dinamis di lorong kampus.

`jumlah` orang (model orang_1, orang_2 di dunia lorong_kampus) berjalan bolak-balik di lorong,
masing-masing di jalurnya sendiri (y = +0,6 dan -0,6), dengan kecepatan dan jeda acak di ujung.
Orang berhenti jika robot ada tepat di depannya (sopan, seperti orang sungguhan): tabrakan selalu
kesalahan robot. Orang mulai berjalan saat robot mulai bergerak.

Model dipindahkan lewat service /world/<dunia>/set_pose (lihat proyek.launch.py).
"""
import math
import random

from geometry_msgs.msg import Pose
from nav_msgs.msg import Odometry
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from ros_gz_interfaces.msg import Entity
from ros_gz_interfaces.srv import SetEntityPose

JALUR_Y = (0.6, -0.6)
X_MIN, X_MAKS = 2.0, 18.5
JARAK_SOPAN = 1.0       # m: orang berhenti jika robot sedekat ini di depannya


class Orang:
    def __init__(self, nama, y, acak):
        self.nama, self.y, self.acak = nama, y, acak
        self.x = acak.uniform(X_MIN + 2.0, X_MAKS - 2.0)
        self.arah = acak.choice((-1, 1))
        self.kecepatan = acak.uniform(0.4, 0.8)
        self.jeda = acak.uniform(0.0, 8.0)     # mulai tidak serempak
        self.permintaan = None

    def langkah(self, dt, robot):
        if self.jeda > 0:
            self.jeda -= dt
            return
        dx, dy = robot[0] - self.x, robot[1] - self.y
        if abs(dy) < 0.7 and 0 < dx * self.arah < JARAK_SOPAN:
            return                              # robot di depan: tunggu
        self.x += self.arah * self.kecepatan * dt
        if not X_MIN <= self.x <= X_MAKS:
            self.x = min(max(self.x, X_MIN), X_MAKS)
            self.arah = -self.arah
            self.kecepatan = self.acak.uniform(0.4, 0.8)
            self.jeda = self.acak.uniform(2.0, 6.0)


class OrangLewat(Node):
    def __init__(self):
        super().__init__('orang_lewat')
        self.declare_parameter('dunia', 'lorong_kampus')
        self.declare_parameter('jumlah', 2)
        self.declare_parameter('benih', -1)
        benih = self.get_parameter('benih').value
        acak = random.Random(None if benih < 0 else benih)
        self.orang = [Orang(f'orang_{i + 1}', JALUR_Y[i % 2], acak)
                      for i in range(self.get_parameter('jumlah').value)]
        self.klien = self.create_client(
            SetEntityPose, f'/world/{self.get_parameter("dunia").value}/set_pose')
        self.robot = self.robot_awal = None
        self.t_lalu = None
        self.create_subscription(Odometry, 'odom_benar', self.terima_robot, 10)
        self.create_timer(0.05, self.langkah)

    def terima_robot(self, msg):
        p = msg.pose.pose.position
        self.robot = (p.x, p.y)
        if self.robot_awal is None:
            self.robot_awal = self.robot

    def langkah(self):
        if self.robot is None or not self.klien.service_is_ready():
            return
        sekarang = self.get_clock().now().nanoseconds * 1e-9
        if self.t_lalu is None:
            if math.dist(self.robot, self.robot_awal) < 0.05:
                return                          # tunggu robot mulai bergerak
            self.t_lalu = sekarang
            self.get_logger().info(f'{len(self.orang)} orang mulai berjalan di lorong')
        dt, self.t_lalu = sekarang - self.t_lalu, sekarang
        for o in self.orang:
            o.langkah(dt, self.robot)
            if o.permintaan is None or o.permintaan.done():
                req = SetEntityPose.Request(entity=Entity(name=o.nama, type=Entity.MODEL),
                                            pose=Pose())
                req.pose.position.x, req.pose.position.y = o.x, o.y
                o.permintaan = self.klien.call_async(req)


def main(args=None):
    try:
        rclpy.init(args=args)
        rclpy.spin(OrangLewat())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
