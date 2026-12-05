"""
Uji rancangan URDF robot_saya (Modul 5).

Uji ini tidak memeriksa ukuran tertentu — rancanganmu bebas — tetapi memeriksa aturan yang
harus dipenuhi SEMUA robot di kursus ini agar bisa dipakai di Gazebo, SLAM, dan Nav2.
"""
import math
import os
import xml.etree.ElementTree as ET

import numpy as np
import pytest
import xacro

BERKAS = os.path.join(os.path.dirname(__file__), '..', 'urdf', 'robot_saya.urdf.xacro')
TOLERANSI = 0.001   # 1 mm

LINK_WAJIB = ['base_footprint', 'base_link', 'roda_kiri', 'roda_kanan',
              'lidar_link', 'camera_link', 'camera_optical_link', 'imu_link']


def matriks(xyz, rpy):
    """Transformasi homogen 4x4 dari <origin xyz rpy> (urutan URDF: Rz·Ry·Rx)."""
    r, p, y = rpy
    rx = np.array([[1, 0, 0], [0, math.cos(r), -math.sin(r)], [0, math.sin(r), math.cos(r)]])
    ry = np.array([[math.cos(p), 0, math.sin(p)], [0, 1, 0], [-math.sin(p), 0, math.cos(p)]])
    rz = np.array([[math.cos(y), -math.sin(y), 0], [math.sin(y), math.cos(y), 0], [0, 0, 1]])
    t = np.eye(4)
    t[:3, :3] = rz @ ry @ rx
    t[:3, 3] = xyz
    return t


def baca_origin(elemen):
    o = elemen.find('origin') if elemen is not None else None
    if o is None:
        return matriks((0, 0, 0), (0, 0, 0))
    xyz = [float(v) for v in o.get('xyz', '0 0 0').split()]
    rpy = [float(v) for v in o.get('rpy', '0 0 0').split()]
    return matriks(xyz, rpy)


@pytest.fixture(scope='module')
def robot():
    return ET.fromstring(xacro.process_file(BERKAS).toxml())


@pytest.fixture(scope='module')
def links(robot):
    return {link.get('name'): link for link in robot.findall('link')}


@pytest.fixture(scope='module')
def joints(robot):
    return {j.find('child').get('link'): j for j in robot.findall('joint')}


@pytest.fixture(scope='module')
def pose(links, joints):
    """Pose setiap link dilihat dari base_footprint (semua sendi di posisi nol)."""
    hasil = {}

    def hitung(nama):
        if nama not in hasil:
            if nama not in joints:
                hasil[nama] = np.eye(4)
            else:
                j = joints[nama]
                hasil[nama] = hitung(j.find('parent').get('link')) @ baca_origin(j)
        return hasil[nama]

    for nama in links:
        hitung(nama)
    return hasil


def test_link_wajib_ada(links):
    kurang = [n for n in LINK_WAJIB if n not in links]
    assert not kurang, f'Link belum ada: {kurang}'


def test_akar_pohon_adalah_base_footprint(links, joints):
    akar = [n for n in links if n not in joints]
    assert akar == ['base_footprint'], f'Akar pohon harus base_footprint saja, bukan {akar}'


def test_link_fisik_punya_collision_dan_inertial(links):
    for nama, link in links.items():
        if link.find('visual') is None:
            continue   # frame "kosong" seperti base_footprint dan camera_optical_link
        assert link.find('collision') is not None, f'{nama} tidak punya <collision>'
        inersia = link.find('inertial')
        assert inersia is not None, f'{nama} tidak punya <inertial>'
        assert float(inersia.find('mass').get('value')) > 0, f'massa {nama} harus > 0'


@pytest.mark.parametrize('sisi', ['kiri', 'kanan'])
def test_sendi_roda(joints, sisi):
    j = joints[f'roda_{sisi}']
    assert j.get('name') == f'roda_{sisi}_joint'
    assert j.get('type') == 'continuous', 'roda harus bisa berputar terus (continuous)'
    assert j.find('parent').get('link') == 'base_link'
    sumbu = [float(v) for v in j.find('axis').get('xyz').split()]
    assert sumbu == pytest.approx([0, 1, 0]), 'sumbu putar roda harus +y (maju = putaran positif)'


def test_roda_kiri_di_kiri_dan_simetris(pose):
    y_kiri, y_kanan = pose['roda_kiri'][1, 3], pose['roda_kanan'][1, 3]
    assert y_kiri > 0 > y_kanan, 'roda_kiri harus di +y (sebelah kiri robot), roda_kanan di -y'
    assert y_kiri == pytest.approx(-y_kanan, abs=TOLERANSI), 'roda harus simetris'
    assert pose['roda_kiri'][0, 3] == pytest.approx(pose['roda_kanan'][0, 3], abs=TOLERANSI)


@pytest.mark.parametrize('sisi', ['kiri', 'kanan'])
def test_roda_menyentuh_lantai(links, pose, sisi):
    silinder = links[f'roda_{sisi}'].find('collision/geometry/cylinder')
    assert silinder is not None, 'collision roda harus berbentuk cylinder'
    r = float(silinder.get('radius'))
    z_poros = pose[f'roda_{sisi}'][2, 3]
    assert z_poros == pytest.approx(r, abs=TOLERANSI), \
        f'poros roda di z={z_poros:.3f} m, seharusnya = jari-jari ({r:.3f} m)'


def test_base_link_setinggi_poros_roda(pose):
    assert pose['base_link'][2, 3] == pytest.approx(pose['roda_kiri'][2, 3], abs=TOLERANSI)


def test_ada_roda_bebas_yang_menyentuh_lantai(links, pose):
    menyentuh = []
    for nama, link in links.items():
        bola = link.find('collision/geometry/sphere')
        if bola is None:
            continue
        pusat = pose[nama] @ baca_origin(link.find('collision'))
        bawah = pusat[2, 3] - float(bola.get('radius'))
        assert bawah > -TOLERANSI, f'{nama} menembus lantai ({bawah:.3f} m)'
        if abs(bawah) < TOLERANSI:
            menyentuh.append((nama, pusat[0, 3]))
    assert menyentuh, 'perlu minimal satu roda bebas (collision sphere) yang menyentuh lantai'


def test_badan_tidak_menyentuh_lantai(links, pose):
    link = links['base_link']
    tengah = (pose['base_link'] @ baca_origin(link.find('collision')))[2, 3]
    geo = link.find('collision/geometry')
    if geo.find('box') is not None:
        tinggi = float(geo.find('box').get('size').split()[2])
    else:
        tinggi = float(geo.find('cylinder').get('length'))
    assert tengah - tinggi / 2 > 0.005, 'bagian bawah badan minimal 5 mm di atas lantai'


def test_ukuran_robot_maksimum_40_cm(links, pose):
    for nama in links:
        x, y = pose[nama][:2, 3]
        assert abs(x) <= 0.20 and abs(y) <= 0.20, f'{nama} di luar kotak 40 x 40 cm'


def test_lidar_di_atas_badan(links, pose):
    link = links['base_link']
    tengah = (pose['base_link'] @ baca_origin(link.find('collision')))[2, 3]
    geo = link.find('collision/geometry')
    tinggi = (float(geo.find('box').get('size').split()[2]) if geo.find('box') is not None
              else float(geo.find('cylinder').get('length')))
    assert pose['lidar_link'][2, 3] > tengah + tinggi / 2, 'LiDAR harus di atas badan'


def test_frame_optik_kamera(pose):
    # Relatif terhadap camera_link: z optik = maju (+x), x optik = kanan (-y), y optik = bawah (-z)
    r = np.linalg.inv(pose['camera_link'])[:3, :3] @ pose['camera_optical_link'][:3, :3]
    assert r[:, 2] == pytest.approx([1, 0, 0], abs=1e-6), 'sumbu z optik harus menghadap ke depan'
    assert r[:, 0] == pytest.approx([0, -1, 0], abs=1e-6), 'sumbu x optik harus ke kanan'
    assert r[:, 1] == pytest.approx([0, 0, -1], abs=1e-6), 'sumbu y optik harus ke bawah'


def test_kamera_menghadap_depan(pose):
    assert pose['camera_link'][0, 3] > 0, 'kamera dipasang di bagian depan (+x)'
