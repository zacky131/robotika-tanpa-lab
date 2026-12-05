"""Uji deteksi dan pose penanda ArUco dengan gambar buatan (tanpa kamera, tanpa ROS)."""
import cv2
import numpy as np
import pytest
from robot_saya.penanda import deteksi_penanda, KAMUS, pose_penanda

K = np.array([[500.0, 0, 320], [0, 500.0, 240], [0, 0, 1]])
D = np.zeros(5)


def gambar_penanda(id_, sisi_px):
    if hasattr(cv2.aruco, 'generateImageMarker'):      # OpenCV >= 4.7
        return cv2.aruco.generateImageMarker(KAMUS, id_, sisi_px)
    return cv2.aruco.drawMarker(KAMUS, id_, sisi_px)


def adegan(*penanda):
    """Gambar abu-abu 640x480 putih berisi penanda (id, pusat_u, pusat_v, sisi_px)."""
    img = np.full((480, 640), 255, np.uint8)
    for id_, u, v, s in penanda:
        img[v - s // 2:v + s // 2, u - s // 2:u + s // 2] = gambar_penanda(id_, s)
    return img


def test_tidak_ada_penanda():
    assert deteksi_penanda(np.full((480, 640), 255, np.uint8)) == {}


def test_deteksi_id_dan_pojok():
    hasil = deteksi_penanda(adegan((7, 320, 240, 100)))
    assert list(hasil) == [7]
    pojok = hasil[7]
    assert pojok.shape == (4, 2)
    # Urutan pojok: kiri-atas, kanan-atas, kanan-bawah, kiri-bawah
    assert pojok[0] == pytest.approx([270, 190], abs=1.5)
    assert pojok[2] == pytest.approx([370, 290], abs=1.5)


def test_dua_penanda():
    hasil = deteksi_penanda(adegan((3, 160, 240, 80), (5, 480, 240, 80)))
    assert sorted(hasil) == [3, 5]
    assert hasil[3][:, 0].mean() < hasil[5][:, 0].mean()


def test_jarak_dari_pose():
    # Sisi 0,20 m tampak 100 px dengan fx = 500 px -> z = 500 * 0.2 / 100 = 1 m
    jarak, sudut, _ = pose_penanda(deteksi_penanda(adegan((1, 320, 240, 100)))[1], 0.20, K, D)
    assert jarak == pytest.approx(1.0, rel=0.03)
    assert sudut == pytest.approx(0.0, abs=0.01)


def test_sudut_kiri_positif():
    # Pusat penanda 100 px di kiri pusat gambar -> x = -0,2 m pada z = 1 m -> sudut = atan(0,2)
    jarak, sudut, _ = pose_penanda(deteksi_penanda(adegan((1, 220, 240, 100)))[1], 0.20, K, D)
    assert jarak == pytest.approx(1.0, rel=0.03)
    assert sudut == pytest.approx(np.arctan(0.2), abs=0.01)


def test_penanda_jauh_lebih_kecil():
    jarak, _, _ = pose_penanda(deteksi_penanda(adegan((2, 320, 240, 50)))[2], 0.20, K, D)
    assert jarak == pytest.approx(2.0, rel=0.03)
