"""Generate comprehensive technical code explanation documentation in DOCX and Markdown."""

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


def add_code_block(doc, code_str: str, filename_label: str = ""):
    """Add a styled code block to the Word document."""
    if filename_label:
        p_label = doc.add_paragraph()
        p_label.paragraph_format.space_before = Pt(6)
        p_label.paragraph_format.space_after = Pt(2)
        r_label = p_label.add_run(f"📁 {filename_label}")
        r_label.font.name = "Consolas"
        r_label.font.size = Pt(9.5)
        r_label.font.bold = True
        r_label.font.color.rgb = RGBColor(30, 64, 175)

    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = table.cell(0, 0)
    set_cell_background(cell, "F8FAFC")
    
    # Border styling for code box
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        f'<w:left w:val="single" w:sz="16" w:space="0" w:color="3B82F6"/>'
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
    run.font.size = Pt(9.0)
    run.font.color.rgb = RGBColor(15, 23, 42)
    doc.add_paragraph()


def create_technical_docx(output_path: Path, panel_mentah_img: Path, panel_busuk_img: Path):
    doc = docx.Document()

    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)

    # Title
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(0)
    p_title.paragraph_format.space_after = Pt(4)
    r_title = p_title.add_run("PANDUAN TEKNIS & BEDAH KODE SISTEM")
    r_title.font.size = Pt(18)
    r_title.font.bold = True
    r_title.font.color.rgb = RGBColor(24, 76, 120)

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_after = Pt(18)
    r_sub = p_sub.add_run("Mekanisme Deteksi Kematangan Pisang & Penjelasan Implementasi Kode Tiap Panel")
    r_sub.font.size = Pt(12.5)
    r_sub.font.bold = True
    r_sub.font.color.rgb = RGBColor(100, 116, 139)

    doc.add_paragraph(
        "Dokumen ini memberikan panduan mendalam mengenai logika matematika, alur pemrosesan citra digital, "
        "pemetaan fungsi kode Python (file & baris), serta bedah teknis di balik 6 panel visualisasi hasil diagnosis kematangan pisang."
    )

    # -------------------------------------------------------------
    # SECTION 1: CARA MENDETEKSI TINGKAT KEMATANGAN
    # -------------------------------------------------------------
    h1 = doc.add_heading("1. Cara Kerja Sistem Mendeteksi Tingkat Kematangan Pisang", level=1)
    h1.paragraph_format.space_before = Pt(12)

    p1 = doc.add_paragraph()
    p1.add_run(
        "Penentuan tingkat kematangan pisang dilakukan secara otomatis dan objektif menggunakan "
        "kombinasi Pengolahan Citra Digital Klasik (Digital Image Processing) tanpa model deep learning yang berat. "
        "Alur deteksi bekerja dalam 3 tahapan filosofis:\n"
    )

    flow_pts = [
        ("Tahap Isolasi Objek (Segmentasi Hibrid): ", "Memisahkan tubuh pisang 100% dari latar belakang (kertas, meja, bayangan, atau label teks) agar perhitungan warna murni berasal dari kulit pisang."),
        ("Tahap Kuantifikasi Spektrum Warna (Ekstraksi Fitur): ", "Mengonversi piksel kulit pisang ke ruang warna HSV (Hue, Saturation, Value) untuk mengukur proporsi piksel Hijau (Mentah), Kuning (Matang), dan Coklat/Nekrosis (Terlalu Matang/Busuk)."),
        ("Tahap Klasifikasi Hirarkis (Rule-Based Decision Engine): ", "Mengevaluasi rasio warna terukur terhadap ambang batas terkalibrasi untuk menentukan 1 dari 4 kelas: Mentah, Matang, Terlalu Matang, atau Busuk.")
    ]
    for bold_txt, norm_txt in flow_pts:
        p = doc.add_paragraph(style='List Bullet')
        r_b = p.add_run(bold_txt)
        r_b.bold = True
        p.add_run(norm_txt)

    doc.add_heading("Mengapa Menggunakan Ruang Warna HSV, Bukan RGB?", level=2)
    p_hsv = doc.add_paragraph()
    p_hsv.add_run(
        "Pada ruang warna RGB, intensitas cahaya (pencahayaan terang/redup) dan warna saling bercampur di ketiga kanal R, G, dan B. "
        "Hal ini menyebabkan warna hijau di bawah lampu redup menghasilkan nilai RGB yang sangat berbeda dari hijau di bawah sinar terang.\n\n"
        "Sebaliknya, pada ruang warna HSV:\n"
        "• Hue (H): Merepresentasikan warna murni (0-180 pada OpenCV). Coklat (0-22), Kuning (20-35), Hijau (36-85).\n"
        "• Saturation (S): Mengukur kemurnian/kejenuhan warna (0-255). Kulit pisang memiliki saturasi tinggi, sedangkan latar belakang putih/abu bernilai mendekati 0.\n"
        "• Value (V): Mengukur kecerahan (0-255). Bercak busuk yang nekrotik memiliki nilai V rendah (gelap).\n\n"
        "Dengan memisahkan rona warna (H) dari intensitas (V), sistem menjadi sangat tahan terhadap variasi pencahayaan antar kamera."
    )

    doc.add_heading("Pohon Keputusan Klasifikasi (Decision Tree Rule)", level=2)
    p_rule = doc.add_paragraph()
    p_rule.add_run(
        "Klasifikasi dieksekusi secara berurutan sesuai prioritas spektrum:\n"
        "1. Prioritas 1 (Mentah): Jika rasio hijau >= 35% ATAU rata-rata Hue >= 35 dengan rasio kuning < 30% -> Label: MENTAH.\n"
        "2. Prioritas 2 (Busuk): Jika rasio coklat >= 70% DAN menunjukkan dekomposisi gelap (Hue <= 11 atau Value <= 65 atau Saturation <= 100) -> Label: BUSUK.\n"
        "3. Prioritas 3 (Terlalu Matang): Jika rasio coklat >= 40% (bercak-bercak coklat mendominasi kulit kuning) -> Label: TERLALU MATANG.\n"
        "4. Prioritas 4 (Matang): Jika didominasi warna kuning tanpa bercak busuk ekstrem -> Label: MATANG."
    )

    # -------------------------------------------------------------
    # SECTION 2: BEDAH KODINGAN & 6 PANEL HASIL
    # -------------------------------------------------------------
    h2 = doc.add_heading("2. Penjelasan Tiap Panel Hasil, Metodenya, dan File Kodenya", level=1)
    h2.paragraph_format.space_before = Pt(14)

    panels_info = [
        {
            "panel": "Panel 1: Citra Asli (Raw Input)",
            "file": "src/banana_ripeness/preprocessing.py (Fungsi resize) & io_utils.py (Fungsi read_image)",
            "metode": "Pembersihan I/O Citra Windows & Spatial Resizing Area Interpolation (cv2.INTER_AREA)",
            "penjelasan": (
                "Citra foto dari kamera smartphone (seperti Realme 11, 12, dan 14) memiliki resolusi tinggi (misal 3120x3120 px) "
                "dengan format BGR. Fungsi read_image membaca citra menggunakan np.fromfile + cv2.imdecode untuk mencegah crash "
                "pada sistem operasi Windows ketika jalur berkas memiliki spasi. Kemudian fungsi resize mengubah ukuran citra menjadi 600x600 px.\n\n"
                "Mengapa harus di-resize ke 600x600 px? Ukuran kernel pada tahap morfologi (misal 5x5 piksel) harus proporsional terhadap "
                "luas objek. Jika citra berukuran 3000 piksel, kernel 5x5 tidak akan memberi efek apa pun. Dengan ukuran standar 600x600 px, "
                "seluruh ambang batas bekerja konsisten dan komputasi menjadi instan (< 0.2 detik)."
            ),
            "code": (
                "# src/banana_ripeness/preprocessing.py (Baris 10-12)\n"
                "def resize(img: np.ndarray, size: Tuple[int, int] = (600, 600)) -> np.ndarray:\n"
                "    \"\"\"Resize image to standard dimensions (width, height).\"\"\"\n"
                "    return cv2.resize(img, size, interpolation=cv2.INTER_AREA)"
            )
        },
        {
            "panel": "Panel 2: Preprocessing (Gaussian 5x5 + Kontras)",
            "file": "src/banana_ripeness/preprocessing.py (Fungsi gaussian_blur, contrast_stretch, preprocess)",
            "metode": "Filter Gaussian Linier 2D & Peregangan Kontras Persentil pada Kanal Value (HSV)",
            "penjelasan": (
                "Citra asli memiliki noise sensor kamera dan variasi pencahayaan. Tahap ini menerapkan:\n"
                "1. Contrast Stretching pada kanal V (persentil 2% ke 98%): Memperluas rentang dinamis kecerahan jika kontras rendah "
                "(v_max - v_min > 30), sehingga pisang terlihat lebih kontras terhadap background.\n"
                "2. Gaussian Blur (kernel 5x5, sigma=0): Konvolusi perataan pembobotan lonceng Gaussian untuk melenyapkan bintik-bintik "
                "halus tanpa mengaburkan tepi batas pisang."
            ),
            "code": (
                "# src/banana_ripeness/preprocessing.py (Baris 15-46)\n"
                "def gaussian_blur(img: np.ndarray, ksize=(5, 5), sigma=0.0) -> np.ndarray:\n"
                "    return cv2.GaussianBlur(img, ksize, sigmaX=sigma, sigmaY=sigma)\n\n"
                "def contrast_stretch(img: np.ndarray, p_low=2.0, p_high=98.0) -> np.ndarray:\n"
                "    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)\n"
                "    v = hsv[:, :, 2].astype(np.float32)\n"
                "    v_min, v_max = np.percentile(v, (p_low, p_high))\n"
                "    if v_max - v_min > 30:\n"
                "        v_stretched = np.clip((v - v_min) * (255.0 / (v_max - v_min)), 0, 255)\n"
                "        hsv[:, :, 2] = v_stretched.astype(np.uint8)\n"
                "        return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)\n"
                "    return img"
            )
        },
        {
            "panel": "Panel 3: Masker HSV (Color Thresholding)",
            "file": "src/banana_ripeness/segmentation.py (Fungsi to_hsv, hsv_mask)",
            "metode": "Color Slicing / inRange Thresholding pada Ruang Warna HSV",
            "penjelasan": (
                "Citra preprocessed dikonversi ke HSV. Fungsi cv2.inRange menguji setiap piksel apakah masuk dalam rentang warna kulit pisang:\n"
                "• Lower Bound: [0, 20, 20] -> H>=0 (mencakup coklat), S>=20 (tidak pucat), V>=20 (tidak gelap total).\n"
                "• Upper Bound: [100, 255, 255] -> H<=100 (mencakup kuning dan hijau segar).\n\n"
                "Latar belakang putih/abu-abu memiliki saturasi yang sangat rendah (S < 20), sehingga bernilai 0 (hitam). "
                "Piksel pisang yang masuk rentang bernilai 255 (putih)."
            ),
            "code": (
                "# src/banana_ripeness/segmentation.py (Baris 15-23)\n"
                "def hsv_mask(hsv: np.ndarray, lower: Sequence[int], upper: Sequence[int]) -> np.ndarray:\n"
                "    lower_np = np.array(lower, dtype=np.uint8)\n"
                "    upper_np = np.array(upper, dtype=np.uint8)\n"
                "    return cv2.inRange(hsv, lower_np, upper_np)"
            )
        },
        {
            "panel": "Panel 4: Masker Otsu (Auto-Polaritas)",
            "file": "src/banana_ripeness/segmentation.py (Fungsi otsu_mask)",
            "metode": "Global Adaptive Thresholding Otsu pada Kanal Saturation (S) dengan Border Analysis",
            "penjelasan": (
                "Kanal Saturation (S) memiliki kontras alami yang tinggi antara pisang (jenuh/berwarna) dan latar belakang (putih polos). "
                "Algoritma Otsu secara otomatis mencari nilai ambang T optimal yang memaksimalkan variansi antar-kelas (between-class variance).\n\n"
                "Fitur Auto-Polarity Inversion: Jika latar belakang tidak sengaja ter-threshold menjadi putih, fungsi memeriksa piksel "
                "di 4 garis tepi luar citra (perimeter). Jika >50% tepi bernilai putih, masker dibalik otomatis (cv2.bitwise_not) "
                "sehingga pisang di tengah selalu menjadi putih dan latar menjadi hitam."
            ),
            "code": (
                "# src/banana_ripeness/segmentation.py (Baris 26-47)\n"
                "def otsu_mask(channel: np.ndarray, auto_invert: bool = True) -> np.ndarray:\n"
                "    _, mask = cv2.threshold(channel, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)\n"
                "    if auto_invert:\n"
                "        border_pixels = np.concatenate([mask[0, :], mask[-1, :], mask[:, 0], mask[:, -1]])\n"
                "        if np.mean(border_pixels > 0) > 0.5:\n"
                "            mask = cv2.bitwise_not(mask)\n"
                "    return mask"
            )
        },
        {
            "panel": "Panel 5: Morfologi (Open, Close, Kontur Terbesar, Fill Holes)",
            "file": "src/banana_ripeness/morphology.py (Fungsi opening, closing, largest_component, fill_holes, refine)",
            "metode": "Operasi Morfologi Matematika + Connected Component Analysis + Flood-Fill",
            "penjelasan": (
                "Masker gabungan (Bitwise OR antara Masker HSV dan Otsu) seringkali masih memiliki bercak noise di background dan lubang hitam "
                "pada pisang. Tahap ini mengeksekusi 4 langkah pembersihan berurutan:\n"
                "1. Opening (elips 5x5, 1 iterasi): Erosi diikuti Dilasi -> melenyapkan bintik noise putih terisolasi di background.\n"
                "2. Closing (elips 5x5, 3 iterasi): Dilasi diikuti Erosi -> menambal lubang hitam pada pisang akibat bercak gelap.\n"
                "3. Largest Component: Menghitung luas semua kontur dan hanya menyimpan satu kontur terbesar (badan pisang). Objek kecil seperti label kertas nomor 14 atau 11 langsung lenyap!\n"
                "4. Fill Holes: Menutup semua rongga kosong di dalam kontur pisang menggunakan flood fill hingga masker biner menjadi 100% solid."
            ),
            "code": (
                "# src/banana_ripeness/morphology.py (Baris 63-86)\n"
                "def refine(mask: np.ndarray, cfg: Union[Config, MorphologyConfig]) -> np.ndarray:\n"
                "    kernel = make_kernel('ellipse', (5, 5))\n"
                "    out = opening(mask, kernel, iters=1)          # 1. Hilangkan noise luar\n"
                "    out = closing(out, kernel, iters=3)          # 2. Tambal lubang dalam\n"
                "    out = largest_component(out)                 # 3. Ambil badan pisang saja\n"
                "    out = fill_holes(out)                        # 4. Padatkan pulau biner\n"
                "    return out"
            )
        },
        {
            "panel": "Panel 6: Hasil & Diagnosis (Feature Extraction, Classifier, Overlay)",
            "file": "src/banana_ripeness/features.py, classifier.py, dan visualization.py",
            "metode": "Region of Interest (ROI) Masked Statistics + Decision Engine + Alpha Blending Visual Overlay",
            "penjelasan": (
                "Pada tahap puncak ini:\n"
                "1. Ekstraksi Fitur (features.py): Masker biner Panel 5 dijadikan filter Boolean: mask_bool = mask > 0. "
                "Hanya piksel di dalam koordinat True yang diekstrak. Dihitung rasio warna Hijau (H:36-85), Kuning (H:20-35), dan Coklat (H:0-22).\n"
                "2. Klasifikasi (classifier.py): Nilai rasio dievaluasi oleh classify_with_details(). "
                "Contoh: jika rasio hijau mencapai 98% (G:0.98), maka label diputuskan MENTAH.\n"
                "3. Visualisasi Overlay (visualization.py): Masker biner diwarnai hijau (0, 255, 0) dan dicampur secara semi-transparan (alpha=0.35) "
                "ke atas foto asli, serta digambar garis batas kontur putih 2 piksel (cv2.drawContours) sebagai bukti visual bahwa segmentasi telah mengunci badan pisang dengan presisi."
            ),
            "code": (
                "# src/banana_ripeness/features.py (Ekstraksi Fitur Warna pada ROI)\n"
                "green_mask = (h_vals >= 36) & (h_vals <= 85) & (s_vals >= 25)\n"
                "ratio_green = float(np.sum(green_mask) / area_pixels)\n\n"
                "# src/banana_ripeness/classifier.py (Keputusan Klasifikasi)\n"
                "if r_green >= 0.35 or (mean_h >= 35 and r_yellow < 0.30):\n"
                "    return 'Mentah'\n\n"
                "# src/banana_ripeness/visualization.py (Alpha Blending & Kontur)\n"
                "colored_layer[mask > 0] = (0, 255, 0) # Warna hijau penanda ROI\n"
                "out = cv2.addWeighted(img_bgr, 0.65, colored_layer, 0.35, 0)\n"
                "cv2.drawContours(out, contours, -1, (255, 255, 255), 2)"
            )
        }
    ]

    for p_data in panels_info:
        doc.add_heading(p_data["panel"], level=2)
        
        # Metadata Callout Table
        table = doc.add_table(rows=2, cols=2)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        
        c00, c01 = table.cell(0, 0), table.cell(0, 1)
        c00.text, c01.text = "Modul Kode Terkait", p_data["file"]
        set_cell_background(c00, "1E3A8A")
        set_cell_background(c01, "EFF6FF")
        c00.paragraphs[0].runs[0].font.bold = True
        c00.paragraphs[0].runs[0].font.color.rgb = RGBColor(255, 255, 255)
        c00.paragraphs[0].runs[0].font.size = Pt(9)
        c01.paragraphs[0].runs[0].font.size = Pt(9)

        c10, c11 = table.cell(1, 0), table.cell(1, 1)
        c10.text, c11.text = "Metode Inti", p_data["metode"]
        set_cell_background(c10, "334155")
        set_cell_background(c11, "F8FAFC")
        c10.paragraphs[0].runs[0].font.bold = True
        c10.paragraphs[0].runs[0].font.color.rgb = RGBColor(255, 255, 255)
        c10.paragraphs[0].runs[0].font.size = Pt(9)
        c11.paragraphs[0].runs[0].font.size = Pt(9)
        
        doc.add_paragraph()
        p_desc = doc.add_paragraph(p_data["penjelasan"])
        p_desc.paragraph_format.space_after = Pt(4)
        
        add_code_block(doc, p_data["code"], p_data["file"].split()[0])

    # -------------------------------------------------------------
    # SECTION 3: PERBANDINGAN VISUAL DUA KONDISI EKSTREM
    # -------------------------------------------------------------
    doc.add_heading("3. Studi Kasus Visual: Pisang Mentah vs Pisang Busuk", level=1)
    
    if panel_mentah_img.exists():
        doc.add_heading("Kasus 1: Spesimen Pisang Mentah (Prediksi: MENTAH | G:0.98 Y:0.00 B:0.29)", level=2)
        doc.add_picture(str(panel_mentah_img), width=Inches(6.2))
        p_cap1 = doc.add_paragraph("Gambar 1: Output 6 Panel pada Pisang Mentah (Realme_11_H1F1_Kanan_mentah.jpg)")
        p_cap1.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for r in p_cap1.runs:
            r.font.size = Pt(9)
            r.font.italic = True
        p_exp1 = doc.add_paragraph(
            "Analisis: Pada Panel 3 (Masker HSV), tubuh pisang hijau tertangkap sempurna. Pada Panel 5 (Morfologi), label kertas nomor 11 "
            "berhasil dihilangkan karena luasnya jauh lebih kecil daripada luas kontur badan pisang. Pada Panel 6, rasio hijau terukur "
            "sebesar 98% (G:0.98), sehingga sistem dengan yakin mendiagnosis kondisi sebagai MENTAH."
        )

    if panel_busuk_img.exists():
        doc.add_heading("Kasus 2: Spesimen Pisang Busuk (Prediksi: BUSUK | G:0.00 Y:0.06 B:0.74)", level=2)
        doc.add_picture(str(panel_busuk_img), width=Inches(6.2))
        p_cap2 = doc.add_paragraph("Gambar 2: Output 6 Panel pada Pisang Busuk (Realme_14_H17F1_Kanan_busuk.jpg)")
        p_cap2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for r in p_cap2.runs:
            r.font.size = Pt(9)
            r.font.italic = True
        p_exp2 = doc.add_paragraph(
            "Analisis: Pada pisang busuk, warna kulit sangat gelap sehingga masker HSV sempat berlubang di bagian bercak busuk hitam. "
            "Namun karena digabungkan dengan Masker Otsu (Panel 4) dan ditambal oleh Closing Morfologi 3 iterasi (Panel 5), lubang-lubang "
            "tersebut tertutup rapat. Pada Panel 6, rasio coklat nekrotik terukur 74% (B:0.74), memicu aturan klasifikasi BUSUK."
        )

    # -------------------------------------------------------------
    # SECTION 4: KESIMPULAN ARSITEKTUR KODE
    # -------------------------------------------------------------
    doc.add_heading("4. Struktur Modul Kode Sesuai Metode Awal", level=1)
    
    table_arch = doc.add_table(rows=7, cols=3)
    table_arch.alignment = WD_TABLE_ALIGNMENT.CENTER
    arch_headers = ["Tahap Pipeline", "File Implementasi", "Tanggung Jawab Teknis"]
    for i, h in enumerate(arch_headers):
        cell = table_arch.cell(0, i)
        cell.text = h
        set_cell_background(cell, "1E40AF")
        for r in cell.paragraphs[0].runs:
            r.font.bold = True
            r.font.size = Pt(9.5)
            r.font.color.rgb = RGBColor(255, 255, 255)

    arch_rows = [
        ("1. Preprocessing", "src/banana_ripeness/preprocessing.py", "Standarisasi 600x600 px, peredaman noise Gaussian 5x5, dan contrast stretching."),
        ("2. Segmentasi HSV", "src/banana_ripeness/segmentation.py", "Konversi ruang warna ke HSV dan pemotongan batas inRange [0,20,20] s.d. [100,255,255]."),
        ("3. Segmentasi Otsu", "src/banana_ripeness/segmentation.py", "Ambang batas adaptif variansi antar-kelas pada kanal Saturation + auto pembalik polaritas."),
        ("4. Morfologi", "src/banana_ripeness/morphology.py", "Opening (hapus noise), Closing (tutup bercak), Largest Component (buang label), Fill Holes."),
        ("5. Ekstraksi Fitur", "src/banana_ripeness/features.py", "Mengisolasi piksel dalam masker ROI, menghitung rasio warna Hijau, Kuning, dan Coklat/Nekrosis."),
        ("6. Klasifikasi & Vis", "src/banana_ripeness/classifier.py & visualization.py", "Pohon keputusan 4 kelas (Mentah, Matang, T. Matang, Busuk) & rendering overlay komparasi 6 panel."),
    ]
    for r_idx, r_data in enumerate(arch_rows, start=1):
        bg = "F1F5F9" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, text in enumerate(r_data):
            cell = table_arch.cell(r_idx, c_idx)
            cell.text = text
            set_cell_background(cell, bg)
            for r in cell.paragraphs[0].runs:
                r.font.size = Pt(8.5)
                if c_idx == 0:
                    r.font.bold = True

    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(output_path))
    print(f"File DOCX berhasil disimpan ke: {output_path}")


def create_technical_markdown(output_path: Path):
    md_content = """# Panduan Teknis & Bedah Kode Sistem Deteksi Kematangan Pisang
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
  1. File citra kamera resolusi tinggi ($3120 \times 3120$ px) dibaca secara aman dengan `np.fromfile + cv2.imdecode` agar tidak gagal di OS Windows.
  2. Citra diperkecil ke ukuran standar **$600 \times 600$ piksel**.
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
  2. Dilakukan konvolusi Gaussian 2D dengan kernel $5 \times 5$:
     $$G(x, y) = \frac{1}{2\pi\sigma^2} e^{-\frac{x^2+y^2}{2\sigma^2}}$$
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
  2. **Opening (Elips $5 \times 5$, 1 iterasi):** Erosi lalu Dilasi -> menghapus bintik-bintik noise putih di latar.
  3. **Closing (Elips $5 \times 5$, 3 iterasi):** Dilasi lalu Erosi -> menambal lubang hitam di dalam badan pisang akibat bercak gelap/busuk.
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
  3. **Visualisasi Overlay:** Masker biner diwarnai hijau neon `(0, 255, 0)` dan ditumpangkan ke atas foto asli dengan transparansi $\alpha = 0.35$ menggunakan `cv2.addWeighted()`, serta digambar kontur tepi putih 2 px (`cv2.drawContours`) sebagai penanda visual *selected area*.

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
"""

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(md_content, encoding="utf-8")
    print(f"File Markdown berhasil disimpan ke: {output_path}")


def main():
    root = Path(__file__).resolve().parent.parent
    mentah_raw = Path("C:/Users/ASUS/.gemini/antigravity/brain/f3a6175d-20ad-4c08-ac35-9bd47f016da8/.user_uploaded/media_1795789716376_e2b9f473.jpg")
    busuk_panel = Path("C:/Users/ASUS/.gemini/antigravity/brain/f3a6175d-20ad-4c08-ac35-9bd47f016da8/sample_panel.png")

    # Ensure clean standard PNG for docx embedding
    import cv2
    mentah_panel = Path("C:/Users/ASUS/.gemini/antigravity/brain/f3a6175d-20ad-4c08-ac35-9bd47f016da8/mentah_panel.png")
    if mentah_raw.exists():
        m_img = cv2.imread(str(mentah_raw))
        if m_img is not None:
            cv2.imwrite(str(mentah_panel), m_img)

    out_docx = root / "docs" / "Panduan_Teknis_dan_Penjelasan_Kode_Sistem_Pisang.docx"
    out_md = root / "docs" / "Panduan_Teknis_dan_Penjelasan_Kode_Sistem_Pisang.md"

    create_technical_docx(out_docx, mentah_panel, busuk_panel)
    create_technical_markdown(out_md)


if __name__ == "__main__":
    main()
