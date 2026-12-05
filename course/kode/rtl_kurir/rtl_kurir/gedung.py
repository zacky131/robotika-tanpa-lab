"""
Denah dunia `lorong_kampus` (tanpa ROS, mudah diuji).

Salinan konstanta di rtl_dunia/scripts/buat_dunia.py: ubah keduanya bersamaan.
Semua koordinat di frame DUNIA Gazebo. Robot dimunculkan di AWAL_ROBOT; peta SLAM yang dimulai di
sana punya frame map = dunia digeser AWAL_ROBOT (lihat dunia_ke_peta).

    y
    ▲   101 (2-6)      102 (8-12)      103 (14-18)        ← ruang utara, y 1,25 .. 5,25
    │ ──[pintu]──────[pintu]────────[pintu]────
    │  robot ►                lorong (y -1,25 .. 1,25)
    │ ──────[pintu]────────[pintu]──────────────
    │       104 (4-8)       105 (12-16)                   ← ruang selatan, y -5,25 .. -1,25
    └────────────────────────────────────────► x (0 .. 20)
"""
import math

LORONG_Y = 1.25
KEDALAMAN_RUANG = 4.0
TEBAL_DINDING = 0.1
LEBAR_PINTU = 1.0
# nomor: (x awal, x akhir, sisi: +1 utara / -1 selatan)
RUANG = {101: (2.0, 6.0, 1), 102: (8.0, 12.0, 1), 103: (14.0, 18.0, 1),
         104: (4.0, 8.0, -1), 105: (12.0, 16.0, -1)}
AWAL_ROBOT = (1.0, 0.0, 0.0)          # x, y, yaw robot saat dimunculkan


def pintu(ruang):
    """Pusat pintu ruang (x, y) di garis dinding lorong."""
    a, b, sisi = RUANG[ruang]
    return (a + b) / 2, sisi * LORONG_Y


def penanda(ruang):
    """Pusat penanda ArUco ruang (id = ruang - 100), 0,8 m di sebelah pintu, menghadap lorong."""
    a, b, sisi = RUANG[ruang]
    return (a + b) / 2 + 0.8, sisi * (LORONG_Y - TEBAL_DINDING / 2 - 0.01)


def ruang_di(x, y):
    """Nomor ruang yang memuat titik (x, y), atau None (lorong atau di luar)."""
    t = TEBAL_DINDING / 2
    for nomor, (a, b, sisi) in RUANG.items():
        if a + t < x < b - t and LORONG_Y + t < sisi * y < LORONG_Y + KEDALAMAN_RUANG - t:
            return nomor
    return None


def dunia_ke_peta(x, y, awal=AWAL_ROBOT):
    """Titik dunia -> frame map peta yang dibuat dengan SLAM mulai dari pose `awal`."""
    x0, y0, yaw = awal
    c, s = math.cos(yaw), math.sin(yaw)
    dx, dy = x - x0, y - y0
    return c * dx + s * dy, -s * dx + c * dy


def peta_ke_dunia(x, y, awal=AWAL_ROBOT):
    x0, y0, yaw = awal
    c, s = math.cos(yaw), math.sin(yaw)
    return x0 + c * x - s * y, y0 + s * x + c * y
