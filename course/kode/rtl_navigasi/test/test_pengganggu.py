"""Uji pembacaan kejadian pengganggu dan konsistensi config/misi.yaml."""
import os

import pytest
from rtl_navigasi.pengganggu import baca_kejadian
import yaml

MISI = os.path.join(os.path.dirname(__file__), '..', 'config', 'misi.yaml')


def test_baca_kejadian():
    assert baca_kejadian(' 0.8, -0.8 ,0.8,palet,3.5,-1.3') == (0.8, -0.8, 0.8, 'palet', 3.5, -1.3)


def test_baca_kejadian_salah():
    with pytest.raises(ValueError):
        baca_kejadian('0.8,-0.8,palet')


def test_misi_konsisten():
    with open(MISI) as f:
        misi = yaml.safe_load(f)
    titik = misi['patroli']['ros__parameters']['titik']
    periksa = misi['wasit']['ros__parameters']['titik_periksa']
    assert len(titik) % 3 == 0
    # Titik periksa wasit = (x, y) titik patroli, berurutan
    assert periksa == [v for i, v in enumerate(titik) if i % 3 != 2]
    for k in misi['pengganggu']['ros__parameters']['kejadian']:
        assert baca_kejadian(k)[3] in ('palet', 'orang', 'troli')
