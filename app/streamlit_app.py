"""Streamlit Web Application: Sistem Deteksi Kematangan Pisang Berbasis Pengolahan Citra Digital (Versi Detail & Komprehensif)."""

import io
import json
from pathlib import Path
import sys
import time

import cv2
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

# Ensure src and root are in python path
root_dir = Path(__file__).resolve().parent.parent
src_dir = root_dir / "src"
if str(src_dir) not in sys.path:
    sys.path.insert(0, str(src_dir))
if str(root_dir) not in sys.path:
    sys.path.insert(0, str(root_dir))

from banana_ripeness.config import Config, load_config
from banana_ripeness.evaluation import evaluate_folder
from banana_ripeness.io_utils import CANONICAL_CLASSES, list_images, parse_filename_metadata, read_image
from banana_ripeness.pipeline import BananaRipenessPipeline
from banana_ripeness.visualization import LABEL_COLORS, overlay, stage_panel

# Set page configuration
st.set_page_config(
    page_title="Sistem Deteksi Kematangan Pisang",
    page_icon="🍌",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom Styling
st.markdown(
    """
    <style>
    .main-header { font-size: 2.2rem; font-weight: 700; color: #1E293B; margin-bottom: 0.2rem; }
    .sub-header { font-size: 1.05rem; color: #64748B; margin-bottom: 1.2rem; }
    .badge-mentah { background-color: #22c55e; color: white; padding: 6px 18px; border-radius: 9999px; font-weight: 700; font-size: 1.1rem; }
    .badge-matang { background-color: #eab308; color: black; padding: 6px 18px; border-radius: 9999px; font-weight: 700; font-size: 1.1rem; }
    .badge-terlalu-matang { background-color: #f97316; color: white; padding: 6px 18px; border-radius: 9999px; font-weight: 700; font-size: 1.1rem; }
    .badge-busuk { background-color: #ef4444; color: white; padding: 6px 18px; border-radius: 9999px; font-weight: 700; font-size: 1.1rem; }
    .telemetry-card { background: #F1F5F9; border-radius: 8px; padding: 10px 14px; font-size: 0.88rem; color: #334155; margin-bottom: 1rem; border-left: 4px solid #0EA5E9; }
    .insight-card { background: #FFFFFF; border-radius: 10px; padding: 16px; border: 1px solid #E2E8F0; box-shadow: 0 1px 3px rgba(0,0,0,0.05); margin-top: 10px; }
    </style>
    """,
    unsafe_allow_html=True,
)


def get_badge_html(label: str) -> str:
    slug = label.lower().replace(" ", "-")
    cls_map = {
        "mentah": "badge-mentah",
        "matang": "badge-matang",
        "terlalu-matang": "badge-terlalu-matang",
        "busuk": "badge-busuk",
    }
    css_class = cls_map.get(slug, "badge-matang")
    return f'<span class="{css_class}">{label.upper()}</span>'


# Load default config
base_cfg = load_config()

# -------------------------------------------------------------
# SIDEBAR: PARAMETER TUNING & KONTROL VISUAL
# -------------------------------------------------------------
st.sidebar.title("⚙️ Kontrol & Tuning Pipeline")

with st.sidebar.expander("1. Preprocessing", expanded=False):
    contrast_stretch = st.checkbox("Contrast Stretching (Kanal V)", value=base_cfg.preprocessing.contrast_stretch)
    blur_k = st.slider("Ukuran Gaussian Kernel", min_value=3, max_value=11, value=5, step=2)

with st.sidebar.expander("2. Segmentasi Hibrid", expanded=False):
    h_low = st.slider("HUE Min (Lower)", 0, 180, base_cfg.segmentation.hsv_lower[0])
    h_high = st.slider("HUE Max (Upper)", 0, 180, base_cfg.segmentation.hsv_upper[0])
    s_low = st.slider("SAT Min (Lower)", 0, 255, base_cfg.segmentation.hsv_lower[1])
    v_low = st.slider("VAL Min (Lower)", 0, 255, base_cfg.segmentation.hsv_lower[2])
    otsu_ch = st.selectbox("Kanal untuk Otsu", ["S", "V"], index=0 if base_cfg.segmentation.otsu_channel == "S" else 1)
    combine_mode = st.radio("Metode Gabung Masker", ["or", "and"], index=0 if base_cfg.segmentation.combine_mode == "or" else 1)

with st.sidebar.expander("3. Morfologi", expanded=False):
    close_iters = st.slider("Iterasi Closing", 1, 5, base_cfg.morphology.close_iterations)
    open_iters = st.slider("Iterasi Opening", 0, 3, base_cfg.morphology.open_iterations)
    keep_largest = st.checkbox("Ambil Kontur Terbesar", value=base_cfg.morphology.keep_largest_component)
    fill_holes_opt = st.checkbox("Isi Lubang (Fill Holes)", value=base_cfg.morphology.fill_holes)

with st.sidebar.expander("4. Ambang Klasifikasi", expanded=False):
    th_green = st.slider("Min Rasio Hijau (Mentah)", 0.1, 0.9, base_cfg.classification.green_ratio_unripe, 0.05)
    th_overripe = st.slider("Min Rasio Coklat (Terlalu Matang)", 0.05, 0.6, base_cfg.classification.brown_ratio_overripe, 0.02)
    th_rotten = st.slider("Min Rasio Coklat (Busuk)", 0.2, 0.9, base_cfg.classification.brown_ratio_rotten, 0.02)

with st.sidebar.expander("5. Kustomisasi Visualisasi Overlay", expanded=True):
    color_scheme_opt = st.selectbox(
        "Warna Overlay Panel 6:",
        ["Otomatis Sesuai Diagnosis", "Neon Green (Default)", "Cyan (Biru Muda)", "Gold / Kuning", "Crimson (Merah)"],
        index=0,
    )
    overlay_alpha = st.slider("Transparansi Overlay (Alpha):", min_value=0.10, max_value=0.85, value=0.35, step=0.05)
    show_defect_map = st.checkbox("Tampilkan Peta Sebaran Bercak Busuk", value=True)

# Build active config
active_cfg = Config()
active_cfg.preprocessing.contrast_stretch = contrast_stretch
active_cfg.preprocessing.gaussian_kernel = (blur_k, blur_k)
active_cfg.segmentation.hsv_lower = [h_low, s_low, v_low]
active_cfg.segmentation.hsv_upper = [h_high, 255, 255]
active_cfg.segmentation.otsu_channel = otsu_ch
active_cfg.segmentation.combine_mode = combine_mode
active_cfg.morphology.close_iterations = close_iters
active_cfg.morphology.open_iterations = open_iters
active_cfg.morphology.keep_largest_component = keep_largest
active_cfg.morphology.fill_holes = fill_holes_opt
active_cfg.classification.green_ratio_unripe = th_green
active_cfg.classification.brown_ratio_overripe = th_overripe
active_cfg.classification.brown_ratio_rotten = th_rotten

pipeline = BananaRipenessPipeline(cfg=active_cfg)

# -------------------------------------------------------------
# MAIN HEADER
# -------------------------------------------------------------
st.markdown('<div class="main-header">🍌 Sistem Deteksi Tingkat Kematangan Pisang</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Metode Hibrid PCD: Preprocessing + HSV Color Slicing + Otsu Thresholding + Morfologi Matematika</div>', unsafe_allow_html=True)

# Global state defaults
selected_img_bgr = None
res = None
custom_vis_overlay = None
current_filename = "custom_image.jpg"
meta = {}

tab1, tab2, tab3, tab4 = st.tabs([
    "🔍 Uji Citra Tunggal & Diagnostik",
    "📊 Evaluasi Batch & Metrik",
    "🔬 Komparasi Spasial (Before-After)",
    "📖 Bedah Arsitektur & Rumus",
])

# -------------------------------------------------------------
# TAB 1: UJI CITRA TUNGGAL & DIAGNOSTIK
# -------------------------------------------------------------
with tab1:
    col_input, col_result = st.columns([1.1, 1.3])

    with col_input:
        st.subheader("1. Pilih atau Unggah Citra Pisang")
        input_choice = st.radio("Sumber Citra:", ["Pilih dari Dataset Acuan (16 Citra)", "Unggah Citra Sendiri"], horizontal=True)

        selected_img_bgr = None
        current_filename = "custom_image.jpg"
        meta = {}

        if input_choice == "Pilih dari Dataset Acuan (16 Citra)":
            raw_dir = Path("Data/Raw").resolve()
            img_files = list_images(raw_dir)
            if img_files:
                file_names = [f.name for f in img_files]
                chosen_name = st.selectbox("Daftar Citra Spesimen Uji:", file_names)
                chosen_path = raw_dir / chosen_name
                selected_img_bgr = read_image(chosen_path)
                current_filename = chosen_name
                meta = parse_filename_metadata(chosen_path)
            else:
                st.warning("Folder Data/Raw kosong.")
        else:
            uploaded_file = st.file_uploader("Unggah foto pisang (JPG/PNG)", type=["jpg", "jpeg", "png"])
            if uploaded_file is not None:
                file_bytes = np.asarray(bytearray(uploaded_file.read()), dtype=np.uint8)
                selected_img_bgr = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
                current_filename = uploaded_file.name
                meta = parse_filename_metadata(uploaded_file.name)

        if selected_img_bgr is not None:
            st.image(cv2.cvtColor(selected_img_bgr, cv2.COLOR_BGR2RGB), caption=f"Pratinjau Citra: {current_filename}", use_container_width=True)

    if selected_img_bgr is not None:
        # Measure inference execution time
        t_start = time.perf_counter()
        res = pipeline.run(selected_img_bgr)
        exec_ms = (time.perf_counter() - t_start) * 1000.0

        # Determine custom overlay color
        if color_scheme_opt == "Otomatis Sesuai Diagnosis":
            color_map = {
                "Mentah": (0, 200, 0),          # Green
                "Matang": (0, 215, 255),        # Yellow/Gold
                "Terlalu Matang": (0, 120, 240),# Orange
                "Busuk": (30, 30, 210),         # Crimson
            }
            active_color = color_map.get(res.label, (0, 255, 0))
        elif color_scheme_opt == "Cyan (Biru Muda)":
            active_color = (255, 255, 0)
        elif color_scheme_opt == "Gold / Kuning":
            active_color = (0, 215, 255)
        elif color_scheme_opt == "Crimson (Merah)":
            active_color = (30, 30, 220)
        else:
            active_color = (0, 255, 0)

        # Generate custom overlay
        custom_vis_overlay = overlay(
            res.stages["preprocessed"],
            res.stages["final"],
            alpha=overlay_alpha,
            color=active_color,
        )

        with col_result:
            st.subheader("2. Hasil Diagnostik Kematangan")
            
            # Status Badge & Hardware Telemetry
            badge_html = get_badge_html(res.label)
            st.markdown(f"<div style='margin-bottom: 8px;'>Status Kematangan: {badge_html}</div>", unsafe_allow_html=True)
            
            # st.markdown(
            #     f"""<div class="telemetry-card">
            #     ⚡ <b>Waktu Komputasi:</b> {exec_ms:.1f} ms &nbsp;|&nbsp; 
            #     🖥️ <b>Akselerasi:</b> OpenCV OpenCL (GPU) {'Aktif ✅' if res.gpu_accelerated else 'Fallback CPU'} &nbsp;|&nbsp;
            #     📐 <b>Resolusi Input:</b> 600×600 px
            #     </div>""",
            #     unsafe_allow_html=True,
            # )

            if meta.get("label"):
                match_icon = "✅ Sesuai Ground Truth" if meta["label"] == res.label else "❌ Berbeda dari Ground Truth"
                st.caption(f"Label Asli Nama Berkas: **{meta['label']}** ({match_icon})")

            st.write(f"**Aturan Pemicu Keputusan:** `{res.decision_info.get('rule')}`")

            # Key metrics 4 columns
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Rasio Hijau", f"{res.features['ratio_green']*100:.1f}%")
            m2.metric("Rasio Kuning", f"{res.features['ratio_yellow']*100:.1f}%")
            m3.metric("Rasio Coklat", f"{res.features['ratio_brown']*100:.1f}%")
            m4.metric("Luas Pisang", f"{res.features['area_ratio']*100:.1f}%")

            # Charts: Donut Chart + Necrosis Map side-by-side
            c_chart1, c_chart2 = st.columns([1, 1])

            with c_chart1:
                st.write("**Komposisi Warna Kulit (Donut):**")
                r_g = res.features["ratio_green"] * 100
                r_y = res.features["ratio_yellow"] * 100
                r_b = res.features["ratio_brown"] * 100
                r_other = max(0.0, 100.0 - (r_g + r_y + r_b))

                fig, ax = plt.subplots(figsize=(3.4, 3.4))
                raw_labels = ["Hijau (Mentah)", "Kuning (Matang)", "Bercak Coklat", "Lainnya"]
                raw_sizes = [r_g, r_y, r_b, r_other]
                raw_colors = ["#22c55e", "#eab308", "#854d0e", "#cbd5e1"]

                # Filter components > 0.5% for clean layout
                plot_labels = [l for l, s in zip(raw_labels, raw_sizes) if s >= 0.5]
                plot_sizes = [s for s in raw_sizes if s >= 0.5]
                plot_colors = [c for c, s in zip(raw_colors, raw_sizes) if s >= 0.5]

                wedges, texts, autotexts = ax.pie(
                    plot_sizes,
                    labels=plot_labels,
                    colors=plot_colors,
                    autopct="%1.1f%%",
                    pctdistance=0.75,
                    startangle=90,
                    textprops=dict(color="#1e293b", fontsize=8),
                )
                for autotext in autotexts:
                    autotext.set_color("white")
                    autotext.set_weight("bold")
                    autotext.set_fontsize(7.5)

                centre_circle = plt.Circle((0, 0), 0.52, fc="white")
                fig.gca().add_artist(centre_circle)
                ax.axis("equal")
                plt.tight_layout()
                st.pyplot(fig)
                plt.close(fig)

            with c_chart2:
                st.write("**Peta Sebaran Bercak & Nekrosis:**")
                # Detect brown spot pixels specifically on banana
                pre_hsv = cv2.cvtColor(res.stages["preprocessed"], cv2.COLOR_BGR2HSV)
                h_ch = pre_hsv[:, :, 0]
                s_ch = pre_hsv[:, :, 1]
                v_ch = pre_hsv[:, :, 2]
                brown_spec = ((h_ch <= 22) & (v_ch <= 110) & (s_ch >= 20)) | (v_ch <= 60)
                spot_mask = (res.stages["final"] > 0) & brown_spec
                
                # Defect visualization: Red highlight on spots
                defect_vis = res.stages["preprocessed"].copy()
                defect_layer = np.zeros_like(defect_vis)
                defect_layer[spot_mask] = (0, 0, 230)  # Red in BGR
                defect_vis[spot_mask] = cv2.addWeighted(defect_vis, 0.35, defect_layer, 0.65, 0)[spot_mask]
                
                spot_count = int(np.sum(spot_mask))
                st.image(cv2.cvtColor(defect_vis, cv2.COLOR_BGR2RGB), caption=f"Bercak/Nekrosis: {spot_count:,} px ({res.features['ratio_brown']*100:.1f}%)", use_container_width=True)

            # Actionable Recommendations Card
            st.markdown('<div class="insight-card">', unsafe_allow_html=True)
            st.markdown("#### Rekomendasi Pemanfaatan & Tindakan")
            if res.label == "Mentah":
                st.markdown(
                    """
                    * **Estimasi Siap Konsumsi:** 3–5 hari ke depan pada suhu ruang ($20\text{--}25^\circ\text{C}$).
                    * **Cara Penyimpanan:** Simpan di area sejuk dan berventilasi. Hindari lemari es untuk mencegah *chilling injury*.
                    * **Potensi Pemanfaatan:** Sangat cocok untuk diolah menjadi keripik pisang gurih atau disimpan hingga matang alami.
                    """
                )
            elif res.label == "Matang":
                st.markdown(
                    """
                    * **Estimasi Masa Simpan:** 2–3 hari dalam kondisi prima.
                    * **Cara Penyimpanan:** Jauhkan dari buah pelepas etilen tinggi (seperti apel) jika ingin memperlambat pematangan.
                    * **Potensi Pemanfaatan:** **Puncak kematangan terbaik.** Sangat lezat dikonsumsi segar langsung sebagai buah meja.
                    """
                )
            elif res.label == "Terlalu Matang":
                st.markdown(
                    """
                    * **Estimasi Masa Simpan:** 1–2 hari sebelum dekomposisi lanjut.
                    * **Cara Penyimpanan:** Simpan di chiller lemari es untuk menghambat pembusukan atau kupas lalu bekukan.
                    * **Potensi Pemanfaatan:** Kandungan gula sangat tinggi dan aroma harum kuat. Sangat ideal untuk bahan olahan: **pisang goreng, bolu pisang (*banana bread*), kolak, atau smoothie**.
                    """
                )
            else:  # Busuk
                st.markdown(
                    """
                    * **Status Kelayakan:** **TIDAK LAYAK KONSUMSI.**
                    * **Tindakan:** Segera pisahkan dan buang agar spora jamur dan gas etilen tidak memicu pembusukan buah lain di sekitarnya.
                    * **Potensi Pemanfaatan:** Sangat baik dialihkan menjadi bahan pupuk kompos organik bernutrisi kalium tinggi.
                    """
                )
            st.markdown("</div>", unsafe_allow_html=True)

            # Download Center for this image
            st.write("---")
            st.write("**Pusat Unduhan Hasil Citra Ini:**")
            dl_col1, dl_col2, dl_col3 = st.columns(3)

            # 1. Download Final Mask PNG
            _, mask_buf = cv2.imencode(".png", res.stages["final"])
            dl_col1.download_button(
                label="Unduh Masker (PNG)",
                data=mask_buf.tobytes(),
                file_name=f"{Path(current_filename).stem}_mask.png",
                mime="image/png",
            )

            # 2. Download 6-Panel Grid PNG
            grid_img = stage_panel(res.stages, label=res.label, features=res.features)
            _, grid_buf = cv2.imencode(".png", grid_img)
            dl_col2.download_button(
                label="Unduh 6-Panel (PNG)",
                data=grid_buf.tobytes(),
                file_name=f"{Path(current_filename).stem}_panel.png",
                mime="image/png",
            )

            # 3. Download Diagnostics JSON
            diag_dict = {
                "filename": current_filename,
                "label": res.label,
                "rule": res.decision_info.get("rule"),
                "features": res.features,
                "exec_time_ms": round(exec_ms, 2),
            }
            dl_col3.download_button(
                label="Unduh Diagnostik (JSON)",
                data=json.dumps(diag_dict, indent=2),
                file_name=f"{Path(current_filename).stem}_diag.json",
                mime="application/json",
            )

        # 6-STAGE VISUALIZATION GRID
        st.divider()
        st.subheader("3. Visualisasi 6 Tahapan Pipeline Lengkap")
        grid_cols1 = st.columns(3)
        grid_cols1[0].image(cv2.cvtColor(res.stages["raw"], cv2.COLOR_BGR2RGB), caption="1. Citra Asli (Standarisasi 600x600)", use_container_width=True)
        grid_cols1[1].image(cv2.cvtColor(res.stages["preprocessed"], cv2.COLOR_BGR2RGB), caption="2. Preprocessed (Gaussian 5x5 + Kontras)", use_container_width=True)
        grid_cols1[2].image(res.stages["mask_hsv"], caption="3. Masker HSV (Hijau-Kuning-Coklat)", use_container_width=True)

        grid_cols2 = st.columns(3)
        grid_cols2[0].image(res.stages["mask_otsu"], caption="4. Masker Otsu (Auto-polaritas Kanal S)", use_container_width=True)
        grid_cols2[1].image(res.stages["final"], caption="5. Morfologi (Open, Close, Kontur Terbesar)", use_container_width=True)
        grid_cols2[2].image(cv2.cvtColor(custom_vis_overlay, cv2.COLOR_BGR2RGB), caption=f"6. Hasil & Diagnosis ({color_scheme_opt})", use_container_width=True)

# -------------------------------------------------------------
# TAB 2: EVALUASI BATCH & METRIK
# -------------------------------------------------------------
with tab2:
    st.subheader("Evaluasi Seluruh Dataset Uji terhadap Ground Truth")
    if st.button("Jalankan Evaluasi Batch Sekarang", type="primary"):
        with st.spinner("Memproses seluruh dataset dan menghitung metrik IoU..."):
            raw_dir = Path("Data/Raw").resolve()
            gt_dir = Path("Data/ground_truth").resolve()

            if not gt_dir.exists() or len(list_images(gt_dir)) == 0:
                st.info("Masker Ground Truth belum ada. Menghasilkan baseline ground truth...")
                from scripts.create_ground_truth import generate_precise_mask
                from banana_ripeness.io_utils import write_image
                gt_dir.mkdir(parents=True, exist_ok=True)
                for r_img in list_images(raw_dir):
                    g_img = read_image(r_img)
                    g_mask = generate_precise_mask(g_img)
                    write_image(gt_dir / f"{r_img.stem}.png", g_mask)

            df, summary = evaluate_folder(raw_dir, gt_dir, pipeline=pipeline)

            st.success("Evaluasi Selesai!")

            # 4 Summary Metric Cards
            k1, k2, k3, k4 = st.columns(4)
            k1.metric("Rata-rata IoU", f"{summary['mean_iou']:.4f}", help="Target PRD >= 0.85 (Acuan Benchmark: 0.934)")
            k2.metric("Keberhasilan Segmentasi", f"{summary['success_rate']:.1f}%", help="IoU >= 0.80, Target PRD >= 90%")
            k3.metric("Akurasi Klasifikasi", f"{summary['accuracy']:.1f}%", help="Target PRD >= 85%")
            k4.metric("Rata-rata Dice", f"{summary['mean_dice']:.4f}")

            # Visual Confusion Matrix Heatmap
            c_cm1, c_cm2 = st.columns([1.1, 1.3])

            with c_cm1:
                st.write("### Peta Panas Confusion Matrix")
                labels = ["Mentah", "Matang", "Terlalu Matang", "Busuk"]
                cm_raw = summary.get("confusion_matrix", np.zeros((4, 4), dtype=int))
                cm_matrix = np.array(cm_raw, dtype=int)

                # Persentase per baris (per label sebenarnya) = proporsi prediksi untuk tiap kelas aktual
                row_sums = cm_matrix.sum(axis=1, keepdims=True)
                cm_pct = np.divide(
                    cm_matrix.astype(float) * 100.0,
                    row_sums,
                    out=np.zeros_like(cm_matrix, dtype=float),
                    where=row_sums != 0,
                )

                fig_cm, ax_cm = plt.subplots(figsize=(4.2, 3.8))
                im = ax_cm.imshow(cm_pct, cmap="Blues", interpolation="nearest", vmin=0, vmax=100)
                ax_cm.set_xticks(np.arange(len(labels)))
                ax_cm.set_yticks(np.arange(len(labels)))
                ax_cm.set_xticklabels(labels, rotation=45, ha="right", fontsize=8)
                ax_cm.set_yticklabels(labels, fontsize=8)
                ax_cm.set_xlabel("Prediksi Sistem", fontweight="bold", fontsize=9)
                ax_cm.set_ylabel("Label Sebenarnya", fontweight="bold", fontsize=9)
                
                # Annotate values inside cells: jumlah + persentase
                for i in range(len(labels)):
                    for j in range(len(labels)):
                        val = int(cm_matrix[i, j])
                        pct = cm_pct[i, j]
                        ax_cm.text(
                            j, i, f"{val}\n({pct:.1f}%)",
                            ha="center", va="center",
                            color="white" if pct > 50 else "black",
                            fontweight="bold", fontsize=8,
                        )

                cbar = fig_cm.colorbar(im, ax=ax_cm, fraction=0.046, pad=0.04)
                cbar.set_label("Persentase (%)", fontsize=8)
                cbar.ax.tick_params(labelsize=7)

                plt.tight_layout()
                st.pyplot(fig_cm)
                plt.close(fig_cm)

                st.caption("Persentase dihitung per baris: proporsi citra dari tiap label sebenarnya yang diprediksi ke masing-masing kelas.")

            with c_cm2:
                st.write("### Performa Antar Model Perangkat Kamera")
                # Group by device
                df["device"] = df["filename"].apply(lambda fn: parse_filename_metadata(fn).get("device", "Unknown"))
                dev_grp = df.groupby("device").agg(
                    Jumlah=("filename", "count"),
                    Akurasi=("label_match", lambda x: f"{x.mean()*100:.1f}%"),
                    Mean_IoU=("iou", lambda x: f"{x.mean():.4f}"),
                    Mean_Dice=("dice", lambda x: f"{x.mean():.4f}"),
                ).reset_index()
                st.dataframe(dev_grp, use_container_width=True)

                st.write("### Rekapitulasi Per Kondisi")
                cond_records = []
                for c_name, c_s in summary.get("condition_stats", {}).items():
                    cond_records.append({
                        "Kondisi": c_name,
                        "Jumlah": c_s["count"],
                        "Akurasi (%)": round(c_s["accuracy"] * 100, 1),
                        "Mean IoU": round(c_s["mean_iou"], 4) if c_s["mean_iou"] is not None else None,
                        "Success Rate (%)": round(c_s["success_rate"] * 100, 1) if c_s["success_rate"] is not None else None,
                    })
                st.dataframe(pd.DataFrame(cond_records), use_container_width=True)

            # Tabel Confusion Matrix (Persentase) - lebar penuh
            st.write("### Confusion Matrix dalam Persentase (%)")
            df_cm_pct = pd.DataFrame(
                np.round(cm_pct, 1),
                index=[f"Aktual: {l}" for l in labels],
                columns=[f"Pred: {l}" for l in labels],
            )
            st.dataframe(
                df_cm_pct.style.format("{:.1f}%"),
                use_container_width=True,
                height=(len(labels) + 1) * 35 + 3,
            )

            st.write("### Rincian Lengkap Seluruh 16 Citra")
            st.dataframe(df[["filename", "device", "true_label", "pred_label", "iou", "dice", "label_match", "ratio_green", "ratio_yellow", "ratio_brown"]], use_container_width=True)

            # Download CSV button
            csv_data = df.to_csv(index=False).encode("utf-8")
            st.download_button(
                label="📥 Unduh Laporan Evaluasi Lengkap (CSV)",
                data=csv_data,
                file_name="laporan_evaluasi_kematangan_pisang.csv",
                mime="text/csv",
            )

# -------------------------------------------------------------
# TAB 3: KOMPARASI SPASIAL (BEFORE-AFTER)
# -------------------------------------------------------------
with tab3:
    st.subheader("Komparasi Spasial Langsung: Citra Asli vs Segmentasi & Deteksi Bercak")
    if selected_img_bgr is not None and res is not None and custom_vis_overlay is not None:
        c_comp1, c_comp2, c_comp3 = st.columns(3)
        c_comp1.image(cv2.cvtColor(res.stages["raw"], cv2.COLOR_BGR2RGB), caption="1. Citra Asli Tanpa Pemrosesan", use_container_width=True)
        c_comp2.image(res.stages["final"], caption="2. Masker Biner Solid (Area Pisang Murni)", use_container_width=True)
        c_comp3.image(cv2.cvtColor(custom_vis_overlay, cv2.COLOR_BGR2RGB), caption="3. Hasil Akhir dengan Kontur Tepi Presisi", use_container_width=True)
    else:
        st.info("Pilih citra terlebih dahulu pada Tab 1 untuk melihat komparasi spasial.")

# -------------------------------------------------------------
# TAB 4: BEDAH ARSITEKTUR & RUMUS
# -------------------------------------------------------------
with tab4:
    st.subheader("Arsitektur Pipeline Hibrid & Formulasi Matematika")
    st.markdown(
        """
        Sistem ini mengimplementasikan kombinasi terbaik dari benchmark 22 metode pengolahan citra:
        
        #### 1. Preprocessing
        * **Standarisasi Spasial:** Resize ke $600 \times 600$ piksel menggunakan interpolasi area (`cv2.INTER_AREA`).
        * **Gaussian Blur 2D:**
          $$G(x, y) = \\frac{1}{2\\pi\\sigma^2} e^{-\\frac{x^2+y^2}{2\\sigma^2}}$$
        * **Peregangan Kontras Persentil (Kanal V):**
          $$V_{out} = \\text{clip}\\left(\\frac{V - V_{p2}}{V_{p98} - V_{p2}} \\times 255, 0, 255\\right)$$
        
        #### 2. Segmentasi HSV & Otsu Thresholding
        * **Rentang HSV:** Hue $[0, 100]$, Saturation $[20, 255]$, Value $[20, 255]$.
        * **Otsu Thresholding:** Memaksimalkan variansi antar-kelas pada kanal Saturation:
          $$\\sigma_B^2(T) = \\omega_0(T)\\omega_1(T)[\\mu_0(T) - \\mu_1(T)]^2$$
        * **Pembalikan Polaritas Otomatis:** Memeriksa apakah keliling citra $>50\\%$ bernilai putih.
        
        #### 3. Morfologi Matematika
        * **Opening:** $(M \\ominus K) \\oplus K$ dengan kernel elips $5 \\times 5$ (1 iterasi) untuk menghilangkan noise latar.
        * **Closing:** $(M \\oplus K) \\ominus K$ dengan kernel elips $5 \\times 5$ (3 iterasi) untuk menutup lubang nekrosis.
        * **Largest Connected Component:** Memilih satu kontur area terluas dan membuang label kertas nomor.
        * **Fill Holes:** Menutup rongga internal tubuh pisang dengan flood fill.
        
        #### 4. Ekstraksi Fitur & Klasifikasi
        * Mengambil piksel hanya pada koordinat $M > 0$.
        * Evaluasi pohon keputusan hirarkis 4 kelas: **Mentah, Matang, Terlalu Matang, dan Busuk**.
        """
    )
