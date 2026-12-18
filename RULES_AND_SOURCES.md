# Aturan, sumber, dan asumsi MVP

Tanggal penelusuran: **25 Oktober 2026 (WIB)**. Sistem ini demonstrasi mata kuliah,
bukan diagnosis, resep, alat klinis, atau jaminan keamanan produk. Belum ada
validasi dokter kulit. Sumber dipakai untuk konteks aturan; pemetaan otomatis
dan skoring produk merupakan keputusan proyek.

| Aturan | Dasar yang dibaca | Implementasi dan batasan |
| --- | --- | --- |
| Bahan untuk jerawat | [AAD acne guideline 2024](https://www.aad.org/news/updated-guidelines-acne-management/) | Salicylic acid dan benzoyl peroxide masuk kandidat kebutuhan pada level proyek tertentu. Level 0–3 dari jumlah lesi tidak setara tingkat keparahan klinis. Tidak ada dosis atau instruksi pengobatan otomatis. |
| Kering/hidrasi | [Balai POM Batam](https://batam.pom.go.id/berita/merawat-kulit-selama-kehamilan-dan-menyusui-kenali-kandungan-skincare-pilihanmu) | Hyaluronic acid/ceramide sebagai kandidat hidrasi/barrier; bukan bukti kecocokan setiap formula. |
| Berminyak dan noda | [Balai POM Tasikmalaya](https://tasikmalaya.pom.go.id/berita/niacinamide-bahan-aktif-andalan-untuk-kulit-sehat-kenali-manfaat-dan-cara-memilih-produknya-dengan-bijak) | Niacinamide sebagai kandidat; penentuan tipe dan ranking tetap heuristik. Kulit berminyak tanpa jerawat tidak otomatis diberi salicylic acid. |
| Kehamilan | [AAD pregnancy skin care](https://www.aad.org/public/everyday-care/skin-care-secrets/routine/pregnancy-skin-care), [ACOG](https://www.acog.org/womens-health/faqs/skin-conditions-during-pregnancy) | Saring retinoid/hydroquinone. Kebijakan proyek lebih konservatif: tunda seluruh slot treatment saat hamil atau menyusui. Ini tidak menyatakan semua treatment dilarang secara medis; keadaan hamil dan menyusui juga tidak identik. |
| Sensitif | [AAD pemilihan sunscreen](https://www.aad.org/public/everyday-care/sun-protection/shade-clothing-sunscreen/choosing-right-sunscreen) | Saring fragrance/parfum dan alcohol denat; treatment iritatif ditunda sebagai kebijakan MVP. Bukan aturan bahwa setiap alkohol berbahaya: cetyl/cetearyl alcohol tidak disamakan dengan alcohol denat. |
| Flek dan sunscreen | [BPOM penjelasan sunscreen](https://www.pom.go.id/penjelasan-publik/penjelasan-bpom-ri-nomor-hm-01-1-2-08-23-33-tanggal-4-september-2023-tentang-informasi-kosmetik-tabir-surya-sunscreen-dengan-klaim-spf) | Sunscreen bagian rutinitas dasar; ada pesan tambahan jika area flek >=1% seluruh gambar. Angka 1% bukan ambang klinis dan perlu pengamatan Jalur A. |
| Legalitas produk | [Cek BPOM](https://cekbpom.pom.go.id/) | Nomor, nama varian, merek, status, dan tanggal dicocokkan. Bukti snapshot ada di evidence/. Cek saat runtime membaca metadata tersimpan, tidak menelusuri BPOM langsung. |
| Istilah BHA | [CIR, Safety Assessment of BHA](https://www.cir-safety.org/sites/default/files/FAR_BHA_092024.pdf) | BHA pada INCI bisa berarti butylated hydroxyanisole. Tidak otomatis diinferensikan sebagai salicylic acid. Tag katalog `bha` tetap dinormalisasi ke keluarga salicylic_acid. |

## Kebijakan proyek yang belum divalidasi

- Pemetaan lengkap `SKIN_NEEDS`, `ACNE_NEEDS`, `PIG_NEEDS`, skor jumlah tag cocok,
  dan urutan prioritas adalah heuristik. Skor sama mengikuti urutan CSV.
- Maksimal satu kelompok aktif iritatif per produk; aktif tersebut hanya boleh
  pada slot treatment. Ini penyederhanaan demo, bukan larangan universal
  kombinasi bahan. Beberapa kombinasi justru dipakai dalam praktik klinis.
- Kuesioner menentukan tipe kulit, termasuk combination. Model skin type hanya
  pembanding. Proyek ini belum mengukur akurasi model apa pun.
- Jumlah lesi <=5, <=20, <=50, >50 memetakan level proyek 0–3. Default ini harus
  diperiksa dengan `severity.csv` dari Jalur A; tidak disebut diagnosis klinis.
- Persentase flek memakai gabungan mask dibagi **seluruh gambar**. Latar, rambut,
  dan crop mempengaruhinya. Belum ada deteksi wajah atau segmentasi kulit wajah.
- Batas kualitas: sisi terpendek >=200 piksel, rerata grayscale 50..220.
  Lolos kualitas tidak berarti foto berisi wajah atau hasil model akurat.
- Alergi dicocokkan dengan teks INCI dan alias terbatas. Belum ada ontologi
  lengkap, deteksi alergi, atau penilaian interaksi obat/konsentrasi/durasi.
- Kebutuhan yang sesuai alergi disisihkan juga dari daftar kandidat bahan.
- Demo UI untuk usia >=18; metadata usia Avoskin mengikuti teks produsen
  (umumnya 15, retinol ampoule 20). Batas 18 untuk merek lain adalah lingkup
  proyek dewasa, bukan klaim batas usia resmi produk tersebut.
- `for_types=all` mengikuti teks produsen untuk Avoskin/Cetaphil. Untuk dua
  produk Sensatia, perluasan dari rekomendasi kulit sensitif ke empat tipe adalah
  asumsi proyek yang belum diuji; tercatat pada kolom notes.

## Katalog dan penolakan yang disengaja

Katalog per 18 Desember 2026 memuat 52 catatan. Ada 51 catatan dari 15 merek
yang memenuhi filter metadata tersimpan pada tanggal tersebut (12 pembersih,
15 treatment, 11 pelembap, dan 13 sunscreen). Pemilihan produk tetap
mengikuti filter kuesioner dan pencocokan bahan.

Impor `consulify_61_produk_gabungan.csv` menambah 26 produk dan memperbarui
dua catatan berdasarkan nomor BPOM. Dua belas catatan yang cocok dengan
snapshot sebelumnya dipertahankan. Bukti baru menyimpan metadata dari CSV,
tautan produsen, dan tautan BPOM. Bukti yang diperbarui juga menyimpan
snapshot sebelumnya. Status mengikuti metadata sumber pada tanggal
pemeriksaan yang tercantum.

Daftar `evidence/needs_review.json` mencatat 21 entri sumber yang perlu
ditinjau. Pelembap Avoskin Alpha Arbutin tetap tercatat di katalog dan
ditahan dari rekomendasi sampai nomor varian pada kemasan dikonfirmasi.
Untuk produk baru tanpa usia minimum dari produsen, batas 18 tahun mengikuti
lingkup demo. Tag `for_types=all` pada produk impor baru berarti produk
dipertimbangkan untuk empat tipe kulit. Daftar INCI tetap dipakai untuk
menyaring bahan berdasarkan profil pengguna.

Daftar komposisi (INCI) diambil dari situs resmi merek atau halaman retailer
Indonesia yang menampilkan daftar bahan untuk varian yang cocok. Registrasi
diambil dari Cek BPOM. Kartu rekomendasi menampilkan kedua tautan beserta
tanggal pengecekan BPOM. Bagian **Alternatif yang lolos filter** di detail
kartu memuat pilihan lain untuk slot yang sama, dengan tautan per varian.
Catatan bukti per produk ada di `evidence/`.
Cetaphil memakai INCI formula FIL.1747.V00 dari situs resmi. Kemasan terbaru
tetap perlu diperiksa sebelum penggunaan nyata.

### Sumber tujuh produk tambahan

Registrasi diperiksa pada 18 Desember 2026 dengan mencocokkan nama, merek,
nomor notifikasi, dan ukuran. Status `Berlaku` dan tanggal kedaluwarsa
dikonfirmasi lewat filter di [Cek Produk Kosmetika BPOM](https://cekbpom.pom.go.id/produk-kosmetika/).
Untuk Azarine Hydrasoothe, data komposisi berikut berlaku untuk kemasan 110 mL.

| Produk | Sumber komposisi | Registrasi BPOM |
| --- | --- | --- |
| Wardah Lightening Micellar Gentle Wash 100 mL | [Wardah Indonesia](https://www.wardahbeauty.com/en/product/skincare/wardah-lightening-micellar-gentle-wash) | [NA18191234044](https://cekbpom.pom.go.id/produk/MAZA-231350/01/detail) |
| Somethinc Low pH Gentle Jelly Cleanser 100 mL | [GAMAL Men](https://gamal.men/produk/somethinc-low-ph-gentle-jelly-cleanser-100ml) | [NA18211200050](https://cekbpom.pom.go.id/produk/MAZA-307491/01/detail) |
| Skintific Sensitive Soothe Cleanser 120 mL | [Watsons Indonesia](https://www.watsons.co.id/id/skintific-skintific-sensitive-soothe-cleanser-120ml/p/BP_44142) | [NA11241201475](https://cekbpom.pom.go.id/produk/MAZA-3583463574/01/detail) |
| Somethinc Holyshield Watery Sunscreen Gel SPF 50+ PA++++ 50 g | [Watsons Indonesia](https://www.watsons.co.id/id/somethinc-holyshield-uv-watery-sunscreen-gel-spf-50-pa-50g/p/BP_66320) | [NA18251701984](https://cekbpom.pom.go.id/produk/MAZA-3583530770/01/detail) |
| Somethinc Calm Down 100% Mineral Soothing Sunscreen SPF 50+ PA++++ 50 g | [Watsons Indonesia](https://www.watsons.co.id/id/somethinc-calm-down%C2%AE-100-mineral-soothing-sunscreen-spf-50-pa-50-ml/p/BP_66732) | [NA18251702383](https://cekbpom.pom.go.id/produk/MAZA-3583535225/01/detail) |
| Azarine HydraMax-C Sunscreen Serum SPF 50 PA++++ 40 mL | [Watsons Indonesia](https://www.watsons.co.id/id/azarine-azarine-hydramax-c-sunscreen-serum-spf-50-pa-40ml/p/BP_36164) | [NA18211701919](https://cekbpom.pom.go.id/produk/MAZA-382934/01/detail) |
| Azarine Hydrasoothe Sunscreen Gel SPF 45 PA++++ 110 mL | [Watsons Indonesia](https://www.watsons.co.id/id/azarine-azarine-hydrashoothe-sunscreen-gel-spf45%25C2%25A0pa%25C2%25A0-%25C2%25A0110ml/p/BP_43670) | [NA18221701516](https://cekbpom.pom.go.id/produk/MAZA-3583192010/01/detail) |

Tiga kandidat pada pemeriksaan awal dikeluarkan karena tanggal izin pada hasil BPOM sudah lewat,
meskipun label STATUS berbunyi Berlaku. Ini keputusan konservatif saat data
tidak selaras, bukan tuduhan bahwa produknya ilegal. Rincian ada di
`evidence/needs_review.json`. Nomor lain untuk nama sama tidak otomatis dipakai
karena kesesuaian formula belum diperiksa.

`bpom_ok()` menolak nomor TEST/placeholder, status tanpa bukti, tanggal masa
berlaku yang lewat, INCI kosong, dan tautan BPOM palsu. Fungsi memeriksa metadata
yang dipercaya; bukan mekanisme kriptografis atau pengganti pemeriksaan manusia.
Fixture fiktif hanya bisa dipakai dengan flag eksplisit dan tidak dipakai UI.

## Batasan laporan dan demo

- Tiga bobot Jalur A tersedia di salinan kerja lokal. Evaluasi selfie berizin
  masih diperlukan.
- Mode simulasi mempunyai angka tetap dan selalu berlabel. Screenshot QA memakai
  gambar geometris tanpa wajah, tidak menunjukkan kemampuan computer vision.
- Model optional yang hilang menghasilkan `None`, bukan angka nol palsu.
- Tidak ada deteksi wajah, redness, atau combination dari foto.
- Belum ada pengukuran bias warna kulit dan validasi klinis.
- Kode tidak menyimpan foto pengguna ke disk atau cache global. Unggahan berada
  pada memori sesi Streamlit; tidak ada fitur penyimpanan/pengiriman eksternal.
- Gunakan lokal dan patuhi lisensi akademik ACNE04. Jangan memasukkan foto
  anggota/dataset mentah ke Git. Pemakaian foto anggota memerlukan persetujuan.

## Kontrak integrasi

`recommend(cv, answers, products)` mempertahankan kunci guide: `skin_type`,
`needs`, `routine`, `messages`; tambahan `reasons`, `exclusions`, dan `mode`
memudahkan penjelasan. `is_safe()` mengikuti nama guide, artinya hanya lolos
filter MVP. `load_products()` default selalu relatif file rules.py.

```python
cv = {
    "mode": "model",  # atau simulation dengan label terlihat
    "quality": {"passed": True, "face_found": None},
    "skin_type": {"label": "oily", "confidence": 0.6},
    "acne": {"count": 12, "level": 1},
    "pigmentation": {"area_pct": None},  # belum tersedia, bukan 0%
}
answers = {
    "skin_type": "combination", "age": 20,
    "pregnant": False, "breastfeeding": False,
    "sensitive": True, "allergies": ["niacinamide"],
}
```
