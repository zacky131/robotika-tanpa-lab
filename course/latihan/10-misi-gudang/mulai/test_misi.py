"""Uji fungsi bantu misi navigasi (tanpa ROS)."""
import math

import pytest
from robot_saya.misi import panjang_rute, pose_dari_daftar, quaternion_dari_yaw


def test_pose_dari_daftar():
    hasil = pose_dari_daftar([1, 2, 0.5, -1.0, 3.0, 3.1416])
    assert hasil == [(1.0, 2.0, 0.5), (-1.0, 3.0, 3.1416)]
    assert pose_dari_daftar([]) == []


def test_pose_dari_daftar_panjang_salah():
    with pytest.raises(ValueError):
        pose_dari_daftar([1.0, 2.0, 0.0, 4.0])


def test_quaternion_dari_yaw():
    assert quaternion_dari_yaw(0.0) == pytest.approx((0.0, 0.0, 0.0, 1.0))
    assert quaternion_dari_yaw(math.pi) == pytest.approx((0.0, 0.0, 1.0, 0.0))
    x, y, z, w = quaternion_dari_yaw(math.pi / 2)
    assert (z, w) == pytest.approx((math.sqrt(0.5), math.sqrt(0.5)))
    assert z * z + w * w == pytest.approx(1.0)       # quaternion satuan


def test_quaternion_yaw_negatif():
    _, _, z, w = quaternion_dari_yaw(-math.pi / 2)
    assert z < 0 and w > 0


def test_panjang_rute():
    titik = [(3.0, 4.0, 0.0), (3.0, 0.0, 1.0)]
    assert panjang_rute((0.0, 0.0), titik) == pytest.approx(5.0 + 4.0)
    assert panjang_rute((1.0, 1.0), []) == 0.0
