"""
Modul 3 — klien action: meminta kura-kura berputar dan memantau progresnya.

    ros2 run rtl_komunikasi klien_putar --ros-args -p sudut:=3.14
    ros2 run rtl_komunikasi klien_putar --ros-args -p sudut:=3.14 -p batal_setelah:=1.0

Secara bawaan klien memanggil action `putar_halus` (dari server_putar). Untuk memakai
action bawaan turtlesim, remap namanya:
    ... --ros-args -r putar_halus:=turtle1/rotate_absolute
"""
from action_msgs.msg import GoalStatus
import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node
from turtlesim.action import RotateAbsolute


class KlienPutar(Node):
    def __init__(self):
        super().__init__('klien_putar')
        self.declare_parameter('sudut', 1.57)          # rad
        self.declare_parameter('batal_setelah', 0.0)   # detik; 0 = tidak dibatalkan
        self.klien = ActionClient(self, RotateAbsolute, 'putar_halus')

    def jalankan(self):
        if not self.klien.wait_for_server(timeout_sec=5.0):
            self.get_logger().error('Server action "putar_halus" tidak ditemukan')
            return

        goal = RotateAbsolute.Goal()
        goal.theta = self.get_parameter('sudut').value
        self.get_logger().info(f'Kirim goal: sudut {goal.theta:.2f} rad')

        # 1. Kirim goal; umpan_balik() dipanggil setiap ada feedback
        masa_depan = self.klien.send_goal_async(goal, feedback_callback=self.umpan_balik)
        rclpy.spin_until_future_complete(self, masa_depan)
        handle = masa_depan.result()
        if not handle.accepted:
            self.get_logger().warn('Goal ditolak server')
            return

        # 2. Tunggu hasil (atau batalkan setelah beberapa detik)
        masa_depan_hasil = handle.get_result_async()
        batas = self.get_parameter('batal_setelah').value
        if batas > 0:
            rclpy.spin_until_future_complete(self, masa_depan_hasil, timeout_sec=batas)
            if not masa_depan_hasil.done():
                self.get_logger().info('Waktu habis, membatalkan goal...')
                rclpy.spin_until_future_complete(self, handle.cancel_goal_async())
        rclpy.spin_until_future_complete(self, masa_depan_hasil)

        # 3. Baca hasil dan status akhirnya
        hasil = masa_depan_hasil.result()
        status = {GoalStatus.STATUS_SUCCEEDED: 'BERHASIL',
                  GoalStatus.STATUS_CANCELED: 'DIBATALKAN',
                  GoalStatus.STATUS_ABORTED: 'GAGAL'}.get(hasil.status, hasil.status)
        self.get_logger().info(
            f'Status: {status}, sudut yang ditempuh: {hasil.result.delta:.2f} rad')

    def umpan_balik(self, pesan):
        self.get_logger().info(f'Sisa putaran: {pesan.feedback.remaining:.2f} rad')


def main(args=None):
    rclpy.init(args=args)
    node = KlienPutar()
    try:
        node.jalankan()
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
