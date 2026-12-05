# Laporan pengantaran dari robot kurir ke /status_antar (proyek akhir).

uint8 BERANGKAT = 0       # mulai menuju ruang ini
uint8 TERKIRIM = 1        # robot di dalam ruang yang benar, sudah memverifikasi penanda
uint8 GAGAL = 2           # tidak bisa diantar (jelaskan di `keterangan`)

std_msgs/Header header    # stamp = waktu laporan, frame_id = "map"
string id_pesanan
int32 ruang               # nomor ruang (101-105)
uint8 status              # BERANGKAT, TERKIRIM, atau GAGAL
int32 id_penanda          # id ArUco yang terlihat di pintu (-1 jika tidak ada)
string keterangan         # bebas, mis. "penanda tidak terlihat"
