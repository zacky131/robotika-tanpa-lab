"""
Deteksi benda berwarna dengan OpenCV (tanpa ROS, mudah diuji).

Alur: gambar BGR -> HSV -> topeng (piksel yang warnanya masuk rentang) -> kontur -> gumpalan
terbesar -> arah dan jarak benda dari kamera (model kamera lubang jarum / pinhole).

Rentang HSV di OpenCV: H 0-179 (setengah derajat), S 0-255, V 0-255. Merah ada di kedua ujung
H (sekitar 170-179 dan 0-10), jadi rentangnya "melingkar".
"""
from collections import namedtuple
import math

import cv2
import numpy as np

Gumpalan = namedtuple('Gumpalan', 'cx cy jari_jari luas')


def topeng_hsv(bgr, bawah, atas):
    """
    Topeng biner (uint8, 0 atau 255): 255 untuk piksel yang warnanya di antara `bawah` dan `atas`.

    `bawah` dan `atas` berupa (H, S, V). Jika H bawah > H atas, rentang H dianggap melingkar
    melewati 0: misalnya (170, ...) s.d. (10, ...) untuk merah.
    """
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    (h1, s1, v1), (h2, s2, v2) = bawah, atas
    if h1 <= h2:
        return cv2.inRange(hsv, (h1, s1, v1), (h2, s2, v2))
    return cv2.bitwise_or(cv2.inRange(hsv, (h1, s1, v1), (179, s2, v2)),
                          cv2.inRange(hsv, (0, s1, v1), (h2, s2, v2)))


def bersihkan(topeng, ukuran=3):
    """Buang bintik kecil (opening), lalu tutup lubang kecil (closing)."""
    inti = np.ones((ukuran, ukuran), np.uint8)
    topeng = cv2.morphologyEx(topeng, cv2.MORPH_OPEN, inti)
    return cv2.morphologyEx(topeng, cv2.MORPH_CLOSE, inti)


def gumpalan_terbesar(topeng, luas_min=20.0):
    """Gumpalan (kontur luar) terluas di topeng; None jika tidak ada yang >= luas_min px2."""
    kontur, _ = cv2.findContours(topeng, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not kontur:
        return None
    terbesar = max(kontur, key=cv2.contourArea)
    luas = cv2.contourArea(terbesar)
    if luas < luas_min:
        return None
    m = cv2.moments(terbesar)
    _, jari_jari = cv2.minEnclosingCircle(terbesar)
    return Gumpalan(m['m10'] / m['m00'], m['m01'] / m['m00'], jari_jari, luas)


def sudut_dari_piksel(u, cx, fx):
    """Arah (rad) benda di kolom piksel u. Positif = di kiri robot (sumbu x gambar ke kanan)."""
    return -math.atan2(u - cx, fx)


def jarak_dari_ukuran(ukuran_piksel, ukuran_m, fx):
    """Jarak (m) benda berukuran `ukuran_m` yang tampak `ukuran_piksel` di gambar (pinhole)."""
    return fx * ukuran_m / ukuran_piksel
