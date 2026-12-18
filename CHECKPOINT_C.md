# Status Jalur C setelah dilanjutkan — 25 Oktober 2026 (WIB)

Pekerjaan dari checkpoint jeda telah dilanjutkan di salinan lokal proyek.

UI dan dokumentasi siap untuk demo simulasi lokal. Server terbaru memakai
127.0.0.1:8502. Port 8501 tidak disentuh; harness 8503 telah dihentikan.
Panduan menjalankan: DEMO_JALUR_C.md dan run_demo.ps1.

Hasil verifikasi: 35 tes B, 13 tes pipeline memakai stub, 80 pemeriksaan
browser utama, empat tes loading/keyboard, dan empat tes batas unggahan lulus.
Space checkbox berhasil lima kali dan state terkirim ke rule engine.
Screenshot kini menunggu animasi selesai. Hash 20 berkas B tetap cocok.

Inferensi dan akurasi nyata tetap memerlukan bobot serta metadata Jalur A.
QA tambahan: axe-core, pembaca layar, ponsel fisik, baseline regresi pixel,
dan penelusuran layout shift. Baca qa/REPORT_JALUR_C.md untuk rincian.

## Arsip checkpoint saat jeda, sebelum pekerjaan dilanjutkan

Tanggal: 25 Oktober 2026 (WIB). Lanjutkan dari berkas proyek ini, jangan mulai
ulang dan jangan mengubah berkas Jalur B yang dilindungi.

Sudah dikerjakan:

- UI upload/enam pertanyaan, hasil simulasi, hasil parsial, error foto,
  model wajib hilang, indikator fokus, dan pembungkusan metrik yang sebelumnya
  terpotong. Pipeline mempertahankan hasil wajib bila model opsional gagal.
- 35 tes B dan 13 tes pipeline lulus. Pipeline menggunakan stub; tidak ada
  bobot asli atau pengujian akurasi/inferensi nyata.
- QA utama 80 pemeriksaan lulus; empat pemeriksaan tambahan loading/radio
  keyboard lulus. Space checkbox berhasil lima kali dan state benar-benar
  diteruskan ke rule engine saat submit lewat keyboard.
- Bukti baru: qa/latest-c/. Hash 20 berkas B terlindungi tetap sama.
- Draft panduan: DEMO_JALUR_C.md. Draft laporan: qa/REPORT_JALUR_C.md.
  qa/latest-c/ui-evidence.json lolos checker kelengkapan bukti.

Keadaan server saat jeda: server demo yang dibuat pekerjaan ini di 8502 dan
server harness di 8503 sudah dihentikan. Server sebelumnya di 8501 tidak
disentuh. Environment tersedia di ../../work/.venv/Scripts/python.exe.

Langkah saat melanjutkan:

1. Baca ulang keadaan berkas sebelum mengedit; workspace dipakai bersama.
   Belum dilakukan pemeriksaan akhir kesesuaian snapshot server dengan semua
   isi berkas terbaru. Restart server dan verifikasi perubahan terakhir.
2. Telaah screenshot akhir. Beberapa capture alert tampak sedang transisi
   opacity; tambahkan penantian selesainya animasi pada skrip capture bila
   perlu, tanpa memanipulasi state kontrol untuk memaksa hasil.
3. Finalisasi laporan dan paket serah terima. Belum ada ZIP/final handoff.
4. Pertahankan catatan: layout-shift lokal >0.1 pada 390px/768px; axe-core,
   pembaca layar, ponsel fisik, batas atas 10MB/20MP, dan regresi pixel belum
   diuji lengkap. Jangan menyatakan seluruh QA selesai.
5. Inferensi/akurasi nyata tetap menunggu bobot dan metadata Jalur A.

Perintah menjalankan demo dari folder proyek:

```powershell
& '..\..\work\.venv\Scripts\python.exe' -m streamlit run app/app.py --server.port 8502
```

Skrip browser qa/verify_ui.cjs memerlukan Playwright dan Edge. Path paket lokal
dan perintah pengujian ada di DEMO_JALUR_C.md. Harness loading harus dijalankan
terpisah menggunakan qa/slow_simulation.py; penundaannya bukan waktu inferensi.
