"""Uji unit untuk model_baterai — dijalankan oleh `colcon test`."""
import pytest
from robot_saya.model_baterai import (
    arus_dari_gerak, KRITIS, ModelBaterai, NORMAL, RENDAH, TEGANGAN_KOSONG, TEGANGAN_PENUH)


def test_baterai_baru_penuh():
    baterai = ModelBaterai()
    assert baterai.persen == pytest.approx(100.0)
    assert baterai.tegangan() == pytest.approx(TEGANGAN_PENUH)
    assert baterai.tingkat() == NORMAL


def test_arus_sebesar_kapasitas_habis_dalam_satu_jam():
    baterai = ModelBaterai(kapasitas_ah=2.0)
    baterai.langkah(dt=1800.0, arus=2.0)          # setengah jam
    assert baterai.persen == pytest.approx(50.0)
    baterai.langkah(dt=1800.0, arus=2.0)          # setengah jam lagi
    assert baterai.persen == pytest.approx(0.0)
    assert baterai.tegangan() == pytest.approx(TEGANGAN_KOSONG)


def test_muatan_tidak_bisa_negatif_atau_lebih_dari_penuh():
    baterai = ModelBaterai(kapasitas_ah=1.0, persen_awal=50.0)
    baterai.langkah(dt=36000.0, arus=1.0)         # dipakai 10 jam
    assert baterai.persen == 0.0
    baterai.langkah(dt=36000.0, arus=-1.0)        # diisi 10 jam
    assert baterai.persen == 100.0


def test_pengisian_menambah_muatan():
    baterai = ModelBaterai(kapasitas_ah=2.0, persen_awal=10.0)
    baterai.langkah(dt=3600.0, arus=-1.0)         # diisi 1 A selama 1 jam = +1 Ah
    assert baterai.persen == pytest.approx(60.0)


@pytest.mark.parametrize('persen, harapan', [
    (100.0, NORMAL), (20.1, NORMAL), (20.0, RENDAH), (10.1, RENDAH), (10.0, KRITIS), (0.0, KRITIS),
])
def test_tingkat_sesuai_batas(persen, harapan):
    baterai = ModelBaterai(persen_awal=persen, batas_rendah=20.0, batas_kritis=10.0)
    assert baterai.tingkat() == harapan


@pytest.mark.parametrize('argumen', [
    {'kapasitas_ah': 0.0},
    {'persen_awal': 120.0},
    {'batas_rendah': 10.0, 'batas_kritis': 20.0},
])
def test_argumen_salah_ditolak(argumen):
    with pytest.raises(ValueError):
        ModelBaterai(**argumen)


def test_arus_dari_gerak():
    assert arus_dari_gerak(0.0, 0.0) == pytest.approx(0.3)            # diam pun tetap memakai arus
    assert arus_dari_gerak(-0.5, 0.0) == arus_dari_gerak(0.5, 0.0)    # mundur sama borosnya
    assert arus_dari_gerak(0.5, 1.0) > arus_dari_gerak(0.5, 0.0)
