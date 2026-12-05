"""Uji Pid tanpa ROS: `colcon test --packages-select rtl_kendali`."""
import pytest
from rtl_kendali.pid import Pid


def test_p_saja_sebanding_galat():
    pid = Pid(kp=2.0)
    assert pid.hitung(0.5, 0.1) == pytest.approx(1.0)
    assert pid.hitung(-0.25, 0.1) == pytest.approx(-0.5)


def test_keluaran_dibatasi():
    pid = Pid(kp=10.0, batas=1.5)
    assert pid.hitung(1.0, 0.1) == 1.5
    assert pid.hitung(-1.0, 0.1) == -1.5


def test_integral_menumpuk():
    pid = Pid(kp=0.0, ki=1.0)
    for _ in range(10):
        keluaran = pid.hitung(1.0, 0.1)
    assert keluaran == pytest.approx(1.0)       # 10 x 1.0 x 0.1


def test_turunan_langkah_pertama_nol():
    pid = Pid(kp=0.0, kd=1.0)
    assert pid.hitung(5.0, 0.1) == 0.0           # belum ada galat lalu: tidak boleh melonjak
    assert pid.hitung(6.0, 0.1) == pytest.approx(10.0)


def test_reset_menghapus_masa_lalu():
    pid = Pid(kp=0.0, ki=1.0, kd=1.0)
    pid.hitung(1.0, 0.1)
    pid.hitung(2.0, 0.1)
    pid.reset()
    assert pid.hitung(0.0, 0.1) == 0.0


def test_anti_windup():
    # Keluaran mentok di batas: integral tidak boleh terus membengkak, sehingga saat galat
    # berbalik tanda, keluaran langsung ikut berbalik (tidak "tertahan" integral lama).
    pid = Pid(kp=1.0, ki=1.0, batas=1.0)
    for _ in range(100):
        pid.hitung(5.0, 0.1)
    assert pid.integral < 2.0
    assert pid.hitung(-3.0, 0.1) < 0.0


def test_dt_tidak_sah():
    with pytest.raises(ValueError):
        Pid(kp=1.0).hitung(1.0, 0.0)
