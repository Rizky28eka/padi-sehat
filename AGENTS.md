# AGENTS.md: Padi Sehat

Ikuti aturan di `../../AGENTS.md`. Berkas ini hanya memuat yang khusus untuk produk ini dan tidak boleh bertentangan dengan aturan root.

## Model

Satu pemesan per instalasi, bukan multi-tenant. Penyesuaian oleh pemesan lewat konfigurasi (nama, logo, warna, isi).

## Aturan khusus produk

- Jangan menulis angka akurasi, recall, F1, latensi, atau ukuran model di dokumen sebelum diukur; tulis sebagai yang akan diukur.
- Dataset, bobot model, dan hasil percobaan (`data/`, `mlruns/`, `*.pt`, `*.tflite`) tidak di-commit. Dataset hanya dipakai bila sumber dan lisensinya tercatat di kartu data.
- Dependensi pelatihan berat (PyTorch, MLflow, TensorFlow) tetap di extras opsional pada `training/pyproject.toml`; tes ringan harus lulus tanpanya.
- Aplikasi tidak memberi dosis atau merek pestisida, dan model bukan satu-satunya jalur (selalu ada panduan gejala).
- Aplikasi Android belum dibangun di mesin tanpa Android SDK; jangan menyatakannya sudah dibangun atau diuji sebelum `./gradlew assembleDebug` berhasil dijalankan.

## Pertanyaan terbuka

(Kosong. Tulis di sini bila ada keputusan produk atau keamanan yang tidak bisa dipastikan.)
