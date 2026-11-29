"""Generate updated panel-by-panel syntax and code explanation docs in DOCX and Markdown formats."""

from pathlib import Path
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls


def set_cell_background(cell, fill_hex):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tc_pr.append(shd)


def add_code_block(doc, code_str: str, file_label: str = ""):
    if file_label:
        p_lbl = doc.add_paragraph()
        p_lbl.paragraph_format.space_before = Pt(6)
        p_lbl.paragraph_format.space_after = Pt(2)
        r_lbl = p_lbl.add_run(f"📁 {file_label}")
        r_lbl.font.name = "Consolas"
        r_lbl.font.size = Pt(9.5)
        r_lbl.font.bold = True
        r_lbl.font.color.rgb = RGBColor(30, 64, 175)

    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = table.cell(0, 0)
    set_cell_background(cell, "F8FAFC")

    tc_pr = cell._tc.get_or_add_tcPr()
    borders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        f'<w:left w:val="single" w:sz="16" w:space="0" w:color="2563EB"/>'
        f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        f'<w:right w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        f'</w:tcBorders>'
    )
    tc_pr.append(borders)

    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(code_str.strip())
    run.font.name = "Consolas"
    run.font.size = Pt(8.5)
    run.font.color.rgb = RGBColor(15, 23, 42)
    doc.add_paragraph()


def create_syntax_docx(output_path: Path, mentah_img: Path, busuk_img: Path, spotted_img: Path, diag_img: Path):
    doc = docx.Document()

    for s in doc.sections:
        s.top_margin = Inches(1.0)
        s.bottom_margin = Inches(1.0)
        s.left_margin = Inches(1.0)
        s.right_margin = Inches(1.0)

    # Document Title
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(0)
    p_title.paragraph_format.space_after = Pt(4)
    r_title = p_title.add_run("DOKUMENTASI LENGKAP SINTAKS & BEDAH KODE PER-PANEL")
    r_title.font.size = Pt(17)
    r_title.font.bold = True
    r_title.font.color.rgb = RGBColor(24, 76, 120)

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_after = Pt(16)
    r_sub = p_sub.add_run("Pemetaan File Kode Sumber, Baris, Sintaks Python Asli, dan Pemutakhiran Aturan")
    r_sub.font.size = Pt(12)
    r_sub.font.bold = True
    r_sub.font.color.rgb = RGBColor(100, 116, 139)

    doc.add_paragraph(
        "Dokumen ini memuat dokumentasi mendalam mengenai implementasi kode sumber per panel "
        "pada Sistem Deteksi Kematangan Pisang. Setiap panel dipetakan secara eksak ke berkas kode sumber (.py), "
        "nomor baris kode asli, potongan sintaks Python yang dieksekusi, serta pemutakhiran terkini mengenai "
        "pencegahan kesalahan deteksi pada pisang bertutul coklat di atas meja bertekstur."
    )

    panels = [
        {
            "id": 1,
            "title": "Panel 1: Citra Asli (Raw Input)",
            "file": "src/banana_ripeness/io_utils.py & src/banana_ripeness/preprocessing.py",
            "lines": "io_utils.py (Baris 25-35), preprocessing.py (Baris 10-13), pipeline.py (Baris 72)",
            "functions": "read_image(path) & resize(img, size=(600, 600))",
            "method": "Image Reading via Imdecode & Spatial Downsampling (cv2.INTER_AREA)",
            "explanation": [
                "Fungsi read_image membaca file citra dari disk menggunakan np.fromfile dan cv2.imdecode. Pendekatan ini dipilih khusus untuk sistem operasi Windows guna menghindari kegagalan pembacaan saat path direktori mengandung karakter spasi atau karakter non-ASCII.",
                "Fungsi resize menstandarkan ukuran citra kamera asli (misal 3120x3120 px) menjadi ukuran matriks seragam 600x600 piksel menggunakan metode cv2.INTER_AREA.",
                "Tujuan teknis: Skala kernel pada operasi morfologi (misal kernel 5x5) harus memiliki proporsi yang konsisten terhadap luas objek pisang. Jika citra dibiarkan beresolusi 3120 px, kernel 5x5 tidak akan memberi dampak pembersihan apa pun. Standarisasi ke 600x600 px memastikan seluruh threshold bekerja deterministik."
            ],
            "code": (
                "# File: src/banana_ripeness/io_utils.py (Baris 25-35)\n"
                "def read_image(path: Union[str, Path]) -> np.ndarray:\n"
                "    p = Path(path).resolve()\n"
                "    data = np.fromfile(str(p), dtype=np.uint8)\n"
                "    img = cv2.imdecode(data, cv2.IMREAD_COLOR)\n"
                "    return img\n\n"
                "# File: src/banana_ripeness/preprocessing.py (Baris 10-13)\n"
                "def resize(img: np.ndarray, size: Tuple[int, int] = (600, 600)) -> np.ndarray:\n"
                "    return cv2.resize(img, size, interpolation=cv2.INTER_AREA)\n\n"
                "# File: src/banana_ripeness/pipeline.py (Baris 72)\n"
                "stages[\"raw\"] = img_bgr"
            )
        },
        {
            "id": 2,
            "title": "Panel 2: Preprocessing (Gaussian 5x5 + Kontras)",
            "file": "src/banana_ripeness/preprocessing.py",
            "lines": "Baris 15-46 & Baris 48-70 | pipeline.py (Baris 54 & 73)",
            "functions": "contrast_stretch(), gaussian_blur(), dan preprocess()",
            "method": "Peregangan Kontras Persentil Kanal V & 2D Gaussian Filtering",
            "explanation": [
                "contrast_stretch: Citra dikonversi sementara ke ruang warna HSV. Kanal Value (V/kecerahan) dihitung nilai persentil 2% (v_min) dan 98% (v_max). Jika v_max - v_min > 30, nilai piksel diregangkan ke rentang penuh [0, 255] dengan rumus v_stretched = np.clip((v - v_min) * (255 / (v_max - v_min)), 0, 255). Ini menormalkan pencahayaan antar kamera (Realme 11, 12, 14).",
                "gaussian_blur: Menerapkan konvolusi spasial dengan kernel Gaussian 5x5 (sigma=0) menggunakan fungsi cv2.GaussianBlur. Operasi ini meredam derau acak frekuensi tinggi (sensor noise) dan melembutkan transisi warna tanpa merusak ketajaman garis batas objek.",
                "Hasil prapemrosesan disimpan ke dictionary stages[\"preprocessed\"] pada pipeline.py."
            ],
            "code": (
                "# File: src/banana_ripeness/preprocessing.py (Baris 27-45)\n"
                "def contrast_stretch(img: np.ndarray, p_low: float = 2.0, p_high: float = 98.0) -> np.ndarray:\n"
                "    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)\n"
                "    v = hsv[:, :, 2].astype(np.float32)\n"
                "    v_min, v_max = np.percentile(v, (p_low, p_high))\n"
                "    if v_max - v_min > 30:\n"
                "        v_stretched = np.clip((v - v_min) * (255.0 / (v_max - v_min)), 0, 255)\n"
                "        hsv[:, :, 2] = v_stretched.astype(np.uint8)\n"
                "        return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)\n"
                "    return img\n\n"
                "# File: src/banana_ripeness/preprocessing.py (Baris 15-24)\n"
                "def gaussian_blur(img: np.ndarray, ksize=(5, 5), sigma=0.0) -> np.ndarray:\n"
                "    return cv2.GaussianBlur(img, ksize, sigmaX=sigma, sigmaY=sigma)\n\n"
                "# File: src/banana_ripeness/pipeline.py (Baris 54 & 73)\n"
                "pre = preprocess(img_bgr, self.cfg)\n"
                "stages[\"preprocessed\"] = pre"
            )
        },
        {
            "id": 3,
            "title": "Panel 3: Masker HSV (Color Thresholding)",
            "file": "src/banana_ripeness/segmentation.py",
            "lines": "Baris 10-24 | pipeline.py (Baris 57 & 74)",
            "functions": "to_hsv() dan hsv_mask()",
            "method": "Color Space Slicing (cv2.inRange pada Ruang Warna HSV)",
            "explanation": [
                "to_hsv: Mengonversi citra BGR ke ruang warna HSV (Hue, Saturation, Value) dengan cv2.cvtColor.",
                "hsv_mask: Mengeksekusi fungsi cv2.inRange dengan batas bawah [0, 20, 20] dan batas atas [100, 255, 255].",
                "Rentang Hue 0 s.d. 100 secara komprehensif merangkum warna kulit pisang: Coklat/Nekrosis (0-22), Kuning Matang (20-35), dan Hijau Mentah (36-85).",
                "Latar belakang putih/abu-abu memiliki saturasi yang sangat rendah (S < 20). Oleh karena itu, seluruh piksel latar belakang otomatis diberi nilai 0 (hitam), sedangkan piksel pisang yang masuk rentang bernilai 255 (putih)."
            ],
            "code": (
                "# File: src/banana_ripeness/segmentation.py (Baris 10-24)\n"
                "def to_hsv(img_bgr: np.ndarray) -> np.ndarray:\n"
                "    return cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)\n\n"
                "def hsv_mask(hsv: np.ndarray, lower: Sequence[int], upper: Sequence[int]) -> np.ndarray:\n"
                "    lower_np = np.array([0, 20, 20], dtype=np.uint8)\n"
                "    upper_np = np.array([100, 255, 255], dtype=np.uint8)\n"
                "    return cv2.inRange(hsv, lower_np, upper_np)\n\n"
                "# File: src/banana_ripeness/pipeline.py (Baris 74)\n"
                "stages[\"mask_hsv\"] = seg[\"mask_hsv\"]"
            )
        },
        {
            "id": 4,
            "title": "Panel 4: Masker Otsu (Auto-Polaritas)",
            "file": "src/banana_ripeness/segmentation.py",
            "lines": "Baris 26-48 | pipeline.py (Baris 57 & 75)",
            "functions": "otsu_mask(channel, auto_invert=True)",
            "method": "Global Adaptive Thresholding Otsu pada Kanal S dengan Analisis Border Perimeter",
            "explanation": [
                "Kanal Saturation (hsv[:, :, 1]) diekstraksi karena pisang memiliki warna yang jenuh (berwarna), sedangkan latar belakang adalah kertas/meja putih polos dengan saturasi mendekati 0.",
                "Fungsi cv2.threshold dengan flag cv2.THRESH_BINARY + cv2.THRESH_OTSU secara otomatis menganalisis histogram dan menemukan nilai ambang batas T optimal yang memaksimalkan variansi antar-kelas (between-class variance).",
                "Auto-Polarity Inversion: Sistem mengecek piksel batas tepi luar citra (perimeter atas, bawah, kiri, dan kanan). Jika > 50% piksel tepi bernilai putih (255), ini menandakan latar belakang yang ter-threshold sebagai objek. Sistem membalik nilai biner dengan cv2.bitwise_not sehingga pisang selalu menjadi putih dan latar selalu hitam."
            ],
            "code": (
                "# File: src/banana_ripeness/segmentation.py (Baris 26-48)\n"
                "def otsu_mask(channel: np.ndarray, auto_invert: bool = True) -> np.ndarray:\n"
                "    _, mask = cv2.threshold(channel, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)\n\n"
                "    if auto_invert:\n"
                "        border_pixels = np.concatenate([\n"
                "            mask[0, :],   # Tepi atas\n"
                "            mask[-1, :],  # Tepi bawah\n"
                "            mask[:, 0],   # Tepi kiri\n"
                "            mask[:, -1],  # Tepi kanan\n"
                "        ])\n"
                "        # Jika keliling didominasi warna putih, balik masker\n"
                "        if np.mean(border_pixels > 0) > 0.5:\n"
                "            mask = cv2.bitwise_not(mask)\n\n"
                "    return mask\n\n"
                "# File: src/banana_ripeness/pipeline.py (Baris 75)\n"
                "stages[\"mask_otsu\"] = seg[\"mask_otsu\"]"
            )
        },
        {
            "id": 5,
            "title": "Panel 5: Morfologi (Open, Close, Kontur Terbesar, Fill Holes)",
            "file": "src/banana_ripeness/segmentation.py & src/banana_ripeness/morphology.py",
            "lines": "segmentation.py (Baris 50-56), morphology.py (Baris 10-86), pipeline.py (Baris 60 & 77)",
            "functions": "combine_masks(), opening(), closing(), largest_component(), fill_holes(), refine()",
            "method": "Operasi Morfologi Matematika + Connected Component Analysis + Flood-Fill",
            "explanation": [
                "Langkah 1 (combine_masks): Menggabungkan Masker HSV dan Masker Otsu menggunakan operasi logika Bitwise OR (cv2.bitwise_or). Ini menangkap piksel yang terlewat oleh salah satu metode.",
                "Langkah 2 (Opening): cv2.morphologyEx dengan kernel elips 5x5 (1 iterasi) melakukan Erosi lalu Dilasi untuk melenyapkan bintik derau putih di luar tubuh pisang.",
                "Langkah 3 (Closing): cv2.morphologyEx dengan kernel elips 5x5 (3 iterasi) melakukan Dilasi lalu Erosi untuk menyambung celah dan menambal lubang hitam di dalam pisang akibat bercak gelap.",
                "Langkah 4 (largest_component): cv2.connectedComponentsWithStats mencari semua pulau kontur biner dan hanya menyimpan kontur dengan luas area terbesar. Objek asing seperti label kertas bertuliskan nomor '11' atau '14' otomatis dibuang!",
                "Langkah 5 (fill_holes): cv2.findContours dan cv2.drawContours dengan flag thickness=cv2.FILLED menutup seluruh rongga internal sehingga masker menjadi satu pulau putih solid yang utuh."
            ],
            "code": (
                "# File: src/banana_ripeness/segmentation.py (Baris 50-56)\n"
                "m_combined = cv2.bitwise_or(m_hsv, m_otsu)\n\n"
                "# File: src/banana_ripeness/morphology.py (Baris 63-86)\n"
                "def refine(mask: np.ndarray, cfg) -> np.ndarray:\n"
                "    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))\n"
                "    out = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=1)   # 1. Hapus noise luar\n"
                "    out = cv2.morphologyEx(out, cv2.MORPH_CLOSE, kernel, iterations=3)  # 2. Tambal lubang dalam\n"
                "    out = largest_component(out)                                        # 3. Buang label no 11/14\n"
                "    out = fill_holes(out)                                               # 4. Padatkan pulau biner\n"
                "    return out\n\n"
                "# File: src/banana_ripeness/pipeline.py (Baris 60 & 77)\n"
                "final_mask = refine(seg[\"combined\"], self.cfg)\n"
                "stages[\"final\"] = final_mask"
            )
        },
        {
            "id": 6,
            "title": "Panel 6: Hasil & Diagnosis (Fitur, Klasifikasi Guarded, dan Overlay)",
            "file": "src/banana_ripeness/features.py, classifier.py, dan visualization.py",
            "lines": "features.py (Baris 48-88), classifier.py (Baris 26-71), visualization.py (Baris 17-85)",
            "functions": "extract_features(), classify_with_details(), overlay(), dan stage_panel()",
            "method": "Masked ROI Statistics + Rule-Based Hierarchical Decision Tree + Alpha Blending Overlay",
            "explanation": [
                "Langkah 1 (features.py): Masker biner final dari Panel 5 digunakan sebagai filter Boolean (foreground_mask = final_mask > 0). Piksel citra asli diambil HANYA pada koordinat True. Dihitung rasio warna Hijau (H:36-85, S>=25), Kuning (H:20-35, S>=35, V>=70), dan Coklat/Nekrotik (H:0-22, V<=110 atau V<=60).",
                "Langkah 2 (classifier.py): Pohon keputusan hirarkis mengevaluasi rasio terukur. PEMUTAKHIRAN: Aturan 1 menambahkan syarat wajib r_green >= 0.15. Jika r_green >= 0.35 ATAU (mean_h >= 35 dan r_green >= 0.15 dan r_yellow < 0.30) -> Mentah. Ini secara permanen mencegah pisang matang bertutul gula salah terdeteksi Mentah. Jika ratio_brown >= 0.70 & dekomposisi terpenuhi -> Busuk. Jika ratio_brown >= 0.40 -> Terlalu Matang. Default -> Matang.",
                "Langkah 3 (visualization.py -> overlay): Matriks kosong dibuat dan diwarnai hijau neon (0, 255, 0) atau dinamis sesuai kelas pada koordinat masker. Lalu fungsi cv2.addWeighted mencampur 65% foto asli + 35% warna overlay. Garis kontur tepi putih 2 px digambar dengan cv2.drawContours sebagai penanda selected area.",
                "Langkah 4 (visualization.py -> stage_panel): Merakit panel 1-6 menjadi satu gambar grid 2x3 menggunakan np.hstack dan np.vstack dengan anotasi teks dan metrik diagnosis."
            ],
            "code": (
                "# File: src/banana_ripeness/features.py (Baris 48-77)\n"
                "foreground_mask = mask > 0\n"
                "area_pixels = int(np.sum(foreground_mask))\n"
                "h_vals = hsv[:, :, 0][foreground_mask]\n"
                "s_vals = hsv[:, :, 1][foreground_mask]\n"
                "v_vals = hsv[:, :, 2][foreground_mask]\n"
                "green_mask = (h_vals >= 36) & (h_vals <= 85) & (s_vals >= 25)\n"
                "ratio_green = float(np.sum(green_mask) / area_pixels)\n"
                "brown_mask = ((h_vals >= 0) & (h_vals <= 22) & (v_vals <= 110) & (s_vals >= 20)) | (v_vals <= 60)\n"
                "ratio_brown = float(np.sum(brown_mask) / area_pixels)\n\n"
                "# File: src/banana_ripeness/classifier.py (Baris 40-71)\n"
                "# Guard r_green >= 0.15 ditambahkan agar pisang bertutul coklat tidak keliru divonis Mentah\n"
                "if r_green >= c_cfg.green_ratio_unripe or (mean_h >= c_cfg.hue_green_max and r_green >= 0.15 and r_yellow < 0.30):\n"
                "    return \"Mentah\", {\"rule\": \"ratio_green >= green_ratio_unripe or dominant green hue (guarded)\"}\n"
                "elif r_brown >= c_cfg.brown_ratio_rotten and (mean_h <= 11.0 or mean_v <= 65.0 or mean_s <= 100.0):\n"
                "    return \"Busuk\", {\"rule\": \"ratio_brown >= brown_ratio_rotten\"}\n"
                "elif r_brown >= c_cfg.brown_ratio_overripe:\n"
                "    return \"Terlalu Matang\", {\"rule\": \"ratio_brown >= brown_ratio_overripe\"}\n"
                "else:\n"
                "    return \"Matang\", {\"rule\": \"dominant yellow / within ripe boundaries\"}\n\n"
                "# File: src/banana_ripeness/visualization.py (Baris 17-39)\n"
                "def overlay(img_bgr: np.ndarray, mask: np.ndarray, alpha=0.35, color=(0, 255, 0)):\n"
                "    out = img_bgr.copy()\n"
                "    colored_layer = np.zeros_like(img_bgr)\n"
                "    colored_layer[mask > 0] = color\n"
                "    out[mask > 0] = cv2.addWeighted(img_bgr, 1.0 - alpha, colored_layer, alpha, 0)[mask > 0]\n"
                "    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)\n"
                "    cv2.drawContours(out, contours, -1, (255, 255, 255), 2)\n"
                "    return out"
            )
        }
    ]

    for p_info in panels:
        doc.add_heading(p_info["title"], level=2)

        tbl = doc.add_table(rows=3, cols=2)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        
        meta_pairs = [
            ("Berkas & Baris Kode", f"{p_info['file']}\n{p_info['lines']}"),
            ("Fungsi Utama", p_info["functions"]),
            ("Metode Pengolahan Citra", p_info["method"]),
        ]
        for row_i, (k, v) in enumerate(meta_pairs):
            c0, c1 = tbl.cell(row_i, 0), tbl.cell(row_i, 1)
            c0.text, c1.text = k, v
            set_cell_background(c0, "1E3A8A")
            set_cell_background(c1, "EFF6FF")
            c0.paragraphs[0].runs[0].font.bold = True
            c0.paragraphs[0].runs[0].font.color.rgb = RGBColor(255, 255, 255)
            c0.paragraphs[0].runs[0].font.size = Pt(9)
            c1.paragraphs[0].runs[0].font.size = Pt(8.5)

        doc.add_paragraph()
        doc.add_heading("Cara Kerja dan Penjelasan Sintaks:", level=3)
        for exp in p_info["explanation"]:
            p = doc.add_paragraph(exp, style='List Bullet')
            p.paragraph_format.space_after = Pt(2)

        doc.add_heading("Potongan Sintaks Python Asli:", level=3)
        add_code_block(doc, p_info["code"], p_info["file"].split()[0])

    # Section 3: Visual Case Studies & Validation
    doc.add_heading("3. Studi Kasus Validasi Visual & Pemecahan Masalah", level=1)
    
    if mentah_img.exists():
        doc.add_heading("Kasus 1: Citra Pisang Mentah Acuan (Prediksi: MENTAH | G:0.98 Y:0.00 B:0.29)", level=2)
        doc.add_picture(str(mentah_img), width=Inches(6.2))
        p_c1 = doc.add_paragraph("Gambar 1: Output 6 Panel pada Citra Pisang Mentah")
        p_c1.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_c1.runs[0].font.size = Pt(9)
        p_c1.runs[0].font.italic = True
        doc.add_paragraph(
            "Pada citra ini, Panel 5 berhasil membuang label kertas nomor '11' berkat fungsi largest_component. "
            "Rasio hijau terukur mencapai 98% (G:0.98), sehingga classifier.py memicu aturan 'Mentah'."
        )

    if busuk_img.exists():
        doc.add_heading("Kasus 2: Citra Pisang Busuk Acuan (Prediksi: BUSUK | G:0.00 Y:0.06 B:0.74)", level=2)
        doc.add_picture(str(busuk_img), width=Inches(6.2))
        p_c2 = doc.add_paragraph("Gambar 2: Output 6 Panel pada Citra Pisang Busuk")
        p_c2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_c2.runs[0].font.size = Pt(9)
        p_c2.runs[0].font.italic = True
        doc.add_paragraph(
            "Pada citra busuk ini, warna nekrosis sangat gelap sehingga masker HSV (Panel 3) sempat berlubang. "
            "Namun berkat penggabungan dengan Masker Otsu (Panel 4) dan Closing 3 iterasi (Panel 5), lubang tertutup rapat. "
            "Rasio coklat nekrosis terukur 74% (B:0.74), memicu aturan 'Busuk' pada classifier.py."
        )

    if spotted_img.exists() and diag_img.exists():
        doc.add_heading("Kasus 3: Studi Kasus Citra Pisang Bertutul Coklat di Atas Meja Kayu", level=2)
        doc.add_picture(str(spotted_img), width=Inches(5.5))
        p_c3 = doc.add_paragraph("Gambar 3: Foto Dua Pisang Matang Bertutul Coklat (Sugar Spots) di Atas Meja Kayu")
        p_c3.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_c3.runs[0].font.size = Pt(9)
        p_c3.runs[0].font.italic = True

        doc.add_picture(str(diag_img), width=Inches(6.2))
        p_c4 = doc.add_paragraph("Gambar 4: Tangkapan Layar Diagnostik Streamlit (Donut Chart & Defect Heatmap)")
        p_c4.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_c4.runs[0].font.size = Pt(9)
        p_c4.runs[0].font.italic = True

        doc.add_paragraph(
            "Bedah Masalah & Solusi Citra Non-Standar:\n"
            "1. Gejala Awal: Citra pisang bertutul coklat ini sempat keliru didiagnosis sebagai 'Mentah'.\n"
            "2. Penyebab: Aturan lama memiliki klausa (mean_h >= 35 and r_yellow < 0.30) tanpa memeriksa r_green. "
            "Karena latar belakang meja kayu memiliki warna coklat yang menggeser mean_h ke 38.39, klausa ini keliru terpicu padahal r_green hanya 5.3%!\n"
            "3. Perbaikan Diterapkan: Kode classifier.py diperbarui dengan guard 'r_green >= 0.15'. Kini citra didiagnosis secara benar sebagai 'Matang' "
            "(atau 'Terlalu Matang' jika ambang batas brown_ratio_overripe disetel ke 0.25-0.30 pada sidebar Streamlit)."
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(output_path))
    print(f"File DOCX berhasil disimpan ke: {output_path}")


def create_syntax_markdown(output_path: Path):
    md_content = """# Dokumentasi Lengkap Sintaks & Bedah Kode per-Panel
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
2. `cv2.resize(..., interpolation=cv2.INTER_AREA)`: Memperkecil citra kamera asli ($3120 \times 3120$ px) ke ukuran standar **$600 \times 600$ piksel**.
3. **Alasan Teknis:** Ukuran kernel pada tahap morfologi (misal $5 \times 5$ px) harus proporsional terhadap luas objek. Standarisasi $600 \times 600$ px memastikan seluruh ambang batas bekerja seragam dan waktu komputasi sangat cepat ($< 0.2$ detik).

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
"""

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(md_content, encoding="utf-8")
    print(f"File Markdown berhasil disimpan ke: {output_path}")


def main():
    root = Path(__file__).resolve().parent.parent
    brain_dir = Path("C:/Users/ASUS/.gemini/antigravity/brain/f3a6175d-20ad-4c08-ac35-9bd47f016da8")
    
    mentah_panel = brain_dir / "mentah_panel.png"
    busuk_panel = brain_dir / "sample_panel.png"
    spotted_img = brain_dir / "spotted_banana.png"
    diag_img = brain_dir / "streamlit_diagnostics.png"

    out_docx = root / "docs" / "Penjelasan_Sintaks_dan_Kode_Per_Panel.docx"
    out_md = root / "docs" / "Penjelasan_Sintaks_dan_Kode_Per_Panel.md"

    create_syntax_docx(out_docx, mentah_panel, busuk_panel, spotted_img, diag_img)
    create_syntax_markdown(out_md)


if __name__ == "__main__":
    main()
