"""Uji denah lorong kampus, termasuk kecocokan dengan berkas dunia rtl_dunia."""
import math
import os
import xml.etree.ElementTree as ET

from ament_index_python.packages import get_package_share_directory
import pytest
from rtl_kurir.gedung import dunia_ke_peta, penanda, peta_ke_dunia, pintu, RUANG, ruang_di


def test_ruang_di():
    assert ruang_di(4.0, 3.0) == 101
    assert ruang_di(10.0, 1.6) == 102
    assert ruang_di(6.0, -3.0) == 104
    assert ruang_di(4.0, 0.0) is None          # lorong
    assert ruang_di(7.0, 3.0) is None          # di antara ruang 101 dan 102 (tidak ada ruang)
    assert ruang_di(4.0, 6.0) is None          # di luar gedung


def test_pintu_dan_penanda():
    assert pintu(101) == (4.0, 1.25)
    assert pintu(105) == (14.0, -1.25)
    x, y = penanda(103)
    assert x == pytest.approx(16.8) and 1.1 < y < 1.25


def test_dunia_ke_peta():
    assert dunia_ke_peta(1.0, 0.0) == pytest.approx((0.0, 0.0))
    assert dunia_ke_peta(4.0, 3.0) == pytest.approx((3.0, 3.0))
    awal = (2.0, 1.0, math.pi / 2)
    assert peta_ke_dunia(*dunia_ke_peta(5.0, -2.0, awal), awal) == pytest.approx((5.0, -2.0))


def test_cocok_dengan_dunia():
    berkas = os.path.join(get_package_share_directory('rtl_dunia'), 'worlds',
                          'lorong_kampus.sdf')
    dunia = ET.parse(berkas).getroot().find('world')
    pose_penanda = {}
    for inc in dunia.findall('include'):
        nama = inc.find('name').text
        if nama.startswith('aruco_'):
            pose = inc.find('pose').text.split()
            pose_penanda[int(nama.split('_')[1])] = [float(v) for v in pose]
    for ruang in RUANG:
        x, y, *_ = pose_penanda[ruang - 100]
        assert (x, y) == pytest.approx(penanda(ruang), abs=0.01)
