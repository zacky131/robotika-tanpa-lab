"""
Fungsi bantu peta occupancy grid (tanpa ROS, mudah diuji).

Konvensi nav_msgs/OccupancyGrid: larik 2D [baris, kolom], baris 0 = sisi y terkecil (bawah),
kolom 0 = sisi x terkecil (kiri). Nilai sel: -1 = belum diketahui, 0 = bebas, 100 = terisi
(slam_toolbox hanya memakai -1, 0, 100).
Sel (baris, kolom) berpusat di dunia pada:
    x = origin_x + (kolom + 0,5) * resolusi,   y = origin_y + (baris + 0,5) * resolusi
(origin peta selalu tanpa rotasi di kursus ini).
"""
from collections import namedtuple
import os

import cv2
import numpy as np
import yaml

TAK_DIKETAHUI = -1
BEBAS = 0
TERISI = 100

InfoPeta = namedtuple('InfoPeta', 'resolusi origin_x origin_y')


def grid_ke_larik(msg):
    """nav_msgs/OccupancyGrid -> (larik int8 [tinggi, lebar], InfoPeta)."""
    larik = np.array(msg.data, dtype=np.int8).reshape(msg.info.height, msg.info.width)
    o = msg.info.origin.position
    return larik, InfoPeta(msg.info.resolution, o.x, o.y)


def sel_ke_dunia(baris, kolom, info):
    """Pusat sel (baris, kolom) dalam koordinat peta (m). Bisa menerima larik NumPy."""
    return (info.origin_x + (np.asarray(kolom) + 0.5) * info.resolusi,
            info.origin_y + (np.asarray(baris) + 0.5) * info.resolusi)


def dunia_ke_sel(x, y, info):
    """Sel (baris, kolom) yang memuat titik (x, y). Bisa di luar peta; periksa sendiri."""
    return (np.floor((np.asarray(y) - info.origin_y) / info.resolusi).astype(int),
            np.floor((np.asarray(x) - info.origin_x) / info.resolusi).astype(int))


def hitung_luas(larik, resolusi):
    """Luas (m2) sel bebas, terisi, dan belum diketahui."""
    per_sel = resolusi ** 2
    return {'bebas': float(np.count_nonzero(larik == BEBAS)) * per_sel,
            'terisi': float(np.count_nonzero(larik >= 50)) * per_sel,
            'tak_diketahui': float(np.count_nonzero(larik < 0)) * per_sel}


def baca_peta(berkas_yaml):
    """
    Baca peta tersimpan (map_saver: .yaml + .pgm) -> (larik OccupancyGrid, InfoPeta).

    Gambar PGM: putih = bebas, hitam = terisi, abu-abu = tak diketahui; baris 0 gambar = sisi y
    terbesar (atas), jadi gambar dibalik agar baris 0 = bawah seperti OccupancyGrid.
    """
    with open(berkas_yaml) as f:
        meta = yaml.safe_load(f)
    gambar = os.path.join(os.path.dirname(os.path.abspath(berkas_yaml)), meta['image'])
    piksel = cv2.imread(gambar, cv2.IMREAD_GRAYSCALE)
    if piksel is None:
        raise FileNotFoundError(gambar)
    terisi = (255 - piksel.astype(float)) / 255.0
    if meta.get('negate', 0):
        terisi = 1.0 - terisi
    larik = np.full(piksel.shape, TAK_DIKETAHUI, dtype=np.int8)
    larik[terisi > meta['occupied_thresh']] = TERISI
    larik[terisi < meta['free_thresh']] = BEBAS
    return np.flipud(larik), InfoPeta(meta['resolution'], *meta['origin'][:2])
