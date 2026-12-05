"""
Penanda ArUco: deteksi dan estimasi pose (tanpa ROS, mudah diuji).

Ubuntu 24.04 memakai OpenCV 4.6, jadi deteksi memakai API lama `cv2.aruco.detectMarkers`.
Pose dihitung dengan `cv2.solvePnP` (bukan `estimatePoseSingleMarkers` yang sudah dihapus di
OpenCV versi baru), sehingga kode ini juga jalan di OpenCV >= 4.7.
"""
import math

import cv2
import numpy as np

KAMUS = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)


def parameter_detektor():
    if hasattr(cv2.aruco, 'DetectorParameters_create'):     # OpenCV <= 4.6
        return cv2.aruco.DetectorParameters_create()
    return cv2.aruco.DetectorParameters()


def deteksi_penanda(abu, kamus=KAMUS, parameter=None):
    """
    Cari penanda di gambar abu-abu.

    Mengembalikan {id: sudut_sudut} dengan sudut_sudut berbentuk (4, 2): koordinat piksel pojok
    kiri-atas, kanan-atas, kanan-bawah, kiri-bawah penanda (searah jarum jam).
    """
    pojok, ids, _ = cv2.aruco.detectMarkers(abu, kamus, parameters=parameter
                                            or parameter_detektor())
    if ids is None:
        return {}
    return {int(i): p.reshape(4, 2) for i, p in zip(ids.ravel(), pojok)}


def pose_penanda(pojok, sisi, K, D):
    """
    Posisi penanda di frame optik kamera (x kanan, y bawah, z depan).

    `pojok` (4, 2) dari deteksi_penanda, `sisi` = panjang sisi hitam penanda (m), K = matriks
    kamera 3x3, D = koefisien distorsi. Mengembalikan (jarak, sudut, tvec): jarak = z (m) ke
    depan kamera, sudut (rad) arah penanda dengan positif = di kiri.
    """
    h = sisi / 2
    titik_3d = np.array([[-h, h, 0], [h, h, 0], [h, -h, 0], [-h, -h, 0]], dtype=np.float64)
    ok, _, tvec = cv2.solvePnP(titik_3d, pojok.astype(np.float64), K, D,
                               flags=cv2.SOLVEPNP_IPPE_SQUARE)
    if not ok:
        return None
    x, _, z = tvec.ravel()
    return z, math.atan2(-x, z), tvec.ravel()
