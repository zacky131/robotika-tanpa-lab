# Laporan: penanda ArUco yang dicari sudah ditemukan dan robot berhenti di depannya.

std_msgs/Header header    # stamp = waktu gambar, frame_id = frame optik kamera
int32 id                  # id penanda (kamus DICT_4X4_50)
float64 jarak             # m, dari kamera ke penanda (sumbu depan kamera)
float64 sudut             # rad, arah penanda dari depan robot; positif = di kiri
