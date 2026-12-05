"""
Pengendali PID yang bisa dipakai ulang (tanpa ROS, mudah diuji).

    pid = Pid(kp=2.0, ki=0.1, kd=0.5, batas=1.5)
    keluaran = pid.hitung(galat, dt)      # panggil sekali setiap langkah kontrol

galat = nilai yang diinginkan - nilai terukur. Keluaran dibatasi ke [-batas, batas].
Uji: colcon test --packages-select robot_saya --pytest-args -k pid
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
        # TODO 1: turunan = laju perubahan galat sejak langkah lalu. Pada langkah pertama
        #         (self.galat_lalu masih None) turunan = 0. Simpan galat untuk langkah berikut.
        turunan = 0.0

        # TODO 2: integral_baru = integral + galat * dt, dibatasi ke
        #         [-batas_integral, batas_integral].
        integral_baru = self.integral

        # TODO 3: keluaran = kp * galat + ki * integral_baru + kd * turunan,
        #         lalu potong ke [-batas, batas].
        keluaran = self.kp * galat
        terpotong = keluaran

        # TODO 4 (anti-windup): simpan integral_baru ke self.integral HANYA jika keluaran tidak
        #         terpotong, atau jika galat berlawanan tanda dengan keluaran.
        del integral_baru, turunan   # hapus baris ini setelah TODO selesai
        return terpotong
