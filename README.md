# Consulify

Paket demo lokal untuk tugas mata kuliah AI. **Jalur B sudah dapat dijalankan
tanpa GPU, model, atau pustaka eksternal.** Jalur C menyediakan Streamlit dengan
simulasi yang ditandai dan analisis foto dengan tiga model Jalur A.
Ketiga bobot model ikut saat repositori di-clone.

Pengguna bisa mengambil foto lewat kamera atau memilih file, lalu melihat
rekomendasi dan alternatif yang lolos filter. Lihat
[sumber katalog](RULES_AND_SOURCES.md) dan [catatan QA Jalur C](qa/REPORT_JALUR_C.md).

## Mulai dari sini

Di terminal, jalankan perintah ini dari folder repositori:

```powershell
python app/test_rules.py
python app/test_catalog.py
python app/demo_rules.py --acne-level 1
python app/demo_rules.py --acne-level 1 --pregnant
```

Input kondisi pada demo terminal adalah **simulasi**. Produk yang digunakan
secara default adalah katalog asli, bukan fixture fiktif. Untuk menguji fixture
secara sengaja: `python app/demo_rules.py --fixtures`.

## Menjalankan tampilan

Untuk mencoba analisis foto asli pada Windows, pakai Python 3.12 dan
jalankan perintah berikut dari PowerShell:

```powershell
git clone https://github.com/DavidLauda/Consulify.git
cd Consulify
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-models.txt
.\.venv\Scripts\python.exe -m streamlit run app/app.py --server.port 8502
```

Di halaman aplikasi, buka menu mode dan pilih **Model lokal**, lalu klik
**Terapkan**. Untuk mode **Simulasi** saja, cukup pasang `requirements.txt`.

Konfigurasi mengikat server ke `127.0.0.1`, menonaktifkan statistik penggunaan,
dan membatasi foto 10 MB (10.000.000 byte). Buka `http://127.0.0.1:8502` pada laptop yang sama.
File watcher dimatikan; setelah mengubah kode/model, hentikan dan jalankan ulang.

Setelah memasang dependensi, kamu juga bisa menjalankan launcher PowerShell.
Launcher memakai `.venv` proyek jika tersedia.

```powershell
.\run_demo.ps1
```

Gunakan `-Port 8504` jika 8502 sedang dipakai.

Unggah foto close-up dan isi enam pertanyaan. Tombol Analisis aktif setelah ada
unggahan. Uji dengan skenario simulasi yang tersedia. Nomor/model tidak perlu
diganti di kode untuk memicu jerawat tinggi atau flek.

## Isi paket

| File/folder | Kegunaan |
| --- | --- |
| app/rules.py | Aturan, normalisasi bahan/alergi, seleksi, dan alasan penolakan |
| app/products.csv | Katalog skincare dengan INCI, bukti BPOM, dan catatan tinjauan |
| evidence/ | Bukti pencocokan tiap nomor dan daftar kandidat yang perlu ditinjau |
| app/test_rules.py | Unit test, termasuk enam skenario guide dan edge cases |
| app/test_catalog.py | Integrasi memakai katalog produk asli |
| app/app.py | UI Streamlit lokal |
| app/pipeline_dummy.py | Skenario simulasi tetap yang ditandai |
| app/pipeline.py | Inferensi lokal; model hilang tidak berubah diam-diam ke dummy |
| app/model_config.json | Confidence, batas jumlah lesi, kelas flek, cek kualitas |
| run_demo.ps1 | Launcher PowerShell; memilih interpreter dan port demo |
| RULES_AND_SOURCES.md | Sumber, asumsi, kontrak integrasi, dan batasan laporan |
| qa/ | Screenshot, laporan pemeriksaan browser, dan tes kontrak pipeline |

## Integrasi dengan Jalur A

Mode **Model lokal** memuat `acne.pt`, `pigmentation.pt`, dan `skin_type.pt`
dari `app/models/` dan menjalankan inferensi di CPU. Bagian detail analisis
menampilkan kotak jerawat, mask kelas `Pigmentation` saat terdeteksi, serta
prediksi tipe kulit dari foto. Jika model tipe kulit atau flek gagal dimuat,
hasil terkait ditandai belum tersedia.

Metadata ketiga checkpoint tercatat di [folder model](app/models/README.md).
Ambang jumlah lesi mengikuti konfigurasi proyek hingga hasil kalibrasi Jalur A
tersedia. Bobot yang dibundel ditujukan untuk demo akademik Consulify.

## Uji dan presentasi

Uji dasar B hanya memerlukan Python biasa. Tes pipeline perlu Pillow:

```powershell
python -m unittest discover -s app -p 'test_*.py' -v
python qa/test_pipeline.py
```

Alur demo: unggah foto -> hasil simulasi -> centang hamil -> Analisis lagi ->
treatment hilang dan peringatan muncul. Lanjutkan skenario jerawat level tinggi,
alergi niacinamide, kulit sensitif, dan flek. Tunjukkan sumber BPOM/INCI jika
penguji menanyakan alasan produk dipilih.

Screenshot dalam qa memakai gambar sintetis **tanpa wajah**, untuk verifikasi
alur dan layout saja. Ambil screenshot/rekaman baru dengan foto yang disetujui
anggota serta model asli untuk demo akhir.

Lolos filter berarti lolos aturan MVP yang terbatas, bukan jaminan aman secara
medis. Konsentrasi, formulasi lengkap, interaksi obat, dan kecocokan individual
belum dinilai oleh sistem. Baca RULES_AND_SOURCES.md sebelum menyusun klaim laporan.

## Sisa integrasi kelompok

- Jalur A: metrik pada data test dan `severity.csv`.
- Bersama: tinjau kewajaran produk/aturan, uji 10–20 foto berizin secara lokal,
  catat pengamatan kualitatif, atur ambang, dan rekam demo akhir.
- Salin paket dan model ke laptop kedua. Jangan menyebarkan dataset/foto wajah.
