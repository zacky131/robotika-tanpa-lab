"""Uji fungsi bantu occupancy grid dengan peta buatan (tanpa ROS)."""
from types import SimpleNamespace

import numpy as np
import pytest
from robot_saya.peta import BEBAS, dunia_ke_sel, grid_ke_larik, hitung_luas, InfoPeta, \
    sel_ke_dunia, TAK_DIKETAHUI, TERISI

INFO = InfoPeta(resolusi=0.05, origin_x=-2.0, origin_y=-1.0)


def pesan_grid(larik, info):
    """Tiruan nav_msgs/OccupancyGrid (cukup field yang dipakai)."""
    return SimpleNamespace(
        data=larik.ravel().tolist(),
        info=SimpleNamespace(width=larik.shape[1], height=larik.shape[0], resolution=info.resolusi,
                             origin=SimpleNamespace(position=SimpleNamespace(x=info.origin_x,
                                                                             y=info.origin_y))))


def test_grid_ke_larik_baris_dan_kolom():
    # data OccupancyGrid berurutan per baris, mulai dari baris y terkecil
    asli = np.array([[0, 0, 0], [100, -1, 0]], dtype=np.int8)       # 2 baris x 3 kolom
    larik, info = grid_ke_larik(pesan_grid(asli, INFO))
    assert larik.shape == (2, 3)
    assert larik[1, 0] == TERISI and larik[1, 1] == TAK_DIKETAHUI
    assert info == INFO


def test_sel_ke_dunia_pusat_sel():
    x, y = sel_ke_dunia(0, 0, INFO)
    assert (x, y) == pytest.approx((-1.975, -0.975))
    x, y = sel_ke_dunia(20, 40, INFO)                 # baris = y, kolom = x
    assert (x, y) == pytest.approx((0.025, 0.025))


def test_dunia_ke_sel():
    assert tuple(dunia_ke_sel(0.0, 0.0, INFO)) == (20, 40)
    assert tuple(dunia_ke_sel(-1.99, -0.99, INFO)) == (0, 0)
    baris, kolom = dunia_ke_sel(-3.0, 0.0, INFO)      # di luar peta: indeks negatif
    assert kolom < 0


def test_bolak_balik_banyak_sel_sekaligus():
    baris = np.array([0, 5, 17])
    kolom = np.array([3, 0, 99])
    b, k = dunia_ke_sel(*sel_ke_dunia(baris, kolom, INFO), INFO)
    assert list(b) == list(baris) and list(k) == list(kolom)


def test_hitung_luas():
    larik = np.full((20, 40), TAK_DIKETAHUI, dtype=np.int8)   # 1 m x 2 m
    larik[:10, :] = BEBAS                                     # 0,5 m x 2 m = 1 m2
    larik[10, :20] = TERISI                                   # 0,05 m x 1 m = 0,05 m2
    luas = hitung_luas(larik, 0.05)
    assert luas['bebas'] == pytest.approx(1.0)
    assert luas['terisi'] == pytest.approx(0.05)
    assert luas['tak_diketahui'] == pytest.approx(2.0 - 1.0 - 0.05)
