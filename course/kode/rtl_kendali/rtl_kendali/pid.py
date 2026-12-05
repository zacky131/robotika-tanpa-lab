"""
Pengendali PID yang bisa dipakai ulang (tanpa ROS, mudah diuji).

    pid = Pid(kp=2.0, ki=0.1, kd=0.5, batas=1.5)
    keluaran = pid.hitung(galat, dt)      # panggil sekali setiap langkah kontrol

galat = nilai yang diinginkan - nilai terukur. Keluaran dibatasi ke [-batas, batas].
"""


class Pid:
    def __init__(self, kp, ki=0.0, kd=0.0, batas=float('inf'), batas_integral=float('inf')):
        self.kp, self.ki, self.kd = kp, ki, kd
        self.batas = batas
        self.batas_integral = batas_integral
        self.reset()

    def reset(self):
        """Lupakan masa lalu: panggil saat target berganti atau kontrol baru dimulai."""
        self.integral = 0.0
        self.galat_lalu = None

    def hitung(self, galat, dt):
        if dt <= 0:
            raise ValueError('dt harus positif')
        # D: laju perubahan galat. Langkah pertama belum punya galat lalu -> anggap nol.
        turunan = 0.0 if self.galat_lalu is None else (galat - self.galat_lalu) / dt
        self.galat_lalu = galat

        integral_baru = self.integral + galat * dt
        integral_baru = max(-self.batas_integral, min(self.batas_integral, integral_baru))
        keluaran = self.kp * galat + self.ki * integral_baru + self.kd * turunan
        terpotong = max(-self.batas, min(self.batas, keluaran))
        # Anti-windup: integral hanya bertambah jika keluaran tidak sedang mentok di batas
        # (atau jika galat justru membawa keluaran menjauhi batas).
        if terpotong == keluaran or galat * keluaran < 0:
            self.integral = integral_baru
        return terpotong
