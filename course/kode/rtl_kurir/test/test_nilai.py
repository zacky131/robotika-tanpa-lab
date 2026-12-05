"""Uji penilaian laporan pengantaran (tanpa ROS)."""
import pytest
from rtl_antarmuka.msg import StatusAntar
from rtl_kurir.wasit_kurir import nilai_otomatis, periksa_laporan


def test_periksa_laporan():
    assert periksa_laporan(101, StatusAntar.TERKIRIM, 1, 4.0, 3.0) == 'BENAR'
    assert periksa_laporan(101, StatusAntar.TERKIRIM, 1, 4.0, 0.5) == 'SALAH_RUANG'   # di lorong
    assert periksa_laporan(101, StatusAntar.TERKIRIM, 2, 4.0, 3.0) == 'PENANDA_SALAH'
    assert periksa_laporan(102, StatusAntar.TERKIRIM, 2, 4.0, 3.0) == 'SALAH_RUANG'   # di 101
    assert periksa_laporan(104, StatusAntar.GAGAL, -1, 1.0, 0.0) == 'GAGAL'


def test_nilai_otomatis():
    semua = {101: ('BENAR', 1, 101), 103: ('BENAR', 3, 103), 105: ('BENAR', 5, 105)}
    assert nilai_otomatis(semua, 3, 0) == pytest.approx((35.0, 20.0))
    assert nilai_otomatis(semua, 3, 2) == pytest.approx((25.0, 20.0))
    sebagian = {101: ('BENAR', 1, 101), 103: ('SALAH_RUANG', 3, None)}
    assert nilai_otomatis(sebagian, 3, 0) == pytest.approx((35.0 / 3, 40.0 / 3))
    assert nilai_otomatis(sebagian, 3, 10) == pytest.approx((0.0, 40.0 / 3))
