# Panduan Teknis & Bedah Kode Sistem Deteksi Kematangan Pisang
## Implementasi Metode Hibrid Pengolahan Citra Digital (Digital Image Processing)

> **Dokumen Panduan Teknis Lengkap:** Menjelaskan alur deteksi kematangan, teori matematika, pemetaan file kode Python, dan bedah 6 panel hasil visualisasi.

---

## 1. Cara Kerja Sistem Mendeteksi Tingkat Kematangan Pisang

Sistem ini beroperasi secara otomatis dan objektif menggunakan metode **Pengolahan Citra Digital Klasik** tanpa memerlukan pelatihan model *deep learning* yang membutuhkan komputasi berat. 

Alur deteksi bekerja dalam 3 pilar utama:
1. **Isolasi Objek (Segmentasi Hibrid):** Memisahkan tubuh buah pisang 100% dari latar belakang putih, bayangan meja, dan label kertas nomor spesimen.
2. **Kuantifikasi Spektrum Warna (Ekstraksi Fitur Masked ROI):** Mengukur persentase piksel di dalam tubuh pisang yang tergolong warna Hijau (Mentah), Kuning (Matang), dan Coklat/Nekrosis (Terlalu Matang/Busuk) pada ruang warna HSV.
3. **Pohon Keputusan (Rule-Based Classifier):** Mengambil keputusan diagnosis berdasarkan ambang batas rasio warna terkalibrasi.

```mermaid
flowchart TD
    A["Foto Pisang Asli (Kamera)"] --> B["Preprocessing: Resize 600x600 + Gaussian Blur + Kontras"]
    B --> C["Segmentasi HSV (inRange Warna Pisang)"]
    B --> D["Segmentasi Otsu (Ambang Adaptif Kanal S)"]
    C & D --> E["Gabung Masker (Bitwise OR)"]
    E --> F["Morfologi: Opening + Closing + Kontur Terbesar + Fill Holes"]
    F --> G["Masker Biner ROI (Area Tubuh Pisang Saja)"]
    G --> H["Ekstraksi Rasio Warna: Hijau, Kuning, Coklat"]
    H --> I{"Pohon Keputusan (Classifier)"}
    I -->|Rasio Hijau >= 35%| J["MENTAH 🟢"]
    I -->|Rasio Coklat >= 70% & Dekomposisi Gelap| K["BUSUK 🔴"]
    I -->|Rasio Coklat >= 40%| L["TERLALU MATANG 🟠"]
    I -->|Dominan Kuning| M["MATANG 🟡"]
    G & J & K & L & M --> N["Visualisasi 6 Panel & Overlay Alpha-Blend"]
```

### Mengapa Menggunakan Ruang Warna HSV, Bukan RGB?
* **RGB (Red, Green, Blue):** Nilai warna dan intensitas cahaya bercampur di ketiga kanal. Cahaya redup atau bayangan mengubah nilai RGB secara drastis, sehingga warna hijau pisang di ruangan gelap bisa disalahartikan sebagai coklat.
* **HSV (Hue, Saturation, Value):**
  * **Hue ($H$):** Merepresentasikan warna murni $[0, 180]$. Coklat $[0, 22]$, Kuning $[20, 35]$, Hijau $[36, 85]$. Rona warna ini **kebal terhadap perubahan intensitas cahaya**.
  * **Saturation ($S$):** Mengukur kejenuhan/kepekatan warna $[0, 255]$. Latar belakang putih/abu-abu memiliki saturasi sangat rendah ($S < 20$), sedangkan pisang memiliki warna jenuh ($S \ge 25$).
  * **Value ($V$):** Mengukur kecerahan $[0, 255]$. Bercak nekrotik/busuk memiliki nilai $V$ sangat rendah ($V \le 60$).

---

## 2. Bedah 6 Panel Hasil, Metode, dan Kodingannya

Setiap citra spesimen menghasilkan visualisasi 6 panel debug pada file output:

---

### Panel 1: Citra Asli (*Raw Input*)
* **File Kode:** `src/banana_ripeness/preprocessing.py` & `src/banana_ripeness/io_utils.py`
* **Fungsi:** `resize(img, size=(600, 600))` dan `read_image(path)`
* **Metode:** *Image Reading via Imdecode* & *Spatial Area Downsampling (`cv2.INTER_AREA`)*
* **Cara Kerjanya:**
  1. File citra kamera resolusi tinggi ($3120 	imes 3120$ px) dibaca secara aman dengan `np.fromfile + cv2.imdecode` agar tidak gagal di OS Windows.
  2. Citra diperkecil ke ukuran standar **$600 	imes 600$ piksel**.
  3. **Tujuan:** Menjamin efisiensi komputasi seragam dan memastikan ukuran kernel filter pada tahap berikutnya memiliki skala proporsional yang tepat terhadap objek pisang.

```python
# src/banana_ripeness/preprocessing.py
def resize(img: np.ndarray, size: Tuple[int, int] = (600, 600)) -> np.ndarray:
    return cv2.resize(img, size, interpolation=cv2.INTER_AREA)
```

---

### Panel 2: Preprocessing (*Gaussian 5x5 + Kontras*)
* **File Kode:** `src/banana_ripeness/preprocessing.py`
* **Fungsi:** `gaussian_blur()`, `contrast_stretch()`, dan `preprocess()`
* **Metode:** *2D Gaussian Convolution Filter* & *Percentile-Based Contrast Stretching (Kanal V)*
* **Cara Kerjanya:**
  1. Citra dikonversi sementara ke HSV, lalu kanal $V$ diregangkan dari persentil 2% ke 98% ke rentang penuh $[0, 255]$ jika variansinya memadai ($V_{max} - V_{min} > 30$). Ini menormalkan pencahayaan antar smartphone (Realme 11 vs Realme 14).
  2. Dilakukan konvolusi Gaussian 2D dengan kernel $5 	imes 5$:
     $$G(x, y) = rac{1}{2\pi\sigma^2} e^{-rac{x^2+y^2}{2\sigma^2}}$$
  3. **Tujuan:** Mereduksi *sensor noise* dan menghaluskan variasi tekstur mikro pada kulit pisang tanpa mengaburkan tepi batas luar buah.

```python
# src/banana_ripeness/preprocessing.py
def gaussian_blur(img: np.ndarray, ksize=(5, 5), sigma=0.0) -> np.ndarray:
    return cv2.GaussianBlur(img, ksize, sigmaX=sigma, sigmaY=sigma)

def contrast_stretch(img: np.ndarray, p_low=2.0, p_high=98.0) -> np.ndarray:
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    v = hsv[:, :, 2].astype(np.float32)
    v_min, v_max = np.percentile(v, (p_low, p_high))
    if v_max - v_min > 30:
        v_stretched = np.clip((v - v_min) * (255.0 / (v_max - v_min)), 0, 255)
        hsv[:, :, 2] = v_stretched.astype(np.uint8)
        return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    return img
```

---

### Panel 3: Masker HSV (*Color Thresholding*)
* **File Kode:** `src/banana_ripeness/segmentation.py`
* **Fungsi:** `to_hsv()` dan `hsv_mask()`
* **Metode:** *Color Space Slicing (`cv2.inRange`)*
* **Cara Kerjanya:**
  1. Citra preprocessed diubah ke HSV dengan `cv2.cvtColor(img, cv2.COLOR_BGR2HSV)`.
  2. Dilakukan pemotongan biner berdasarkan rentang warna kulit pisang:
     * Lower bound: $[0, 20, 20]$
     * Upper bound: $[100, 255, 255]$
  3. Latar belakang putih/abu-abu memiliki saturasi sangat rendah ($S < 20$) sehingga langsung di-nol-kan (menjadi hitam). Bagian tubuh pisang yang masuk rentang bernilai 255 (putih).

```python
# src/banana_ripeness/segmentation.py
def hsv_mask(hsv: np.ndarray, lower: Sequence[int], upper: Sequence[int]) -> np.ndarray:
    lower_np = np.array(lower, dtype=np.uint8)
    upper_np = np.array(upper, dtype=np.uint8)
    return cv2.inRange(hsv, lower_np, upper_np)
```

---

### Panel 4: Masker Otsu (*Auto-Polaritas*)
* **File Kode:** `src/banana_ripeness/segmentation.py`
* **Fungsi:** `otsu_mask(channel, auto_invert=True)`
* **Metode:** *Otsu Global Adaptive Thresholding on Saturation Channel + Border Perimeter Analysis*
* **Cara Kerjanya:**
  1. Menerapkan algoritma Otsu pada kanal Saturation ($S$). Otsu menganalisis histogram dan menemukan nilai ambang batas $T$ optimal yang memaksimalkan variansi antar-kelas:
     $$\sigma_B^2(T) = \omega_0(T)\omega_1(T)[\mu_0(T) - \mu_1(T)]^2$$
  2. **Auto-Polarity Inversion:** Memeriksa nilai piksel di garis keliling tepi citra (perimeter). Jika tepi citra bernilai putih ($>50\%$), berarti latar belakang yang ter-threshold sebagai objek, sehingga masker otomatis dibalik (`cv2.bitwise_not`) agar pisang selalu bernilai putih dan latar hitam.

```python
# src/banana_ripeness/segmentation.py
def otsu_mask(channel: np.ndarray, auto_invert: bool = True) -> np.ndarray:
    _, mask = cv2.threshold(channel, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    if auto_invert:
        border_pixels = np.concatenate([mask[0, :], mask[-1, :], mask[:, 0], mask[:, -1]])
        if np.mean(border_pixels > 0) > 0.5:
            mask = cv2.bitwise_not(mask)
    return mask
```

---

### Panel 5: Morfologi (*Open, Close, Kontur Terbesar, Fill Holes*)
* **File Kode:** `src/banana_ripeness/morphology.py`
* **Fungsi:** `opening()`, `closing()`, `largest_component()`, `fill_holes()`, dan `refine()`
* **Metode:** *Mathematical Morphology + Connected Component Filtering + Flood-Fill*
* **Cara Kerjanya:**
  1. **Penggabungan Masker:** Masker HSV dan Otsu digabung dengan logika Bitwise OR ($M_{HSV} \lor M_{Otsu}$).
  2. **Opening (Elips $5 	imes 5$, 1 iterasi):** Erosi lalu Dilasi -> menghapus bintik-bintik noise putih di latar.
  3. **Closing (Elips $5 	imes 5$, 3 iterasi):** Dilasi lalu Erosi -> menambal lubang hitam di dalam badan pisang akibat bercak gelap/busuk.
  4. **Largest Component:** Menganalisis seluruh pulau kontur (`cv2.connectedComponentsWithStats`) dan hanya menyimpan satu kontur dengan area terluas (badan pisang). Objek asing seperti label kertas nomor "11" atau "14" dibuang di sini!
  5. **Fill Holes:** Menutup ruang kosong internal hingga tubuh pisang menjadi pulau biner solid utuh.

```python
# src/banana_ripeness/morphology.py
def refine(mask: np.ndarray, cfg: Union[Config, MorphologyConfig]) -> np.ndarray:
    kernel = make_kernel("ellipse", (5, 5))
    out = opening(mask, kernel, iters=1)          # 1. Hapus noise luar
    out = closing(out, kernel, iters=3)          # 2. Tambal lubang dalam
    out = largest_component(out)                 # 3. Ambil pisang saja
    out = fill_holes(out)                        # 4. Padatkan pulau biner
    return out
```

---

### Panel 6: Hasil & Diagnosis (*Ekstraksi Fitur, Klasifikasi, dan Overlay*)
* **File Kode:** `src/banana_ripeness/features.py`, `classifier.py`, dan `visualization.py`
* **Fungsi:** `extract_features()`, `classify_with_details()`, dan `overlay()`
* **Metode:** *Masked ROI Statistics + Rule-Based Hierarchical Decision Tree + Alpha Blending Overlay*
* **Cara Kerjanya:**
  1. **Ekstraksi Fitur Warna pada ROI:** Menggunakan masker Panel 5 sebagai filter Boolean (`mask > 0`). Piksel latar diabaikan 100%. Dihitung rasio warna:
     * **Rasio Hijau:** Piksel dengan $H \in [36, 85]$ dan $S \ge 25$.
     * **Rasio Kuning:** Piksel dengan $H \in [20, 35]$ dan $S \ge 35, V \ge 70$.
     * **Rasio Coklat/Bercak:** Piksel dengan $H \in [0, 22], V \le 110$ atau dekomposisi gelap ($V \le 60$).
  2. **Pengambilan Keputusan (Classifier):**
     * Jika `ratio_green >= 0.35` -> **MENTAH**.
     * Jika `ratio_brown >= 0.70` & `(mean_h <= 11 atau mean_v <= 65 atau mean_s <= 100)` -> **BUSUK**.
     * Jika `ratio_brown >= 0.40` -> **TERLALU MATANG**.
     * Jika dominan kuning -> **MATANG**.
  3. **Visualisasi Overlay:** Masker biner diwarnai hijau neon `(0, 255, 0)` dan ditumpangkan ke atas foto asli dengan transparansi $lpha = 0.35$ menggunakan `cv2.addWeighted()`, serta digambar kontur tepi putih 2 px (`cv2.drawContours`) sebagai penanda visual *selected area*.

```python
# src/banana_ripeness/features.py (Ekstraksi Fitur ROI)
green_mask = (h_vals >= 36) & (h_vals <= 85) & (s_vals >= 25)
ratio_green = float(np.sum(green_mask) / area_pixels)

# src/banana_ripeness/classifier.py (Keputusan Klasifikasi)
if r_green >= 0.35 or (mean_h >= 35 and r_yellow < 0.30):
    return "Mentah"

# src/banana_ripeness/visualization.py (Alpha Blending & Kontur)
colored_layer[mask > 0] = (0, 255, 0)
out = cv2.addWeighted(img_bgr, 0.65, colored_layer, 0.35, 0)
cv2.drawContours(out, contours, -1, (255, 255, 255), 2)
```

---

## 3. Ringkasan Pemetaan Kode Sesuai Arsitektur Proyek

| Tahapan Pipeline | Berkas Kode Sumber | Fungsi Utama yang Dipanggil |
|---|---|---|
| **1. Pembacaan & Resize** | `src/banana_ripeness/io_utils.py`<br>`src/banana_ripeness/preprocessing.py` | `read_image()`<br>`resize(img, (600,600))` |
| **2. Preprocessing** | `src/banana_ripeness/preprocessing.py` | `contrast_stretch()`<br>`gaussian_blur()` |
| **3. Masker HSV** | `src/banana_ripeness/segmentation.py` | `to_hsv()`<br>`hsv_mask()` |
| **4. Masker Otsu** | `src/banana_ripeness/segmentation.py` | `otsu_mask(auto_invert=True)` |
| **5. Morfologi** | `src/banana_ripeness/morphology.py` | `combine_masks()`<br>`opening()`<br>`closing()`<br>`largest_component()`<br>`fill_holes()` |
| **6. Fitur & Klasifikasi** | `src/banana_ripeness/features.py`<br>`src/banana_ripeness/classifier.py` | `extract_features()`<br>`classify_with_details()` |
| **7. Visualisasi Grid** | `src/banana_ripeness/visualization.py` | `overlay()`<br>`stage_panel()` |
| **8. Orkestrator** | `src/banana_ripeness/pipeline.py` | `BananaRipenessPipeline.run()` |
