# Kontrak antarmuka

Referensi lokal: bagian 6–9 guide pengguna. Surface: aplikasi Streamlit lokal,
bukan halaman pemasaran. Pengguna: mahasiswa/penguji demo; aksi utama unggah foto,
isi enam pertanyaan, klik Analisis. Tipe kulit dari kuesioner; mode simulasi wajib
terbaca sebelum dan sesudah tombol. Tone tenang dan utilitarian, kolom dua untuk
pertanyaan terkait, lalu hasil ringkas dan rutinitas berurutan. Detail pembeda:
jejak sumber INCI/BPOM di setiap kandidat, tanpa menjanjikan aman secara medis.

Target viewport: 390x844 dan 1440x900. Kontrol Streamlit memakai label tampak,
fokus keyboard bawaan, form pada layar sempit bertumpuk. Tidak ada animasi kustom.
Palet putih/abu-hijau dengan teks gelap; amber menandai simulasi.

State:
- Empty: tanpa unggahan, pesan tindakan berikutnya dan tombol Analisis nonaktif.
- Loading: spinner saat pipeline dan katalog diproses.
- Error: foto invalid/terlalu gelap atau bobot wajib hilang; pesan pemulihan.
- Partial: model skin type/flek opsional hilang; tampilkan belum tersedia.
- Success: ringkasan, sumber, rutinitas, alasan filter.
- Permission: tidak ada izin OS/kamera diminta; unggahan dipilih sendiri lewat browser.

Tidak ada foto wajah asli dipakai dalam QA; fixture gambar geometris hanya untuk
menguji alur, bukan bukti kemampuan computer vision.

Penyelesaian C, 25 Oktober 2026: toolbar pengembang dan tombol step usia yang
tanpa nama aksesibel disembunyikan. Usia tetap berupa input dengan operasi
panah keyboard. Ringkasan parsial menyebut kedua model opsional yang hilang;
nilai metrik dapat membungkus agar `Belum tersedia` terbaca utuh. Error PNG
rusak memakai pesan Indonesia. Batas ukuran unggahan tercantum sebelum memilih.
Bukti baru berada di `latest-c/`, mencakup juga 768x1024 dan 375x812. Laporan
memisahkan audit DOM/keyboard dari axe-core, pembaca layar, dan model nyata
yang belum diuji. Tidak ada permission OS/kamera atau alur akun pada aplikasi.
