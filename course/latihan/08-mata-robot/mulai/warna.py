"""
Deteksi benda berwarna dengan OpenCV (tanpa ROS, mudah diuji).

Alur: gambar BGR -> HSV -> topeng (piksel yang warnanya masuk rentang) -> kontur -> gumpalan
terbesar -> arah dan jarak benda dari kamera (model kamera lubang jarum / pinhole).

Rentang HSV di OpenCV: H 0-179 (setengah derajat), S 0-255, V 0-255. Merah ada di kedua ujung
H (sekitar 170-179 dan 0-10), jadi rentangnya "melingkar".
Uji: colcon test --packages-select robot_saya --pytest-args -k warna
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
    # TODO 1: jika h1 <= h2, cukup satu cv2.inRange(hsv, (h1, s1, v1), (h2, s2, v2)).
    #         Jika h1 > h2 (melingkar), gabungkan dua rentang dengan cv2.bitwise_or:
    #         H dari h1 s.d. 179, dan H dari 0 s.d. h2 (S dan V sama).
    del h1, s1, v1, h2, s2, v2   # hapus baris ini setelah TODO 1 selesai
    return np.zeros(hsv.shape[:2], np.uint8)


def bersihkan(topeng, ukuran=3):
    """Buang bintik kecil (opening), lalu tutup lubang kecil (closing)."""
    inti = np.ones((ukuran, ukuran), np.uint8)
    topeng = cv2.morphologyEx(topeng, cv2.MORPH_OPEN, inti)
    return cv2.morphologyEx(topeng, cv2.MORPH_CLOSE, inti)


def gumpalan_terbesar(topeng, luas_min=20.0):
    """Gumpalan (kontur luar) terluas di topeng; None jika tidak ada yang >= luas_min px2."""
    kontur, _ = cv2.findContours(topeng, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    # TODO 2: pilih kontur dengan luas terbesar (cv2.contourArea). Kembalikan None jika tidak
    #         ada kontur atau luasnya < luas_min. Selain itu kembalikan
    #         Gumpalan(cx, cy, jari_jari, luas) dengan:
    #           - pusat (cx, cy) dari momen: m = cv2.moments(kontur); cx = m['m10'] / m['m00'],
    #             cy = m['m01'] / m['m00']
    #           - jari_jari dari cv2.minEnclosingCircle(kontur) -> ((x, y), jari_jari)
    del kontur, luas_min         # hapus baris ini setelah TODO 2 selesai
    return None


def sudut_dari_piksel(u, cx, fx):
    """Arah (rad) benda di kolom piksel u. Positif = di kiri robot (sumbu x gambar ke kanan)."""
    # TODO 3a: benda di kolom u terletak (u - cx) piksel di kanan pusat gambar. Dengan jarak
    #          fokus fx piksel, sudutnya atan2(u - cx, fx) ke KANAN. Ingat tanda: kiri = positif.
    del u, cx, fx
    return math.nan


def jarak_dari_ukuran(ukuran_piksel, ukuran_m, fx):
    """Jarak (m) benda berukuran `ukuran_m` yang tampak `ukuran_piksel` di gambar (pinhole)."""
    # TODO 3b: model pinhole: ukuran_piksel / fx = ukuran_m / jarak. Selesaikan untuk jarak.
    del ukuran_piksel, ukuran_m, fx
    return math.nan
