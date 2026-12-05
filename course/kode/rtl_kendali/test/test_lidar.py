"""Uji fungsi LaserScan tanpa ROS (pesan tiruan)."""
import math
from types import SimpleNamespace

import pytest
from rtl_kendali.lidar import jarak_sektor, normalisasi_sudut, titik_terdekat


def scan_tiruan(ranges, angle_min=-math.pi, angle_max=math.pi):
    n = len(ranges)
    return SimpleNamespace(angle_min=angle_min, angle_max=angle_max,
                           angle_increment=(angle_max - angle_min) / (n - 1),
                           range_min=0.12, range_max=8.0, ranges=ranges)


def scan_360(dinding):
    """360 bacaan dari -180 deg; `dinding` = {derajat: jarak}, selebihnya inf."""
    r = [math.inf] * 360
    for d, jarak in dinding.items():
        r[d + 180] = jarak
    return scan_tiruan(r)


def test_normalisasi():
    assert normalisasi_sudut(3 * math.pi / 2) == pytest.approx(-math.pi / 2)
    assert normalisasi_sudut(-3 * math.pi / 2) == pytest.approx(math.pi / 2)
    assert normalisasi_sudut(math.pi) == pytest.approx(math.pi)
    assert normalisasi_sudut(0.3) == pytest.approx(0.3)


def test_sektor_depan_kiri_kanan():
    scan = scan_360({0: 1.0, 90: 2.0, -90: 0.5, 30: 3.0})
    rad = math.radians
    assert jarak_sektor(scan, 0.0, rad(40)) == pytest.approx(1.0)
    assert jarak_sektor(scan, rad(90), rad(40)) == pytest.approx(2.0)
    assert jarak_sektor(scan, rad(-90), rad(40)) == pytest.approx(0.5)
    assert jarak_sektor(scan, 0.0, rad(70)) == pytest.approx(1.0)    # 30 deg ikut, tapi 3.0


def test_sektor_belakang_melewati_pi():
    # Sektor belakang memuat bacaan pertama (-180 deg) DAN terakhir (+179 deg)
    scan = scan_360({-180: 1.5, 179: 1.2})
    assert jarak_sektor(scan, math.pi, math.radians(20)) == pytest.approx(1.2)


def test_bacaan_tidak_sah_diabaikan():
    scan = scan_360({0: float('nan'), 1: 0.05, 2: 9.5, -1: 2.5})
    assert jarak_sektor(scan, 0.0, math.radians(10)) == pytest.approx(2.5)


def test_sektor_kosong_inf():
    assert jarak_sektor(scan_360({}), 0.0, math.radians(60)) == math.inf


def test_titik_terdekat():
    jarak, sudut = titik_terdekat(scan_360({45: 0.8, -120: 1.1}))
    assert jarak == pytest.approx(0.8)
    assert math.degrees(sudut) == pytest.approx(45, abs=1.5)
