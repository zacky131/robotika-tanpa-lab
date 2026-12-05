r"""
Latihan 03 — TITIK AWAL: server action `pergi_ke_titik`.

Lengkapi bagian TODO. Kendali geraknya sudah jadi (sama dengan tantangan Latihan 02);
tugasmu adalah bagian action-nya: menolak goal yang salah, mengirim umpan balik,
melayani pembatalan, dan mengirim hasil.

    ros2 run kura_saya server_pergi
    ros2 action send_goal --feedback /pergi_ke_titik \
        rtl_antarmuka/action/PergiKeTitik "{x: 9.0, y: 2.0}"
"""
import math
import time

from geometry_msgs.msg import Twist
import rclpy
from rclpy.action import ActionServer, CancelResponse, GoalResponse
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.executors import ExternalShutdownException, MultiThreadedExecutor
from rclpy.node import Node
from rtl_antarmuka.action import PergiKeTitik
from turtlesim.msg import Pose

BATAS_ARENA = (0.5, 10.5)   # titik di luar ini terlalu dekat dinding turtlesim
TOLERANSI_SUDUT = 0.05      # rad; di atas ini, putar dulu sebelum maju
KP_MAJU = 1.5
KP_BELOK = 4.0


def normalisasi_sudut(sudut):
    """Membuat sudut berada di rentang [-pi, pi]."""
    return math.atan2(math.sin(sudut), math.cos(sudut))


def batasi(nilai, maks):
    """Membatasi nilai ke rentang [-maks, maks]."""
    return max(-maks, min(maks, nilai))


class ServerPergi(Node):
    def __init__(self):
        super().__init__('server_pergi')
        self.declare_parameter('kecepatan_maks', 2.0)        # satuan/detik
        self.declare_parameter('kecepatan_belok_maks', 2.0)  # rad/s
        # TODO 1: deklarasikan parameter 'toleransi' (0.05) dan 'batas_waktu' (30.0 detik)

        self.pose = None
        self.sibuk = False
        self.penerbit = self.create_publisher(Twist, 'turtle1/cmd_vel', 10)
        self.create_subscription(Pose, 'turtle1/pose', self.terima_pose, 10)
        self.server = ActionServer(
            self, PergiKeTitik, 'pergi_ke_titik',
            execute_callback=self.eksekusi_goal,
            goal_callback=self.terima_goal,
            cancel_callback=lambda goal_handle: CancelResponse.ACCEPT,
            callback_group=ReentrantCallbackGroup())

    def terima_pose(self, pose):
        self.pose = pose

    def terima_goal(self, goal):
        # TODO 2: tolak (GoalResponse.REJECT) jika:
        #   - goal.x atau goal.y di luar BATAS_ARENA, atau
        #   - server sedang sibuk, atau belum ada data pose.
        # Jika diterima: set self.sibuk = True lalu kembalikan GoalResponse.ACCEPT.
        self.sibuk = True
        return GoalResponse.ACCEPT

    def jarak_ke(self, x, y):
        return math.hypot(x - self.pose.x, y - self.pose.y)

    def eksekusi_goal(self, goal_handle):
        tx, ty = goal_handle.request.x, goal_handle.request.y
        jarak_awal = max(self.jarak_ke(tx, ty), 1e-6)
        mulai = time.monotonic()
        umpan = PergiKeTitik.Feedback()
        hasil = PergiKeTitik.Result()

        try:
            while rclpy.ok():
                jarak = self.jarak_ke(tx, ty)

                # TODO 3: tiga cara keluar dari loop (masing-masing diakhiri `break`):
                #   a. goal_handle.is_cancel_requested -> goal_handle.canceled(),
                #      hasil.pesan = 'dibatalkan'
                #   b. jarak < parameter toleransi -> goal_handle.succeed(),
                #      hasil.sukses = True, hasil.pesan = 'sampai'
                #   c. lewat parameter batas_waktu -> goal_handle.abort(),
                #      hasil.pesan = 'batas waktu habis'

                galat_sudut = normalisasi_sudut(
                    math.atan2(ty - self.pose.y, tx - self.pose.x) - self.pose.theta)
                perintah = Twist()
                perintah.angular.z = batasi(
                    KP_BELOK * galat_sudut, self.get_parameter('kecepatan_belok_maks').value)
                if abs(galat_sudut) < TOLERANSI_SUDUT:
                    perintah.linear.x = min(
                        KP_MAJU * jarak, self.get_parameter('kecepatan_maks').value)
                self.penerbit.publish(perintah)

                # TODO 4: isi umpan.jarak_tersisa dan umpan.progres (0-100 %, pakai
                #         jarak_awal), lalu kirim dengan goal_handle.publish_feedback(umpan)

                time.sleep(0.05)
        finally:
            self.penerbit.publish(Twist())   # selalu berhenti di akhir
            self.sibuk = False

        # TODO 5: isi hasil.galat_akhir dan hasil.waktu_tempuh
        return hasil


def main(args=None):
    try:
        rclpy.init(args=args)
        rclpy.spin(ServerPergi(), executor=MultiThreadedExecutor())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
