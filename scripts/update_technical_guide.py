import sys
from pathlib import Path
import docx

def main():
    doc_path = Path(r'D:\Banana Ripeness\docs\Panduan_Teknis_dan_Penjelasan_Kode_Sistem_Pisang.docx')
    if not doc_path.exists():
        print(f'Document not found: {doc_path}', file=sys.stderr)
        sys.exit(1)
    doc = docx.Document(doc_path)
    # Add new subsection at end
    doc.add_heading('Perbaikan Guard pada Klasifikasi (Rasio Hijau ≥ 0.15)', level=2)
    para = doc.add_paragraph()
    para.add_run('Pada file ')
    para.add_run('src/banana_ripeness/classifier.py').italic = True
    para.add_run(' telah ditambahkan guard ')
    para.add_run('r_green >= 0.15').bold = True
    para.add_run(' pada aturan kelas "Mentah" untuk mencegah mis‑klasifikasi pada pisang dengan bintik coklat yang masih mentah. Guard ini memastikan bahwa rasio hijau pada citra harus minimal 15% agar dipertimbangkan sebagai "Mentah".').italic = True
    doc.save(doc_path)
    print('Technical guide updated')

if __name__ == '__main__':
    main()
