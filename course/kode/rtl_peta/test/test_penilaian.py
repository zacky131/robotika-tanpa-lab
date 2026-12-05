"""Uji peta sebenarnya dari .sdf, pembacaan peta tersimpan, dan penilaian peta."""
import math

import cv2
import numpy as np
import pytest
from rtl_peta.penilaian import lantai_terjangkau, nilai_peta
from rtl_peta.peta import baca_peta, BEBAS, InfoPeta, TAK_DIKETAHUI, TERISI
from rtl_peta.peta_benar import baca_benda, rasterisasi

# Ruang 4 x 2 m (dinding 0,1 m) dengan satu tiang silinder; model diputar 90 derajat.
# Karpet setinggi 2 cm tidak terlihat LiDAR dan harus diabaikan.


def link(nama, pose, geometri):
    return (f'<link name="{nama}"><pose>{pose}</pose><collision name="c"><geometry>{geometri}'
            '</geometry></collision></link>')


def kotak(ukuran):
    return f'<box><size>{ukuran}</size></box>'


SDF = ('<?xml version="1.0"?><sdf version="1.10"><world name="uji">'
       '<model name="lantai"><static>true</static><link name="l"><collision name="c"><geometry>'
       '<plane><normal>0 0 1</normal><size>9 9</size></plane></geometry></collision></link>'
       '</model><model name="ruang"><static>true</static><pose>0 0 0 0 0 1.5708</pose>'
       + link('a', '0 1 0.3 0 0 0', kotak('4.1 0.1 0.6'))
       + link('b', '0 -1 0.3 0 0 0', kotak('4.1 0.1 0.6'))
       + link('c', '2 0 0.3 0 0 1.5708', kotak('2.1 0.1 0.6'))
       + link('d', '-2 0 0.3 0 0 1.5708', kotak('2.1 0.1 0.6'))
       + link('tiang', '1 0 0.3 0 0 0', '<cylinder><radius>0.2</radius><length>0.6</length>'
              '</cylinder>')
       + link('karpet', '-1 0 0.01 0 0 0', kotak('0.5 0.5 0.02'))
       + '</model></world></sdf>')


@pytest.fixture
def dunia(tmp_path):
    berkas = tmp_path / 'uji.sdf'
    berkas.write_text(SDF)
    return rasterisasi(baca_benda(str(berkas)))


def test_benda_dan_pose_model(tmp_path):
    berkas = tmp_path / 'uji.sdf'
    berkas.write_text(SDF)
    benda = baca_benda(str(berkas))
    assert len(benda) == 5                       # lantai dan karpet rendah diabaikan
    tiang = [b for b in benda if b[0] == 'silinder'][0]
    assert tiang[1:3] == pytest.approx((0.0, 1.0), abs=1e-3)   # (1, 0) diputar 90 derajat


def test_rasterisasi(dunia):
    benar, info = dunia

    def sel(x, y):
        return benar[int((y - info.origin_y) / info.resolusi),
                     int((x - info.origin_x) / info.resolusi)]
    assert sel(1.0, 0.0) == TERISI and sel(-1.0, 0.0) == TERISI     # dinding (sudah diputar)
    assert sel(0.0, 1.0) == TERISI                                  # tiang
    assert sel(0.0, 0.0) == BEBAS and sel(0.0, -1.5) == BEBAS
    lantai = lantai_terjangkau(benar, info, 0.0, -1.5)
    assert lantai.sum() * info.resolusi ** 2 == pytest.approx(1.9 * 3.9 - math.pi * 0.04, rel=0.05)


def ubah_ke_frame_peta(benar, info, pose_awal):
    """Peta 'sempurna' dalam frame map yang berpusat di pose_awal (meniru slam_toolbox)."""
    x0, y0, yaw = pose_awal
    tinggi, lebar = benar.shape
    peta = np.full((tinggi * 2, lebar * 2), TAK_DIKETAHUI, np.int8)
    info_peta = InfoPeta(info.resolusi, -lebar * info.resolusi, -tinggi * info.resolusi)
    b, k = np.indices(peta.shape)
    xm = info_peta.origin_x + (k + 0.5) * info.resolusi
    ym = info_peta.origin_y + (b + 0.5) * info.resolusi
    c, s = math.cos(yaw), math.sin(yaw)
    xw, yw = x0 + c * xm - s * ym, y0 + s * xm + c * ym
    bb = np.floor((yw - info.origin_y) / info.resolusi).astype(int)
    kk = np.floor((xw - info.origin_x) / info.resolusi).astype(int)
    ok = (bb >= 0) & (bb < tinggi) & (kk >= 0) & (kk < lebar)
    peta[ok] = benar[bb[ok], kk[ok]]
    return peta, info_peta


def test_peta_sempurna_dengan_pose_awal_berputar(dunia):
    benar, info = dunia
    pose = (0.3, -1.2, 0.7)
    peta, info_peta = ubah_ke_frame_peta(benar, info, pose)
    hasil = nilai_peta(peta, info_peta, benar, info, pose)
    assert hasil['cakupan'] > 97
    assert hasil['dinding_tepat'] > 97
    assert hasil['galat_dinding_cm'] < 3


def test_peta_salah_pose_dinilai_buruk(dunia):
    benar, info = dunia
    peta, info_peta = ubah_ke_frame_peta(benar, info, (0.3, -1.2, 0.7))
    hasil = nilai_peta(peta, info_peta, benar, info, (0.3, -1.2, 0.0))   # yaw salah
    assert hasil['dinding_tepat'] < 50


def test_peta_kosong(dunia):
    benar, info = dunia
    peta = np.full((10, 10), TAK_DIKETAHUI, np.int8)
    hasil = nilai_peta(peta, InfoPeta(0.05, 0.0, 0.0), benar, info, (0.0, -1.5, 0.0))
    assert hasil['cakupan'] == 0.0 and hasil['dinding_tepat'] == 0.0


def test_baca_peta_tersimpan(tmp_path):
    # PGM 3 baris x 2 kolom: baris ATAS gambar = y terbesar
    gambar = np.array([[0, 254], [205, 254], [254, 254]], np.uint8)
    cv2.imwrite(str(tmp_path / 'p.pgm'), gambar)
    (tmp_path / 'p.yaml').write_text(
        'image: p.pgm\nmode: trinary\nresolution: 0.1\norigin: [1.0, 2.0, 0]\nnegate: 0\n'
        'occupied_thresh: 0.65\nfree_thresh: 0.196\n')
    larik, info = baca_peta(str(tmp_path / 'p.yaml'))
    assert info == InfoPeta(0.1, 1.0, 2.0)
    assert larik[2, 0] == TERISI                 # pojok kiri-atas gambar = baris terakhir
    assert larik[1, 0] == TAK_DIKETAHUI
    assert larik[0, 0] == BEBAS
