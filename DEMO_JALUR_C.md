# Demo Jalur C — 25 Oktober 2026 (WIB)

Jalur C siap untuk **demo simulasi lokal**: unggah satu JPG/PNG, isi enam
pertanyaan, lalu tekan Analisis. Simulasi memakai angka tetap, tidak membaca
kondisi kulit dari foto. Belum ada bobot `.pt` atau pengujian akurasi model.

## Menjalankan demo lokal

Server hasil pekerjaan ini berjalan di **http://127.0.0.1:8502**. Port 8501
tidak dihentikan atau diubah. Bila perlu menjalankan ulang:

```powershell
.\run_demo.ps1
```

Jalankan perintah dari folder repositori setelah membuat `.venv` dan
memasang requirements.txt sesuai README. Bila kebijakan
PowerShell membatasi skrip, gunakan perintah `python -m streamlit run app/app.py
--server.port 8502` dari environment tersebut.

File watcher dimatikan. Setelah kode atau bobot berubah, jalankan ulang server.
Jika port dipakai, pilih port kosong lain. Di komputer lain, ikuti instalasi
environment pada README.md. Aplikasi terikat ke loopback; viewport ponsel dalam
QA merupakan emulasi browser, bukan koneksi dari ponsel fisik.

## Alur presentasi sekitar lima menit

1. Pilih **Simulasi**. Tunjukkan peringatan sebelum unggah. Tanpa unggahan,
   tombol Analisis nonaktif. Untuk latihan alur, gunakan
   `qa/fixtures/synthetic.png`, gambar geometris yang **bukan wajah**.
2. Unggah gambar, isi kondisi kulit, usia 18–100, hamil, menyusui, sensitif,
   dan alergi yang diketahui. Hasil rekomendasi mengikuti tipe kulit dari
   kuesioner. Klik Analisis setiap selesai mengubah jawaban.
3. Jelaskan bahwa angka pada hasil adalah **simulasi**. Perlihatkan rutinitas,
   alasan pemilihan, tautan INCI/BPOM, dan alasan produk disisihkan.
   Metadata katalog adalah snapshot, bukan pencarian BPOM saat runtime.
4. Centang hamil atau menyusui dan Analisis lagi. Slot treatment ditunda oleh
   kebijakan proyek. Uji sensitif, alergi niacinamide, dan jerawat level tinggi.
5. Pilih **Flek di atas ambang**, lalu **Model opsional belum tersedia**.
   Hasil parsial menampilkan `Belum tersedia`, bukan `0%`. Prediksi tipe kulit
   opsional tidak mengganti jawaban kuesioner.
6. Uji foto gelap/kecil/rusak dari `qa/fixtures/`. Pesan gagal memberi langkah
   pemulihan; hasil lama tidak ditampilkan setelah analisis gagal.
7. Pilih **Model lokal**. Selama `acne.pt` belum ada, aplikasi menampilkan
   kegagalan yang jelas dan tidak berpindah ke simulasi secara diam-diam.

Untuk memperlihatkan keadaan tanpa kandidat pembersih, isi alergi `aqua`
**sebagai input uji**, lalu periksa pesan pada slot tersebut. Jangan mengartikan
input uji ini sebagai klaim mengenai alergi pengguna.

## Operasi keyboard

Gunakan Tab/Shift+Tab untuk berpindah kontrol. Browse files dapat dibuka dengan
Enter. Dropdown dibuka dengan ArrowDown, lalu gunakan panah dan Enter untuk
memilih. Usia dapat diketik atau diubah dengan ArrowUp/ArrowDown. Checkbox
diubah dengan Space, kemudian tombol Analisis diaktifkan dengan Enter.
Indikator fokus terlihat. Tombol tambahan usia dan toolbar pengembang yang
tanpa nama aksesibel disembunyikan; input usia tetap dapat dioperasikan.

Lima pengulangan Space di viewport 390x844 berhasil, diikuti submit dengan
keyboard yang benar-benar mengirim centang hamil dan teks alergi ke Jalur B.
Kegagalan lama tidak terulang. Penyebab run lama tidak dapat dibuktikan setelah
interupsi; skrip lama berisiko membaca state sebelum rerun selesai. Skrip baru
menunggu siklus rerun selesai, paint, dan perubahan checked sebelum menilai.

## Bukti pemeriksaan terbaru

- `qa/latest-c/browser-results.json`: **80 pemeriksaan lulus** di Edge headless;
  1440x900, 390x844, 768x1024, serta 375x812.
- `qa/latest-c/loading-results.json`: empat pemeriksaan tambahan lulus untuk
  spinner/transisi hasil dan radio mode lewat keyboard. Harness
  `qa/slow_simulation.py` menambah dua detik hanya untuk QA loading; aplikasi
  demo biasa tidak menggunakannya. Ini bukan pengukuran waktu inferensi.
- `qa/latest-c/limits-results.json`: empat pemeriksaan batas unggahan lulus.
  Tepat 10.000.000 byte dan 20.000.000 piksel diterima; 10.000.001 byte
  ditolak segera dengan tombol Analisis nonaktif, sedangkan 20.005.000 piksel
  ditolak saat submit dengan panduan mengecilkan foto.
- Screenshot baru di `qa/latest-c/`: keadaan kosong, hasil, rutinitas, parsial,
  tanpa kandidat pembersih, foto invalid, bobot hilang, serta fokus keyboard.
- 35 tes Jalur B dan 13 tes pipeline lulus. Tes pipeline memakai stub dan
  gambar sintetis; tidak membuktikan inferensi/akurasi model.
- Tidak ada error JavaScript, console error, respons HTTP 4xx/5xx, atau
  permintaan HTTP gagal selama run browser. Tidak ada overflow horizontal
  pada halaman kosong/hasil yang diperiksa.
- `qa/latest-c/protected-b.json` membandingkan hash berkas Jalur B dan bukti
  katalog sebelum/sesudah. Berkas tersebut tidak diubah oleh pekerjaan C.
- Baca `qa/REPORT_JALUR_C.md` untuk batas audit dan temuan performa.

Untuk mengulang browser QA, sediakan Playwright dan Edge lokal.

```powershell
$env:SKIN_CV_URL = 'http://127.0.0.1:8502'
node qa/verify_ui.cjs
node qa/verify_limits.cjs
& ./.venv/Scripts/python.exe qa/test_pipeline.py
```

Di sandbox Codex, jika direktori temporary bawaan tidak dapat ditulis, arahkan
TEMP/TMP hanya untuk proses QA ke direktori `work/qa-temp` dalam workspace.
Server/browser pada run ini membutuhkan eskalasi alat yang disetujui otomatis.
Tidak perlu mengubah izin Windows atau mematikan proteksi aplikasi.

Skrip browser menulis ulang `qa/latest-c/browser-results.json` dan screenshot
run terbaru. Laporan naratif ini mencatat run 25 Oktober 2026; perbarui jika
kode, environment, atau hasil tes berubah. Screenshot/JSON langsung di `qa/`
berasal dari pekerjaan sebelumnya dan bukan bukti run terbaru.

Capture baru menunggu font, gambar, dan animasi finite selesai; kode sumber
yang diuji dicatat dalam `sourceHashes` di JSON. Pesan error tidak lagi
tertangkap ketika masih transparan di tengah animasi.

## Integrasi Jalur A

1. Salinan kerja lokal memuat `acne.pt`, `skin_type.pt`, dan `pigmentation.pt`.
   Asal checkpoint, kelas, dan metrik validasi tercatat di
   [folder model](app/models/README.md).
2. Gunakan environment dengan `requirements-models.txt`. Konfigurasi flek
   memilih kelas `Pigmentation` dari model segmentasi.
3. Lengkapi metrik test dan `severity.csv` untuk memeriksa aturan level jerawat.
4. Pilih **Model lokal**. Uji pada foto berizin dan periksa kotak
   deteksi, confidence, jumlah lesi, label kelas, dan mask flek. Model opsional
   yang hilang/gagal menghasilkan `None` dan catatan; hasil jerawat yang sudah
   tersedia dipertahankan. Model jerawat wajib yang gagal menghentikan hasil.
5. Jalankan evaluasi nyata, uji selfie berizin, dan rekam demo akhir. Baru
   setelah itu tulis klaim kemampuan atau akurasi yang didukung pengukuran.

## Batas yang perlu disebut saat demo

Belum ada deteksi wajah otomatis, segmentasi area kulit wajah, atau validasi
klinis. Cek kualitas hanya ukuran dan kecerahan. Persentase flek memakai seluruh
gambar; ambang lesi dan flek adalah asumsi proyek. Rekomendasi adalah heuristik
katalog terbatas, bukan diagnosis atau jaminan kecocokan. Aplikasi tidak menulis
foto unggahan ke disk, tetapi memprosesnya dalam memori sesi lokal.

**QA belum sepenuhnya selesai:** axe-core, uji pembaca layar, ponsel fisik,
regresi visual berbasis pixel, serta seluruh pengujian model nyata masih belum
dilakukan. Pengamatan layout shift saat pemuatan juga perlu perbaikan sebelum
menetapkan kesiapan produksi. Audit DOM dan keberhasilan keyboard tidak sama
dengan sertifikasi aksesibilitas.
