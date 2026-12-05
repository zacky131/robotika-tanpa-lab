"""
Modul 3 — server action: memutar kura-kura dengan halus ke arah tertentu.

Memakai tipe action bawaan turtlesim (`turtlesim/action/RotateAbsolute`), tetapi
dengan kecepatan putar yang bisa diatur lewat parameter, umpan balik sisa sudut,
dan dukungan pembatalan (cancel).

    ros2 run turtlesim turtlesim_node
    ros2 run rtl_komunikasi server_putar
    ros2 action send_goal --feedback /putar_halus turtlesim/action/RotateAbsolute "{theta: 3.14}"
"""
import math
import time

from geometry_msgs.msg import Twist
from rcl_interfaces.msg import SetParametersResult
import rclpy
from rclpy.action import ActionServer, CancelResponse, GoalResponse
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.executors import ExternalShutdownException, MultiThreadedExecutor
from rclpy.node import Node
from turtlesim.action import RotateAbsolute
from turtlesim.msg import Pose


def normalisasi_sudut(sudut):
    """Membuat sudut berada di rentang [-pi, pi]."""
    return math.atan2(math.sin(sudut), math.cos(sudut))


class ServerPutar(Node):
    def __init__(self):
        super().__init__('server_putar')
        self.declare_parameter('kecepatan_belok_maks', 1.0)   # rad/s
        self.declare_parameter('toleransi', 0.01)             # rad
        self.add_on_set_parameters_callback(self.periksa_parameter)

        self.pose = None
        self.sibuk = False
        self.penerbit = self.create_publisher(Twist, 'turtle1/cmd_vel', 10)
        self.create_subscription(Pose, 'turtle1/pose', self.terima_pose, 10)

        # Callback group "reentrant" + MultiThreadedExecutor (lihat main) membuat
        # loop di eksekusi_goal tidak menghalangi callback pose.
        self.server = ActionServer(
            self, RotateAbsolute, 'putar_halus',
            execute_callback=self.eksekusi_goal,
            goal_callback=self.terima_goal,
            cancel_callback=self.terima_batal,
            callback_group=ReentrantCallbackGroup())

    def periksa_parameter(self, daftar):
        # Dipanggil sebelum parameter diubah (mis. lewat `ros2 param set`).
        for p in daftar:
            if p.name in ('kecepatan_belok_maks', 'toleransi') and p.value <= 0:
                return SetParametersResult(successful=False, reason=f'{p.name} harus > 0')
        return SetParametersResult(successful=True)

    def terima_pose(self, pose):
        self.pose = pose

    def terima_goal(self, goal):
        if self.sibuk or self.pose is None:
            self.get_logger().warn('Goal ditolak: sedang sibuk atau belum ada data pose')
            return GoalResponse.REJECT
        self.sibuk = True
        return GoalResponse.ACCEPT

    def terima_batal(self, goal_handle):
        return CancelResponse.ACCEPT

    def eksekusi_goal(self, goal_handle):
        target = goal_handle.request.theta
        awal = self.pose.theta
        hasil = RotateAbsolute.Result()
        umpan = RotateAbsolute.Feedback()
        self.get_logger().info(f'Mulai berputar ke {target:.2f} rad')

        try:
            while rclpy.ok():
                galat = normalisasi_sudut(target - self.pose.theta)
                if goal_handle.is_cancel_requested:
                    goal_handle.canceled()
                    self.get_logger().info('Dibatalkan')
                    break
                if abs(galat) < self.get_parameter('toleransi').value:
                    goal_handle.succeed()
                    self.get_logger().info('Selesai')
                    break

                # Parameter dibaca ulang setiap langkah: `ros2 param set` langsung terasa.
                w_maks = self.get_parameter('kecepatan_belok_maks').value
                perintah = Twist()
                perintah.angular.z = max(-w_maks, min(w_maks, 3.0 * galat))
                self.penerbit.publish(perintah)

                umpan.remaining = galat
                goal_handle.publish_feedback(umpan)
                time.sleep(0.05)   # boleh di sini: kita berada di thread milik action
        finally:
            self.penerbit.publish(Twist())   # selalu berhenti di akhir
            self.sibuk = False

        hasil.delta = normalisasi_sudut(self.pose.theta - awal)
        return hasil


def main(args=None):
    try:
        rclpy.init(args=args)
        rclpy.spin(ServerPutar(), executor=MultiThreadedExecutor())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
