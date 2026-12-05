"""
Fungsi bantu untuk sensor_msgs/LaserScan (tanpa ROS, mudah diuji).

Sudut diukur dari sumbu x frame LiDAR (depan robot), positif berlawanan jarum jam:
0 = depan, +pi/2 = kiri, -pi/2 = kanan, pi = belakang.
Uji: colcon test --packages-select robot_saya --pytest-args -k lidar
"""
import math


def normalisasi_sudut(a):
    """Ubah sudut ke rentang (-pi, pi]."""
    a = math.fmod(a + math.pi, 2 * math.pi)
    if a <= 0:
        a += 2 * math.pi
    return a - math.pi


def bacaan_sah(scan, r):
    """Bacaan inf, nan, atau di luar [range_min, range_max] tidak berarti apa-apa."""
    # TODO 1: kembalikan True hanya jika r berhingga (math.isfinite) DAN
    #         scan.range_min <= r <= scan.range_max.
    return True


def sudut_bacaan(scan, i):
    """Sudut bacaan ke-i, sudah dinormalisasi."""
    # TODO 2: angle_min + i * angle_increment, lalu normalisasi.
    return 0.0


def jarak_sektor(scan, tengah, lebar):
    """
    Jarak terdekat di sektor selebar `lebar` rad yang berpusat di sudut `tengah`.

    Mengembalikan math.inf jika tidak ada bacaan sah di sektor itu (tidak ada benda).
    """
    # TODO 3: telusuri semua bacaan (enumerate(scan.ranges)). Ambil yang sah dan yang
    #         selisih sudutnya dengan `tengah` (DINORMALISASI — ingat sektor belakang yang
    #         melewati +-pi) paling banyak lebar / 2. Kembalikan yang terkecil.
    return math.inf


def titik_terdekat(scan):
    """(jarak, sudut) bacaan sah terdekat, atau (inf, 0.0) jika tidak ada."""
    hasil = (math.inf, 0.0)
    for i, r in enumerate(scan.ranges):
        if bacaan_sah(scan, r) and r < hasil[0]:
            hasil = (r, sudut_bacaan(scan, i))
    return hasil
