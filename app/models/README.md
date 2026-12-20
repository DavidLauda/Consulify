# Bobot dari Jalur A

Tiga checkpoint Jalur A berikut ikut saat repositori di-clone dan ditujukan
untuk demo akademik Consulify. Pasang dependensi `requirements-models.txt`,
lalu pilih **Model lokal** di aplikasi.

| Sumber | File aplikasi | Model dan keluaran | Ultralytics saat training | Metrik validasi dalam checkpoint |
| --- | --- | --- | --- | --- |
| `best.pt` | `acne.pt` | YOLO11n deteksi `acne` | 8.4.188 | Box mAP50 0,34222, mAP50–95 0,08410 |
| `best-2.pt` | `pigmentation.pt` | YOLO11n segmentasi `Acne`, `Dark Circle`, `Pigmentation`, `Spots`, `Wrinkle` | 8.4.245 | Mask mAP50 0,27868, mAP50–95 0,09774, rata-rata lima kelas |
| `best-3.pt` | `skin_type.pt` | YOLO11n klasifikasi `dry`, `normal`, `oily` | 8.4.244 | Top-1 accuracy 0,43038 |

Mode Model lokal berjalan di CPU. Aplikasi memakai mask kelas `Pigmentation`
untuk menghitung persentase terhadap seluruh foto. Pada bagian detail analisis,
aplikasi menampilkan mask flek berwarna merah muda, kotak jerawat, serta prediksi
tipe kulit dan confidence. Ambang confidence pada demo adalah 0,10 untuk
jerawat dan 0,05 untuk flek.
Rekomendasi memakai tipe kulit dari kuesioner, yang juga mencakup kulit kombinasi.

Gunakan hasil evaluasi terpisah untuk melaporkan performa pada data test.
Cocokkan ambang jumlah lesi di `../model_config.json` saat `severity.csv` tersedia.
