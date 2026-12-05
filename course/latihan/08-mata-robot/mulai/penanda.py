"""
Penanda ArUco: deteksi dan estimasi pose (tanpa ROS, mudah diuji).

Ubuntu 24.04 memakai OpenCV 4.6, jadi deteksi memakai API lama `cv2.aruco.detectMarkers`.
Pose dihitung dengan `cv2.solvePnP` (bukan `estimatePoseSingleMarkers` yang sudah dihapus di
OpenCV versi baru), sehingga kode ini juga jalan di OpenCV >= 4.7.
Uji: colcon test --packages-select robot_saya --pytest-args -k penanda
"""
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
    # TODO 1: `ids` bernilai None jika tidak ada penanda -> kembalikan {}. Jika ada, ids
    #         berbentuk (N, 1) dan pojok berupa daftar N larik berbentuk (1, 4, 2).
    #         Kembalikan {int(id): pojok berbentuk (4, 2)} (pakai .ravel() dan .reshape(4, 2)).
    del pojok, ids               # hapus baris ini setelah TODO 1 selesai
    return {}


def pose_penanda(pojok, sisi, K, D):
    """
    Posisi penanda di frame optik kamera (x kanan, y bawah, z depan).

    `pojok` (4, 2) dari deteksi_penanda, `sisi` = panjang sisi hitam penanda (m), K = matriks
    kamera 3x3, D = koefisien distorsi. Mengembalikan (jarak, sudut, tvec): jarak = z (m) ke
    depan kamera, sudut (rad) arah penanda dengan positif = di kiri.
    """
    h = sisi / 2
    # TODO 2a: koordinat 3D keempat pojok di frame PENANDA (pusat penanda = (0, 0, 0), x ke
    #          kanan, y ke ATAS, z keluar dari penanda), dengan URUTAN yang sama seperti
    #          `pojok`: kiri-atas, kanan-atas, kanan-bawah, kiri-bawah.
    #          Contoh: pojok kiri-atas = (-h, h, 0).
    titik_3d = np.zeros((4, 3))
    # TODO 2b: ok, rvec, tvec = cv2.solvePnP(titik_3d, pojok.astype(np.float64), K, D,
    #                                         flags=cv2.SOLVEPNP_IPPE_SQUARE)
    #          Jika tidak ok -> None. Selain itu x, y, z = tvec.ravel(), lalu kembalikan
    #          (z, sudut, tvec.ravel()) dengan sudut = math.atan2(-x, z) (kiri = positif;
    #          tambahkan `import math` di atas).
    del h, titik_3d, pojok, K, D
    return None
