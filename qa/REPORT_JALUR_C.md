# QA Jalur C — 25 Oktober 2026 (WIB)

**Verdict: SHIP WITH FIXES untuk demo simulasi lokal.** Alur fungsional dan
keyboard yang diuji lulus. Ini bukan persetujuan produksi, validasi klinis,
sertifikasi aksesibilitas, atau bukti inferensi model nyata.

Target utama: `http://127.0.0.1:8502`, Streamlit 1.50.0 / Pillow 11.3.0,
Microsoft Edge headless melalui Playwright. Port 8501 tidak dihentikan.
Data uji: gambar geometris tanpa wajah. Ultralytics dan bobot `.pt` tidak ada
pada environment pengujian ini.

Run penutup dilakukan pada salinan lokal proyek.
JSON browser mencatat versi Edge dan hash kode yang benar-benar diuji.
Proses server/browser memerlukan eskalasi sandbox yang disetujui otomatis;
tes Python lulus dengan direktori temporary di dalam workspace.

## Hasil fungsional

Run terbaru `latest-c/browser-results.json` berstatus **pass**, 80 pemeriksaan:

- Unggah dari tombol Browse files dengan Enter; enam pertanyaan; tombol
  Analisis nonaktif tanpa foto; label simulasi sebelum input dan pada hasil.
- Hamil, menyusui, sensitif, alergi niacinamide, jerawat level tinggi, flek,
  serta hasil parsial untuk dua model opsional yang belum tersedia.
- Tanpa kandidat pembersih: slot menjelaskan tidak ada kandidat yang lolos.
  Sistem tidak memaksakan pengganti. Ini tidak menguji setiap kemungkinan
  kombinasi input katalog.
- Foto gelap, sisi terlalu kecil, dan PNG rusak ditolak dengan pemulihan.
  Setelah gagal, hasil lama tidak tertinggal. Bobot wajib hilang menghasilkan
  error; tidak ada fallback otomatis ke simulasi.
- Tidak ada uncaught JavaScript error, console error, HTTP 4xx/5xx, atau
  permintaan HTTP gagal selama run. Ini mencakup aplikasi lokal; tautan produk
  eksternal tidak diklik atau divalidasi ulang dalam QA C.

35 tes B lulus; 13 tes pipeline lulus. Tambahan pipeline menguji model opsional
hilang/gagal, task wajib salah, dan kegagalan pustaka. Stub meniru antarmuka
model; hasilnya tidak menyatakan bobot asli berhasil dijalankan. Daftar 20
berkas terlindungi beserta hash sebelum/sesudah ada di `latest-c/protected-b.json`;
seluruhnya sama.

`latest-c/limits-results.json`: empat pemeriksaan tambahan lulus untuk batas
10.000.000/10.000.001 byte dan 20.000.000/20.005.000 piksel. PNG ukuran byte
besar dibuat dengan padding di memori; bukan foto pribadi. Batas aplikasi
sekarang eksplisit **10 MB desimal**, lebih rendah dari batas transport
Streamlit. File di atas batas aplikasi ditolak sebelum submit. Ini menghindari
kasus file valid tepat pada batas transport internal yang sebelumnya mengalami
connection reset. Perilaku setiap ukuran invalid hingga batas transport
framework tidak diuji secara menyeluruh.

## Investigasi checkbox Space dan keyboard

Lima kali Space di 390x844 mengubah state `false → true → false → true → false
→ true`. Selanjutnya Tab mencapai menyusui, sensitif, alergi, dan submit.
Enter pada submit mengirim centang hamil dan alergi ke rule engine; treatment
ditunda dan alternatif pembersih tampil. Input usia merespons ArrowUp/ArrowDown;
dropdown tipe kulit dipilih dengan panah/Enter dan hasil menjadi Kering.

Kegagalan Space sebelumnya **tidak terulang**. Penyebab run yang terinterupsi
tidak dapat dibuktikan. Selama pengerjaan ini ditemukan dua masalah pada
skrip QA: state dibaca segera setelah event, dan pengecekan `notRunning` bisa
terpenuhi sebelum rerun baru mulai. Skrip baru menunggu rerun selesai, paint,
dan perubahan checked. Klik mouse memakai label checkbox karena elemen input
native merupakan bagian tersembunyi dari kontrol Streamlit. Tidak ada handler
Space kustom atau perubahan DOM dari skrip yang dipakai untuk memaksa hasil.

`latest-c/loading-results.json` memuat empat pemeriksaan tambahan yang lulus:
spinner terlihat, transisi ke hasil, radio mode berpindah memakai ArrowRight,
dan mode terpilih benar-benar menghasilkan pesan bobot hilang. Screenshot
`loading-controlled.png` memakai harness `slow_simulation.py` dengan tunda
**dua detik yang sengaja ditambahkan untuk QA**, bukan waktu inferensi asli
atau pengukuran performa. Server harness pada 8503 dihentikan sesudah tes.

## Tampilan dan audit aksesibilitas terbatas

Viewport 1440x900, 390x844, 768x1024, dan 375x812 diperiksa. Delapan audit DOM
pada halaman kosong/hasil tidak menemukan overflow horizontal, kontrol tampak
tanpa nama, tabindex positif, atau kegagalan pada sampel kontras teks yang
diukur. Ada satu h1. Audit melewati input file tersembunyi yang bukan target
keyboard; tombol Browse files diuji langsung. Audit kontras memakai warna CSS
dan background ancestor; tidak menggantikan audit semua kombinasi visual.

Screenshot diperiksa langsung untuk form, fokus, error, hasil parsial,
ringkasan dan rutinitas, termasuk nama produk panjang di ponsel. Teks metrik
`Belum tersedia` kini membungkus utuh di desktop dan tidak berubah menjadi
angka nol. Toolbar pengembang dan stepper usia tanpa nama disembunyikan;
input usia tetap dapat diketik/dinaikkan/diturunkan dengan keyboard.

Capture kini menunggu font, gambar, dan animasi finite selesai serta opacity
alert mencapai setidaknya 0.99. Screenshot pesan gagal yang sebelumnya tampak
pudar di tengah transisi sudah diambil ulang. State kontrol tidak dimanipulasi
oleh skrip untuk memaksa hasil tes.

**Regresi visual: INCONCLUSIVE.** Ada screenshot lama, tetapi belum ada
baseline pixel yang disepakati untuk UI yang telah direvisi. Review visual
manual lulus untuk capture baru; jangan menyebutnya pixel regression pass.
Axe-core, pembaca layar, zoom 200%/400%, dan ponsel fisik belum diuji.

## Pengamatan performa lokal

Nilai di bawah berasal dari PerformanceObserver pada run aplikasi biasa,
tanpa harness penundaan. Layout shift dijumlahkan selama pengamatan lokal;
ini bukan perhitungan CLS lapangan dengan session window lengkap.

| Layar kosong | LCP teramati | Akumulasi layout shift |
| --- | ---: | ---: |
| 1440x900 | 1468 ms | 0.076 |
| 390x844 | 376 ms | 0.021 |
| 768x1024 | 508 ms | 0.242 |
| 375x812 | 276 ms | 0.111 |

Pemuatan di 375px dan 768px melewati target 0.1 untuk metrik shift lokal.
Penyebab belum diprofilkan; pemuatan bertahap Streamlit dan font perlu
ditelusuri sebelum kesiapan produksi ditetapkan. Event interaction terbesar
yang teramati pada rangkaian mobile adalah 24 ms, **bukan hasil INP lapangan**.
Tidak ada data pengguna nyata, perangkat lambat, atau jaringan lambat.

## Pekerjaan tersisa

- Jalur A: bobot tepercaya, versi/dependensi, task dan nama kelas, severity.csv,
  metrik test, inferensi lokal nyata dan evaluasi foto berizin.
- QA tambahan: axe-core dan pembaca layar, ponsel fisik, baseline regresi visual,
  serta pengukuran/perbaikan layout shift. Batas atas ukuran aplikasi telah
  diuji, tetapi seluruh jenis error transport/upload belum dicakup.
- Tidak ada audit klinis atau evaluasi akurasi rekomendasi/model pada pekerjaan
  C. Katalog dan aturan B dipakai sebagai dependensi tanpa diubah.
