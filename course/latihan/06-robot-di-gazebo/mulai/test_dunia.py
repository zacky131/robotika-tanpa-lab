"""Uji dunia Gazebo ruang_saya.sdf (Modul 6)."""
import math
import os
import xml.etree.ElementTree as ET

import pytest

BERKAS = os.path.join(os.path.dirname(__file__), '..', 'worlds', 'ruang_saya.sdf')
RUANG_ROBOT = 0.4   # m; lingkaran bebas di sekitar titik muncul robot (0, 0)


@pytest.fixture(scope='module')
def dunia():
    return ET.parse(BERKAS).getroot().find('world')


def pose(elemen):
    p = elemen.find('pose')
    return [float(v) for v in p.text.split()] if p is not None else [0.0] * 6


def benda_statis(dunia):
    """(nama, x, y, yaw, bentuk) untuk setiap link di model statis, kecuali lantai."""
    for model in dunia.findall('model'):
        if model.findtext('static', '').strip() != 'true' or model.get('name') == 'lantai':
            continue
        mx, my, _, _, _, myaw = pose(model)
        for link in model.findall('link'):
            x, y, _, _, _, yaw = pose(link)
            # pose link relatif terhadap model
            gx = mx + x * math.cos(myaw) - y * math.sin(myaw)
            gy = my + x * math.sin(myaw) + y * math.cos(myaw)
            yield link.get('name'), gx, gy, yaw + myaw, link.find('collision/geometry')


def test_nama_dunia(dunia):
    assert dunia.get('name') == 'ruang_saya'


@pytest.mark.parametrize('sistem', ['Physics', 'UserCommands', 'SceneBroadcaster',
                                    'Sensors', 'Imu'])
def test_sistem_wajib(dunia, sistem):
    nama = [p.get('name') for p in dunia.findall('plugin')]
    assert f'gz::sim::systems::{sistem}' in nama, f'plugin dunia {sistem} belum ada'


def test_langkah_fisika_wajar(dunia):
    langkah = float(dunia.find('physics/max_step_size').text)
    assert 0.001 <= langkah <= 0.01


def test_tanpa_bayangan(dunia):
    for cahaya in dunia.findall('light'):
        assert cahaya.findtext('cast_shadows', 'true').strip() == 'false', \
            'matikan bayangan agar ringan di laptop'


def test_cukup_banyak_dinding_dan_rintangan(dunia):
    assert len(list(benda_statis(dunia))) >= 6, 'minimal 4 dinding + 2 rintangan'


def test_titik_muncul_robot_kosong(dunia):
    for nama, x, y, yaw, geo in benda_statis(dunia):
        # titik (0, 0) dilihat dari pusat benda
        dx, dy = -x, -y
        lx = dx * math.cos(-yaw) - dy * math.sin(-yaw)
        ly = dx * math.sin(-yaw) + dy * math.cos(-yaw)
        if geo.find('box') is not None:
            sx, sy, _ = (float(v) for v in geo.find('box/size').text.split())
            jarak = math.hypot(max(abs(lx) - sx / 2, 0), max(abs(ly) - sy / 2, 0))
        elif geo.find('cylinder') is not None:
            jarak = math.hypot(lx, ly) - float(geo.find('cylinder/radius').text)
        else:
            continue
        assert jarak >= RUANG_ROBOT, f'{nama} terlalu dekat dengan titik muncul robot (0, 0)'
