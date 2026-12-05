"""
Fungsi bantu misi navigasi (tanpa ROS, mudah diuji).

Uji: colcon test --packages-select robot_saya --pytest-args -k misi
"""
import math


def pose_dari_daftar(datar):
    """[x1, y1, yaw1, x2, y2, yaw2, ...] -> [(x1, y1, yaw1), ...]. Panjang harus kelipatan 3."""
    # TODO 1: jika panjang datar bukan kelipatan 3, raise ValueError dengan pesan yang jelas.
    #         Selain itu kembalikan daftar tuple (x, y, yaw) bertipe float, setiap 3 angka.
    del datar
    return []


def quaternion_dari_yaw(yaw):
    """Quaternion (x, y, z, w) untuk putaran `yaw` rad di sekitar sumbu z."""
    # TODO 2: putaran sebesar yaw di sekitar sumbu z: x = y = 0, z = sin(yaw / 2), w = cos(yaw / 2)
    del yaw
    return 0.0, 0.0, 0.0, 1.0


def panjang_rute(awal, titik):
    """Jarak garis lurus total (m) dari `awal` (x, y) melewati semua titik berurutan."""
    # TODO 3: jumlahkan math.hypot(dx, dy) dari awal ke titik pertama, titik pertama ke kedua, dst.
    del awal, titik
    return math.nan
