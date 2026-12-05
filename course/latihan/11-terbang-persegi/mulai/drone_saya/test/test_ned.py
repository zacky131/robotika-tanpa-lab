"""Uji konversi frame ENU (ROS) <-> NED (PX4)."""
import math

from drone_saya.ned import enu_ke_ned, ned_ke_enu, normalisasi_sudut, yaw_enu_ke_ned, \
    yaw_ned_ke_enu
import pytest


def test_titik():
    # 4 m ke timur dan 2,5 m di atas -> NED: utara 0, timur 4, bawah -2,5
    assert enu_ke_ned(4.0, 0.0, 2.5) == (0.0, 4.0, -2.5)
    assert enu_ke_ned(0.0, 3.0, 0.0) == (3.0, 0.0, -0.0)


def test_bolak_balik():
    for p in [(1.0, -2.0, 3.0), (0.0, 0.0, 0.0), (-5.5, 4.25, -1.0)]:
        assert ned_ke_enu(*enu_ke_ned(*p)) == pytest.approx(p)


def test_yaw():
    assert yaw_enu_ke_ned(0.0) == pytest.approx(math.pi / 2)        # timur
    assert yaw_enu_ke_ned(math.pi / 2) == pytest.approx(0.0)        # utara
    assert yaw_enu_ke_ned(math.pi) == pytest.approx(-math.pi / 2)   # barat
    assert yaw_ned_ke_enu(yaw_enu_ke_ned(0.3)) == pytest.approx(0.3)


def test_normalisasi_sudut():
    assert normalisasi_sudut(3 * math.pi / 2) == pytest.approx(-math.pi / 2)
    assert normalisasi_sudut(-math.pi) == pytest.approx(math.pi)
