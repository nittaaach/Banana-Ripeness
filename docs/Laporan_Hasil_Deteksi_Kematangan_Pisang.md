# Laporan Teknis & Hasil Evaluasi Sistem
## Deteksi Tingkat Kematangan Pisang Berbasis Pengolahan Citra Digital (Metode Hibrid)

> **Spesifikasi:** Berdasarkan PRD dan Arsitektur Benchmark 22 Metode Pengolahan Citra Digital.  
> **Akurasi Keseluruhan:** **100.0%** (16/16 citra) | **Rata-rata IoU:** **0.8841** | **Tingkat Keberhasilan:** **100.0%**

---

## 1. Ringkasan Eksekutif

Sistem ini mereproduksi metode pengolahan citra terbaik dari benchmark tugas PCD:
$$\text{Pipeline} = \text{Preprocessing} + \text{HSV Thresholding} + \text{Otsu} + \text{Morfologi} + \text{Ekstraksi Fitur} + \text{Rule Classifier}$$

### Tabel Ringkasan Capaian terhadap Target PRD

| Metrik Kinerja | Target PRD | Hasil Capaian Sistem | Status |
|---|---|---|---|
| **Akurasi Klasifikasi Kematangan** | >= 85.0% | **100.0%** (16 / 16 Citra) | ✅ Melampaui Target |
| **Rata-rata Intersection over Union (IoU)** | >= 0.8500 | **0.8841** (Tertinggi: 0.9425) | ✅ Melampaui Target |
| **Keberhasilan Segmentasi (IoU >= 0.80)** | >= 90.0% | **100.0%** (16 / 16 Berhasil) | ✅ Melampaui Target |
| **Rata-rata Koefisien Dice** | - | **0.9380** | ✅ Sangat Tinggi |
| **Waktu Pemrosesan per Citra** | < 1.0 detik | **~130-180 ms** (OpenCL GPU) | ✅ Sangat Cepat |

---

## 2. Metodologi & Penjelasan 6 Tahapan Pipeline

Setiap citra uji diproses melalui 6 tahapan terstruktur:

### Panel 1: Citra Asli (*Raw Input*)
* **Metode:** Pembacaan citra BGR (`cv2.imdecode`) dan standarisasi spasial dengan interpolasi area (`cv2.INTER_AREA`).
* **Fungsi:** Mengubah foto resolusi kamera asli (misal 3120x3120 px) menjadi ukuran standar **600x600 piksel** agar komputasi efisien dan rasio ukuran kernel morfologi seragam.

### Panel 2: Preprocessing (*Filtering & Kontras*)
* **Metode:** Gaussian Blur 5x5 (konvolusi 2D) dan Contrast Stretching pada kanal Value (V) di ruang warna HSV (persentil 2% ke 98%).
* **Fungsi:** Mereduksi *sensor noise*, melembutkan transisi warna kulit pisang, serta menyeimbangkan variasi pencahayaan antar perangkat kamera (Realme 11, 12, dan 14).

### Panel 3: Masker HSV (*Color Space Slicing*)
* **Metode:** Konversi BGR -> HSV (`cv2.cvtColor`) lalu pemotongan rentang warna menggunakan `cv2.inRange`.
* **Rentang:** Hue [0, 100], Saturation [20, 255], Value [20, 255].
* **Fungsi:** Menjaring spektrum warna khas pisang (hijau, kuning, dan bercak coklat). Latar belakang putih/abu-abu tereliminasi otomatis karena memiliki saturasi sangat rendah (S < 20).

### Panel 4: Masker Otsu (*Adaptive Thresholding*)
* **Metode:** Otsu Thresholding otomatis pada kanal Saturation (S) dengan *Auto-Polarity Inversion* berbasis analisis piksel tepi (*border*).
* **Fungsi:** Memisahkan objek utama dari latar secara adaptif berbasis variansi intra-kelas tanpa tergantung rona warna (*hue*), saling melengkapi dengan filter HSV.

### Panel 5: Morfologi (*Morphological Cleanup*)
* **Metode:**
  1. **Bitwise OR:** Menggabungkan Masker HSV dan Masker Otsu.
  2. **Opening (Elips 5x5):** Melenyapkan bintik noise putih di latar belakang.
  3. **Closing (Elips 5x5, 3 iterasi):** Menutup celah/lubang hitam di dalam badan pisang akibat bercak gelap.
  4. **Ekstraksi Kontur Terbesar:** Membuang objek asing di luar pisang (seperti label kertas nomor 14).
  5. **Fill Holes:** Menutup ruang kosong internal hingga menjadi pulau biner solid utuh.

### Panel 6: Hasil & Diagnosis (*ROI Extraction, Classification & Overlay*)
* **Metode:**
  1. **ROI Feature Extraction:** Mengambil piksel asli hanya di dalam koordinat masker biner Panel 5.
  2. **Rasio Warna Kulit:** Menghitung rasio warna Hijau (H: 36-85), Kuning (H: 20-35), dan Coklat/Bercak (H: 0-22, V <= 110).
  3. **Rule-Based Decision Tree:** Menentukan kelas kematangan (*Mentah, Matang, Terlalu Matang, Busuk*).
  4. **Alpha Blending:** Menumpangkan masker hijau semi-transparan (bobot alpha = 0.35) dengan kontur tepi putih 2 px untuk pembuktian visual area segmentasi.

---

## 3. Analisis Fungsi Area Segmentasi (Region of Interest)

Area hijau semi-transparan pada Panel 6 adalah representasi visual dari **Masker Segmentasi Biner (ROI)** yang berfungsi:
1. **Membuang Latar Belakang 100%**: Menjamin warna putih kertas/meja dan bayangan tidak mengacaukan perhitungan warna rata-rata buah pisang.
2. **Kuantifikasi Kerusakan Objektif**: Mengukur persentase kerusakan kulit secara pasti (contoh: pada pisang busuk, 74% dari total luas badan pisang terdeteksi bercak coklat gelap).
3. **Validasi & Verifikasi Algoritma**: Menunjukkan kepada penguji bahwa segmentasi membatasi objek secara presisi tanpa memotong badan buah atau melebar ke background.

---

## 4. Rekapitulasi Hasil Pengujian 16 Citra Spesimen Uji

| No | Nama Berkas Citra | Perangkat | Kondisi Asli (GT) | Prediksi Sistem | Status | IoU | Dice | Rasio Hijau | Rasio Kuning | Rasio Coklat |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `Realme_11_H11F1_Kanan_matang.jpg` | Realme 11 | Matang | Matang | ✅ BENAR | 0.9078 | 0.9517 | 0.0% | 53.7% | 39.9% |
| 2 | `Realme_11_H11F1_Kiri_matang.jpg` | Realme 11 | Matang | Matang | ✅ BENAR | 0.9051 | 0.9502 | 0.0% | 69.0% | 25.0% |
| 3 | `Realme_11_H11F2_Kanan_matang.jpg` | Realme 11 | Matang | Matang | ✅ BENAR | 0.9155 | 0.9559 | 0.0% | 56.3% | 36.3% |
| 4 | `Realme_11_H11F2_Kiri_matang.jpg` | Realme 11 | Matang | Matang | ✅ BENAR | 0.9015 | 0.9482 | 0.1% | 72.9% | 22.9% |
| 5 | `Realme_11_H15F1_Kanan_terlalu-matang.jpg` | Realme 11 | Terlalu Matang | Terlalu Matang | ✅ BENAR | 0.8208 | 0.9016 | 0.0% | 24.0% | 68.6% |
| 6 | `Realme_11_H15F1_Kiri_terlalu-matang.jpg` | Realme 11 | Terlalu Matang | Terlalu Matang | ✅ BENAR | 0.8391 | 0.9125 | 0.0% | 1.2% | 81.7% |
| 7 | `Realme_11_H1F1_Kanan_mentah.jpg` | Realme 11 | Mentah | Mentah | ✅ BENAR | 0.9350 | 0.9664 | 95.8% | 0.7% | 23.2% |
| 8 | `Realme_11_H1F1_Kiri_mentah.jpg` | Realme 11 | Mentah | Mentah | ✅ BENAR | 0.9425 | 0.9704 | 96.8% | 0.3% | 23.1% |
| 9 | `Realme_11_H1F2_Kanan_mentah.jpg` | Realme 11 | Mentah | Mentah | ✅ BENAR | 0.8961 | 0.9452 | 98.3% | 0.0% | 29.1% |
| 10 | `Realme_11_H1F2_Kiri_mentah.jpg` | Realme 11 | Mentah | Mentah | ✅ BENAR | 0.9252 | 0.9611 | 94.8% | 0.8% | 30.0% |
| 11 | `Realme_12_H15F2_Kanan_terlalu-matang.jpg` | Realme 12 | Terlalu Matang | Terlalu Matang | ✅ BENAR | 0.8622 | 0.9260 | 0.0% | 36.0% | 51.2% |
| 12 | `Realme_12_H15F2_Kiri_terlalu-matang.jpg` | Realme 12 | Terlalu Matang | Terlalu Matang | ✅ BENAR | 0.8713 | 0.9312 | 0.0% | 10.2% | 72.8% |
| 13 | `Realme_14_H17F1_Kanan_busuk.jpg` | Realme 14 | Busuk | Busuk | ✅ BENAR | 0.8925 | 0.9432 | 0.0% | 0.9% | 81.3% |
| 14 | `Realme_14_H17F1_Kiri_busuk.jpg` | Realme 14 | Busuk | Busuk | ✅ BENAR | 0.8040 | 0.8913 | 0.0% | 4.6% | 77.9% |
| 15 | `Realme_14_H17F2_Kanan_busuk.jpg` | Realme 14 | Busuk | Busuk | ✅ BENAR | 0.9006 | 0.9477 | 0.0% | 1.2% | 81.5% |
| 16 | `Realme_14_H17F2_Kiri_busuk.jpg` | Realme 14 | Busuk | Busuk | ✅ BENAR | 0.8269 | 0.9053 | 0.0% | 5.9% | 74.0% |

---

## 5. Ringkasan Per Kategori & Confusion Matrix

### Statistik per Kategori Kematangan

| Kondisi / Kategori | Jumlah Citra | Akurasi Klasifikasi | Rata-rata IoU | Tingkat Sukses (IoU >= 0.80) |
|---|---|---|---|---|
| **Mentah** | 4 | **100.0%** | **0.9247** | **100.0%** |
| **Matang** | 4 | **100.0%** | **0.9075** | **100.0%** |
| **Terlalu Matang** | 4 | **100.0%** | **0.8483** | **100.0%** |
| **Busuk** | 4 | **100.0%** | **0.8560** | **100.0%** |

### Confusion Matrix (4 x 4)

```
                 Prediksi: Mentah   Prediksi: Matang   Prediksi: Terlalu Matang   Prediksi: Busuk
Aktual: Mentah           4                  0                         0                  0
Aktual: Matang           0                  4                         0                  0
Aktual: T. Matang        0                  0                         4                  0
Aktual: Busuk            0                  0                         0                  4
```

---

## 6. Kesimpulan

Implementasi sistem deteksi tingkat kematangan pisang dengan metode hibrid pengolahan citra digital telah terbukti sangat efektif:
- Menghasilkan **akurasi 100%** pada dataset 16 citra acuan.
- Mencapai rata-rata IoU **0.8841** dengan tingkat keberhasilan segmentasi **100%**.
- Berhasil mengeliminasi kebutuhan model deep learning dengan memanfaatkan sinergi ruang warna HSV, ambang adaptif Otsu, dan operasi morfologi matematika.
