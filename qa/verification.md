# Hasil verifikasi — 25 Oktober 2026

## Jalur B

- **27 unit test** di app/test_rules.py lolos, termasuk enam skenario guide,
  alias alergi, nomor palsu, masa berlaku, batas usia, dan input invalid.
- **8 integration test** di app/test_catalog.py lolos dengan katalog asli.
- 15 entri dicocokkan dengan nama/varian, merek, nomor registrasi, status,
  tanggal, serta file bukti lokal. Cakupan 3 merek dan 4 kategori rutinitas.
- Nomor/INCI belum diperiksa terhadap kemasan fisik. Label cocok BPOM bukan
  sertifikasi kecocokan formula atau pengguna.

## Jalur C

- **8 tes kontrak pipeline** lolos: batas jumlah lesi, parameter invalid,
  ukuran/kecerahan, tidak ada fallback diam-diam, gabungan mask yang bertumpuk,
  nama kelas, dan data optional yang tidak tersedia.
- **19 pemeriksaan browser** lolos, lihat browser-results.json.
- Lima skenario guide dijalankan lewat UI: hamil, sensitif, alergi niacinamide,
  jerawat tinggi, serta flek di atas ambang. Produk yang terpilih mengikuti
  kondisi yang diisi, tanpa mengubah data model diam-diam.
- Foto gelap menghasilkan pesan pemulihan. Mode model tanpa acne.pt
  menghasilkan error yang jelas. Partial area flek memakai “Belum tersedia”.
- Layout ditinjau pada 1440x900 dan 390x844. Metrik bertumpuk pada ponsel;
  label panjang membungkus; tidak ada overflow horizontal pada main content.
- Fokus keyboard terlihat dan Space mengubah checkbox. Label tetap tersedia
  untuk kontrol. Tinggi target tombol/label terkait minimal 44 piksel lewat CSS.
- Reduced motion diaktifkan pada browser QA; aplikasi tidak punya animasi kustom.
- Warna teks utama #183330, caption #4D6260, latar putih; sumber warna diperiksa
  lewat computed style. Ini pemeriksaan dasar, bukan audit WCAG menyeluruh.
- Tidak ada uncaught JavaScript error pada rangkaian pengujian.

Screenshot desktop-empty, desktop-loading, desktop-result, desktop-routine,
desktop-partial, desktop-error, desktop-missing-model, mobile-empty,
mobile-result, dan mobile-keyboard-focus menunjukkan kondisi yang diuji.

**Total tes Python: 43 lolos.** Tes mask menggunakan polygon sintetis, bukan
hasil model terlatih. Gambar browser adalah pola geometris tanpa wajah.

## Belum diverifikasi

- Memuat bobot asli, kompatibilitas dependensi Ultralytics/PyTorch, latensi
  inferensi CPU, hasil klinis, dan metrik model Jalur A.
- Uji 10–20 selfie berizin, bias warna kulit, pengaturan ambang empiris,
  serta tinjauan rekomendasi oleh anggota/dokter.
- Rekaman demo dengan hasil model asli dan pemindahan ke laptop kedua.

Tidak ada angka simulasi atau screenshot QA yang boleh dipakai sebagai bukti
akurasi computer vision. Kode integrasi model sudah disiapkan, tetapi baru bisa
divalidasi setelah bobot Jalur A tersedia.
