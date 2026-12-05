"""
Peta sebenarnya dari berkas dunia .sdf, untuk menilai peta hasil SLAM (tanpa ROS).

Setiap <collision> berbentuk kotak atau silinder digambar ke grid. Pose model, link, dan
collision digabung (cukup x, y, yaw: dunia kita datar). Benda yang puncaknya lebih rendah dari
`tinggi_min` (lantai, penanda tipis di lantai) tidak dihitung karena tidak terlihat LiDAR.
<include> (bola, penanda ArUco) diabaikan.
"""
import math
import xml.etree.ElementTree as ET

import cv2
import numpy as np
from rtl_peta.peta import BEBAS, InfoPeta, TERISI


def _pose(elemen):
    """(x, y, z, yaw) dari <pose> anak langsung elemen, atau nol."""
    p = elemen.find('pose')
    if p is None or not p.text:
        return 0.0, 0.0, 0.0, 0.0
    v = [float(a) for a in p.text.split()]
    return v[0], v[1], v[2], v[5]


def _gabung(a, b):
    """Pose b (relatif terhadap a) -> pose di dunia."""
    ax, ay, az, ayaw = a
    bx, by, bz, byaw = b
    c, s = math.cos(ayaw), math.sin(ayaw)
    return ax + c * bx - s * by, ay + s * bx + c * by, az + bz, ayaw + byaw


def baca_benda(berkas_sdf, tinggi_min=0.08):
    """Daftar benda: ('kotak', x, y, yaw, panjang, lebar) atau ('silinder', x, y, jari_jari)."""
    dunia = ET.parse(berkas_sdf).getroot().find('world')
    benda = []
    for model in dunia.findall('model'):
        pose_model = _pose(model)
        for link in model.findall('link'):
            pose_link = _gabung(pose_model, _pose(link))
            for col in link.findall('collision'):
                x, y, z, yaw = _gabung(pose_link, _pose(col))
                kotak = col.find('geometry/box/size')
                silinder = col.find('geometry/cylinder')
                if kotak is not None:
                    sx, sy, sz = (float(a) for a in kotak.text.split())
                    if z + sz / 2 >= tinggi_min:
                        benda.append(('kotak', x, y, yaw, sx, sy))
                elif silinder is not None:
                    r = float(silinder.find('radius').text)
                    tinggi = float(silinder.find('length').text)
                    if z + tinggi / 2 >= tinggi_min:
                        benda.append(('silinder', x, y, r))
    return benda


def _pojok_kotak(yaw, sx, sy):
    """Empat pojok kotak sx x sy yang diputar yaw, relatif terhadap pusatnya."""
    c, s = math.cos(yaw), math.sin(yaw)
    hx, hy = sx / 2, sy / 2
    pojok = ((-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy))
    return [(c * u - s * v, s * u + c * v) for u, v in pojok]


def rasterisasi(benda, resolusi=0.05, tepi=0.5):
    """Grid OccupancyGrid (0 / 100) yang memuat semua benda, ditambah `tepi` m di sekelilingnya."""
    titik = []
    for b in benda:
        if b[0] == 'kotak':
            _, x, y, yaw, sx, sy = b
            titik += [(x + u, y + v) for u, v in _pojok_kotak(yaw, sx, sy)]
        else:
            _, x, y, r = b
            titik += [(x - r, y - r), (x + r, y + r)]
    xs, ys = zip(*titik)
    info = InfoPeta(resolusi, min(xs) - tepi, min(ys) - tepi)
    lebar = int(math.ceil((max(xs) + tepi - info.origin_x) / resolusi))
    tinggi = int(math.ceil((max(ys) + tepi - info.origin_y) / resolusi))
    grid = np.zeros((tinggi, lebar), np.uint8)

    def ke_piksel(px, py):          # koordinat piksel (kolom, baris), pusat sel di +0,5
        return ((px - info.origin_x) / resolusi - 0.5, (py - info.origin_y) / resolusi - 0.5)

    for b in benda:
        if b[0] == 'kotak':
            _, x, y, yaw, sx, sy = b
            poligon = np.array([ke_piksel(x + u, y + v) for u, v in _pojok_kotak(yaw, sx, sy)],
                               np.float32)
            cv2.fillConvexPoly(grid, np.round(poligon * 16).astype(np.int32), 1, shift=4)
        else:
            _, x, y, r = b
            u, v = ke_piksel(x, y)
            cv2.circle(grid, (round(u * 16), round(v * 16)), round(r / resolusi * 16), 1, -1,
                       shift=4)
    larik = np.where(grid > 0, TERISI, BEBAS).astype(np.int8)
    return larik, info
