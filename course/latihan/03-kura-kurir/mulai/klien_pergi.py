"""
Latihan 03 — TITIK AWAL: klien action `pergi_ke_titik`.

    ros2 run kura_saya klien_pergi --ros-args -p x:=9.0 -p y:=2.0
"""
import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node
from rtl_antarmuka.action import PergiKeTitik


class KlienPergi(Node):
    def __init__(self):
        super().__init__('klien_pergi')
        self.declare_parameter('x', 9.0)
        self.declare_parameter('y', 9.0)
        self.klien = ActionClient(self, PergiKeTitik, 'pergi_ke_titik')

    def jalankan(self):
        if not self.klien.wait_for_server(timeout_sec=5.0):
            self.get_logger().error('Server action "pergi_ke_titik" tidak ditemukan')
            return

        goal = PergiKeTitik.Goal()
        goal.x = self.get_parameter('x').value
        goal.y = self.get_parameter('y').value

        # TODO 1: kirim goal dengan send_goal_async (sertakan feedback_callback),
        #         tunggu dengan rclpy.spin_until_future_complete, lalu cek handle.accepted.

        # TODO 2: minta hasil dengan handle.get_result_async(), tunggu, lalu cetak
        #         hasil.pesan, hasil.galat_akhir, dan hasil.waktu_tempuh.

    def umpan_balik(self, pesan):
        # TODO 3: cetak pesan.feedback.progres dan jarak_tersisa.
        #         Petunjuk: get_logger().info(..., throttle_duration_sec=0.5)
        pass


def main(args=None):
    rclpy.init(args=args)
    node = KlienPergi()
    try:
        node.jalankan()
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
