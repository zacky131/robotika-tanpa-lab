"""
Fungsi bantu untuk sensor_msgs/LaserScan (tanpa ROS, mudah diuji).

Sudut diukur dari sumbu x frame LiDAR (depan robot), positif berlawanan jarum jam:
0 = depan, +pi/2 = kiri, -pi/2 = kanan, pi = belakang.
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
    return math.isfinite(r) and scan.range_min <= r <= scan.range_max


def sudut_bacaan(scan, i):
    return normalisasi_sudut(scan.angle_min + i * scan.angle_increment)


def jarak_sektor(scan, tengah, lebar):
    """
    Jarak terdekat di sektor selebar `lebar` rad yang berpusat di sudut `tengah`.

    Mengembalikan math.inf jika tidak ada bacaan sah di sektor itu (tidak ada benda).
    """
    terdekat = math.inf
    for i, r in enumerate(scan.ranges):
        if bacaan_sah(scan, r) and \
                abs(normalisasi_sudut(sudut_bacaan(scan, i) - tengah)) <= lebar / 2:
            terdekat = min(terdekat, r)
    return terdekat


def titik_terdekat(scan):
    """(jarak, sudut) bacaan sah terdekat, atau (inf, 0.0) jika tidak ada."""
    hasil = (math.inf, 0.0)
    for i, r in enumerate(scan.ranges):
        if bacaan_sah(scan, r) and r < hasil[0]:
            hasil = (r, sudut_bacaan(scan, i))
    return hasil
