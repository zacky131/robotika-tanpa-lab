# Kode Kursus

Kode untuk semua modul kursus **Lab Robotika Tanpa Lab** (lisensi MIT). Teks pelajaran,
petunjuk latihan, dan contoh solusi ada di situs **Lemurion Edubot**
(Modul 0–2 terbuka; Modul 3–11 gratis dengan akun): https://lemurion-edubot.pages.dev

| Paket | Dipakai di | Isi |
|---|---|---|
| [`cek_lab.sh`](cek_lab.sh) | Modul 0 | Cek kesehatan instalasi ROS 2 + Gazebo |
| [`rtl_dasar`](rtl_dasar/) | Modul 2 | Publisher/subscriber pertama, turtlesim (persegi, spiral, pemantau) |
| [`rtl_antarmuka`](rtl_antarmuka/) | Modul 3 → proyek akhir | Antarmuka bersama: action `PergiKeTitik`, pesan `Penanda` (ArUco), `Pesanan` dan `StatusAntar` (proyek akhir) |
| [`rtl_komunikasi`](rtl_komunikasi/) | Modul 3 | Contoh service, action, parameter & launch dengan turtlesim |
| [`rtl_tf`](rtl_tf/) | Modul 5 | Robot semu (odometri + TF tanpa simulator) dan pendengar TF |
| [`rtl_kendali`](rtl_kendali/) | Modul 7 | Pembaca LaserScan, pembanding odometri, kontrol P + mesin keadaan, PID, wasit lomba |
| [`rtl_drone`](rtl_drone/) | Modul 11 (bonus) | PX4 lewat ROS 2: QoS dan topic PX4, ENU ↔ NED, pemantau, contoh offboard lepas landas, wasit terbang. Butuh `px4_msgs` (`release/1.17`); jangan dihubungkan jika belum memasang PX4 |
| [`rtl_kurir`](rtl_kurir/) | Proyek akhir | Wasit Robot Kurir Kampus (pesanan acak, menilai laporan dengan posisi sebenarnya dan id penanda, tabrakan, nilai otomatis) dan orang lewat di lorong |
| [`rtl_navigasi`](rtl_navigasi/) | Modul 10 → proyek akhir | Konfigurasi + launch Nav2 (AMCL, RPP), peta gudang, misi lima titik + rintangan tiba-tiba |
| [`rtl_peta`](rtl_peta/) | Modul 9 → 10 | Konfigurasi + launch `slam_toolbox`, memuat peta (`map_server`), penilai peta terhadap dunia sebenarnya |
| [`rtl_visi`](rtl_visi/) | Modul 8 → proyek akhir | Penyaring warna HSV, detektor penanda ArUco, deteksi objek pralatih, bola bergerak + penilai |
| [`rtl_robot`](rtl_robot/) | Modul 5 → proyek akhir | Model robot (URDF/xacro), plugin Gazebo, jembatan ROS 2, penjaga gerak, launch, konfigurasi RViz |
| [`rtl_dunia`](rtl_dunia/) | Modul 6 → proyek akhir | Empat dunia Gazebo + model bersama (penanda ArUco 0–9, bola merah) |

Target: **ROS 2 Jazzy + Gazebo Harmonic di Ubuntu 24.04**.

> Nama paket diawali `rtl_` agar tidak bentrok dengan paket buatanmu sendiri
> (misalnya `robot_saya` di Modul 4).

## Pasang di workspace-mu

Repo ini sudah kamu clone di Modul 0. Ambil versi terbarunya, lalu hubungkan paketnya:

```bash
cd ~/robotika-tanpa-lab && git pull
for p in rtl_antarmuka rtl_komunikasi rtl_tf rtl_kendali rtl_visi rtl_peta rtl_navigasi rtl_kurir rtl_robot rtl_dunia; do
  ln -s ~/robotika-tanpa-lab/course/kode/$p ~/ros2_ws/src/$p
done
cd ~/ros2_ws && colcon build --symlink-install
source install/setup.bash
```

## Contoh Modul 3 (`rtl_komunikasi`)

| Node | Menunjukkan |
|---|---|
| `pemunculan_kura` | klien service (`spawn` turtlesim) |
| `pencatat_jarak` | server service `reset_jarak` (`std_srvs/srv/Trigger`) |
| `server_putar` | server action `putar_halus` (`turtlesim/action/RotateAbsolute`), parameter + validasi |
| `klien_putar` | klien action: feedback, hasil, pembatalan |

```bash
ros2 launch rtl_komunikasi demo.launch.py namespace:=kura_a kecepatan:=2.0
```

## Contoh Modul 5 (`rtl_tf`)

| Node | Menunjukkan |
|---|---|
| `robot_semu` | robot diferensial tanpa simulator: `/cmd_vel` → TF `odom` → `base_footprint`, `/odom`, `/joint_states`; berhenti sendiri jika `/cmd_vel` diam 0,5 s |
| `pengamat_tf` | `lookup_transform`: posisi `frame_target` dilihat dari `frame_acuan` |

```bash
ros2 launch rtl_tf robot_semu.launch.py                  # rtl_robot di RViz, digerakkan teleop
ros2 run teleop_twist_keyboard teleop_twist_keyboard
ros2 run rtl_tf pengamat_tf --ros-args -p frame_acuan:=odom -p frame_target:=lidar_link
```

Argumen `model`, `jari_jari_roda`, dan `jarak_roda` mengganti robotnya (misalnya robot rancanganmu
dari Latihan 05). `rviz:=false` untuk tanpa jendela.

## Contoh Modul 7 (`rtl_kendali`)

| Node | Menunjukkan |
|---|---|
| `pembaca_scan` | LaserScan: jarak terdekat di sektor depan/kiri/belakang/kanan, bacaan sah vs `inf` |
| `pembanding_odom` | galat odometri: `/odom` dibandingkan posisi sebenarnya `/odom_benar` |
| `pergi_ke_titik` | kontrol P + mesin keadaan `PUTAR` → `MAJU` → `SELESAI` |
| `wasit` | lomba: waktu tempuh, jarak, luas jelajah, dan jumlah tabrakan |

Modul `rtl_kendali.pid` (kelas `Pid`) dan `rtl_kendali.lidar` bisa diimpor node lain.

```bash
ros2 run rtl_kendali pembaca_scan --ros-args -p use_sim_time:=true
ros2 run rtl_kendali pergi_ke_titik --ros-args -p use_sim_time:=true -p x:=1.5 -p y:=1.0
ros2 launch rtl_robot simulasi.launch.py dunia:=lintasan
ros2 launch rtl_kendali wasit.launch.py lomba:=dinding           # lomba:=jelajah untuk 180 s bebas
```

## Contoh Modul 8 (`rtl_visi`)

| Node | Menunjukkan |
|---|---|
| `penyaring_hsv` | `cv_bridge`, topeng HSV (rentang merah melingkar), kontur; rentang diubah langsung lewat `rqt_reconfigure`; gambar `/visi/topeng`, `/visi/anotasi` |
| `detektor_penanda` | ArUco (API OpenCV 4.6) + `solvePnP`: `/penanda` (`rtl_antarmuka/msg/Penanda`: id, jarak, sudut), gambar `/visi/penanda` |
| `detektor_objek` | SSD MobileNet v2 (COCO, Apache 2.0) lewat `cv2.dnn` di CPU, 2 Hz; gambar `/visi/objek`. Unduh model dulu: `unduh_model` |
| `penggerak_bola` | menggerakkan `bola_merah` melingkar lewat service `/world/<dunia>/set_pose` dan menilai pengikut bola (persen waktu di jarak 0,4–1,2 m, sentuhan) |

Modul `rtl_visi.warna` (topeng HSV, gumpalan, pinhole) dan `rtl_visi.penanda` (deteksi, pose)
bisa diimpor node lain.

```bash
ros2 run rtl_visi penyaring_hsv --ros-args -p use_sim_time:=true
ros2 run rtl_visi detektor_penanda --ros-args -p use_sim_time:=true
ros2 run rtl_visi unduh_model && ros2 run rtl_visi detektor_objek --ros-args -p use_sim_time:=true
ros2 launch rtl_visi bola_bergerak.launch.py                    # setelah simulasi arena hidup
ros2 run rqt_image_view rqt_image_view /visi/anotasi
```

## Contoh Modul 9 (`rtl_peta`)

| Isi | Kegunaan |
|---|---|
| `launch/slam.launch.py` | `slam_toolbox` (online async, *lifecycle* dinyalakan otomatis) + RViz; `lanjutkan:=<graf pose>` untuk melanjutkan peta |
| `launch/tampilkan_peta.launch.py` | `map_server` + `lifecycle_manager` + RViz untuk peta `.yaml` tersimpan |
| `config/slam.yaml` | parameter SLAM yang dibahas di modul (LiDAR 8 m, sel 5 cm); sisanya bawaan `slam_toolbox` |
| `penilai_peta` | cakupan lantai, dinding tepat (≤ 10 cm), dan galat dinding terhadap peta sebenarnya yang digambar dari berkas `.sdf` |

```bash
ros2 launch rtl_robot simulasi.launch.py dunia:=gudang
ros2 launch rtl_peta slam.launch.py
ros2 run rtl_peta penilai_peta --ros-args -p use_sim_time:=true -p dunia:=gudang
ros2 run nav2_map_server map_saver_cli -f ~/peta/gudang --ros-args -p use_sim_time:=true
ros2 launch rtl_peta tampilkan_peta.launch.py peta:=$HOME/peta/gudang.yaml
```

## Contoh Modul 10 (`rtl_navigasi`)

| Isi | Kegunaan |
|---|---|
| `launch/navigasi.launch.py` | map_server + AMCL, lalu planner (NavFn), controller (Regulated Pure Pursuit), behavior, BT navigator, waypoint follower, velocity smoother + RViz; argumen `peta`, `parameter`, `jari_jari` |
| `config/nav2.yaml` | parameter Nav2 (berdasarkan `nav2_params.yaml` Nav2, Apache-2.0), pose awal AMCL (0, 0, 0) |
| `peta/gudang.yaml` | peta gudang buatan penulis (SLAM, dari pose awal (0, 0, 0)) |
| `launch/misi.launch.py` + `config/misi.yaml` | wasit lima titik + `pengganggu` (palet, orang, troli muncul saat robot lewat) |

```bash
ros2 launch rtl_robot simulasi.launch.py dunia:=gudang
ros2 launch rtl_navigasi navigasi.launch.py
ros2 launch rtl_navigasi misi.launch.py                         # pengganggu:=false tanpa rintangan
```

## Contoh Modul 11 (`rtl_drone`)

| Node | Menunjukkan |
|---|---|
| `pemantau_drone` | mode, arming, posisi NED dan ENU dari `/fmu/out/...` (QoS best effort) |
| `lepas_landas` | offboard: detak + setpoint 10 Hz, ganti mode, arm, naik, melayang, mendarat |
| `wasit_drone` | titik ENU yang dilewati berurutan, tinggi maksimum, waktu, mendarat dan disarm |

```bash
MicroXRCEAgent udp4 -p 8888
cd ~/PX4-Autopilot && make px4_sitl gz_x500
ros2 run rtl_drone pemantau_drone
ros2 run rtl_drone lepas_landas --ros-args -p tinggi:=2.5
```

## Menjalankan simulasi

```bash
ros2 launch rtl_robot simulasi.launch.py                        # dunia arena
ros2 launch rtl_robot simulasi.launch.py dunia:=lorong_kampus
ros2 launch rtl_robot simulasi.launch.py dunia:=gudang rviz:=true
ros2 launch rtl_robot simulasi.launch.py gui:=false             # tanpa jendela Gazebo (laptop pelan)
ros2 launch rtl_robot simulasi.launch.py penjaga:=false         # tanpa penjaga gerak
```

| Argumen | Bawaan | Arti |
|---|---|---|
| `dunia` | `arena` | `arena`, `lorong_kampus`, `gudang`, atau `lintasan` |
| `gui` | `true` | `false` = Gazebo tanpa jendela (sensor tetap jalan) |
| `rviz` | `false` | `true` = buka RViz2 dengan tampilan robot, LiDAR, dan kamera |
| `x`, `y`, `yaw` | titik awal dunia | posisi awal robot (meter, radian) |

Nav2 juga bisa dipakai sambil memetakan: `ros2 launch rtl_navigasi navigasi.launch.py slam:=true`
(slam_toolbox menggantikan map_server + AMCL).
| `penjaga` | `true` | `false` = tanpa penjaga gerak: robot menjalankan perintah terakhir selamanya |

Gerakkan robot dari terminal lain:

```bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

**Tahan** tombolnya: perintah lewat `penjaga_gerak` (`/cmd_vel` → `/cmd_vel_aman` → Gazebo),
yang menghentikan robot 1 detik setelah perintah terakhir. Node buatanmu harus mengirim
`/cmd_vel` berulang dengan timer, dan tetap mengirim nol saat selesai.

> ⚠️ Dengan `penjaga:=false`, robot **terus menjalankan perintah terakhir** yang diterimanya
> (plugin DiffDrive tidak punya batas waktu). Untuk berhenti, kirim perintah nol (tombol `k` di
> teleop, atau `ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist "{}"`).

Model saja di RViz, tanpa simulator (Modul 5):

```bash
sudo apt install ros-jazzy-joint-state-publisher-gui
ros2 launch rtl_robot tampilkan.launch.py
```

## Robot `rtl_robot`

Badan 30 × 24 × 10 cm, roda Ø 10 cm, jarak antar-roda 27 cm, dua roda bebas (caster).
Kecepatan maksimum 0,5 m/s dan 2 rad/s.

| Topic | Tipe | Frekuensi | Arah |
|---|---|---|---|
| `/cmd_vel` | `geometry_msgs/msg/Twist` | — | perintah ke robot (lewat `penjaga_gerak`) |
| `/cmd_vel_aman` | `geometry_msgs/msg/Twist` | — | dari `penjaga_gerak` ke Gazebo |
| `/odom` | `nav_msgs/msg/Odometry` | 30 Hz | dari robot (putaran roda) |
| `/odom_benar` | `nav_msgs/msg/Odometry` | 20 Hz | posisi sebenarnya di dunia (**hanya simulasi**) |
| `/scan` | `sensor_msgs/msg/LaserScan` | 10 Hz, 360 sinar, 0,12–8 m | dari robot |
| `/imu` | `sensor_msgs/msg/Imu` | 100 Hz | dari robot |
| `/camera/image_raw` | `sensor_msgs/msg/Image` | 15 Hz, 320 × 240 | dari robot |
| `/camera/camera_info` | `sensor_msgs/msg/CameraInfo` | 15 Hz | dari robot |
| `/joint_states` | `sensor_msgs/msg/JointState` | — | posisi roda |
| `/tf`, `/tf_static` | `tf2_msgs/msg/TFMessage` | — | kerangka koordinat |
| `/clock` | `rosgraph_msgs/msg/Clock` | — | waktu simulasi |

Rantai frame: `odom` → `base_footprint` → `base_link` → `lidar_link`, `imu_link`,
`camera_link` → `camera_optical_link`, `roda_kiri`, `roda_kanan`, `caster_depan`, `caster_belakang`.

Nama topic dan frame standar sengaja memakai bahasa Inggris agar langsung cocok dengan
Nav2, slam_toolbox, dan dokumentasi ROS 2; selebihnya berbahasa Indonesia.

## Dunia

| Dunia | Ukuran | Dipakai di | Isi |
|---|---|---|---|
| `arena` | 6 × 6 m | Modul 6–8 | rintangan, bola merah di (1,5; 1,0), ArUco id 0–3 di dinding timur, utara, barat, selatan |
| `lorong_kampus` | 20 × 10,5 m | Modul 6, proyek akhir | lorong 2,5 m, ruang 101–105, ArUco id 1–5 di samping pintu (id = nomor ruang − 100); dua orang lewat diparkir di luar (y = 9) |
| `gudang` | 14 × 10 m | Modul 9–10 | tertutup (tanpa pintu); 6 rak, 4 pilar, 5 kardus, ArUco id 6–7 di ujung rak; palet, orang, troli diparkir di luar (y = 8) untuk Modul 10 |
| `lintasan` | 8,6 × 6,4 m | Modul 7 | lorong melingkar 1,6 m mengelilingi pulau; dinding luar bertonjolan, sudut miring, ceruk, dan tiang; 4 titik periksa |

Penanda ArUco: kamus `DICT_4X4_50`, sisi hitam **0,20 m**, pusat 0,25 m dari lantai.
Dunia dibuat oleh skrip `rtl_dunia/scripts/buat_dunia.py`; ubah skripnya (bukan berkas `.sdf`), jalankan
`python3 scripts/buat_dunia.py`, lalu `colcon build`.

## Catatan

- Peringatan `XML Element[gz_frame_id] ... not defined in SDF` saat launch **aman diabaikan**:
  Gazebo tetap memakainya untuk memberi nama frame pada pesan sensor.
- Ubuntu 24.04 memakai **OpenCV 4.6**. Untuk ArUco pakai API lama:
  `cv2.aruco.detectMarkers(...)` dan `cv2.aruco.DetectorParameters_create()`, bukan
  `cv2.aruco.ArucoDetector` (baru ada di OpenCV 4.7+) yang sering muncul di tutorial internet.
- Bayangan dimatikan dan kamera beresolusi rendah agar ringan di laptop tanpa GPU khusus.
