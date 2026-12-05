"""
Latihan 04 — TITIK AWAL: model baterai sederhana, murni Python tanpa ROS.

Lengkapi bagian TODO sampai `colcon test --packages-select robot_saya` lulus.

Karena tidak bergantung pada ROS, model ini bisa diuji dengan pytest biasa
(lihat test/test_model_baterai.py). Node simulator_baterai hanya "membungkusnya".

Baterai yang dimodelkan: LiPo 3 sel (3S), 12,6 V saat penuh dan 9,9 V saat kosong.
"""

# Nilai tingkat sama dengan konstanta di robot_saya_antarmuka/msg/StatusBaterai.msg
NORMAL = 0
RENDAH = 1
KRITIS = 2

TEGANGAN_PENUH = 12.6   # volt
TEGANGAN_KOSONG = 9.9   # volt


class ModelBaterai:
    """Menghitung muatan, tegangan, dan tingkat baterai dari arus yang mengalir."""

    def __init__(self, kapasitas_ah=2.2, persen_awal=100.0,
                 batas_rendah=20.0, batas_kritis=10.0):
        # TODO 1: lempar ValueError jika kapasitas_ah <= 0, jika persen_awal di luar
        #         0-100, atau jika tidak berlaku 0 <= batas_kritis < batas_rendah <= 100
        self.kapasitas_ah = kapasitas_ah
        self.muatan_ah = kapasitas_ah * persen_awal / 100.0
        self.batas_rendah = batas_rendah
        self.batas_kritis = batas_kritis

    @property
    def persen(self):
        """Sisa muatan, 0-100 persen."""
        return 100.0 * self.muatan_ah / self.kapasitas_ah

    def langkah(self, dt, arus):
        """
        Maju dt detik dengan arus tertentu.

        Arus dalam ampere: positif = baterai dipakai, negatif = baterai diisi.
        """
        # TODO 2: kurangi self.muatan_ah dengan arus x waktu (ingat: dt dalam detik,
        #         muatan dalam ampere-JAM). Jaga agar tetap di antara 0 dan kapasitas_ah.
        pass

    def tegangan(self):
        """Tegangan baterai (model linear sederhana)."""
        return TEGANGAN_KOSONG + (TEGANGAN_PENUH - TEGANGAN_KOSONG) * self.persen / 100.0

    def tingkat(self):
        """Kembalikan NORMAL, RENDAH, atau KRITIS."""
        # TODO 3: KRITIS jika persen <= batas_kritis, RENDAH jika persen <= batas_rendah,
        #         selain itu NORMAL
        return NORMAL


def arus_dari_gerak(linear, sudut, arus_diam=0.3, k_linear=2.0, k_sudut=0.5):
    """Perkiraan arus (A) dari kecepatan robot: makin cepat, makin boros."""
    return arus_diam + k_linear * abs(linear) + k_sudut * abs(sudut)
