"""
Modul 10 — patroli: mengunjungi titik-titik misi berurutan dengan Nav2 (Simple Commander).

Untuk setiap titik: kirim tujuan (action NavigateToPose), pantau umpan balik (jarak tersisa,
jumlah pemulihan), lalu periksa hasilnya. Jika gagal, coba lagi `ulang` kali, lalu lewati titik
itu dan lanjut. Di akhir, cetak ringkasan.

    M=$(ros2 pkg prefix rtl_navigasi)/share/rtl_navigasi/config/misi.yaml
    ros2 run robot_saya patroli --ros-args -p use_sim_time:=true --params-file $M
"""
from geometry_msgs.msg import PoseStamped
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult
import rclpy
from robot_saya.misi import panjang_rute, pose_dari_daftar, quaternion_dari_yaw


def pose_peta(nav, x, y, yaw):
    pose = PoseStamped()
    pose.header.frame_id = 'map'
    pose.header.stamp = nav.get_clock().now().to_msg()
    pose.pose.position.x, pose.pose.position.y = x, y
    q = pose.pose.orientation
    q.x, q.y, q.z, q.w = quaternion_dari_yaw(yaw)
    return pose


def sekarang(nav):
    return nav.get_clock().now().nanoseconds * 1e-9


def kunjungi(nav, nomor, pose, batas_waktu):
    """Kirim satu tujuan dan tunggu hasilnya. Mengembalikan TaskResult."""
    # TODO 2: kirim tujuan dengan nav.goToPose(pose). Selama nav.isTaskComplete() masih False:
    #   - ambil umpan = nav.getFeedback(); setiap ±3 s catat umpan.distance_remaining dan
    #     umpan.number_of_recoveries di log (pakai sekarang(nav) untuk mengukur waktu)
    #   - (impor Duration dari rclpy.duration) jika
    #     Duration.from_msg(umpan.navigation_time) > Duration(seconds=batas_waktu),
    #     batalkan dengan nav.cancelTask()
    # Setelah selesai, kembalikan nav.getResult().
    del nav, nomor, pose, batas_waktu
    return TaskResult.UNKNOWN


def main(args=None):
    rclpy.init(args=args)
    nav = BasicNavigator(node_name='patroli')
    for nama, nilai in (('titik', [0.0, 0.0, 0.0]), ('ulang', 1), ('batas_waktu', 120.0),
                        ('atur_pose_awal', True), ('awal_x', 0.0), ('awal_y', 0.0),
                        ('awal_yaw', 0.0)):
        nav.declare_parameter(nama, nilai)
    p = lambda nama: nav.get_parameter(nama).value  # noqa: E731
    titik = pose_dari_daftar(p('titik'))
    log = nav.get_logger()
    log.info(f'{len(titik)} titik, rute garis lurus {panjang_rute((0.0, 0.0), titik):.1f} m')

    # TODO 1: jika atur_pose_awal, beri tahu AMCL pose awal robot dengan
    #         nav.setInitialPose(pose_peta(nav, awal_x, awal_y, awal_yaw)). Lalu tunggu semua
    #         server Nav2 aktif: nav.waitUntilNav2Active(localizer='amcl').

    mulai = sekarang(nav)
    hasil = []
    try:
        for nomor, (x, y, yaw) in enumerate(titik, start=1):
            # TODO 3: kunjungi titik ini dengan kunjungi(nav, nomor, pose_peta(...), batas_waktu).
            #         Jika hasilnya bukan TaskResult.SUCCEEDED, coba lagi sampai `ulang` kali.
            #         Catat waktu tempuh titik yang berhasil, dan peringatan untuk yang gagal.
            #         Simpan (nomor, status.name) ke `hasil`.
            status = kunjungi(nav, nomor, pose_peta(nav, x, y, yaw), p('batas_waktu'))
            hasil.append((nomor, status.name))
    except KeyboardInterrupt:
        nav.cancelTask()
    berhasil = sum(1 for _, s in hasil if s == 'SUCCEEDED')
    log.info(f'SELESAI: {berhasil}/{len(titik)} titik dalam {sekarang(nav) - mulai:.1f} s | '
             + ', '.join(f'{n}:{s}' for n, s in hasil))
    nav.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
