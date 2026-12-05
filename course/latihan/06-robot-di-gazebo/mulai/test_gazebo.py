"""
Uji bagian Gazebo robot_saya (Modul 6).

Memeriksa bahwa plugin dan sensor di gazebo.xacro cocok dengan model URDF-mu: ukuran roda sama,
nama sendi dan frame benar, dan topic sesuai yang diharapkan jembatan, SLAM, dan Nav2.
"""
import math
import os
import xml.etree.ElementTree as ET

import numpy as np
import pytest
import xacro

BERKAS = os.path.join(os.path.dirname(__file__), '..', 'urdf', 'robot_saya.urdf.xacro')
TOLERANSI = 0.001
MARGIN_STABIL = 0.01   # m; titik berat minimal 1 cm di dalam daerah tumpuan


@pytest.fixture(scope='module')
def robot():
    return ET.fromstring(xacro.process_file(BERKAS).toxml())


def plugin(robot, nama):
    ketemu = [p for g in robot.findall('gazebo') for p in g.findall('plugin')
              if p.get('name') == nama]
    assert len(ketemu) == 1, f'harus ada tepat satu plugin {nama}, ada {len(ketemu)}'
    return ketemu[0]


def sensor(robot, link):
    for g in robot.findall('gazebo'):
        if g.get('reference') == link and g.find('sensor') is not None:
            return g.find('sensor')
    pytest.fail(f'tidak ada <sensor> di <gazebo reference="{link}">')


def teks(elemen, tag):
    hasil = elemen.find(tag)
    assert hasil is not None, f'<{tag}> belum diisi'
    return hasil.text.strip()


def sendi(robot, nama):
    return next(j for j in robot.findall('joint') if j.get('name') == nama)


def test_diff_drive_memakai_sendi_roda(robot):
    dd = plugin(robot, 'gz::sim::systems::DiffDrive')
    assert teks(dd, 'left_joint') == 'roda_kiri_joint'
    assert teks(dd, 'right_joint') == 'roda_kanan_joint'


def test_diff_drive_ukuran_roda_sama_dengan_urdf(robot):
    dd = plugin(robot, 'gz::sim::systems::DiffDrive')
    roda = next(link for link in robot.findall('link') if link.get('name') == 'roda_kiri')
    r = float(roda.find('collision/geometry/cylinder').get('radius'))
    assert float(teks(dd, 'wheel_radius')) == pytest.approx(r, abs=TOLERANSI)
    y = [float(sendi(robot, f'roda_{s}_joint').find('origin').get('xyz').split()[1])
         for s in ('kiri', 'kanan')]
    assert float(teks(dd, 'wheel_separation')) == pytest.approx(y[0] - y[1], abs=TOLERANSI)


def test_diff_drive_topic_dan_frame(robot):
    dd = plugin(robot, 'gz::sim::systems::DiffDrive')
    assert teks(dd, 'topic') == '/cmd_vel'
    assert teks(dd, 'odom_topic') == '/odom'
    assert teks(dd, 'tf_topic') == '/tf'
    assert teks(dd, 'frame_id') == 'odom'
    assert teks(dd, 'child_frame_id') == 'base_footprint'


def test_joint_state_publisher_kedua_roda(robot):
    jsp = plugin(robot, 'gz::sim::systems::JointStatePublisher')
    nama = sorted(j.text.strip() for j in jsp.findall('joint_name'))
    assert nama == ['roda_kanan_joint', 'roda_kiri_joint']


def test_roda_bebas_licin(robot):
    """Setiap link ber-collision bola (roda bebas) harus licin (mu1 kecil)."""
    bola = [link.get('name') for link in robot.findall('link')
            if link.find('collision/geometry/sphere') is not None]
    assert bola, 'tidak ada roda bebas'
    gesekan = {g.get('reference'): g for g in robot.findall('gazebo') if g.get('reference')}
    for nama in bola:
        assert nama in gesekan and gesekan[nama].find('mu1') is not None, \
            f'{nama}: beri <gazebo reference="{nama}"><mu1>..</mu1><mu2>..</mu2></gazebo>'
        assert float(teks(gesekan[nama], 'mu1')) <= 0.1, f'{nama} harus licin (mu1 <= 0.1)'


@pytest.mark.parametrize('link, jenis, topic, frame', [
    ('lidar_link', 'gpu_lidar', '/scan', 'lidar_link'),
    ('camera_link', 'camera', '/camera/image_raw', 'camera_optical_link'),
    ('imu_link', 'imu', '/imu', 'imu_link'),
])
def test_sensor(robot, link, jenis, topic, frame):
    s = sensor(robot, link)
    assert s.get('type') == jenis
    assert teks(s, 'topic') == topic
    assert teks(s, 'gz_frame_id') == frame, 'frame_id di pesan ROS harus nama frame yang benar'
    assert float(teks(s, 'update_rate')) > 0


def test_kamera_ringan_dan_punya_camera_info(robot):
    kamera = sensor(robot, 'camera_link').find('camera')
    assert teks(kamera, 'camera_info_topic') == '/camera/camera_info'
    lebar = int(teks(kamera, 'image/width'))
    assert lebar <= 640, 'resolusi besar membuat simulasi lambat di laptop'


def matriks(elemen):
    """Transformasi 4x4 dari <origin xyz rpy> di dalam `elemen` (urutan URDF: Rz·Ry·Rx)."""
    o = elemen.find('origin') if elemen is not None else None
    xyz = [float(v) for v in o.get('xyz', '0 0 0').split()] if o is not None else [0, 0, 0]
    r, p, y = [float(v) for v in o.get('rpy', '0 0 0').split()] if o is not None else [0, 0, 0]
    rx = np.array([[1, 0, 0], [0, math.cos(r), -math.sin(r)], [0, math.sin(r), math.cos(r)]])
    ry = np.array([[math.cos(p), 0, math.sin(p)], [0, 1, 0], [-math.sin(p), 0, math.cos(p)]])
    rz = np.array([[math.cos(y), -math.sin(y), 0], [math.sin(y), math.cos(y), 0], [0, 0, 1]])
    t = np.eye(4)
    t[:3, :3] = rz @ ry @ rx
    t[:3, 3] = xyz
    return t


def pose_link(robot):
    sendi = {j.find('child').get('link'): j for j in robot.findall('joint')}
    hasil = {}

    def hitung(nama):
        if nama not in hasil:
            j = sendi.get(nama)
            hasil[nama] = np.eye(4) if j is None else (
                hitung(j.find('parent').get('link')) @ matriks(j))
        return hasil[nama]

    for link in robot.findall('link'):
        hitung(link.get('name'))
    return hasil


def selubung(titik):
    """Selubung cembung (berlawanan arah jarum jam) dari titik-titik 2D."""
    titik = sorted(set(titik))

    def silang(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    bawah, atas = [], []
    for p in titik:
        while len(bawah) >= 2 and silang(bawah[-2], bawah[-1], p) <= 0:
            bawah.pop()
        bawah.append(p)
    for p in reversed(titik):
        while len(atas) >= 2 and silang(atas[-2], atas[-1], p) <= 0:
            atas.pop()
        atas.append(p)
    return bawah[:-1] + atas[:-1]


def test_titik_berat_di_dalam_tumpuan(robot):
    """Robot tidak terjungkal: titik berat harus di dalam daerah roda + roda bebas."""
    pose = pose_link(robot)
    links = {link.get('name'): link for link in robot.findall('link')}
    massa_total, momen = 0.0, np.zeros(3)
    for nama, link in links.items():
        inersia = link.find('inertial')
        if inersia is None:
            continue
        m = float(inersia.find('mass').get('value'))
        massa_total += m
        momen += m * (pose[nama] @ matriks(inersia))[:3, 3]
    gx, gy = (momen / massa_total)[:2]

    tumpuan = [tuple(pose[f'roda_{s}'][:2, 3]) for s in ('kiri', 'kanan')]
    tumpuan += [tuple(pose[n][:2, 3]) for n, link in links.items()
                if link.find('collision/geometry/sphere') is not None]
    poligon = selubung(tumpuan)
    assert len(poligon) >= 3, 'butuh minimal 3 titik tumpuan (2 roda + roda bebas)'
    for (x1, y1), (x2, y2) in zip(poligon, poligon[1:] + poligon[:1]):
        # jarak bertanda titik berat ke sisi poligon; positif = di dalam
        jarak = ((x2 - x1) * (gy - y1) - (y2 - y1) * (gx - x1)) / math.hypot(x2 - x1, y2 - y1)
        assert jarak >= MARGIN_STABIL, (
            f'titik berat ({gx:.3f}, {gy:.3f}) hanya {jarak * 100:.1f} cm dari tepi daerah '
            'tumpuan — robot bisa terjungkal. Geser roda/roda bebas atau tambah roda bebas.')
