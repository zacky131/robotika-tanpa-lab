# Penanda ArUco yang terlihat kamera (Modul 8, proyek akhir).
# Dikirim rtl_visi/detektor_penanda: satu pesan per penanda per gambar.

std_msgs/Header header    # stamp = waktu gambar diambil, frame_id = frame optik kamera
int32 id                  # id penanda (kamus DICT_4X4_50)
float64 jarak             # m, dari kamera ke pusat penanda (sumbu depan kamera)
float64 sudut             # rad, arah penanda dari depan robot; positif = di kiri
