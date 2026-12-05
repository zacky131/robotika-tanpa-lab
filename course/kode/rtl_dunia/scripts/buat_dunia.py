#!/usr/bin/env python3
"""
Membuat ulang semua dunia (worlds/*.sdf) dan model (models/*) untuk rtl_dunia.

Dunia ditulis lewat skrip agar ukuran dinding, pintu, dan posisi penanda mudah
diubah dan selalu konsisten. Jalankan dari folder paket:
    python3 scripts/buat_dunia.py
Lalu `colcon build` lagi. Jangan edit berkas .sdf hasil skrip ini secara manual.

Butuh: python3-opencv (untuk gambar penanda ArUco).
"""
import math
import os

import cv2

PAKET = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR_DUNIA = os.path.join(PAKET, 'worlds')
DIR_MODEL = os.path.join(PAKET, 'models')

TINGGI_DINDING = 0.6
TEBAL_DINDING = 0.1
SISI_ARUCO = 0.20        # sisi penanda hitam (m) — dipakai untuk estimasi pose di Modul 8
SISI_PAPAN = 0.26        # papan putih termasuk tepi putih
TINGGI_ARUCO = 0.25      # tinggi pusat penanda dari lantai (sejajar kamera robot)
KAMUS_ARUCO = cv2.aruco.DICT_4X4_50
JUMLAH_ARUCO = 10


# ---------------------------------------------------------------- utilitas SDF

def warna(r, g, b):
    return (f'<material><ambient>{r} {g} {b} 1</ambient>'
            f'<diffuse>{r} {g} {b} 1</diffuse><specular>0.1 0.1 0.1 1</specular></material>')


def link_kotak(nama, x, y, z, sx, sy, sz, yaw=0.0, rgb=(0.85, 0.85, 0.8)):
    geo = f'<geometry><box><size>{sx:.3f} {sy:.3f} {sz:.3f}</size></box></geometry>'
    return (f'      <link name="{nama}">\n'
            f'        <pose>{x:.3f} {y:.3f} {z:.3f} 0 0 {yaw:.4f}</pose>\n'
            f'        <collision name="c">{geo}</collision>\n'
            f'        <visual name="v">{geo}{warna(*rgb)}</visual>\n'
            f'      </link>\n')


def dinding(nama, x1, y1, x2, y2, rgb=(0.9, 0.88, 0.82), tinggi=TINGGI_DINDING):
    """Satu ruas dinding lurus dari (x1, y1) ke (x2, y2)."""
    panjang = math.hypot(x2 - x1, y2 - y1)
    yaw = math.atan2(y2 - y1, x2 - x1)
    return link_kotak(nama, (x1 + x2) / 2, (y1 + y2) / 2, tinggi / 2,
                      panjang + TEBAL_DINDING, TEBAL_DINDING, tinggi, yaw, rgb)


def dinding_berpintu(nama, x1, y, x2, pintu, lebar_pintu=1.0, **kw):
    """Dinding horizontal (sejajar sumbu x) dengan celah pintu di pusat-pusat `pintu`."""
    hasil, mulai, i = '', x1, 0
    for p in sorted(pintu):
        hasil += dinding(f'{nama}_{i}', mulai, y, p - lebar_pintu / 2, y, **kw)
        mulai, i = p + lebar_pintu / 2, i + 1
    return hasil + dinding(f'{nama}_{i}', mulai, y, x2, y, **kw)


def link_silinder(nama, x, y, r, tinggi, rgb):
    geo = (f'<geometry><cylinder><radius>{r}</radius><length>{tinggi}</length>'
           '</cylinder></geometry>')
    return (f'      <link name="{nama}">\n'
            f'        <pose>{x:.3f} {y:.3f} {tinggi / 2:.3f} 0 0 0</pose>\n'
            f'        <collision name="c">{geo}</collision>\n'
            f'        <visual name="v">{geo}{warna(*rgb)}</visual>\n'
            f'      </link>\n')


def model_statis(nama, isi):
    return f'    <model name="{nama}">\n      <static>true</static>\n{isi}    </model>\n'


def model_berpose(nama, x, y, isi):
    """Model statis dengan pose sendiri: bisa dipindahkan utuh (service set_pose)."""
    return (f'    <model name="{nama}">\n      <static>true</static>\n'
            f'      <pose>{x:.3f} {y:.3f} 0 0 0 0</pose>\n{isi}    </model>\n')


def sertakan(uri, nama, x, y, z=0.0, yaw=0.0):
    return (f'    <include>\n      <uri>model://{uri}</uri>\n      <name>{nama}</name>\n'
            f'      <pose>{x:.3f} {y:.3f} {z:.3f} 0 0 {yaw:.4f}</pose>\n    </include>\n')


def aruco(id_, x, y, yaw):
    """Penanda ArUco menghadap arah `yaw` (penanda terlihat dari arah tersebut)."""
    return sertakan(f'penanda_aruco_{id_}', f'aruco_{id_}', x, y, TINGGI_ARUCO, yaw)


LANTAI = '<geometry><plane><normal>0 0 1</normal><size>60 60</size></plane></geometry>'


def dunia(nama, isi, matahari_z=10):
    return f"""<?xml version="1.0"?>
<!-- DIBUAT OTOMATIS oleh scripts/buat_dunia.py — jangan diedit manual. -->
<sdf version="1.10">
  <world name="{nama}">
    <!-- Langkah fisika 4 ms: cukup akurat untuk robot beroda dan ringan untuk laptop. -->
    <physics name="4ms" type="ignored">
      <max_step_size>0.004</max_step_size>
      <real_time_factor>1.0</real_time_factor>
    </physics>
    <plugin filename="gz-sim-physics-system" name="gz::sim::systems::Physics"/>
    <plugin filename="gz-sim-user-commands-system" name="gz::sim::systems::UserCommands"/>
    <plugin filename="gz-sim-scene-broadcaster-system" name="gz::sim::systems::SceneBroadcaster"/>
    <plugin filename="gz-sim-sensors-system" name="gz::sim::systems::Sensors">
      <render_engine>ogre2</render_engine>
    </plugin>
    <plugin filename="gz-sim-imu-system" name="gz::sim::systems::Imu"/>

    <scene>
      <ambient>0.8 0.8 0.8 1</ambient>
      <background>0.75 0.85 0.95 1</background>
      <grid>false</grid>
    </scene>

    <light type="directional" name="matahari">
      <!-- Bayangan dimatikan: jauh lebih ringan untuk kartu grafis laptop. -->
      <cast_shadows>false</cast_shadows>
      <pose>0 0 {matahari_z} 0 0 0</pose>
      <diffuse>0.9 0.9 0.9 1</diffuse>
      <specular>0.2 0.2 0.2 1</specular>
      <direction>-0.3 0.4 -0.85</direction>
    </light>

    <model name="lantai">
      <static>true</static>
      <link name="link">
        <collision name="c">{LANTAI}</collision>
        <visual name="v">{LANTAI}{warna(0.55, 0.55, 0.55)}</visual>
      </link>
    </model>

{isi}  </world>
</sdf>
"""


# ---------------------------------------------------------------- model bersama

def tulis(path, teks):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w') as f:
        f.write(teks)


def model_config(nama, deskripsi):
    return f"""<?xml version="1.0"?>
<model>
  <name>{nama}</name>
  <version>1.0</version>
  <sdf version="1.10">model.sdf</sdf>
  <author><name>Lab Robotika Tanpa Lab</name></author>
  <description>{deskripsi}</description>
</model>
"""


def gambar_aruco(id_):
    kamus = cv2.aruco.getPredefinedDictionary(KAMUS_ARUCO)
    piksel = 400
    if hasattr(cv2.aruco, 'generateImageMarker'):        # OpenCV >= 4.7
        img = cv2.aruco.generateImageMarker(kamus, id_, piksel)
    else:                                                # OpenCV 4.6 (Ubuntu 24.04)
        img = cv2.aruco.drawMarker(kamus, id_, piksel)
    tepi = round(piksel * (SISI_PAPAN - SISI_ARUCO) / 2 / SISI_ARUCO)
    return cv2.copyMakeBorder(img, tepi, tepi, tepi, tepi, cv2.BORDER_CONSTANT, value=255)


def buat_model_aruco(id_):
    nama = f'penanda_aruco_{id_}'
    folder = os.path.join(DIR_MODEL, nama)
    tekstur = os.path.join(folder, 'materials', 'textures', f'aruco_{id_}.png')
    os.makedirs(os.path.dirname(tekstur), exist_ok=True)
    cv2.imwrite(tekstur, gambar_aruco(id_))
    tulis(os.path.join(folder, 'model.config'),
          model_config(nama, f'Penanda ArUco DICT_4X4_50 id {id_}, sisi {SISI_ARUCO} m.'))
    # Bidang (plane) menghadap +x model; papan tipis di belakangnya agar terdeteksi LiDAR.
    tulis(os.path.join(folder, 'model.sdf'), f"""<?xml version="1.0"?>
<sdf version="1.10">
  <model name="{nama}">
    <static>true</static>
    <link name="link">
      <visual name="penanda">
        <pose>0.006 0 0 0 0 0</pose>
        <geometry>
          <plane><normal>1 0 0</normal><size>{SISI_PAPAN} {SISI_PAPAN}</size></plane>
        </geometry>
        <material>
          <ambient>1 1 1 1</ambient>
          <diffuse>1 1 1 1</diffuse>
          <pbr><metal>
            <albedo_map>model://{nama}/materials/textures/aruco_{id_}.png</albedo_map>
            <roughness>1.0</roughness><metalness>0.0</metalness>
          </metal></pbr>
        </material>
      </visual>
      <visual name="papan">
        <geometry><box><size>0.01 {SISI_PAPAN + 0.02} {SISI_PAPAN + 0.02}</size></box></geometry>
        {warna(0.2, 0.2, 0.2)}
      </visual>
      <collision name="c">
        <geometry><box><size>0.01 {SISI_PAPAN + 0.02} {SISI_PAPAN + 0.02}</size></box></geometry>
      </collision>
    </link>
  </model>
</sdf>
""")


def buat_model_bola():
    nama = 'bola_merah'
    folder = os.path.join(DIR_MODEL, nama)
    r, m = 0.1, 0.2
    i = 2 / 5 * m * r * r
    tulis(os.path.join(folder, 'model.config'),
          model_config(nama, 'Bola merah (r = 0,1 m) untuk latihan pengikut warna.'))
    tulis(os.path.join(folder, 'model.sdf'), f"""<?xml version="1.0"?>
<sdf version="1.10">
  <model name="{nama}">
    <link name="link">
      <pose>0 0 {r} 0 0 0</pose>
      <inertial><mass>{m}</mass>
        <inertia><ixx>{i:.6f}</ixx><iyy>{i:.6f}</iyy><izz>{i:.6f}</izz></inertia>
      </inertial>
      <collision name="c"><geometry><sphere><radius>{r}</radius></sphere></geometry>
        <surface><friction><ode><mu>0.6</mu><mu2>0.6</mu2></ode></friction></surface>
      </collision>
      <visual name="v"><geometry><sphere><radius>{r}</radius></sphere></geometry>
        <material><ambient>0.8 0 0 1</ambient><diffuse>0.9 0.05 0.05 1</diffuse></material>
      </visual>
    </link>
  </model>
</sdf>
""")


# ---------------------------------------------------------------- tiga dunia

def dunia_arena():
    """Arena 6 x 6 m: tempat latihan sensor, kendali, dan computer vision (Modul 6-8)."""
    s = 3.0  # setengah sisi
    isi = model_statis('dinding_arena',
                       dinding('utara', -s, s, s, s) + dinding('selatan', -s, -s, s, -s)
                       + dinding('barat', -s, -s, -s, s) + dinding('timur', s, -s, s, s))
    coklat = (0.8, 0.55, 0.3)
    isi += model_statis('rintangan',
                        link_kotak('kotak_1', 1.2, -1.2, 0.2, 0.4, 0.4, 0.4, 0.3, coklat)
                        + link_kotak('kotak_2', -1.3, 1.4, 0.2, 0.6, 0.4, 0.4, 0.0, coklat)
                        + link_silinder('tiang', -1.0, -1.5, 0.15, 0.6, (0.3, 0.45, 0.7)))
    isi += sertakan('bola_merah', 'bola_merah', 1.5, 1.0)
    # Satu penanda di tiap dinding, menghadap ke dalam arena (Modul 8: cari penanda id tertentu)
    d = s - TEBAL_DINDING / 2 - 0.01
    isi += aruco(0, d, 0.0, math.pi)              # timur
    isi += aruco(1, 1.0, d, -math.pi / 2)         # utara
    isi += aruco(2, -d, -0.3, 0.0)                # barat
    isi += aruco(3, 0.5, -d, math.pi / 2)         # selatan
    return dunia('arena', isi)


# Lorong kampus: lorong 2,5 m sepanjang sumbu x (0..20 m), ruang kelas di kedua sisi.
LORONG_Y = 1.25
RUANG_UTARA = [(101, 2.0, 6.0), (102, 8.0, 12.0), (103, 14.0, 18.0)]
RUANG_SELATAN = [(104, 4.0, 8.0), (105, 12.0, 16.0)]
KEDALAMAN_RUANG = 4.0


PARKIR_LORONG_Y = 9.0   # tempat parkir orang lewat, di luar dinding utara lorong kampus


def dunia_lorong_kampus():
    """Gedung kampus untuk Modul 6 dan proyek akhir Robot Kurir Kampus."""
    isi = ''
    tepi = LORONG_Y + KEDALAMAN_RUANG
    dinding_luar = (dinding('barat', 0, -tepi, 0, tepi) + dinding('timur', 20, -tepi, 20, tepi)
                    + dinding('utara', 0, tepi, 20, tepi)
                    + dinding('selatan', 0, -tepi, 20, -tepi))
    pintu_utara = [(a + b) / 2 for _, a, b in RUANG_UTARA]
    pintu_selatan = [(a + b) / 2 for _, a, b in RUANG_SELATAN]
    dinding_lorong = (dinding_berpintu('lorong_utara', 0, LORONG_Y, 20, pintu_utara)
                      + dinding_berpintu('lorong_selatan', 0, -LORONG_Y, 20, pintu_selatan))
    sekat = ''
    for sisi, ruang, tanda in (('u', RUANG_UTARA, 1), ('s', RUANG_SELATAN, -1)):
        y1, y2 = tanda * LORONG_Y, tanda * (LORONG_Y + KEDALAMAN_RUANG)
        for nomor, a, b in ruang:
            for x in (a, b):
                sekat += dinding(f'sekat_{nomor}_{x:g}'.replace('.', '_'), x, y1, x, y2)
    isi += model_statis('gedung', dinding_luar + dinding_lorong + sekat)

    # Perabot: meja di tiap ruang (membuat peta SLAM lebih menarik)
    perabot = ''
    for nomor, a, b in RUANG_UTARA:
        perabot += link_kotak(f'meja_{nomor}', (a + b) / 2, LORONG_Y + 2.8, 0.375,
                              1.6, 0.8, 0.75, 0.0, (0.6, 0.45, 0.3))
    for nomor, a, b in RUANG_SELATAN:
        perabot += link_kotak(f'meja_{nomor}', (a + b) / 2, -LORONG_Y - 2.8, 0.375,
                              1.6, 0.8, 0.75, 0.0, (0.6, 0.45, 0.3))
    perabot += link_kotak('pot_bunga', 19.4, 0.8, 0.3, 0.4, 0.4, 0.6, 0.0, (0.2, 0.55, 0.25))
    isi += model_statis('perabot', perabot)

    # Penanda ArUco di samping pintu, id = nomor ruang - 100, menghadap ke lorong.
    for nomor, a, b in RUANG_UTARA:
        isi += aruco(nomor - 100, (a + b) / 2 + 0.8, LORONG_Y - TEBAL_DINDING / 2 - 0.01,
                     -math.pi / 2)
    for nomor, a, b in RUANG_SELATAN:
        isi += aruco(nomor - 100, (a + b) / 2 + 0.8, -LORONG_Y + TEBAL_DINDING / 2 + 0.01,
                     math.pi / 2)
    # Orang lewat (proyek akhir): diparkir di luar gedung, digerakkan rtl_kurir/orang_lewat.
    for i, x in enumerate((3.0, 6.0)):
        isi += model_berpose(f'orang_{i + 1}', x, PARKIR_LORONG_Y,
                             link_silinder('l', 0, 0, 0.22, 1.7, (0.25, 0.3, 0.5)))
    return dunia('lorong_kampus', isi)


PARKIR_Y = 8.0     # tempat parkir rintangan Modul 10, di luar dinding utara gudang


def dunia_gudang():
    """Gudang 14 x 10 m dengan rak-rak: untuk SLAM (Modul 9) dan Nav2 (Modul 10)."""
    pjg, lbr = 14.0, 10.0
    x0, y0 = -2.0, -5.0
    biru = (0.25, 0.4, 0.65)
    isi = model_statis('dinding_gudang',
                       dinding('barat', x0, y0, x0, y0 + lbr)
                       + dinding('timur', x0 + pjg, y0, x0 + pjg, y0 + lbr)
                       + dinding('utara', x0, y0 + lbr, x0 + pjg, y0 + lbr)
                       + dinding('selatan', x0, y0, x0 + pjg, y0))   # tertutup: SLAM & Nav2
    rak = ''
    for i, x in enumerate([2.0, 6.5]):
        for j, y in enumerate([-2.6, 0.0, 2.6]):
            rak += link_kotak(f'rak_{i}_{j}', x + 1.5, y, 0.75, 3.0, 0.6, 1.5, 0.0, biru)
    for k, (x, y) in enumerate([(0.0, -1.3), (0.0, 1.3), (10.5, 2.5), (10.5, -2.5)]):
        rak += link_kotak(f'pilar_{k}', x, y, 1.0, 0.3, 0.3, 2.0, 0.0, (0.7, 0.7, 0.7))
    kardus = (0.75, 0.55, 0.3)
    for k, (x, y, yaw) in enumerate([(-1.2, 4.2, 0.0), (-0.6, 4.3, 0.4), (11.3, 4.2, 0.0),
                                     (11.3, -4.1, 0.2), (-1.3, -4.2, 0.0)]):
        rak += link_kotak(f'kardus_{k}', x, y, 0.25, 0.5, 0.5, 0.5, yaw, kardus)
    isi += model_statis('isi_gudang', rak)
    # Rintangan "tiba-tiba" (Modul 10): diparkir di luar gedung, tidak terlihat LiDAR dan tidak
    # ada di peta. rtl_navigasi/pengganggu memindahkannya ke jalur robot saat misi.
    isi += model_berpose('palet', 0.0, PARKIR_Y, link_kotak('l', 0, 0, 0.25, 0.8, 1.7, 0.5, 0.0,
                                                           (0.85, 0.5, 0.15)))
    isi += model_berpose('orang', 3.0, PARKIR_Y, link_silinder('l', 0, 0, 0.25, 1.7,
                                                              (0.2, 0.25, 0.45)))
    isi += model_berpose('troli', 6.0, PARKIR_Y, link_kotak('l', 0, 0, 0.45, 0.8, 0.6, 0.9, 0.0,
                                                           (0.8, 0.75, 0.2)))
    # Penanda di beberapa ujung rak (pemakaian lanjutan / proyek)
    isi += aruco(6, 1.94, 0.0, math.pi)
    isi += aruco(7, 6.44, 0.0, math.pi)
    return dunia('gudang', isi)


# Lintasan: lorong melingkar selebar 1,6 m (antar-pusat dinding) mengelilingi pulau tengah.
# Robot mulai di (0, 0) menghadap +x dan berputar berlawanan jarum jam, dinding LUAR di
# kanannya. Dinding luar sengaja tidak rata (tonjolan, sudut miring, ceruk, tiang) agar
# penyusur dinding harus menangani sudut dalam dan sudut luar.
LINTASAN_LUAR = (-2.3, -0.8, 6.3, 5.6)     # x_min, y_min, x_maks, y_maks
LINTASAN_PULAU = (-0.7, 0.8, 4.7, 4.0)
# Titik periksa (pusat lorong) yang harus dilewati berurutan; titik terakhir = garis finis.
# Salinannya ada di rtl_kendali/launch/wasit.launch.py — ubah keduanya bersamaan.
LINTASAN_PERIKSA = [(5.5, 2.4), (1.0, 4.8), (-1.5, 2.4), (-0.8, 0.0)]


def dunia_lintasan():
    """Lintasan penyusur dinding untuk Modul 7 (dinilai waktu tempuh dan tabrakan)."""
    x0, y0, x1, y1 = LINTASAN_LUAR
    ceruk_a, ceruk_b, ceruk_dalam = 2.0, 3.0, 0.6
    luar = (dinding('selatan', x0, y0, x1, y0) + dinding('timur', x1, y0, x1, y1)
            + dinding('barat', x0, y0, x0, y1)
            + dinding('utara_1', x1, y1, ceruk_b, y1) + dinding('utara_2', ceruk_a, y1, x0, y1)
            + dinding('ceruk_timur', ceruk_b, y1, ceruk_b, y1 + ceruk_dalam)
            + dinding('ceruk_barat', ceruk_a, y1, ceruk_a, y1 + ceruk_dalam)
            + dinding('ceruk_utara', ceruk_b, y1 + ceruk_dalam, ceruk_a, y1 + ceruk_dalam))
    px0, py0, px1, py1 = LINTASAN_PULAU
    abu = (0.55, 0.6, 0.65)
    pulau = link_kotak('pulau', (px0 + px1) / 2, (py0 + py1) / 2, TINGGI_DINDING / 2,
                       px1 - px0 + TEBAL_DINDING, py1 - py0 + TEBAL_DINDING, TINGGI_DINDING,
                       0.0, abu)
    coklat = (0.8, 0.55, 0.3)
    rintangan = (link_kotak('tonjolan_selatan', 2.3, y0 + 0.25, 0.3, 0.6, 0.4, 0.6, 0.0, coklat)
                 + link_kotak('sudut_miring', x1 - 0.35, y0 + 0.35, 0.3, 1.0, 0.15, 0.6,
                              math.pi / 4, coklat)
                 + link_silinder('tiang_barat', x0 + 0.3, 2.3, 0.12, 0.6, (0.3, 0.45, 0.7)))
    isi = model_statis('dinding_lintasan', luar + pulau + rintangan)
    # Garis finis di lantai (hanya tampilan, tanpa collision), 0,8 m di belakang titik mulai
    isi += ('    <model name="garis_finis">\n      <static>true</static>\n'
            '      <link name="garis">\n'
            f'        <pose>{LINTASAN_PERIKSA[-1][0]} {y0 / 2 + py0 / 2:.3f} 0.001 0 0 0</pose>\n'
            f'        <visual name="v"><geometry><box><size>0.05 {py0 - y0:.3f} 0.002</size>'
            f'</box></geometry>{warna(0.1, 0.1, 0.1)}</visual>\n'
            '      </link>\n    </model>\n')
    return dunia('lintasan', isi)


def main():
    for i in range(JUMLAH_ARUCO):
        buat_model_aruco(i)
    buat_model_bola()
    for nama, fungsi in (('arena', dunia_arena), ('lorong_kampus', dunia_lorong_kampus),
                         ('gudang', dunia_gudang), ('lintasan', dunia_lintasan)):
        tulis(os.path.join(DIR_DUNIA, f'{nama}.sdf'), fungsi())
        print(f'worlds/{nama}.sdf')
    print(f'models/: penanda_aruco_0..{JUMLAH_ARUCO - 1}, bola_merah')


if __name__ == '__main__':
    main()
