"""
Frame koordinat ROS (ENU) dan PX4 (NED), tanpa ROS (mudah diuji).

ROS (REP 103): x = timur, y = utara, z = atas;  yaw 0 = timur, positif berlawanan jarum jam
PX4 (NED):     x = utara, y = timur, z = BAWAH; yaw 0 = utara, positif searah jarum jam

Di Gazebo dunia memakai ENU, jadi titik (x, y) di dunia Gazebo = (y, x) di frame lokal PX4
(dengan asal di titik lepas landas).
"""
import math


def normalisasi_sudut(a):
    """Ubah sudut ke rentang (-pi, pi]."""
    a = math.fmod(a + math.pi, 2 * math.pi)
    if a <= 0:
        a += 2 * math.pi
    return a - math.pi


def enu_ke_ned(x, y, z):
    """Titik ENU -> NED: tukar x dan y, balik tanda z."""
    return y, x, -z


def ned_ke_enu(x, y, z):
    """Titik NED -> ENU (kebalikan enu_ke_ned; rumusnya sama)."""
    return y, x, -z


def yaw_enu_ke_ned(yaw):
    """Yaw ENU (0 = timur, berlawanan jarum jam) -> yaw NED (0 = utara, searah jarum jam)."""
    return normalisasi_sudut(math.pi / 2 - yaw)


def yaw_ned_ke_enu(yaw):
    return normalisasi_sudut(math.pi / 2 - yaw)
