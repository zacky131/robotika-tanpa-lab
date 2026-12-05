"""
Menilai peta hasil SLAM terhadap peta sebenarnya (tanpa ROS, mudah diuji).

Frame `map` slam_toolbox berpusat di pose AWAL robot, jadi titik peta diubah ke dunia dengan
pose awal (x, y, yaw) robot saat dimunculkan. Tiga angka:
- cakupan: persen lantai yang bisa dicapai robot (sel bebas sebenarnya yang terhubung dengan
  titik awal) yang di peta sudah tercatat BEBAS;
- dinding tepat: persen sel TERISI di peta yang berjarak <= `ambang` dari benda sebenarnya;
- galat dinding: rata-rata jarak sel TERISI peta ke benda sebenarnya (cm, dibatasi 1 m per sel).
"""
import math

import cv2
import numpy as np
from rtl_peta.peta import BEBAS, dunia_ke_sel, sel_ke_dunia, TERISI


def _peta_ke_dunia(xm, ym, pose_awal):
    x0, y0, yaw = pose_awal
    c, s = math.cos(yaw), math.sin(yaw)
    return x0 + c * xm - s * ym, y0 + s * xm + c * ym


def _dunia_ke_peta(xw, yw, pose_awal):
    x0, y0, yaw = pose_awal
    c, s = math.cos(yaw), math.sin(yaw)
    dx, dy = xw - x0, yw - y0
    return c * dx + s * dy, -s * dx + c * dy


def _ambil(larik, baris, kolom, isi):
    """larik[baris, kolom] dengan nilai `isi` untuk indeks di luar larik."""
    hasil = np.full(baris.shape, isi, dtype=larik.dtype)
    ok = (baris >= 0) & (baris < larik.shape[0]) & (kolom >= 0) & (kolom < larik.shape[1])
    hasil[ok] = larik[baris[ok], kolom[ok]]
    return hasil


def lantai_terjangkau(benar, info_benar, x, y):
    """Topeng bool sel bebas sebenarnya yang terhubung dengan titik (x, y) di dunia."""
    b, k = dunia_ke_sel(x, y, info_benar)
    bebas = (benar == BEBAS).astype(np.uint8)
    topeng = np.zeros((bebas.shape[0] + 2, bebas.shape[1] + 2), np.uint8)
    cv2.floodFill(bebas, topeng, (int(k), int(b)), 2)
    return bebas == 2


def nilai_peta(peta, info, benar, info_benar, pose_awal, ambang=0.10):
    """Kembalikan {'cakupan': %, 'dinding_tepat': %, 'galat_dinding_cm': cm}."""
    jarak_benda = cv2.distanceTransform((benar != TERISI).astype(np.uint8), cv2.DIST_L2, 5)
    jarak_benda = jarak_benda.astype(float) * info_benar.resolusi

    # Sel terisi di peta -> dunia -> jarak ke benda sebenarnya terdekat
    b, k = np.nonzero(peta >= 50)
    xw, yw = _peta_ke_dunia(*sel_ke_dunia(b, k, info), pose_awal)
    jarak = np.minimum(_ambil(jarak_benda, *dunia_ke_sel(xw, yw, info_benar), 1.0), 1.0)
    tepat = 100.0 * float(np.mean(jarak <= ambang)) if jarak.size else 0.0
    galat = 100.0 * float(np.mean(jarak)) if jarak.size else 0.0

    # Lantai terjangkau -> koordinat peta -> sudah tercatat bebas?
    lantai = lantai_terjangkau(benar, info_benar, pose_awal[0], pose_awal[1])
    b, k = np.nonzero(lantai)
    xm, ym = _dunia_ke_peta(*sel_ke_dunia(b, k, info_benar), pose_awal)
    tercatat = _ambil(peta, *dunia_ke_sel(xm, ym, info), -1) == BEBAS
    cakupan = 100.0 * float(np.mean(tercatat)) if tercatat.size else 0.0
    return {'cakupan': cakupan, 'dinding_tepat': tepat, 'galat_dinding_cm': galat}
