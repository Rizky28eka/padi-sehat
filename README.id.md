<div align="right">

[English](README.md) · **Bahasa Indonesia**

</div>

# Padi Sehat: deteksi penyakit daun padi dari foto, bekerja tanpa internet

[![PyTorch](https://img.shields.io/badge/PyTorch-EE4C2C?style=flat-square&logo=pytorch&logoColor=white)](#tech-stack)
[![TensorFlow](https://img.shields.io/badge/TensorFlow-FF6F00?style=flat-square&logo=tensorflow&logoColor=white)](#tech-stack)
[![Kotlin](https://img.shields.io/badge/Kotlin-7F52FF?style=flat-square&logo=kotlin&logoColor=white)](#tech-stack)
[![Jetpack Compose](https://img.shields.io/badge/Jetpack_Compose-4285F4?style=flat-square&logo=jetpackcompose&logoColor=white)](#tech-stack)
[![SQLite](https://img.shields.io/badge/SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white)](#tech-stack)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)](#tech-stack)

Padi Sehat mengenali penyakit padi dari foto selembar daun, menampilkan tingkat keyakinannya dengan jujur, dan memberi saran penanganan langkah pertama. Model berjalan **di ponsel** karena sawah sering tanpa sinyal; saat keyakinan rendah, aplikasi tidak menebak, melainkan meminta foto baru dan menawarkan panduan gejala manual. Dibuat sebagai proyek skripsi pengenalan citra yang utuh: data, model, evaluasi, dan aplikasi.

**Bentuk produk:** pipeline AI (pelatihan dan evaluasi model), aplikasi ponsel untuk petani, dan API kecil yang menerima koreksi dan menyajikan versi model.

## Daftar isi

- [Latar belakang](#latar-belakang)
- [Peran dan hak akses](#peran-dan-hak-akses)
- [Fitur](#fitur)
- [Manfaat](#manfaat)
- [Referensi desain](#referensi-desain)
- [Arsitektur](#arsitektur)
- [Tech stack](#tech-stack)
- [Model data](#model-data)
- [Alur utama](#alur-utama)
- [Keamanan dan keandalan](#keamanan-dan-keandalan)
- [Pengujian](#pengujian)
- [Fase pengembangan](#fase-pengembangan)
- [Penyesuaian](#penyesuaian)
- [Status](#status)
- [Memulai](#memulai)
- [Penulis](#penulis)

## Latar belakang

Petani sering baru mengenali penyakit seperti blast, hawar daun bakteri, dan bercak coklat setelah terlambat, sehingga penanganannya keliru atau tertunda, sementara penyuluh jumlahnya sedikit. Mahasiswa butuh proyek klasifikasi citra yang jujur: evaluasi per kelas, bukan satu angka akurasi.

Penyakit padi punya gejala visual khas dan dataset publik tersedia. Model ringan bisa berjalan di ponsel murah, dan perbandingan arsitektur plus analisis galat menjadi bahan skripsi yang kuat. Setiap metrik di proyek ini (akurasi, recall, latensi, ukuran) adalah sesuatu yang **akan diukur**; tidak ada yang diklaim sebelumnya.

## Peran dan hak akses

Satu pemesan per instalasi, bukan multi-tenant. Peran adalah kontrol akses di dalam satu organisasi (misalnya kelompok tani atau program penelitian) dan ditegakkan di server. Menyembunyikan menu di aplikasi bukan kontrol akses.

| Peran | Siapa | Boleh | Tidak boleh |
| --- | --- | --- | --- |
| **Petani** | Orang yang memotret daun | Memotret, melihat hasil dan kartu penyakit, menyimpan riwayat per petak, menambah catatan, mengajukan koreksi dan menyetujui foto koreksi dibagikan | Melihat riwayat petani lain, mengubah kartu penyakit, mengubah model atau ambang |
| **Penyuluh** | Petugas penyuluh lapangan | Meninjau koreksi, menerima atau menolaknya dengan alasan, mengubah teks kartu penyakit dan rujukan, melihat daftar diagnosis petani yang ditugaskan kepadanya | Merilis model, mengubah ambang keyakinan, mengelola pengguna |
| **Admin** | Orang yang mengelola instalasi (mahasiswa atau pemesan) | Mengelola pengguna dan penugasan, menyetujui dan merilis versi model, memulihkan versi, mengatur ambang keyakinan, mengekspor data latih, membaca log audit | Menghapus log audit atau mengubah diagnosis yang sudah dibuat |

Aksi sensitif (menerima koreksi ke data latih, merilis atau memulihkan model, mengubah ambang, mengekspor data) memerlukan peran admin atau penyuluh dan masuk log audit: siapa, apa, mengapa, dan kapan.

## Fitur

**Pengenalan penyakit**
- Pengambilan foto terpandu (jarak, cahaya, satu daun) dan pemeriksaan kualitas (buram, terlalu gelap, daun tidak ditemukan) sebelum inferensi; foto buruk mendapat petunjuk spesifik, misalnya "dekatkan" atau "tambah cahaya".
- Tiga tebakan teratas dengan skor; ambang keyakinan menentukan hasil "tidak yakin" tanpa nama penyakit. Daun sehat adalah kelas tersendiri, sehingga "sehat" adalah hasil, bukan ketiadaan hasil.
- Foto benda yang bukan daun padi harus berakhir "tidak yakin" atau "daun tidak ditemukan", bukan nama penyakit; perilaku ini diukur dengan foto uji di luar distribusi.
- Penjelasan visual (Grad-CAM) yang menandai bagian daun yang memengaruhi keputusan.
- Jalur tanpa AI: panduan gejala berupa pohon pertanyaan (warna, bentuk bercak, posisi) yang tetap berfungsi bila model gagal dimuat atau pengguna menolak izin kamera.

**Penanganan dan riwayat**
- Kartu penyakit: gejala, penyebab umum, dan penanganan langkah pertama dari rujukan yang tercatat. Aplikasi tidak memberi dosis atau merek pestisida, dan tiap kartu mencantumkan sumbernya.
- Riwayat diagnosis per petak, dengan catatan petani, tanggal, label lokasi, dan foto; riwayat disimpan di ponsel dan disinkronkan saat ada jaringan.
- Petani dapat mengoreksi hasil; koreksi masuk antrean pelatihan ulang hanya setelah penyuluh meninjaunya dan petani setuju membagikan foto.
- Foto ulang petak yang sama dapat dibandingkan dengan foto sebelumnya untuk melihat apakah gejala menyebar, sebagai catatan dan foto berdampingan, bukan klaim otomatis.

**Offline dan sinkron**
- Semua yang dibutuhkan untuk mendiagnosis ada di ponsel: model, kartu penyakit, dan panduan gejala; tidak ada fitur pengenalan yang butuh jaringan.
- Sinkron berupa antrean koreksi dan riwayat; tiap entri punya id unik, sehingga unggahan berulang tidak menggandakan.
- Versi model baru diunduh hanya lewat Wi-Fi kecuali pengguna mengizinkan data seluler, diverifikasi dengan checksum sebelum dipakai, dan versi sebelumnya tetap terpasang sampai yang baru berhasil dimuat.
- Bila model gagal dimuat, aplikasi kembali ke versi sebelumnya, lalu ke panduan gejala saja, dan memberi tahu pengguna.

**Pelatihan dan evaluasi (untuk skripsi)**
- Data dipisah menurut sumber foto agar data latih dan uji tidak bocor, dan foto yang nyaris kembar dikelompokkan sebelum pemisahan.
- Perbandingan beberapa arsitektur ringan dengan presisi, recall, dan F1 per kelas serta confusion matrix.
- Uji ketahanan: foto buram, cahaya redup, latar berbeda dari data latih.
- Kuantisasi dan pengukuran ukuran, latensi, dan penurunan akurasi, serta pemeriksaan bahwa model di ponsel menghasilkan keluaran setara dengan model asli.
- Setiap percobaan dicatat di MLflow beserta konfigurasi dan seed-nya agar bisa diulang.

**Pengelolaan model**
- Versi model dengan catatan evaluasi; hanya versi yang disetujui yang bisa dirilis, dan rilis bisa dipulihkan.
- Ambang keyakinan adalah konfigurasi di server dan bisa berubah tanpa memperbarui aplikasi.
- Kartu data mencatat sumber dan lisensi setiap dataset yang dipakai; data tanpa lisensi jelas tidak dipakai.

**Paket dokumentasi skripsi:** kartu data (sumber dan lisensi dataset), protokol pelatihan, tabel evaluasi, dan analisis galat.

## Manfaat

**Untuk mahasiswa (penulis skripsi):** proyek klasifikasi citra utuh dengan evaluasi jujur dan aplikasi yang berfungsi di lapangan.

**Untuk pengguna akhir:** tebakan penyakit yang cepat tanpa internet, dengan ketidakpastian diakui dan jalur manual saat model ragu.

## Referensi desain

Mengikuti `../../refrensi-design/mobile/mobile-furnivo-furniture-store.png`. Isi gambar: layar sambutan dengan foto penuh di atas latar hijau pastel, judul besar, dan tombol putih lebar ("Explore"); katalog "Discover products" dengan judul tebal, ikon cari dan filter, chip kategori (yang aktif hitam), kartu produk dua kolom di atas putih dengan tombol panah bulat hitam dan titik warna; bilah bawah melayang berbentuk pil; serta layar detail dengan harga di kiri atas, foto besar, deretan gambar kecil, deskripsi abu-abu, dan tombol pil hitam lebar ("Add to cart"). Yang dipinjam: latar hijau pastel yang cocok dengan tema padi; layar kamera dan hasil dengan satu tombol pil hitam lebar ("Simpan diagnosis"); katalog kartu penyakit dua kolom dengan chip kategori (jamur, bakteri, hama, sehat) dan tombol panah bulat; layar detail penyakit dengan foto besar, gambar kecil contoh gejala, dan deskripsi; bilah bawah pil melayang berisi Pindai, Penyakit, Riwayat, dan Profil. Acuan gaya, bukan salinan.

## Arsitektur

```mermaid
flowchart LR
    A["Foto"] --> B["Pemeriksaan kualitas"] --> C["Model TFLite<br/>di ponsel"]
    C --> D["Hasil + Grad-CAM"]
    C -- "tidak yakin" --> E["Panduan gejala"]
    D --> F["Room (SQLite)"] -- "sinkron" --> G["FastAPI"] --> H[("PostgreSQL")]
    H -- "koreksi yang ditinjau" --> I["Pelatihan ulang<br/>PyTorch + MLflow"]
    I -- "versi model baru" --> G
```

## Tech stack

Model harus berjalan di ponsel Android murah tanpa jaringan, sedangkan pelatihan membutuhkan ekosistem riset Python.

| Lapisan | Teknologi | Alasan |
| --- | --- | --- |
| Pelatihan | PyTorch dengan MobileNetV3 dan EfficientNet-Lite sebagai pembanding | Arsitektur ringan yang muat di ponsel dan mudah dibandingkan. |
| Eksperimen | MLflow | Setiap percobaan tercatat dan bisa diulang. |
| Penjelasan model | Grad-CAM | Menunjukkan bagian gambar yang dipakai model. |
| Format model | TensorFlow Lite hasil ekspor, kuantisasi int8 | Ukuran kecil dan cepat di CPU ponsel. |
| Aplikasi | Kotlin dengan Jetpack Compose | Akses kamera langsung dan inferensi lokal, ukuran aplikasi kecil. |
| Penyimpanan lokal | Room (SQLite) | Riwayat dan antrean sinkron tersedia offline. |
| Backend | Python dengan FastAPI | Menerima koreksi dan menyajikan model baru; satu bahasa dengan pelatihan. |
| Database | PostgreSQL, satu database per pemesan | Riwayat, koreksi, dan versi model. Bukan multi-tenant. |

## Model data

User, Assignment, Plot, Photo, Diagnosis, Guess, Correction, ConsentRecord, DiseaseCard, Reference, ModelVersion, ModelEvaluation, TrainingData, DataSource, Configuration, AuditLog.

## Alur utama

- **Diagnosis:** ambil foto, periksa kualitas (ulang bila buruk), inferensi; bila skor di atas ambang tampilkan hasil, bila tidak tampilkan "tidak yakin" dan tawarkan panduan gejala; simpan ke riwayat; sinkron. Bila model tidak bisa dimuat, langsung ke panduan gejala.
- **Koreksi:** `diajukan`, `ditinjau` oleh penyuluh, `diterima` atau `ditolak` dengan alasan, lalu `masuk data latih` (hanya dengan persetujuan petani).
- **Model:** `dilatih`, `dievaluasi`, `disetujui`, `dirilis`, dengan cabang `dipulihkan`; di ponsel `diunduh`, `diverifikasi`, `aktif`, dengan versi sebelumnya dipertahankan sampai yang baru berhasil dimuat.
- **Sinkron:** `antre`, `terkirim`, `diakui`; unggahan ganda diabaikan berdasarkan id-nya.

## Keamanan dan keandalan

- Foto diproses di ponsel; hanya foto yang dikoreksi dan disetujui petani untuk dibagikan yang dikirim ke server.
- Keluaran model divalidasi skema; model tidak pernah menjadi satu-satunya jalur, dan saran pestisida tidak dibuat oleh model.
- Tidak ada data pribadi yang dikirim ke layanan AI pihak ketiga, dan tidak ada ke layanan AI tier gratis.
- Rilis model ditandatangani dan bisa dipulihkan; ambang keyakinan bisa berubah tanpa memperbarui aplikasi.
- Kontrol akses diperiksa di server pada setiap permintaan; log audit hanya bisa ditambah.
- Cadangan database harian dengan uji pemulihan.

## Pengujian

- Evaluasi per kelas pada data uji yang dipisah menurut sumber; angka dilaporkan apa adanya setelah diukur dan belum ada satu pun.
- Uji ketahanan (buram, gelap, latar asing) dan foto di luar distribusi (bukan daun padi).
- Kesetaraan keluaran antara model asli dan model kuantisasi di ponsel.
- Latensi dan memori di ponsel kelas bawah, serta perilaku saat model gagal dimuat.
- Uji sinkron offline: koneksi putus di tengah unggah dan unggahan berulang.
- Uji hak akses untuk setiap peran terhadap setiap endpoint sensitif.
- Uji bahwa model yang dipulihkan benar-benar yang disajikan.

## Fase pengembangan

1. Kumpulkan dan bersihkan dataset, latih model dasar, dan tetapkan evaluasi.
2. Bandingkan arsitektur, kuantisasi, dan analisis galat.
3. Aplikasi ponsel dengan inferensi lokal dan panduan gejala.
4. Sinkron, koreksi, dan pelatihan ulang.

## Penyesuaian

Daftar penyakit, ambang keyakinan, teks kartu penyakit, nama, logo, dan warna, lewat konfigurasi. Satu pemesan per instalasi, bukan multi-tenant.

## Status

Kerangka proyek sudah terpasang: layanan FastAPI (`backend/`) dengan endpoint health, kerangka pipeline pelatihan (`training/`: pemuat konfigurasi dan tes, dependensi berat sebagai extras opsional), proyek Android (`android/`, Kotlin, Jetpack Compose) dengan layar placeholder, tes awal dan lint yang lulus untuk bagian Python, dan CI. **Aplikasi Android belum dibangun dan belum diuji di mesin penulis karena Android SDK tidak terpasang di sana;** job CI yang membangunnya. Fitur belum diimplementasikan, dan belum ada dataset, model, atau angka akurasi.

## Memulai

### Prasyarat

- Python 3.11+ (backend dan kerangka pelatihan)
- JDK 17+ dan Android SDK (aplikasi Android, tidak wajib untuk bagian Python)

### 1. Backend (API)

Sudah diuji dari salinan bersih.

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env       # isi nilainya; jangan commit .env
uvicorn app.main:app --reload   # http://127.0.0.1:8000  (cek kesehatan: /health)
```

### 2. Kerangka pelatihan

Sudah diuji dari salinan bersih. Extras pelatihan (PyTorch, MLflow, dan sebagainya) besar dan baru dipasang saat dibutuhkan: `pip install -e ".[train]"`.

```bash
cd training
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

### 3. Aplikasi Android

Belum dibangun dan belum diuji di mesin ini (tanpa Android SDK). Dengan SDK terpasang:

```bash
cd android
./gradlew assembleDebug
```

### Tes

```bash
cd backend && ruff check . && pytest
cd training && ruff check . && pytest
```

### Penerapan

Jalankan API dengan Uvicorn di belakang Nginx dengan database PostgreSQL. Kontainerisasi dibuat manual di VPS dan bukan bagian repositori ini.

## Penulis

**Rizky Eka Haryadi**  
[GitHub](https://github.com/Rizky28eka) · [LinkedIn](https://www.linkedin.com/in/rizky28eka/) · [Portfolio](https://heyeka.io)
