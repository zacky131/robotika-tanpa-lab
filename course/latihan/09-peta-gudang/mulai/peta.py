"""
Fungsi bantu peta occupancy grid (tanpa ROS, mudah diuji).

Konvensi nav_msgs/OccupancyGrid: larik 2D [baris, kolom], baris 0 = sisi y terkecil (bawah),
kolom 0 = sisi x terkecil (kiri). Nilai sel: -1 = belum diketahui, 0 = bebas, 100 = terisi
(slam_toolbox hanya memakai -1, 0, 100).
Sel (baris, kolom) berpusat di dunia pada:
    x = origin_x + (kolom + 0,5) * resolusi,   y = origin_y + (baris + 0,5) * resolusi
(origin peta selalu tanpa rotasi di kursus ini).
Uji: colcon test --packages-select robot_saya --pytest-args -k peta
"""
from collections import namedtuple

import numpy as np

TAK_DIKETAHUI = -1
BEBAS = 0
TERISI = 100

InfoPeta = namedtuple('InfoPeta', 'resolusi origin_x origin_y')


def grid_ke_larik(msg):
    """nav_msgs/OccupancyGrid -> (larik int8 [tinggi, lebar], InfoPeta)."""
    # TODO 1: msg.data adalah daftar datar (panjang = width * height), berurutan per baris.
    #         Ubah ke larik NumPy int8 berbentuk (height, width) dengan .reshape, lalu
    #         kembalikan bersama InfoPeta(resolution, origin.position.x, origin.position.y).
    return np.zeros((0, 0), np.int8), InfoPeta(1.0, 0.0, 0.0)


def sel_ke_dunia(baris, kolom, info):
    """Pusat sel (baris, kolom) dalam koordinat peta (m). Bisa menerima larik NumPy."""
    # TODO 2a: pakai rumus di atas. Bungkus baris dan kolom dengan np.asarray agar fungsi ini
    #          juga bekerja untuk larik berisi banyak sel sekaligus. Kembalikan (x, y).
    del baris, kolom
    return 0.0, 0.0


def dunia_ke_sel(x, y, info):
    """Sel (baris, kolom) yang memuat titik (x, y). Bisa di luar peta; periksa sendiri."""
    # TODO 2b: kebalikan TODO 2a: baris = lantai((y - origin_y) / resolusi), kolom serupa untuk
    #          x. Pakai np.floor(...).astype(int) (bukan int(): -0,5 harus menjadi -1, bukan 0).
    #          Kembalikan (baris, kolom).
    del x, y
    return 0, 0


def hitung_luas(larik, resolusi):
    """Luas (m2) sel bebas, terisi, dan belum diketahui."""
    # TODO 3: hitung jumlah sel bebas (== BEBAS), terisi (>= 50), dan tak diketahui (< 0) dengan
    #         np.count_nonzero, lalu kalikan dengan luas satu sel (resolusi ** 2).
    del larik, resolusi
    return {'bebas': 0.0, 'terisi': 0.0, 'tak_diketahui': 0.0}
