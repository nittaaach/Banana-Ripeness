# Dokumentasi Lengkap Sintaks & Bedah Kode per-Panel
## Sistem Deteksi Kematangan Pisang Berbasis Pengolahan Citra Digital (Versi Termutakhir)

> **Dokumen Panduan Teknis & Sintaks Asli:** Memuat pemetaan berkas kode sumber (.py), nomor baris kode asli, sintaks Python yang dieksekusi, serta pemutakhiran guard aturan klasifikasi dan diagnostik Streamlit.

---

## 1. Panel 1: Citra Asli (*Raw Input*)

* **Berkas Kode Sumber:** `src/banana_ripeness/io_utils.py` & `src/banana_ripeness/preprocessing.py`
* **Baris Kode:** `io_utils.py` (Baris 25-35) & `preprocessing.py` (Baris 10-13) & `pipeline.py` (Baris 72)
* **Fungsi Utama:** `read_image(path)` dan `resize(img, size=(600, 600))`
* **Metode PCD:** *Windows-Safe Image Reading via Imdecode* & *Spatial Area Interpolation (`cv2.INTER_AREA`)*

### Sintaks Python Asli:
```python
# File: src/banana_ripeness/io_utils.py (Baris 25-35)
def read_image(path: Union[str, Path]) -> np.ndarray:
    p = Path(path).resolve()
    # np.fromfile + cv2.imdecode mencegah kegagalan path spasi di Windows
    data = np.fromfile(str(p), dtype=np.uint8)
    img = cv2.imdecode(data, cv2.IMREAD_COLOR)
    return img

# File: src/banana_ripeness/preprocessing.py (Baris 10-13)
def resize(img: np.ndarray, size: Tuple[int, int] = (600, 600)) -> np.ndarray:
    return cv2.resize(img, size, interpolation=cv2.INTER_AREA)

# File: src/banana_ripeness/pipeline.py (Baris 72)
stages["raw"] = img_bgr
```

### Cara Kerja dan Penjelasan Sintaks:
1. `np.fromfile + cv2.imdecode`: Membaca berkas gambar langsung dari byte array disk. Mencegah error path di Windows saat path mengandung spasi (misal `Banana Ripeness`).
2. `cv2.resize(..., interpolation=cv2.INTER_AREA)`: Memperkecil citra kamera asli ($3120 	imes 3120$ px) ke ukuran standar **$600 	imes 600$ piksel**.
3. **Alasan Teknis:** Ukuran kernel pada tahap morfologi (misal $5 	imes 5$ px) harus proporsional terhadap luas objek. Standarisasi $600 	imes 600$ px memastikan seluruh ambang batas bekerja seragam dan waktu komputasi sangat cepat ($< 0.2$ detik).

---

## 2. Panel 2: Preprocessing (*Gaussian 5x5 + Kontras*)

* **Berkas Kode Sumber:** `src/banana_ripeness/preprocessing.py`
* **Baris Kode:** Baris 15-46 & Baris 48-70 | `pipeline.py` (Baris 54 & 73)
* **Fungsi Utama:** `contrast_stretch()`, `gaussian_blur()`, dan `preprocess()`
* **Metode PCD:** *Percentile-Based Contrast Stretching (Kanal V)* & *2D Gaussian Convolution Filter*

### Sintaks Python Asli:
```python
# File: src/banana_ripeness/preprocessing.py (Baris 27-45)
def contrast_stretch(img: np.ndarray, p_low: float = 2.0, p_high: float = 98.0) -> np.ndarray:
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    v = hsv[:, :, 2].astype(np.float32)
    v_min, v_max = np.percentile(v, (p_low, p_high))
    if v_max - v_min > 30:  # Hanya dijalankan jika terdapat variansi kontras
        v_stretched = np.clip((v - v_min) * (255.0 / (v_max - v_min)), 0, 255)
        hsv[:, :, 2] = v_stretched.astype(np.uint8)
        return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    return img

# File: src/banana_ripeness/preprocessing.py (Baris 15-24)
def gaussian_blur(img: np.ndarray, ksize=(5, 5), sigma=0.0) -> np.ndarray:
    return cv2.GaussianBlur(img, ksize, sigmaX=0.0, sigmaY=0.0)

# File: src/banana_ripeness/pipeline.py (Baris 54 & 73)
pre = preprocess(img_bgr, self.cfg)
stages["preprocessed"] = pre
```

---

## 3. Panel 3: Masker HSV (*Color Thresholding*)

* **Berkas Kode Sumber:** `src/banana_ripeness/segmentation.py`
* **Baris Kode:** Baris 10-24 | `pipeline.py` (Baris 57 & 74)
* **Fungsi Utama:** `to_hsv()` dan `hsv_mask()`
* **Metode PCD:** *Color Space Slicing (`cv2.inRange` pada Ruang Warna HSV)*

### Sintaks Python Asli:
```python
# File: src/banana_ripeness/segmentation.py (Baris 10-24)
def to_hsv(img_bgr: np.ndarray) -> np.ndarray:
    return cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)

def hsv_mask(hsv: np.ndarray, lower: Sequence[int], upper: Sequence[int]) -> np.ndarray:
    lower_np = np.array([0, 20, 20], dtype=np.uint8)     # [H_min, S_min, V_min]
    upper_np = np.array([100, 255, 255], dtype=np.uint8) # [H_max, S_max, V_max]
    return cv2.inRange(hsv, lower_np, upper_np)

# File: src/banana_ripeness/pipeline.py (Baris 74)
stages["mask_hsv"] = seg["mask_hsv"]
```

---

## 4. Panel 4: Masker Otsu (*Auto-Polaritas*)

* **Berkas Kode Sumber:** `src/banana_ripeness/segmentation.py`
* **Baris Kode:** Baris 26-48 | `pipeline.py` (Baris 57 & 75)
* **Fungsi Utama:** `otsu_mask(channel, auto_invert=True)`
* **Metode PCD:** *Global Adaptive Thresholding Otsu pada Kanal S dengan Analisis Border Perimeter*

### Sintaks Python Asli:
```python
# File: src/banana_ripeness/segmentation.py (Baris 26-48)
def otsu_mask(channel: np.ndarray, auto_invert: bool = True) -> np.ndarray:
    # channel adalah hsv[:, :, 1] (Kanal Saturation)
    _, mask = cv2.threshold(channel, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    if auto_invert:
        border_pixels = np.concatenate([
            mask[0, :],   # Tepi atas
            mask[-1, :],  # Tepi bawah
            mask[:, 0],   # Tepi kiri
            mask[:, -1],  # Tepi kanan
        ])
        # Jika > 50% piksel tepi bernilai putih, balik polaritas masker
        if np.mean(border_pixels > 0) > 0.5:
            mask = cv2.bitwise_not(mask)

    return mask

# File: src/banana_ripeness/pipeline.py (Baris 75)
stages["mask_otsu"] = seg["mask_otsu"]
```

---

## 5. Panel 5: Morfologi (*Open, Close, Kontur Terbesar, Fill Holes*)

* **Berkas Kode Sumber:** `src/banana_ripeness/segmentation.py` & `src/banana_ripeness/morphology.py`
* **Baris Kode:** `segmentation.py` (Baris 50-56), `morphology.py` (Baris 10-86), `pipeline.py` (Baris 60 & 77)
* **Fungsi Utama:** `combine_masks()`, `opening()`, `closing()`, `largest_component()`, `fill_holes()`, `refine()`
* **Metode PCD:** *Bitwise OR + Mathematical Morphology + Connected Component Analysis + Flood-Fill*

### Sintaks Python Asli:
```python
# File: src/banana_ripeness/segmentation.py (Baris 50-56)
m_combined = cv2.bitwise_or(m_hsv, m_otsu)

# File: src/banana_ripeness/morphology.py (Baris 63-86)
def refine(mask: np.ndarray, cfg) -> np.ndarray:
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))

    # 1. Opening: Erosi lalu Dilasi -> hapus bintik noise putih di latar
    out = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=1)

    # 2. Closing: Dilasi lalu Erosi -> tambal lubang hitam pada pisang busuk
    out = cv2.morphologyEx(out, cv2.MORPH_CLOSE, kernel, iterations=3)

    # 3. Largest Component: Buang objek kecil selain pisang (label no 11/14)
    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(out, connectivity=8)
    areas = stats[1:, cv2.CC_STAT_AREA]
    largest_label = 1 + int(np.argmax(areas))
    out_single = np.zeros_like(out)
    out_single[labels == largest_label] = 255

    # 4. Fill Holes: Tutup rongga kosong internal hingga solid
    contours, _ = cv2.findContours(out_single, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    filled = np.zeros_like(out_single)
    cv2.drawContours(filled, contours, -1, 255, thickness=cv2.FILLED)

    return filled

# File: src/banana_ripeness/pipeline.py (Baris 60 & 77)
final_mask = refine(seg["combined"], self.cfg)
stages["final"] = final_mask
```

---

## 6. Panel 6: Hasil & Diagnosis (*Ekstraksi Fitur, Klasifikasi Guarded, dan Overlay*)

* **Berkas Kode Sumber:** `src/banana_ripeness/features.py`, `classifier.py`, dan `visualization.py`
* **Baris Kode:** `features.py` (Baris 48-88), `classifier.py` (Baris 26-71), `visualization.py` (Baris 17-85)
* **Fungsi Utama:** `extract_features()`, `classify_with_details()`, `overlay()`, dan `stage_panel()`
* **Metode PCD:** *Masked ROI Statistics + Rule-Based Hierarchical Decision Tree + Alpha Blending Overlay*

### Sintaks Python Asli (Versi Pemutakhiran Guard):
```python
# 1. Ekstraksi Fitur Warna pada ROI (features.py Baris 48-77)
foreground_mask = final_mask > 0
area_pixels = int(np.sum(foreground_mask))
h_vals = hsv[:, :, 0][foreground_mask]
s_vals = hsv[:, :, 1][foreground_mask]
v_vals = hsv[:, :, 2][foreground_mask]

# Rasio Hijau (Mentah)
green_mask = (h_vals >= 36) & (h_vals <= 85) & (s_vals >= 25)
ratio_green = float(np.sum(green_mask) / area_pixels)

# Rasio Coklat/Nekrotik (Busuk/Terlalu Matang)
brown_mask = ((h_vals >= 0) & (h_vals <= 22) & (v_vals <= 110) & (s_vals >= 20)) | (v_vals <= 60)
ratio_brown = float(np.sum(brown_mask) / area_pixels)


# 2. Aturan Inferensi Klasifikasi (classifier.py Baris 40-71)
# Guard: r_green >= 0.15 ditambahkan agar pisang bertutul coklat tidak keliru divonis Mentah
if ratio_green >= c_cfg.green_ratio_unripe or (mean_h >= c_cfg.hue_green_max and ratio_green >= 0.15 and ratio_yellow < 0.30):
    label = "Mentah"
elif ratio_brown >= c_cfg.brown_ratio_rotten and (mean_h <= 11.0 or mean_v <= 65.0 or mean_s <= 100.0):
    label = "Busuk"
elif ratio_brown >= c_cfg.brown_ratio_overripe:
    label = "Terlalu Matang"
else:
    label = "Matang"


# 3. Alpha Blending Overlay Visual & Garis Kontur Putih (visualization.py Baris 17-39)
def overlay(img_bgr: np.ndarray, mask: np.ndarray, alpha=0.35, color=(0, 255, 0)):
    out = img_bgr.copy()
    colored_layer = np.zeros_like(img_bgr)
    colored_layer[mask > 0] = color  # Warna hijau neon / dinamis
    out[mask > 0] = cv2.addWeighted(img_bgr, 1.0 - alpha, colored_layer, alpha, 0)[mask > 0]
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cv2.drawContours(out, contours, -1, (255, 255, 255), 2)
    return out
```

---

## 7. Studi Kasus Validasi Visual: Pisang Bertutul Coklat (Meja Kayu)

Pada pengujian foto pisang dengan latar meja kayu bergaris:
* **Masalah:** Sistem versi awal mendiagnosis pisang sebagai `Mentah` karena nilai `mean_h = 38.39` memicu aturan `(mean_h >= 35 and r_yellow < 0.30)`.
* **Akar Masalah:**
  1. Latar belakang kayu memiliki warna coklat-oranye ($H \in [10, 25]$) yang ikut tertangkap oleh filter HSV pisang.
  2. Rasio hijau sebenarnya hanya **5.3%**, tetapi karena tidak ada pembatas rasio hijau minimal, aturan hijau terpicu.
* **Solusi yang Diterapkan:**
  1. Menambahkan guard `r_green >= 0.15` pada `classifier.py`.
  2. Hasil diagnosis sekarang berhasil memprediksi **"Matang"** (atau **"Terlalu Matang"** bila slider `brown_ratio_overripe` diubah ke 0.25-0.30).
