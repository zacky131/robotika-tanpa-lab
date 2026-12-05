"""
Modul 3 — server service: mencatat jarak tempuh kura-kura.

Node ini menjumlahkan jarak yang ditempuh turtle1 (dari topic pose) dan
menyediakan service `reset_jarak` (std_srvs/srv/Trigger). Setiap kali service
dipanggil, node menjawab dengan jarak sejak reset terakhir lalu mengembalikannya ke nol.

    ros2 run rtl_komunikasi pencatat_jarak
    ros2 service call /reset_jarak std_srvs/srv/Trigger
"""
import math

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from std_srvs.srv import Trigger
from turtlesim.msg import Pose


class PencatatJarak(Node):
    def __init__(self):
        super().__init__('pencatat_jarak')
        self.declare_parameter('periode_lapor', 5.0)    # detik; 0 = tidak melapor
        self.jarak = 0.0
        self.pose_lama = None
        self.create_subscription(Pose, 'turtle1/pose', self.terima_pose, 10)
        self.create_service(Trigger, 'reset_jarak', self.layani_reset)

        periode = self.get_parameter('periode_lapor').value
        if periode > 0:
            self.create_timer(periode, self.lapor)

    def terima_pose(self, pose):
        if self.pose_lama is not None:
            self.jarak += math.hypot(pose.x - self.pose_lama.x, pose.y - self.pose_lama.y)
        self.pose_lama = pose

    def layani_reset(self, permintaan, jawaban):
        # Callback service: isi `jawaban` lalu kembalikan. Harus selesai cepat.
        jawaban.success = True
        jawaban.message = f'Jarak tempuh sejak reset terakhir: {self.jarak:.2f}'
        self.get_logger().info(jawaban.message)
        self.jarak = 0.0
        return jawaban

    def lapor(self):
        self.get_logger().info(f'Jarak tempuh: {self.jarak:.2f}')


def main(args=None):
    try:
        rclpy.init(args=args)
        rclpy.spin(PencatatJarak())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
