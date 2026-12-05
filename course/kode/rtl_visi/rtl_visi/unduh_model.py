"""
Modul 8 — unduh model deteksi objek SSD MobileNet v2 (COCO) untuk detektor_objek.

    ros2 run rtl_visi unduh_model                  # ke ~/.cache/rtl_visi
    ros2 run rtl_visi unduh_model --folder /lokasi/lain

Model: TensorFlow Object Detection API (Google), lisensi Apache 2.0. Unduhan ±190 MB (sekali
saja); yang disimpan hanya graf beku ±70 MB dan berkas konfigurasi OpenCV (.pbtxt).
"""
import argparse
import hashlib
import os
import shutil
import sys
import tarfile
import tempfile
import urllib.request

NAMA = 'ssd_mobilenet_v2_coco_2018_03_29'
URL_MODEL = f'http://download.tensorflow.org/models/object_detection/{NAMA}.tar.gz'
URL_PBTXT = ('https://raw.githubusercontent.com/opencv/opencv_extra/4.6.0/testdata/dnn/'
             f'{NAMA}.pbtxt')
SHA256 = {
    f'{NAMA}.pb': '2a8d8a89d695842e60d8c6d144181100555563e21acf2fa1e8f561fec5c3c6ad',
    f'{NAMA}.pbtxt': 'cfbecf9447c384403ef5cf695f4cd0bb4840c1312938280350639a9a8e82d303',
}
FOLDER_BAWAAN = os.path.join(os.path.expanduser('~'), '.cache', 'rtl_visi')


def sha256(berkas):
    h = hashlib.sha256()
    with open(berkas, 'rb') as f:
        for potong in iter(lambda: f.read(1 << 20), b''):
            h.update(potong)
    return h.hexdigest()


def sudah_ada(folder):
    return all(os.path.exists(os.path.join(folder, n)) for n in SHA256)


def unduh(url, tujuan):
    print(f'Mengunduh {url}')

    def kemajuan(blok, ukuran_blok, total):
        if total > 0:
            persen = min(100, blok * ukuran_blok * 100 // total)
            print(f'\r  {persen:3d} %  dari {total / 1e6:.0f} MB', end='', flush=True)

    urllib.request.urlretrieve(url, tujuan, kemajuan)
    print()


def main(args=None):
    parser = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    parser.add_argument('--folder', default=FOLDER_BAWAAN)
    opsi = parser.parse_args(args)
    os.makedirs(opsi.folder, exist_ok=True)
    if sudah_ada(opsi.folder):
        print(f'Model sudah ada di {opsi.folder}')
        return 0

    with tempfile.TemporaryDirectory() as sementara:
        arsip = os.path.join(sementara, 'model.tar.gz')
        unduh(URL_MODEL, arsip)
        with tarfile.open(arsip) as tar:
            anggota = tar.getmember(f'{NAMA}/frozen_inference_graph.pb')
            with tar.extractfile(anggota) as sumber, \
                    open(os.path.join(sementara, f'{NAMA}.pb'), 'wb') as tujuan:
                shutil.copyfileobj(sumber, tujuan)
        unduh(URL_PBTXT, os.path.join(sementara, f'{NAMA}.pbtxt'))

        for nama, hash_benar in SHA256.items():
            if sha256(os.path.join(sementara, nama)) != hash_benar:
                print(f'GAGAL: {nama} rusak atau berbeda (SHA-256 tidak cocok). Coba lagi.',
                      file=sys.stderr)
                return 1
            shutil.move(os.path.join(sementara, nama), os.path.join(opsi.folder, nama))
    print(f'Selesai: model tersimpan di {opsi.folder}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
