# Kursus: ROS2 & Robotika Otonom dari Nol

Silabus lengkap: [`silabus-ros2-dari-nol.tex`](silabus-ros2-dari-nol.tex) → PDF di [`../pdf/course/`](../pdf/course/)

Semua berbasis simulasi — cukup laptop biasa (ROS 2 Jazzy + Gazebo Harmonic).

## Modul

| # | Modul | Latihan | Status |
|---|---|---|---|
| 0 | [Persiapan Lab di Laptopmu](modul/00-persiapan-lab.md) | [Latihan 00](latihan/00-persiapan/) | ✅ |
| 1 | [Linux & Python Secukupnya untuk Robotika](modul/01-linux-python.md) | [Latihan 01](latihan/01-log-sensor/) | ✅ |
| 2 | [Konsep Inti ROS 2: Node & Topic](modul/02-node-topic.md) | [Latihan 02](latihan/02-turtlesim/) | ✅ |
| 3 | [Service, Action, Parameter & Launch](https://lemurion-edubot.pages.dev/id/modul/03-service-action-launch/) 🔑 | [Berkas awal](latihan/03-kura-kurir/) | ✅ |
| 4 | [Workspace & Paket ROS 2 yang Rapi](https://lemurion-edubot.pages.dev/id/modul/04-workspace-paket/) 🔑 | [Berkas awal](latihan/04-robot-saya/) | ✅ |
| 5 | [Model Robot: URDF, TF2 & RViz](https://lemurion-edubot.pages.dev/id/modul/05-urdf-tf-rviz/) 🔑 | [Berkas awal](latihan/05-robot-rancanganku/) | ✅ |
| 6 | [Simulasi di Gazebo](https://lemurion-edubot.pages.dev/id/modul/06-simulasi-gazebo/) 🔑 | [Berkas awal](latihan/06-robot-di-gazebo/) | ✅ |
| 7 | [Membaca Sensor & Kontrol Gerak](https://lemurion-edubot.pages.dev/id/modul/07-sensor-kontrol/) 🔑 | [Berkas awal](latihan/07-otonom-pertama/) | ✅ |
| 8 | [Computer Vision untuk Robot](https://lemurion-edubot.pages.dev/id/modul/08-computer-vision/) 🔑 | [Berkas awal](latihan/08-mata-robot/) | ✅ |
| 9 | [SLAM: Membuat Peta](https://lemurion-edubot.pages.dev/id/modul/09-slam/) 🔑 | [Berkas awal](latihan/09-peta-gudang/) | ✅ |
| 10 | [Navigasi Otonom dengan Nav2](https://lemurion-edubot.pages.dev/id/modul/10-navigasi-nav2/) 🔑 | [Berkas awal](latihan/10-misi-gudang/) | ✅ |
| 11 | [(Bonus) Sekilas Otonomi Drone dengan PX4](https://lemurion-edubot.pages.dev/id/modul/11-drone-px4/) 🔑 | [Berkas awal](latihan/11-terbang-persegi/) | ✅ |
| ★ | [Proyek akhir: Robot Kurir Kampus](https://lemurion-edubot.pages.dev/id/proyek-akhir/) 🔑 | [`rtl_kurir`](kode/rtl_kurir/) | ✅ |

🔑 = teks pelajaran di situs Lemurion Edubot, gratis dengan akun. Kodenya ada di repo ini.

## Folder

- `modul/` — materi per modul
- `latihan/` — latihan (`mulai/` = kode awal, `solusi/` = contoh jawaban)
- `kode/` — skrip dan paket ROS 2 contoh
