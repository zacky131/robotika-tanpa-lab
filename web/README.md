# Situs web — Lemurion Edubot

Versi web interaktif dari materi gratis (Modul 0–2), dua bahasa: Indonesia (`/id/`) dan
Inggris (`/en/`). Dibangun dengan [Astro](https://astro.build) sebagai situs statis.

## Menjalankan di laptop

Butuh Node.js 20 atau lebih baru.

```bash
cd web
npm install          # sekali saja
npm run dev          # buka http://localhost:4321 — halaman diperbarui otomatis
npm run build        # hasil akhir ke web/dist/
npm run preview      # cek hasil build
```

Untuk mencoba dari HP di Wi-Fi yang sama: `npm run dev -- --host`, lalu buka alamat
`Network` yang tercetak di terminal.

## Dari mana isinya?

| Bagian | Sumber |
|---|---|
| Teks modul | `../course/modul/*.md` — **satu-satunya sumber**; edit di sana, bukan di `web/` |
| Teks latihan | `../course/latihan/*/README.md` |
| Daftar modul, judul EN, ringkasan | `src/lib/kurikulum.ts` |
| Teks antarmuka (tombol, menu) ID/EN | `src/i18n/ui.ts` |
| Tampilan | `src/styles/global.css` |

`src/lib/markdown.ts` mengubah Markdown menjadi halaman: judul + baris "Estimasi/Hasil akhir"
menjadi kepala halaman, tautan relatif diarahkan ke halaman situs atau GitHub, kutipan 💡/⚠️
menjadi kotak tips/peringatan, dan blok kode diberi tombol salin.

## Catatan

- Nama situs: **Lemurion Edubot** (produk Lemurion Robotics). "Lab Robotika Tanpa Lab" adalah nama kursusnya.
- Kontak hanya lewat LinkedIn (`src/components/Contact.astro`), tanpa email, agar tidak banjir spam.
- Progres "modul selesai" hanya disimpan di browser pengguna (`localStorage`), tanpa login.
- Gambar robot di beranda digambar dari ukuran di
  `robotika-tanpa-lab-hardware/mekanik/sarang_lebah/desain.py`.
