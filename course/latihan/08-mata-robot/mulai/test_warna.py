"""Uji fungsi deteksi warna dengan gambar buatan (tanpa kamera, tanpa ROS)."""
import math

import cv2
import numpy as np
import pytest
from robot_saya.warna import gumpalan_terbesar, jarak_dari_ukuran, sudut_dari_piksel, topeng_hsv

MERAH = ((170, 120, 40), (10, 255, 255))     # rentang melingkar melewati H = 0


def gambar(*lingkaran, latar=(200, 200, 200)):
    """Gambar 320x240 berlatar abu-abu dengan lingkaran (x, y, r, warna_bgr)."""
    img = np.full((240, 320, 3), latar, np.uint8)
    for x, y, r, warna in lingkaran:
        cv2.circle(img, (x, y), r, warna, -1)
    return img


def test_topeng_memilih_warna_dalam_rentang():
    img = gambar((80, 120, 30, (255, 0, 0)))           # biru (BGR) -> H = 120
    biru = topeng_hsv(img, (110, 120, 40), (130, 255, 255))
    assert biru.dtype == np.uint8 and biru.shape == (240, 320)
    assert biru[120, 80] == 255 and biru[10, 10] == 0
    assert topeng_hsv(img, *MERAH)[120, 80] == 0


def test_merah_melingkar_menangkap_kedua_ujung_h():
    img = gambar((80, 120, 30, (0, 0, 230)),            # merah murni: H = 0
                 (240, 120, 30, (60, 0, 230)))          # merah keunguan: H ~ 172
    topeng = topeng_hsv(img, *MERAH)
    assert topeng[120, 80] == 255
    assert topeng[120, 240] == 255


def test_rentang_biasa_tidak_melingkar():
    img = gambar((240, 120, 30, (60, 0, 230)))          # H ~ 172
    assert topeng_hsv(img, (0, 120, 40), (10, 255, 255))[120, 240] == 0


def test_saturasi_rendah_bukan_warna():
    img = gambar((80, 120, 30, (180, 180, 200)))        # abu-abu kemerahan pucat
    assert topeng_hsv(img, *MERAH)[120, 80] == 0


def test_gumpalan_terbesar_pusat_dan_jari_jari():
    topeng = np.zeros((240, 320), np.uint8)
    cv2.circle(topeng, (60, 60), 10, 255, -1)
    cv2.circle(topeng, (200, 150), 30, 255, -1)
    g = gumpalan_terbesar(topeng)
    assert g.cx == pytest.approx(200, abs=1) and g.cy == pytest.approx(150, abs=1)
    assert g.jari_jari == pytest.approx(30, abs=1.5)
    assert g.luas == pytest.approx(math.pi * 30 ** 2, rel=0.05)


def test_gumpalan_kosong_atau_terlalu_kecil():
    topeng = np.zeros((240, 320), np.uint8)
    assert gumpalan_terbesar(topeng) is None
    cv2.circle(topeng, (60, 60), 2, 255, -1)            # luas ~ 12 px2
    assert gumpalan_terbesar(topeng, luas_min=20) is None


def test_sudut_dari_piksel():
    assert sudut_dari_piksel(160, 160, 277.0) == pytest.approx(0.0)
    assert sudut_dari_piksel(100, 160, 277.0) > 0       # benda di kiri gambar = di kiri robot
    assert sudut_dari_piksel(160 + 277, 160, 277.0) == pytest.approx(-math.pi / 4)


def test_jarak_dari_ukuran():
    # Bola Ø 0,2 m yang tampak 55,4 px dengan fx = 277 px berada 1 m di depan kamera
    assert jarak_dari_ukuran(55.4, 0.2, 277.0) == pytest.approx(1.0)
    assert jarak_dari_ukuran(27.7, 0.2, 277.0) == pytest.approx(2.0)
