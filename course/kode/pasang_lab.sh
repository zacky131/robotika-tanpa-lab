#!/usr/bin/env bash
# =====================================================================
#  pasang_lab.sh — Pasang "lab" robotika di Ubuntu 24.04 / WSL2 sekali jalan
#  Lab Robotika Tanpa Lab
#
#  Pemakaian:
#     bash pasang_lab.sh                 # Modul 0–2: ROS 2 Jazzy + Gazebo Harmonic
#     bash pasang_lab.sh --lengkap       # + semua paket untuk Modul 3–11 (Nav2, SLAM, dll.)
#     bash pasang_lab.sh --alat-rekam    # + Xvfb & ffmpeg untuk merekam simulasi (pengajar)
#
#  Aman dijalankan ulang: paket yang sudah ada dilewati.
#  Kata sandi Ubuntu-mu diminta sekali di awal (untuk sudo).
#  Langkahnya sama dengan Modul 0; skrip ini hanya merangkumnya.
# =====================================================================
set -euo pipefail

LENGKAP=0; REKAM=0
for arg in "$@"; do
  case "$arg" in
    --lengkap) LENGKAP=1 ;;
    --alat-rekam) REKAM=1 ;;
    -h|--help) sed -n '2,15p' "$0"; exit 0 ;;
    *) echo "Pilihan tidak dikenal: $arg (lihat --help)"; exit 1 ;;
  esac
done

HIJAU='\033[0;32m'; KUNING='\033[0;33m'; MERAH='\033[0;31m'; TEBAL='\033[1m'; NORMAL='\033[0m'
langkah() { echo -e "\n${TEBAL}${HIJAU}==> $1${NORMAL}"; }
awas()    { echo -e "${KUNING}[AWAS]${NORMAL} $1"; }
gagal()   { echo -e "${MERAH}[GAGAL]${NORMAL} $1"; exit 1; }

# ---------------------------------------------------------------------
langkah "Memeriksa sistem"
. /etc/os-release
[ "${VERSION_ID:-}" = "24.04" ] || gagal "ROS 2 Jazzy butuh Ubuntu 24.04 (sekarang: ${PRETTY_NAME:-?}). Lihat Modul 0."
grep -qi microsoft /proc/version 2>/dev/null && echo "Terdeteksi WSL2 — aplikasi grafis tampil lewat WSLg."
BEBAS_GB=$(df --output=avail -BG / | tail -1 | tr -dc '0-9')
[ "$BEBAS_GB" -ge 12 ] || awas "Ruang disk kosong hanya ${BEBAS_GB} GB; disarankan minimal 15 GB."
sudo -v || gagal "Butuh kata sandi Ubuntu (sudo)."
# jaga sesi sudo tetap hidup selama instalasi panjang
( while true; do sudo -n true; sleep 50; kill -0 "$$" 2>/dev/null || exit; done ) 2>/dev/null &

export DEBIAN_FRONTEND=noninteractive
APT="sudo -E apt-get install -y --no-install-recommends"

# ---------------------------------------------------------------------
langkah "1/5  Menyiapkan Ubuntu (Modul 0, langkah 2)"
sudo apt-get update
sudo -E apt-get upgrade -y
$APT software-properties-common curl git locales ca-certificates
sudo add-apt-repository universe -y
if ! locale | grep -qi 'utf-8'; then
  sudo locale-gen en_US en_US.UTF-8
  sudo update-locale LC_ALL=en_US.UTF-8 LANG=en_US.UTF-8
  export LANG=en_US.UTF-8
fi

# ---------------------------------------------------------------------
langkah "2/5  Menambahkan sumber paket ROS 2 (Modul 0, langkah 3)"
if ! dpkg -s ros2-apt-source >/dev/null 2>&1; then
  VERSI=$(curl -fsSL https://api.github.com/repos/ros-infrastructure/ros-apt-source/releases/latest | grep -F '"tag_name"' | awk -F'"' '{print $4}')
  [ -n "$VERSI" ] || gagal "Tidak bisa membaca versi ros-apt-source dari GitHub. Periksa internet lalu ulangi."
  curl -fL -o /tmp/ros2-apt-source.deb \
    "https://github.com/ros-infrastructure/ros-apt-source/releases/download/${VERSI}/ros2-apt-source_${VERSI}.${VERSION_CODENAME}_all.deb"
  sudo dpkg -i /tmp/ros2-apt-source.deb
fi
sudo apt-get update

# ---------------------------------------------------------------------
langkah "3/5  Memasang ROS 2 Jazzy + Gazebo Harmonic (10–30 menit)"
$APT ros-jazzy-desktop ros-dev-tools ros-jazzy-ros-gz python3-opencv python3-venv

if [ "$LENGKAP" = 1 ]; then
  langkah "     + paket Modul 3–11"
  $APT \
    ros-jazzy-xacro ros-jazzy-joint-state-publisher-gui ros-jazzy-robot-state-publisher \
    ros-jazzy-ros-gz-bridge ros-jazzy-ros-gz-sim ros-jazzy-ros-gz-interfaces \
    ros-jazzy-cv-bridge ros-jazzy-rqt-image-view ros-jazzy-rqt-reconfigure \
    ros-jazzy-teleop-twist-keyboard ros-jazzy-slam-toolbox \
    ros-jazzy-navigation2 ros-jazzy-nav2-rviz-plugins ros-jazzy-nav2-simple-commander \
    python3-numpy python3-yaml python3-pytest
fi

if [ "$REKAM" = 1 ]; then
  langkah "     + alat rekam (Xvfb, ffmpeg, ImageMagick)"
  $APT xvfb ffmpeg imagemagick mesa-utils x11-utils
fi

# ---------------------------------------------------------------------
langkah "4/5  Mengaktifkan ROS 2 di setiap terminal baru"
if ! grep -q '/opt/ros/jazzy/setup.bash' ~/.bashrc; then
  echo 'source /opt/ros/jazzy/setup.bash' >> ~/.bashrc
fi
if [ "$LENGKAP" = 1 ] && [ ! -f /etc/ros/rosdep/sources.list.d/20-default.list ]; then
  sudo rosdep init || true
fi
[ "$LENGKAP" = 1 ] && rosdep update || true
mkdir -p ~/ros2_ws/src

# ---------------------------------------------------------------------
langkah "5/5  Cek kesehatan lab"
set +u
# shellcheck disable=SC1091
source /opt/ros/jazzy/setup.bash
set -u
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [ -f "$DIR/cek_lab.sh" ]; then bash "$DIR/cek_lab.sh" || true; fi

echo -e "\n${TEBAL}Selesai!${NORMAL} Tutup terminal ini lalu buka terminal baru, kemudian coba:"
echo "  ros2 run turtlesim turtlesim_node"
