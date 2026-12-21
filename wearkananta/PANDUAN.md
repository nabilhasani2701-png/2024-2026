# PANDUAN LENGKAP — Aplikasi wearkananta (Kas Santri Putra & Putri)

Aplikasi kas untuk HP Android, dibuat dengan **Python + Flet** dan dikerjakan di **VS Code**.
Hasil akhirnya adalah satu file **`.apk`** yang bisa dikirim lewat WhatsApp/Google Drive lalu dipasang di HP.

> Catatan jujur: kode dan logika hitung kas sudah diuji otomatis (7 tes lolos, semua halaman dijalankan
> dengan simulasi). Namun pembuatan `.apk` butuh Android SDK yang harus dijalankan di komputer Anda
> (atau lewat GitHub, Cara B). Jika ada pesan error saat build, lihat bagian **Masalah Umum** di bawah.

---

## 1. Fitur (versi 2.0 — tema cokelat elegan)

| Menu | Isi |
|---|---|
| **Beranda** | Sapaan sesuai waktu + nama lembaga, kartu total kas dengan **kilau emas** dan angka hitung naik, peringatan **santri belum bayar bulan ini**, kartu terpisah **Putra** (biru) dan **Putri** (merah muda) dengan bar target, bar **batas pengeluaran bulanan**, ikon piala berdenyut saat target tercapai, 5 catatan terbaru |
| **Kas** | Pemasukan & pengeluaran lengkap dengan keterangan dan **kategori**. **Pencarian**, filter Putra/Putri, Pemasukan/Pengeluaran, dan periode (Semua / Bulan ini / Bulan lalu). Ubah & hapus |
| **Santri** | Daftar nama putra/putri, jumlah kas tiap santri, **status Lunas / Kurang** bulan ini, pencarian, filter Belum bayar / Lunas, tombol bayar cepat, dan **Kartu Kas Santri** (status 6 bulan + riwayat bayar) |
| **Grafik** | **Lingkaran** Putra vs Putri, **donat per kategori**, **balok**, **garis** tren 6 bulan, dan tabel **Rekap Bulanan** |
| **Setelan** | Profil lembaga & bendahara, **mode Terang Krem / Gelap Espresso**, **galeri wallpaper** (8 warna cokelat + foto sendiri), transparansi kartu, animasi gelembung emas, target, batas pengeluaran, saldo awal, kas standar, **PIN kunci**, salin laporan WhatsApp / CSV Excel / cadangan |

Animasi: layar pembuka dengan cincin emas, transisi halaman, kartu muncul memantul bertahap, angka menghitung naik, bar terisi pelan, kilau emas menyapu kartu total, gelembung emas melayang di latar, getar saat PIN salah.

Data tersimpan di HP (offline, tanpa internet).

---

## 2. Isi folder proyek

```
wearkananta/
├─ pyproject.toml            ← nama, versi, dan pengaturan build
├─ PANDUAN.md                ← file ini
├─ src/
│  ├─ main.py                ← tampilan, animasi, grafik
│  ├─ theme.py               ← palet cokelat & daftar wallpaper
│  ├─ data_store.py          ← logika hitung kas & penyimpanan
│  └─ assets/
│     ├─ icon.png            ← ikon aplikasi (dari logo Arkananta)
│     └─ logo.png            ← logo layar pembuka
├─ tests/test_data_store.py  ← tes otomatis
└─ .github/workflows/build-apk.yml   ← build APK otomatis di GitHub (opsional)
```

---

## 3. Persiapan di komputer (sekali saja)

Panduan ini untuk **Windows** (di macOS/Linux langkahnya sama, hanya perintah aktivasi venv berbeda).

1. **Python 3.12** — unduh dari <https://www.python.org/downloads/>. Saat memasang, **centang "Add python.exe to PATH"**.
2. **VS Code** — <https://code.visualstudio.com/>. Pasang ekstensi **Python** (Microsoft) dari menu Extensions.
3. **Android Studio** — <https://developer.android.com/studio>. Pasang lalu buka sekali sampai selesai
   mengunduh komponen. Ini menyediakan **Android SDK** dan **JDK** yang dibutuhkan untuk membuat APK.
   (Jika tidak mau memasang Android Studio, pakai **Cara B / GitHub** di bagian 6.)
4. **Windows saja:** aktifkan **Developer Mode** (Settings → System → For developers → Developer Mode **On**).
   Flutter (mesin di balik Flet) membutuhkannya untuk proses build.

---

## 4. Membuka & menjalankan proyek di VS Code

1. Ekstrak `wearkananta-proyek.zip` ke folder **dengan alur pendek**, misalnya `C:\wearkananta`
   (alur panjang sering membuat build Windows gagal).
2. VS Code → **File → Open Folder…** → pilih folder `wearkananta`.
3. Buka terminal: **Terminal → New Terminal**, lalu jalankan satu per satu:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\activate
pip install "flet[all]==0.28.3"
```

> Jika muncul error *"running scripts is disabled"*, jalankan dulu:
> `Set-ExecutionPolicy -Scope Process Bypass` lalu ulangi `.venv\Scripts\activate`.
> Di macOS/Linux: `python3 -m venv .venv` lalu `source .venv/bin/activate`.

4. Pilih interpreter: tekan **Ctrl+Shift+P** → ketik *Python: Select Interpreter* → pilih yang ada `.venv`.
5. **Coba jalankan di komputer** (tampil seukuran layar HP):

```powershell
flet run src/main.py
```

Jendela aplikasi akan terbuka. Setiap Anda menyimpan perubahan kode, aplikasi otomatis memuat ulang.

6. (Opsional) Jalankan tes logika kas:

```powershell
python -m unittest discover -s tests -v
```

### Mencoba langsung di HP tanpa membuat APK
Pasang aplikasi **Flet** dari Google Play Store di HP, lalu di terminal jalankan `flet run --android`.
Pindai kode QR yang muncul (HP dan komputer harus di Wi-Fi yang sama).

---

## 5. Cara A — Membuat APK di komputer sendiri

Pastikan Android Studio sudah terpasang (bagian 3), lalu di terminal VS Code (venv aktif):

```powershell
flet build apk
```

- Proses pertama **lama (10–30 menit)** dan butuh internet, karena mengunduh Flutter dan komponen Android.
  Jika diminta menyetujui pemasangan komponen (Flutter/Android SDK), ketik **y**.
- Hasil: file APK ada di folder **`build/apk/`** (misalnya `build/apk/wearkananta.apk`).
- Tambahan opsi bila ingin APK lebih kecil: `flet build apk --split-per-abi`
  (menghasilkan beberapa APK; untuk HP modern pakai yang berakhiran `arm64-v8a`).

## 6. Cara B — Membuat APK lewat GitHub (tanpa memasang Android SDK)

1. Buat akun di <https://github.com> lalu **New repository** (boleh *Private*).
2. Unggah seluruh isi folder proyek (termasuk folder `.github`). Cara mudah: **Add file → Upload files**,
   atau pakai Git di VS Code.
3. Buka tab **Actions** → pilih **Build APK wearkananta** → klik **Run workflow**.
4. Tunggu ±15 menit sampai hijau, buka hasil run-nya, lalu unduh **wearkananta-apk** di bagian *Artifacts*
   (berupa zip berisi APK).

---

## 7. Memasang dan membagikan aplikasi

**Membagikan:** kirim file `.apk` lewat **Google Drive** (paling aman, kirim tautannya), Telegram, atau WhatsApp
(jika WhatsApp menolak `.apk`, ubah dulu nama file menjadi `wearkananta.zip`, lalu penerima mengembalikannya
menjadi `.apk`).

**Memasang di HP Android:**
1. Salin/unduh file `.apk` ke HP, lalu ketuk file tersebut.
2. Jika muncul *"Pemasangan dari sumber tidak dikenal diblokir"*, ketuk **Setelan** → izinkan untuk aplikasi
   yang Anda pakai membuka file (Chrome / File Saya / WhatsApp), lalu kembali dan ketuk **Pasang**.
3. Jika Google Play Protect memperingatkan, pilih **Tetap pasang** (karena aplikasi ini bukan dari Play Store).
4. Buka **wearkananta** dari layar utama. Ikonnya adalah logo Arkananta.

> Aplikasi ini untuk **Android**. iPhone tidak bisa memasang APK (butuh Mac & akun developer Apple).

**Penting saat memperbarui aplikasi:** APK versi baru yang dibuat di komputer/akun **berbeda** memakai kunci
tanda tangan berbeda, sehingga HP menolak menimpanya, dan Anda harus menghapus aplikasi lama (**data ikut hilang**).
Karena itu: **buat cadangan dulu** (lihat bagian 8.6) dan selalu build dari komputer yang sama.

---

## 8. Cara menggunakan aplikasi

Urutan yang disarankan saat pertama kali dipakai:

### 8.1 Atur target & kas standar → menu **Setelan**
- Isi **Target kas Santri Putra** dan **Putri** (misal Rp 5.000.000), ketuk **Simpan target**.
- Isi **Kas standar per santri** (misal Putra Rp 10.000, Putri Rp 10.000), ketuk **Simpan**.
  Angka ini terisi otomatis saat Anda menambah santri baru.
- Tombol **Terapkan ke semua Putra/Putri** mengganti jumlah kas *semua* santri sekaligus.

### 8.1b Tampilan, wallpaper, dan PIN → menu **Setelan**
- **Mode warna**: Terang Krem atau Gelap Espresso.
- **Pilih wallpaper**: ketuk salah satu dari 8 wallpaper cokelat, atau **Foto saya** untuk memakai foto dari galeri HP
  (maks 6 MB; atur seberapa gelap fotonya dengan slider). Wallpaper berganti dengan efek pudar.
- **Transparansi kartu** dan saklar **Animasi gelembung emas** bisa diatur sesuai selera atau untuk menghemat baterai.
- **Keamanan → PIN**: atur PIN 4 angka; aplikasi meminta PIN setiap dibuka. PIN tidak ikut tersalin di cadangan.
  Jika lupa PIN, satu-satunya jalan adalah menghapus data aplikasi (Setelan HP → Aplikasi → wearkananta → Hapus data),
  jadi catat PIN dan buat cadangan.
- **Target & Anggaran**: target kas, **batas pengeluaran per bulan** (bar Beranda berubah kuning/merah mendekati batas),
  dan **saldo awal** bila kas sudah punya uang sebelum memakai aplikasi.

### 8.2 Isi daftar nama santri → menu **Santri**
1. Pilih tab **Putra** atau **Putri** di atas.
2. Ketuk **Santri Baru**, isi **nama**, pilih **Santri Putra / Putri**, isi **jumlah kas**, ketuk **Simpan**.
3. Titik tiga (⋮) di tiap santri: **Ubah** (ganti nama / jumlah kas) atau **Hapus**.
   Riwayat kas santri yang dihapus tetap tersimpan.

### 8.3 Mencatat pemasukan (santri bayar kas)
- Di daftar santri, ketuk ikon **uang hijau** di samping nama → form terbuka dengan nama, jumlah, dan
  keterangan sudah terisi. Ubah jumlah bila perlu (misal bayar sebagian), lalu **Simpan**.
- Atau lewat tombol **Catat Kas** (Beranda / Kas).

### 8.4 Mencatat pemasukan lain atau pengeluaran → tombol **Catat Kas**
1. Pilih **Santri Putra** atau **Santri Putri** (inilah pembeda kas putra dan putri).
2. Pilih **Pemasukan** atau **Pengeluaran**.
3. (Opsional) pilih nama santri bila pemasukan dari santri tertentu.
4. Isi **Jumlah**, **Keterangan** (contoh: *Beli sapu*, *Infak Jumat*), dan ketuk tanggal bila bukan hari ini.
5. **Simpan**.

### 8.4b Kategori, pencarian, dan kartu santri
- Saat mencatat, pilih **kategori** (Iuran Kas, Konsumsi, Perlengkapan, dst.); dipakai di grafik donat dan laporan.
- Di menu **Kas** dan **Santri**, ketik di kotak cari untuk menyaring langsung.
- Ketuk kartu santri untuk membuka **Kartu Kas Santri**: lingkaran hijau = lunas, abu-abu = belum, 6 bulan terakhir.
- Peringatan di Beranda "santri belum bayar" bisa diketuk untuk langsung melihat daftar yang belum bayar.

### 8.5 Melihat data & grafik
- **Beranda**: total gabungan seluruh santri, plus kartu Putra dan Putri terpisah dengan bar target.
- **Kas**: seluruh catatan dengan keterangan; gunakan filter Putra/Putri dan Pemasukan/Pengeluaran.
  Garis warna di kiri tiap catatan: **biru = Putra, merah muda = Putri**. Ketuk ⋮ untuk ubah/hapus.
- **Grafik**: lingkaran, balok, garis. Sentuh bagian grafik untuk melihat nilainya.

### 8.6 Laporan & cadangan → menu **Setelan**
- **Salin laporan (untuk WhatsApp)**: menyalin ringkasan total Putra, Putri, gabungan, dan rincian tiap
  catatan beserta keterangannya. Lalu tempel di WhatsApp.
- **Salin cadangan data**: menyalin seluruh data sebagai teks. Tempel dan simpan di *Catatan Saya*/WhatsApp
  sendiri. Untuk memulihkan (misal HP baru): tempel kode di kotak **Pulihkan dari cadangan**.
  **Lakukan cadangan rutin**, terutama sebelum memasang versi APK baru.

---

## 9. Mengubah aplikasi (untuk yang ingin mengembangkan)

| Ingin mengubah | Lokasi |
|---|---|
| Ikon aplikasi | Ganti `src/assets/icon.png` (persegi, min. 512 px, disarankan 1024 px), build ulang |
| Logo layar pembuka | `src/assets/logo.png` |
| Warna & wallpaper | `src/theme.py` (palet `set_palet`, daftar `WALLPAPERS`, `C_PUTRA`, `C_PUTRI`) |
| Nama aplikasi di HP | `product` di `pyproject.toml` |
| Nomor versi | `version` di `pyproject.toml` (naikkan setiap rilis baru) |
| Aturan hitung | `src/data_store.py` (ada tes di `tests/`) |

Penting: **jangan** mengubah versi Flet (`flet==0.28.3`) tanpa menguji ulang. Flet versi lebih baru
memiliki perubahan perintah sehingga kode ini perlu penyesuaian.

---

## 10. Masalah umum

| Gejala | Solusi |
|---|---|
| `flet` tidak dikenali | Venv belum aktif. Jalankan `.venv\Scripts\activate` di terminal VS Code |
| `flet build apk` gagal soal *Android SDK / licenses* | Buka Android Studio → SDK Manager → pasang *Command-line Tools*, lalu jalankan `flutter doctor --android-licenses` (jika ada) atau gunakan **Cara B (GitHub)** |
| Error *symlink / Developer Mode* di Windows | Aktifkan **Developer Mode** (bagian 3 poin 4) |
| Build error karena alur folder terlalu panjang | Pindahkan proyek ke `C:\wearkananta` |
| Error saat build soal `main.py` tidak ditemukan | Pastikan perintah dijalankan dari folder `wearkananta` (yang berisi `pyproject.toml`) |
| APK tidak bisa dipasang: *aplikasi tidak terpasang* | Hapus versi lama lebih dulu (cadangkan data dulu) |
| Layar putih lama saat dibuka pertama kali | Normal pada pembukaan pertama; berikutnya lebih cepat |
| Foto wallpaper tidak mau terpasang | Pakai foto lebih kecil (maks 6 MB) dan beri izin akses foto bila diminta. Fitur ini belum bisa saya uji di HP asli |
| HP terasa berat / baterai boros | Matikan **Animasi gelembung emas** dan naikkan transparansi kartu di Setelan |
| Data hilang setelah uninstall | Data ikut terhapus saat aplikasi dihapus. Gunakan fitur cadangan |

Dokumentasi resmi pembuatan APK dengan Flet: <https://flet.dev/docs/publish/android>
