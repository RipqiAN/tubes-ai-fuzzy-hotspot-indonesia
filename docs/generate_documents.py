"""
Generator Dokumen Laporan (.docx & .pdf), Slide Presentasi (.pptx),
dan Naskah Video Presentasi (.docx & .md) untuk Tugas Besar AI Kelompok 9.
"""

from pathlib import Path
import pandas as pd

# python-docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

# reportlab (PDF profesional)
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    Image as RLImage,
    PageBreak,
)

# python-pptx
from pptx import Presentation
from pptx.util import Inches as PInches, Pt as PPt
from pptx.dml.color import RGBColor as PRGB
from pptx.enum.text import PP_ALIGN

from src.data_loader import muat_dataset_default


ROOT = Path("/home/antigravity/tubes-ai-fuzzy-hotspot")
DOCS_DIR = ROOT / "docs"
IMG_DIR = DOCS_DIR / "images"
DOCS_DIR.mkdir(parents=True, exist_ok=True)

JUDUL = (
    "Sistem Penilaian Tingkat Risiko Hotspot Kebakaran Hutan dan Lahan di Indonesia "
    "Menggunakan Fuzzy Mamdani pada Aplikasi Web Pemantauan Berbasis Data NASA FIRMS"
)
REPO_URL = "https://github.com/RipqiAN/tubes-ai-fuzzy-hotspot-indonesia"
STREAMLIT_URL = "https://tubes-ai-fuzzy-hotspot-indonesia-uijndgjmlvsbtxzrgaohcr.streamlit.app/"
GENI_URL = "https://geni-indonesia.vercel.app/"
GENI_REPO_URL = "https://github.com/dikzxz/geni-indonesia"

ANGGOTA = [
    ("101032400154", "Mahardika Kusuma Adjie"),
    ("101032400165", "Taufik Dista Nurhadi"),
    ("101032400178", "Ripqi Aqil Nurjamil"),
]

# Ambil top 10 hasil uji MODIS asli Indonesia
df_modis = muat_dataset_default("MODIS Indonesia (7 Hari — 153 Hotspot)")
df_viirs = muat_dataset_default("VIIRS NOAA-20 Indonesia (7 Hari — 917 Hotspot)")

top10_rows = []
for _, r in df_modis.head(10).iterrows():
    top10_rows.append(
        [
            str(int(r["peringkat"])),
            str(r["wilayah"]),
            str(r["acq_date"]),
            f"{r['latitude']:.3f}, {r['longitude']:.3f}",
            f"{r['frp']:.2f}",
            f"{r['confidence_num']:.0f}%",
            f"{r['skor_risiko']:.2f}",
            str(r["kategori_risiko"]),
        ]
    )

RULE_TABLE = [
    ["FRP \\ Confidence", "Confidence Rendah", "Confidence Sedang", "Confidence Tinggi"],
    ["FRP Rendah", "Rendah (R1)", "Rendah (R2)", "Sedang (R3)"],
    ["FRP Sedang", "Rendah (R4)", "Sedang (R5)", "Tinggi (R6)"],
    ["FRP Tinggi", "Sedang (R7)", "Tinggi (R8)", "Tinggi (R9)"],
]


# =============================================================================
# 1. BUAT LAPORAN WORD (.docx)
# =============================================================================
def buat_laporan_docx():
    doc = Document()

    # Margin standar 2.5 cm
    for section in doc.sections:
        section.top_margin = Inches(0.95)
        section.bottom_margin = Inches(0.95)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)

    style_normal = doc.styles["Normal"]
    style_normal.font.name = "Calibri"
    style_normal.font.size = Pt(11)

    def add_heading_custom(text, level=1):
        h = doc.add_heading(text, level=level)
        for run in h.runs:
            run.font.name = "Calibri"
            run.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)
        return h

    def add_table(headers, rows):
        t = doc.add_table(rows=1 + len(rows), cols=len(headers))
        t.style = "Light Grid Accent 1"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for j, h in enumerate(headers):
            cell = t.rows[0].cells[j]
            cell.text = h
            for p in cell.paragraphs:
                for run in p.runs:
                    run.bold = True
                    run.font.size = Pt(9.5)
        for i, row in enumerate(rows):
            for j, val in enumerate(row):
                cell = t.rows[i + 1].cells[j]
                cell.text = str(val)
                for p in cell.paragraphs:
                    for run in p.runs:
                        run.font.size = Pt(9.5)
        doc.add_paragraph("")

    # --- COVER ---
    p0 = doc.add_paragraph()
    p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r0 = p0.add_run("LAPORAN TUGAS BESAR\nMATA KULIAH KECERDASAN BUATAN\n\n")
    r0.bold = True
    r0.font.size = Pt(14)
    r0.font.color.rgb = RGBColor(0x7F, 0x1D, 0x1D)

    p1 = doc.add_paragraph()
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r1 = p1.add_run(JUDUL.upper() + "\n\n")
    r1.bold = True
    r1.font.size = Pt(16)
    r1.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)

    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r2 = p2.add_run("Topik B: Sistem Fuzzy (Model Mamdani)\nKelompok 9 — Kelas TK-48-07\n\n")
    r2.italic = True
    r2.font.size = Pt(12)

    add_table(["NIM", "Nama Anggota"], ANGGOTA)

    p3 = doc.add_paragraph()
    p3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r3 = p3.add_run(
        "\nDosen Pengampu:\nTim Dosen Kecerdasan Buatan (Dr. Budhi Irawan, ST., MT. / Dr. Andrew Brian Osmond, ST., MT. / Dr. Astri Novianty, ST., MT.)\n\n"
        f"Repository GitHub:\n{REPO_URL}\n"
        f"Web App Python (Streamlit): {STREAMLIT_URL}\n"
        f"Interactive Web App (React.js — GENI): {GENI_URL}\n"
        f"GitHub GENI (React.js): {GENI_REPO_URL}\n\n\n"
        "PROGRAM STUDI S1 TEKNIK KOMPUTER\n"
        "FAKULTAS TEKNIK ELEKTRO\n"
        "UNIVERSITAS TELKOM\n"
        "2026"
    )
    r3.bold = True
    r3.font.size = Pt(11)
    doc.add_page_break()

    # --- BAB 1 ---
    add_heading_custom("BAB 1. PENDAHULUAN", level=1)
    add_heading_custom("1.1 Latar Belakang", level=2)
    doc.add_paragraph(
        "Kebakaran hutan dan lahan (karhutla) merupakan salah satu bencana ekologis tahunan yang berdampak besar "
        "terhadap lingkungan, kesehatan masyarakat, dan perekonomian di Indonesia. Untuk memantau kemunculan titik panas "
        "(hotspot) secara cepat, berbagai sistem pemantauan seperti NASA FIRMS (Fire Information for Resource Management System) "
        "maupun portal nasional seperti SiPongi+ Kementerian Kehutanan memanfaatkan citra satelit penginderaan jauh (MODIS dan VIIRS)."
    )
    doc.add_paragraph(
        "Namun, data mentah hotspot dari NASA FIRMS hanya menyajikan koordinat lokasi serta atribut numerik mentah seperti "
        "FRP (Fire Radiative Power, ukuran energi radiasi panas api dalam satuan Megawatt) dan Confidence (tingkat keyakinan satelit "
        "bahwa anomali suhu adalah api nyata). Akibatnya, semua titik panas pada peta tampak setara sehingga petugas atau pengguna "
        "kesulitan menentukan titik mana yang paling berbahaya dan harus diprioritaskan terlebih dahulu."
    )
    doc.add_paragraph(
        "Di sisi lain, penentuan tingkat risiko kebakaran bersifat samar (ambigu) dan tidak tepat jika dipotong dengan aturan tegas "
        "(crisp set) yang kaku. Sebagai contoh, titik dengan FRP 29 MW dan FRP 30 MW seharusnya tidak mengalami lonjakan status "
        "risiko secara ekstrem hanya karena melewati satu angka ambang batas. Oleh karena itu, dirancang sistem penilaian risiko "
        "berbasis Sistem Berbasis Pengetahuan Fuzzy (Model Mamdani) dalam bahasa Python yang diintegrasikan ke dalam aplikasi web pemantauan interaktif."
    )

    add_heading_custom("1.2 Rumusan Masalah", level=2)
    for item in [
        "Bagaimana merancang model Sistem Berbasis Pengetahuan Fuzzy (Model Mamdani) untuk menilai tingkat risiko titik panas kebakaran hutan dan lahan berdasarkan atribut FRP dan Confidence dari NASA FIRMS?",
        "Bagaimana mengimplementasikan algoritma Fuzzy Mamdani secara transparan dalam bahasa pemrograman Python beserta aplikasi web pemantauan interaktif wilayah Indonesia?",
        "Bagaimana hasil pengujian dan pemeringkatan prioritas titik panas paling berbahaya pada data resmi NASA FIRMS Indonesia?",
    ]:
        doc.add_paragraph(item, style="List Bullet")

    add_heading_custom("1.3 Tujuan", level=2)
    for item in [
        "Menghasilkan skor tingkat risiko numerik (0–100) serta kategori risiko (Rendah, Sedang, Tinggi) yang luwes terhadap nilai batas samar.",
        "Menyediakan aplikasi web pemantauan berbasis Python (Streamlit + Folium) yang dapat memuat data NASA FIRMS secara offline (CSV), live feed resmi, maupun API key.",
        "Memudahkan penentuan prioritas penanganan titik panas paling berbahaya beserta visualisasi transparan proses Fuzzifikasi, Inferensi, dan Defuzzifikasi Centroid.",
    ]:
        doc.add_paragraph(item, style="List Bullet")

    # --- BAB 2 ---
    add_heading_custom("BAB 2. DASAR TEORI", level=1)
    add_heading_custom("2.1 Data Hotspot NASA FIRMS", level=2)
    doc.add_paragraph(
        "NASA FIRMS (Fire Information for Resource Management System) menyediakan data anomali suhu permukaan aktif (Near Real-Time) "
        "dari sensor satelit MODIS (Terra & Aqua) dan VIIRS (NOAA-20, NOAA-21, Suomi-NPP). Dua atribut utama yang digunakan dalam penilaian risiko:"
    )
    doc.add_paragraph(
        "• FRP (Fire Radiative Power): laju energi radiasi panas yang dipancarkan kebakaran dalam satuan Megawatt (MW). Semakin besar nilai FRP, semakin kuat intensitas nyala api.",
        style="List Bullet",
    )
    doc.add_paragraph(
        "• Confidence (Tingkat Kepercayaan): derajat keyakinan algoritma deteksi satelit bahwa titik panas adalah kebakaran aktif (skala 0–100% pada MODIS, atau kategori low/nominal/high pada VIIRS yang juga sejalan dengan ambang SiPongi Kemenhut: <30% rendah, 30–79% sedang, ≥80% tinggi).",
        style="List Bullet",
    )

    add_heading_custom("2.2 Sistem Berbasis Pengetahuan Fuzzy (Model Mamdani)", level=2)
    doc.add_paragraph(
        "Konsep himpunan fuzzy diperkenalkan oleh Lotfi A. Zadeh (1965) untuk memodelkan ketidakpastian dan persepsi manusia melalui "
        "derajat keanggotaan μ(x) pada interval [0, 1]. Sesuai arsitektur Sistem Berbasis Pengetahuan (SBP) Fuzzy, terdapat empat komponen utama:"
    )
    for item in [
        "Modul Fuzzifikasi: mengubah nilai masukan numerik tegas (crisp input) menjadi nilai linguistik beserta derajat keanggotaannya menggunakan fungsi keanggotaan (kurva Segitiga dan Trapesium).",
        "Basis Pengetahuan (Rule Base): kumpulan aturan logika pakar berbentuk IF <kondisi> THEN <konsekuen>.",
        "Modul Inferensi (Model Mamdani): mengevaluasi aturan menggunakan operator AND = min(μ1, μ2) untuk memperoleh nilai α-predikat, memotong grafik output setinggi α (metode Clipping), lalu menggabungkan seluruh aturan aktif menggunakan operator OR = max (Agregasi).",
        "Modul Defuzzifikasi (Centroid / Center of Gravity): mengubah area hasil agregasi menjadi satu nilai crisp akhir menggunakan rumus x' = Σ(x · μ(x)) / Σ μ(x).",
    ]:
        doc.add_paragraph(item, style="List Number")

    # --- BAB 3 ---
    add_heading_custom("BAB 3. PERANCANGAN SISTEM", level=1)
    add_heading_custom("3.1 Variabel Input, Output, dan Fungsi Keanggotaan", level=2)
    doc.add_paragraph(
        "Sistem menerima 2 variabel input dari NASA FIRMS (FRP dan Confidence) dan menghasilkan 1 variabel output berupa Skor Tingkat Risiko [0, 100]:"
    )
    add_table(
        ["Variabel", "Himpunan Linguistik", "Tipe Kurva", "Parameter Titik"],
        [
            ["Input 1: FRP (MW)", "Rendah", "Trapesium Bahu Kiri", "(0, 0, 10, 30)"],
            ["Input 1: FRP (MW)", "Sedang", "Segitiga", "(10, 35, 60)"],
            ["Input 1: FRP (MW)", "Tinggi", "Trapesium Bahu Kanan", "(40, 70, ∞, ∞)"],
            ["Input 2: Confidence (%)", "Rendah", "Trapesium Bahu Kiri", "(0, 0, 30, 50)"],
            ["Input 2: Confidence (%)", "Sedang", "Trapesium", "(30, 50, 65, 80)"],
            ["Input 2: Confidence (%)", "Tinggi", "Trapesium Bahu Kanan", "(65, 85, 100, 100)"],
            ["Output: Risiko (0–100)", "Rendah", "Trapesium Bahu Kiri", "(0, 0, 25, 45)"],
            ["Output: Risiko (0–100)", "Sedang", "Segitiga", "(25, 50, 75)"],
            ["Output: Risiko (0–100)", "Tinggi", "Trapesium Bahu Kanan", "(55, 75, 100, 100)"],
        ],
    )
    doc.add_paragraph("Kategori keputusan akhir berdasarkan skor crisp: Rendah (< 40), Sedang (40 – 69,99), dan Tinggi (≥ 70).")

    doc.add_picture(str(IMG_DIR / "01_fungsi_keanggotaan.png"), width=Inches(6.2))
    cap1 = doc.add_paragraph("Gambar 3.1 Kurva Fungsi Keanggotaan Input (FRP, Confidence) dan Output (Tingkat Risiko).")
    cap1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap1.runs[0].italic = True
    cap1.runs[0].font.size = Pt(9.5)

    add_heading_custom("3.2 Basis Aturan (Rule Base)", level=2)
    doc.add_paragraph("Disusun 3 × 3 = 9 aturan fuzzy berdasarkan logika kepakaran bahaya kebakaran hutan:")
    add_table(RULE_TABLE[0], RULE_TABLE[1:])

    add_heading_custom("3.3 Contoh Perhitungan Manual (Verifikasi Metode)", level=2)
    doc.add_paragraph(
        "Diambil satu titik uji kasus batas samar dengan FRP = 25 MW dan Confidence = 77%:"
    )
    doc.add_paragraph(
        "1) Fuzzifikasi:\n"
        "   • FRP = 25 MW → μ_Rendah = (30 − 25)/20 = 0,25 ; μ_Sedang = (25 − 10)/25 = 0,60 ; μ_Tinggi = 0.\n"
        "   • Confidence = 77% → μ_Rendah = 0 ; μ_Sedang = (80 − 77)/15 = 0,20 ; μ_Tinggi = (77 − 65)/20 = 0,60.\n"
        "2) Inferensi Mamdani (AND = min) pada 4 aturan yang aktif:\n"
        "   • R2 (FRP Rendah & Conf Sedang → Risiko Rendah): α = min(0,25 ; 0,20) = 0,20\n"
        "   • R3 (FRP Rendah & Conf Tinggi → Risiko Sedang): α = min(0,25 ; 0,60) = 0,25\n"
        "   • R5 (FRP Sedang & Conf Sedang → Risiko Sedang): α = min(0,60 ; 0,20) = 0,20\n"
        "   • R6 (FRP Sedang & Conf Tinggi → Risiko Tinggi): α = min(0,60 ; 0,60) = 0,60\n"
        "3) Agregasi (OR = max) per himpunan output:\n"
        "   • Risiko Rendah = 0,20 | Risiko Sedang = max(0,25 ; 0,20) = 0,25 | Risiko Tinggi = 0,60.\n"
        "4) Defuzzifikasi Centroid:\n"
        "   • Perhitungan manual 10 titik sampel (x = 10, 20, ..., 100):\n"
        "     y* = [(10+20+30)·0,20 + (40+50+60)·0,25 + (70+80+90+100)·0,60] / [3(0,20) + 3(0,25) + 4(0,60)]\n"
        "     y* = (12 + 37,5 + 204) / 3,75 = 253,5 / 3,75 = 67,60 (Kategori: Sedang).\n"
        "   • Perhitungan akurat Python (201 titik sampel dengan langkah 0,5): 62,71 (Kategori: Sedang).\n"
        "   Perbedaan kecil tersebut sesuai teori karena semakin banyak titik sampel diskrit, titik pusat massa area semakin presisi."
    )

    doc.add_picture(str(IMG_DIR / "03_defuzzifikasi_centroid.png"), width=Inches(5.8))
    cap2 = doc.add_paragraph("Gambar 3.2 Visualisasi Area Clipping, Agregasi, dan Titik Centroid untuk FRP = 25 MW, Confidence = 77%.")
    cap2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap2.runs[0].italic = True
    cap2.runs[0].font.size = Pt(9.5)

    # --- BAB 4 ---
    add_heading_custom("BAB 4. IMPLEMENTASI DAN PENGUJIAN", level=1)
    add_heading_custom("4.1 Implementasi Program Python & Aplikasi Web Pemantauan", level=2)
    doc.add_paragraph(
        f"Seluruh kode program dibangun 100% menggunakan bahasa Python dan dipublikasikan pada GitHub: {REPO_URL}. "
        "Struktur modul utama meliputi:"
    )
    for item in [
        "src/fuzzy_mamdani.py: implementasi transparan fungsi segitiga, trapesium, fuzzifikasi, inferensi Mamdani (min-max & clipping), dan defuzzifikasi Centroid tanpa library fuzzy black-box.",
        "src/data_loader.py: pemuat data NASA FIRMS mendukung 4 jalur — dataset CSV offline bawaan, live feed resmi NASA FIRMS tanpa API key, NASA FIRMS Area API (MAP_KEY), serta upload CSV manual — lengkap dengan penyaringan koordinat wilayah Indonesia.",
        "src/visualisasi.py: penghasil grafik kurva keanggotaan dan diagram area Centroid.",
        "app.py: antarmuka web pemantauan interaktif berbasis Streamlit & Folium (peta OpenStreetMap/Satelit, ranking prioritas, grafik Plotly, serta simulator bedah proses Fuzzy).",
        "notebooks/Simulasi_Fuzzy_Mamdani_NASA_FIRMS.ipynb: notebook eksperimen siap jalankan di Google Colab.",
        f"Web App Python Live (Streamlit): {STREAMLIT_URL}",
        f"Interactive Web App Pendukung (React.js — GENI): {GENI_URL} (kode sumber: {GENI_REPO_URL}) — antarmuka web pemantauan interaktif berbasis React.js yang melengkapi pemantauan titik panas Indonesia dengan visualisasi heatmap kepadatan, kualitas udara PM2.5, arah angin, dan proyeksi sebaran asap.",
    ]:
        doc.add_paragraph(item, style="List Bullet")

    doc.add_picture(str(IMG_DIR / "05_tampilan_web_streamlit.png"), width=Inches(5.6))
    cap3 = doc.add_paragraph("Gambar 4.1 Tampilan Aplikasi Web Pemantauan Risiko Hotspot Indonesia (Streamlit + Folium OpenStreetMap).")
    cap3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap3.runs[0].italic = True
    cap3.runs[0].font.size = Pt(9.5)

    add_heading_custom("4.2 Hasil Pengujian pada Dataset Resmi NASA FIRMS Indonesia", level=2)
    n_m = len(df_modis)
    m_t = int((df_modis["kategori_risiko"] == "Tinggi").sum())
    m_s = int((df_modis["kategori_risiko"] == "Sedang").sum())
    m_r = int((df_modis["kategori_risiko"] == "Rendah").sum())

    n_v = len(df_viirs)
    v_t = int((df_viirs["kategori_risiko"] == "Tinggi").sum())
    v_s = int((df_viirs["kategori_risiko"] == "Sedang").sum())
    v_r = int((df_viirs["kategori_risiko"] == "Rendah").sum())

    doc.add_paragraph(
        f"Pengujian dilakukan menggunakan data resmi satelit NASA FIRMS wilayah Indonesia periode 18–25 Desember 2026:\n"
        f"• Dataset MODIS (n = {n_m} titik, confidence numerik 0–100%): {m_t} titik Risiko Tinggi ({m_t/n_m*100:.1f}%), "
        f"{m_s} titik Risiko Sedang ({m_s/n_m*100:.1f}%), dan {m_r} titik Risiko Rendah ({m_r/n_m*100:.1f}%).\n"
        f"• Dataset VIIRS NOAA-20 (n = {n_v} titik, resolusi 375m): {v_t} titik Risiko Tinggi ({v_t/n_v*100:.1f}%), "
        f"{v_s} titik Risiko Sedang ({v_s/n_v*100:.1f}%), dan {v_r} titik Risiko Rendah ({v_r/n_v*100:.1f}%)."
    )

    doc.add_picture(str(IMG_DIR / "04_hasil_pengujian_modis.png"), width=Inches(6.2))
    cap4 = doc.add_paragraph("Gambar 4.2 Distribusi Kategori Risiko dan Pemetaan FRP vs Confidence pada 153 Hotspot MODIS Indonesia.")
    cap4.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap4.runs[0].italic = True
    cap4.runs[0].font.size = Pt(9.5)

    doc.add_paragraph("Tabel 4.1 menampilkan 10 titik panas paling berbahaya (prioritas utama) hasil pemeringkatan sistem:")
    add_table(
        ["Rank", "Wilayah", "Tanggal", "Koordinat", "FRP (MW)", "Conf.", "Skor", "Kategori"],
        top10_rows,
    )

    add_heading_custom("4.3 Analisis Hasil", level=2)
    doc.add_paragraph(
        "Berdasarkan hasil pengujian, metode Fuzzy Mamdani berhasil membedakan tingkat bahaya antar titik panas yang sebelumnya "
        "tampak setara pada data mentah NASA FIRMS. Titik dengan energi panas (FRP) ekstrem seperti 238,69 MW di Sulawesi "
        "dan 97,81 MW di Kalimantan langsung memperoleh skor maksimum 82,15 (Risiko Tinggi) sehingga otomatis berada di peringkat teratas. "
        "Sementara itu, titik pada daerah perbatasan samar (misalnya FRP sedang dengan confidence tinggi atau sebaliknya) tidak melonjak "
        "secara kaku melainkan memperoleh skor gradasi yang halus pada rentang Sedang."
    )

    # --- BAB 5 ---
    add_heading_custom("BAB 5. KESIMPULAN DAN SARAN", level=1)
    add_heading_custom("5.1 Kesimpulan", level=2)
    for item in [
        "Sistem penilaian risiko hotspot kebakaran hutan dan lahan di Indonesia menggunakan metode Fuzzy Mamdani (Fuzzifikasi, Inferensi Min-Max Clipping, dan Defuzzifikasi Centroid) telah berhasil dirancang dan diimplementasikan 100% dalam bahasa Python.",
        "Pengujian terhadap 153 titik panas MODIS dan 917 titik panas VIIRS NOAA-20 resmi NASA FIRMS Indonesia menunjukkan sistem mampu mengelompokkan dan mengurutkan titik paling berbahaya secara akurat dan konsisten dengan perhitungan manual.",
        "Aplikasi web pemantauan berbasis Streamlit dan Folium memudahkan pengguna memantau sebaran risiko di peta Indonesia, memfilter wilayah, serta melihat proses perhitungan Fuzzy secara interaktif.",
    ]:
        doc.add_paragraph(item, style="List Number")

    add_heading_custom("5.2 Saran Pengembangan", level=2)
    doc.add_paragraph(
        "Pada pengembangan selanjutnya, sistem dapat diperkaya dengan menambahkan variabel input lingkungan seperti kecepatan angin, "
        "kelembapan udara, atau indeks kualitas udara (PM2.5), serta sistem notifikasi peringatan dini otomatis bagi petugas lapangan."
    )

    add_heading_custom("DAFTAR PUSTAKA", level=1)
    for ref in [
        "Dubois, D., & Prade, H. (1980). Fuzzy Sets and Systems: Theory and Applications. Academic Press.",
        "Suyanto. (2008). Soft Computing: Membangun Mesin Ber-IQ Tinggi. Penerbit Informatika, Bandung.",
        "NASA LANCE FIRMS. (2026). Fire Information for Resource Management System (FIRMS) Active Fire Data & API. https://firms.modaps.eosdis.nasa.gov/",
        "Kementerian Kehutanan RI. (2026). SiPongi+ Sistem Pemantauan Karhutla Indonesia. https://sipongi.gakkum.kehutanan.go.id/",
    ]:
        doc.add_paragraph(ref, style="List Bullet")

    out_docx = DOCS_DIR / "Laporan_Tubes_AI_Kelompok_9_Fuzzy_Mamdani.docx"
    doc.save(out_docx)
    print("DOCX dibuat:", out_docx)


# =============================================================================
# 2. BUAT LAPORAN PDF RAPI (.pdf) DENGAN REPORTLAB
# =============================================================================
def buat_laporan_pdf():
    out_pdf = DOCS_DIR / "Laporan_Tubes_AI_Kelompok_9_Fuzzy_Mamdani.pdf"
    doc = SimpleDocTemplate(
        str(out_pdf),
        pagesize=A4,
        leftMargin=2.2 * cm,
        rightMargin=2.2 * cm,
        topMargin=2.0 * cm,
        bottomMargin=2.0 * cm,
    )
    styles = getSampleStyleSheet()
    s_title = ParagraphStyle("T", parent=styles["Title"], fontSize=15, leading=20, textColor=colors.HexColor("#0F172A"), spaceAfter=10)
    s_sub = ParagraphStyle("Sub", parent=styles["Normal"], fontSize=11.5, leading=16, alignment=1, textColor=colors.HexColor("#7F1D1D"), spaceAfter=12)
    s_center = ParagraphStyle("C", parent=styles["Normal"], fontSize=10.5, leading=15, alignment=1)
    s_h1 = ParagraphStyle("H1", parent=styles["Heading1"], fontSize=13, leading=17, textColor=colors.HexColor("#1E293B"), spaceBefore=12, spaceAfter=6)
    s_h2 = ParagraphStyle("H2", parent=styles["Heading2"], fontSize=11, leading=15, textColor=colors.HexColor("#7F1D1D"), spaceBefore=8, spaceAfter=4)
    s_body = ParagraphStyle("B", parent=styles["Normal"], fontSize=10, leading=14.5, spaceAfter=6, alignment=4)
    s_cap = ParagraphStyle("Cap", parent=styles["Normal"], fontSize=8.8, leading=12, alignment=1, textColor=colors.HexColor("#475569"), spaceAfter=8)

    def make_table(data, col_widths=None):
        t = Table(data, colWidths=col_widths, repeatRows=1)
        t.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E293B")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                    ("ALIGN", (0, 0), (-1, 0), "CENTER"),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
                    ("TOPPADDING", (0, 0), (-1, -1), 4),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ]
            )
        )
        return t

    story = []
    # Cover
    story.append(Spacer(1, 1.5 * cm))
    story.append(Paragraph("<b>LAPORAN TUGAS BESAR<br/>MATA KULIAH KECERDASAN BUATAN</b>", s_sub))
    story.append(Spacer(1, 0.5 * cm))
    story.append(Paragraph(JUDUL.upper(), s_title))
    story.append(Paragraph("<i>Topik B: Sistem Fuzzy (Model Mamdani) — Kelompok 9 (TK-48-07)</i>", s_center))
    story.append(Spacer(1, 1.0 * cm))
    story.append(make_table([["NIM", "Nama Anggota"]] + [[a, b] for a, b in ANGGOTA], col_widths=[4.5 * cm, 9.0 * cm]))
    story.append(Spacer(1, 1.2 * cm))
    story.append(
        Paragraph(
            f"<b>Repository GitHub:</b><br/>{REPO_URL}<br/>"
            f"<b>Web App Python (Streamlit):</b> {STREAMLIT_URL}<br/>"
            f"<b>Interactive Web App (React.js — GENI):</b> {GENI_URL}<br/>"
            f"<b>GitHub GENI (React.js):</b> {GENI_REPO_URL}<br/><br/>"
            "<b>Dosen Pengampu:</b><br/>Tim Dosen Kecerdasan Buatan (Dr. Budhi Irawan, ST., MT. / "
            "Dr. Andrew Brian Osmond, ST., MT. / Dr. Astri Novianty, ST., MT.)<br/><br/><br/>"
            "<b>PROGRAM STUDI S1 TEKNIK KOMPUTER<br/>FAKULTAS TEKNIK ELEKTRO<br/>UNIVERSITAS TELKOM<br/>2026</b>",
            s_center,
        )
    )
    story.append(PageBreak())

    # Bab 1
    story.append(Paragraph("BAB 1. PENDAHULUAN", s_h1))
    story.append(Paragraph("1.1 Latar Belakang", s_h2))
    story.append(
        Paragraph(
            "Data titik panas (hotspot) kebakaran hutan dan lahan dari layanan satelit <b>NASA FIRMS</b> hanya menampilkan "
            "koordinat lokasi dan atribut mentah seperti <b>FRP (Fire Radiative Power)</b> dan <b>Confidence</b>. "
            "Hal ini menyebabkan seluruh titik tampak setara pada peta pemantauan dan menyulitkan penentuan prioritas titik "
            "yang paling berbahaya. Karena batasan tingkat risiko bersifat samar (fuzzy) dan tidak dapat dipotong secara kaku, "
            "dibangun sistem penilaian risiko menggunakan metode <b>Fuzzy Mamdani</b> dalam bahasa Python yang ditampilkan pada "
            "aplikasi web pemantauan interaktif.",
            s_body,
        )
    )
    story.append(Paragraph("1.2 Rumusan Masalah & Tujuan", s_h2))
    story.append(
        Paragraph(
            "Penelitian ini bertujuan untuk: (1) merancang sistem Fuzzy Mamdani (Fuzzifikasi, Inferensi Min-Max Clipping, dan "
            "Defuzzifikasi Centroid) berbasis atribut FRP dan Confidence NASA FIRMS; (2) membangun aplikasi web pemantauan "
            "interaktif 100% Python menggunakan Streamlit dan Folium; serta (3) menguji pemeringkatan prioritas bahaya pada data "
            "resmi hotspot Indonesia.",
            s_body,
        )
    )

    # Bab 2
    story.append(Paragraph("BAB 2. DASAR TEORI", s_h1))
    story.append(
        Paragraph(
            "<b>1. NASA FIRMS:</b> Layanan satelit NASA (MODIS Terra/Aqua dan VIIRS NOAA-20) yang menyediakan data titik panas "
            "Near Real-Time. Atribut <b>FRP (MW)</b> menunjukkan intensitas daya radiasi panas api, sedangkan <b>Confidence (%)</b> "
            "menunjukkan keyakinan sensor bahwa titik tersebut benar-benar kebakaran aktif (selaras dengan klasifikasi SiPongi+ Kemenhut).<br/>"
            "<b>2. Sistem Berbasis Pengetahuan Fuzzy (Model Mamdani):</b> Terdiri atas 4 modul utama: <i>Fuzzifikasi</i> "
            "(memetakan input crisp ke derajat keanggotaan [0,1] menggunakan kurva Segitiga/Trapesium), <i>Basis Pengetahuan</i> "
            "(aturan IF–THEN), <i>Inferensi Mamdani</i> (operator AND = min, pemotongan kurva output/Clipping, dan agregasi OR = max), "
            "serta <i>Defuzzifikasi Centroid</i> (x' = Σ(x · μ(x)) / Σ μ(x)) untuk menghasilkan skor crisp akhir [0, 100].",
            s_body,
        )
    )

    # Bab 3
    story.append(Paragraph("BAB 3. PERANCANGAN SISTEM", s_h1))
    story.append(Paragraph("3.1 Variabel dan Fungsi Keanggotaan", s_h2))
    story.append(
        make_table(
            [
                ["Variabel", "Himpunan", "Tipe Kurva", "Titik Parameter"],
                ["Input 1: FRP (MW)", "Rendah / Sedang / Tinggi", "Trap / Segitiga / Trap", "(0,0,10,30) | (10,35,60) | (40,70,∞,∞)"],
                ["Input 2: Confidence (%)", "Rendah / Sedang / Tinggi", "Trap / Trap / Trap", "(0,0,30,50) | (30,50,65,80) | (65,85,100,100)"],
                ["Output: Risiko (0–100)", "Rendah / Sedang / Tinggi", "Trap / Segitiga / Trap", "(0,0,25,45) | (25,50,75) | (55,75,100,100)"],
            ],
            col_widths=[3.6 * cm, 3.6 * cm, 3.4 * cm, 5.8 * cm],
        )
    )
    story.append(Spacer(1, 0.3 * cm))
    story.append(RLImage(str(IMG_DIR / "01_fungsi_keanggotaan.png"), width=16.2 * cm, height=4.6 * cm))
    story.append(Paragraph("Gambar 3.1 Fungsi Keanggotaan Input (FRP, Confidence) dan Output (Tingkat Risiko).", s_cap))

    story.append(Paragraph("3.2 Basis Aturan (9 Aturan Mamdani) & Contoh Perhitungan Manual", s_h2))
    story.append(make_table(RULE_TABLE, col_widths=[4.1 * cm, 4.1 * cm, 4.1 * cm, 4.1 * cm]))
    story.append(Spacer(1, 0.25 * cm))
    story.append(
        Paragraph(
            "<b>Verifikasi Hitung Manual (FRP = 25 MW, Confidence = 77%):</b><br/>"
            "• <b>Fuzzifikasi:</b> FRP → Rendah (0,25), Sedang (0,60), Tinggi (0). Confidence → Rendah (0), Sedang (0,20), Tinggi (0,60).<br/>"
            "• <b>Inferensi (AND = min):</b> R2 → Rendah (0,20); R3 → Sedang (0,25); R5 → Sedang (0,20); R6 → Tinggi (0,60).<br/>"
            "• <b>Agregasi (OR = max):</b> Output Rendah = 0,20; Sedang = max(0,25; 0,20) = 0,25; Tinggi = 0,60.<br/>"
            "• <b>Defuzzifikasi Centroid:</b> Dengan 10 titik sampel manual (x=10..100) diperoleh y* = 253,5 / 3,75 = <b>67,60 (Sedang)</b>; "
            "dengan 201 titik sampel halus di program Python diperoleh <b>62,71 (Sedang)</b>.",
            s_body,
        )
    )
    story.append(RLImage(str(IMG_DIR / "03_defuzzifikasi_centroid.png"), width=14.2 * cm, height=6.8 * cm))
    story.append(Paragraph("Gambar 3.2 Grafik Clipping, Agregasi, dan Titik Centroid untuk FRP = 25 MW, Confidence = 77%.", s_cap))
    story.append(PageBreak())

    # Bab 4
    story.append(Paragraph("BAB 4. IMPLEMENTASI DAN PENGUJIAN", s_h1))
    story.append(Paragraph("4.1 Implementasi Aplikasi Web Python", s_h2))
    story.append(
        Paragraph(
            f"Program utama diimplementasikan 100% menggunakan Python pada repository <b>{REPO_URL}</b> (live di <b>{STREAMLIT_URL}</b>), "
            "terdiri atas modul <b>src/fuzzy_mamdani.py</b> (perhitungan Mamdani dari nol), <b>src/data_loader.py</b> (mendukung CSV offline, "
            "live feed resmi NASA FIRMS tanpa API key, NASA FIRMS API MAP_KEY, serta upload CSV), <b>src/lokasi_indonesia.py</b> "
            "(deteksi otomatis kabupaten/kota & provinsi terdekat), <b>app.py</b> (web Streamlit + peta Dark Mode & Heatmap Folium), "
            "dan notebook Google Colab. Sebagai pelengkap antarmuka pemantauan interaktif, kelompok juga menyertakan "
            f"<b>Interactive Web App (React.js) — GENI</b> pada tautan <b>{GENI_URL}</b> (repository: <b>{GENI_REPO_URL}</b>) yang menampilkan sebaran titik panas, "
            "heatmap kepadatan, kualitas udara PM2.5, angin, dan proyeksi arah asap secara interaktif.",
            s_body,
        )
    )
    story.append(RLImage(str(IMG_DIR / "05_tampilan_web_streamlit.png"), width=11.5 * cm, height=12.1 * cm))
    story.append(Paragraph("Gambar 4.1 Tampilan Dashboard & Peta Risiko Hotspot Indonesia pada Aplikasi Web Streamlit.", s_cap))

    story.append(Paragraph("4.2 Hasil Pengujian pada Dataset Resmi NASA FIRMS Indonesia (18–25 Desember 2026)", s_h2))
    n_m = len(df_modis)
    m_t = int((df_modis["kategori_risiko"] == "Tinggi").sum())
    m_s = int((df_modis["kategori_risiko"] == "Sedang").sum())
    m_r = int((df_modis["kategori_risiko"] == "Rendah").sum())
    story.append(
        Paragraph(
            f"Pada dataset <b>MODIS Indonesia (n = {n_m} titik)</b> diperoleh <b>{m_t} Risiko Tinggi ({m_t/n_m*100:.1f}%)</b>, "
            f"<b>{m_s} Risiko Sedang ({m_s/n_m*100:.1f}%)</b>, dan <b>{m_r} Risiko Rendah ({m_r/n_m*100:.1f}%)</b>. "
            f"Pengujian tambahan pada <b>VIIRS NOAA-20 Indonesia (n = {len(df_viirs)} titik)</b> menunjukkan performa cepat dan konsisten.",
            s_body,
        )
    )
    story.append(RLImage(str(IMG_DIR / "04_hasil_pengujian_modis.png"), width=16.0 * cm, height=5.7 * cm))
    story.append(Paragraph("Gambar 4.2 Distribusi Kategori Risiko dan Scatter Plot FRP vs Confidence (MODIS Indonesia, n = 153).", s_cap))

    story.append(Paragraph("Tabel 4.1 Top 10 Hotspot Paling Berbahaya (Prioritas Utama Penanganan)", s_cap))
    story.append(
        make_table(
            [["#", "Wilayah", "Tanggal", "Koordinat", "FRP", "Conf.", "Skor", "Kategori"]] + top10_rows,
            col_widths=[0.9 * cm, 2.3 * cm, 2.2 * cm, 3.6 * cm, 1.8 * cm, 1.6 * cm, 1.8 * cm, 2.2 * cm],
        )
    )

    # Bab 5
    story.append(Spacer(1, 0.3 * cm))
    story.append(Paragraph("BAB 5. KESIMPULAN", s_h1))
    story.append(
        Paragraph(
            "Sistem penilaian tingkat risiko hotspot kebakaran hutan dan lahan di Indonesia berbasis <b>Fuzzy Mamdani</b> "
            "berhasil menyelesaikan masalah kesetaraan data mentah NASA FIRMS dengan menghasilkan skor prioritas numerik (0–100) "
            "dan kategori risiko yang transparan. Aplikasi web pemantauan Python (Streamlit + Folium) telah teruji pada data satelit "
            "resmi wilayah Indonesia dan siap digunakan sebagai alat bantu pemantauan prioritas bahaya kebakaran.",
            s_body,
        )
    )
    story.append(Paragraph("DAFTAR PUSTAKA", s_h2))
    story.append(
        Paragraph(
            "1. Dubois, D., & Prade, H. (1980). Fuzzy Sets and Systems. Academic Press.<br/>"
            "2. Suyanto. (2008). Soft Computing Membangun Mesin Ber-IQ Tinggi. Penerbit Informatika.<br/>"
            "3. NASA LANCE FIRMS (https://firms.modaps.eosdis.nasa.gov/) & SiPongi+ Kemenhut (https://sipongi.gakkum.kehutanan.go.id/).",
            s_body,
        )
    )

    doc.build(story)
    print("PDF dibuat:", out_pdf)


# =============================================================================
# 3. BUAT SLIDE PRESENTASI (.pptx) — 10 SLIDE 16:9 MODERN
# =============================================================================
def buat_slide_pptx():
    prs = Presentation()
    prs.slide_width = PInches(13.333)
    prs.slide_height = PInches(7.5)
    blank_layout = prs.slide_layouts[6]

    NAVY = PRGB(0x0F, 0x17, 0x2A)
    RED = PRGB(0xB9, 0x1C, 0x1C)
    SLATE = PRGB(0x33, 0x41, 0x55)
    LIGHT_BG = PRGB(0xF8, 0xFA, 0xFC)
    WHITE = PRGB(0xFF, 0xFF, 0xFF)

    def set_bg(slide, color):
        fill = slide.background.fill
        fill.solid()
        fill.fore_color.rgb = color

    def add_header(slide, title, subtitle=""):
        set_bg(slide, LIGHT_BG)
        bar = slide.shapes.add_shape(1, PInches(0), PInches(0), PInches(13.333), PInches(1.15))
        bar.fill.solid()
        bar.fill.fore_color.rgb = NAVY
        bar.line.fill.background()

        accent = slide.shapes.add_shape(1, PInches(0), PInches(1.15), PInches(13.333), PInches(0.08))
        accent.fill.solid()
        accent.fill.fore_color.rgb = RED
        accent.line.fill.background()

        tb = slide.shapes.add_textbox(PInches(0.6), PInches(0.18), PInches(12.1), PInches(0.9))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = PPt(24)
        p.font.bold = True
        p.font.color.rgb = WHITE
        if subtitle:
            p2 = tf.add_paragraph()
            p2.text = subtitle
            p2.font.size = PPt(12.5)
            p2.font.color.rgb = PRGB(0xCB, 0xD5, 0xE1)

    def add_bullets(slide, items, left=0.7, top=1.55, width=11.9, height=5.3, font_size=18):
        tb = slide.shapes.add_textbox(PInches(left), PInches(top), PInches(width), PInches(height))
        tf = tb.text_frame
        tf.word_wrap = True
        for idx, text in enumerate(items):
            p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
            p.text = f"•  {text}"
            p.font.size = PPt(font_size)
            p.font.color.rgb = SLATE
            p.space_after = PPt(12)

    # SLIDE 1: COVER
    s1 = prs.slides.add_slide(blank_layout)
    set_bg(s1, NAVY)
    band = s1.shapes.add_shape(1, PInches(0), PInches(0), PInches(0.35), PInches(7.5))
    band.fill.solid()
    band.fill.fore_color.rgb = RED
    band.line.fill.background()

    tb = s1.shapes.add_textbox(PInches(0.9), PInches(1.0), PInches(11.6), PInches(5.6))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "TUGAS BESAR KECERDASAN BUATAN  |  TOPIK B: SISTEM FUZZY"
    p.font.size = PPt(14)
    p.font.bold = True
    p.font.color.rgb = PRGB(0xFC, 0xA5, 0xA5)

    p2 = tf.add_paragraph()
    p2.text = "\n" + JUDUL
    p2.font.size = PPt(28)
    p2.font.bold = True
    p2.font.color.rgb = WHITE

    p3 = tf.add_paragraph()
    p3.text = (
        "\n\nKelompok 9 — Kelas TK-48-07 (S1 Teknik Komputer, Universitas Telkom)\n"
        "•  101032400154 — Mahardika Kusuma Adjie\n"
        "•  101032400165 — Taufik Dista Nurhadi\n"
        "•  101032400178 — Ripqi Aqil Nurjamil"
    )
    p3.font.size = PPt(16.5)
    p3.font.color.rgb = PRGB(0xE2, 0xE8, 0xF0)

    # SLIDE 2: MASALAH
    s2 = prs.slides.add_slide(blank_layout)
    add_header(s2, "1. Latar Belakang & Masalah yang Diselesaikan", "Mengapa data mentah NASA FIRMS membutuhkan Sistem Fuzzy?")
    add_bullets(
        s2,
        [
            "Data titik panas (hotspot) NASA FIRMS hanya menyediakan lokasi koordinat serta atribut mentah: FRP (Fire Radiative Power, MW) dan Confidence (tingkat keyakinan satelit, %).",
            "Pada peta pemantauan biasa, semua titik panas tampak setara sehingga sulit menentukan titik mana yang paling berbahaya untuk diprioritaskan.",
            "Penentuan risiko bersifat samar (fuzzy) — batas kaku (crisp) menyebabkan lonjakan status ekstrem hanya karena beda angka kecil (misal FRP 29 MW vs 30 MW).",
            "Solusi: Membangun sistem penilaian risiko menggunakan Fuzzy Mamdani (Python) dan menampilkannya pada aplikasi web pemantauan interaktif Indonesia.",
        ],
        font_size=19,
    )

    # SLIDE 3: DATA NASA FIRMS
    s3 = prs.slides.add_slide(blank_layout)
    add_header(s3, "2. Sumber Data Resmi NASA FIRMS Indonesia", "Data satelit penginderaan jauh Near Real-Time (MODIS & VIIRS)")
    add_bullets(
        s3,
        [
            "Sumber resmi: NASA LANCE FIRMS (Fire Information for Resource Management System) — data aktif wilayah Asia Tenggara difilter presisi ke wilayah Indonesia.",
            "Input 1 — FRP (Fire Radiative Power, MW): mengukur kekuatan energi radiasi panas api. Makin besar nilai FRP, makin ganas kebakaran.",
            "Input 2 — Confidence (0–100%): tingkat keyakinan satelit bahwa anomali suhu adalah api nyata (bukan pantulan awan/atap).",
            "Dataset uji (18–25 Desember 2026): 153 titik MODIS (confidence numerik) & 917 titik VIIRS NOAA-20 + dukungan tarik data live resmi langsung dari aplikasi web.",
        ],
        font_size=18.5,
    )

    # SLIDE 4: ARSITEKTUR FUZZY MAMDANI
    s4 = prs.slides.add_slide(blank_layout)
    add_header(s4, "3. Alur Sistem Berbasis Pengetahuan Fuzzy (Model Mamdani)", "Empat tahapan utama dari input mentah hingga skor prioritas risiko")
    add_bullets(
        s4,
        [
            "1) Fuzzifikasi: Mengubah angka mentah FRP dan Confidence menjadi derajat keanggotaan [0, 1] pada himpunan {Rendah, Sedang, Tinggi} dengan kurva Trapesium & Segitiga.",
            "2) Basis Aturan (Rule Base): 9 aturan logika pakar (3 × 3) berbentuk IF FRP = ... AND Confidence = ... THEN Risiko = ...",
            "3) Inferensi Mamdani: Menghitung α-predikat dengan operator AND = min, melakukan pemotongan (Clipping) grafik output, lalu penggabungan (Agregasi) dengan OR = max.",
            "4) Defuzzifikasi Centroid (Center of Gravity): Menghitung titik pusat keseimbangan area agregasi → menghasilkan Skor Risiko Crisp (0–100) & Kategori (Rendah / Sedang / Tinggi).",
        ],
        font_size=18.5,
    )

    # SLIDE 5: FUNGSI KEANGGOTAAN
    s5 = prs.slides.add_slide(blank_layout)
    add_header(s5, "4. Fungsi Keanggotaan Input & Output", "Kurva Trapesium & Segitiga tanpa celah kosong pada seluruh rentang nilai")
    s5.shapes.add_picture(str(IMG_DIR / "01_fungsi_keanggotaan.png"), PInches(0.45), PInches(1.6), width=PInches(12.4))
    tb5 = s5.shapes.add_textbox(PInches(0.6), PInches(5.55), PInches(12.1), PInches(1.4))
    tf5 = tb5.text_frame
    tf5.word_wrap = True
    p5 = tf5.paragraphs[0]
    p5.text = (
        "Kategori Keputusan Akhir (Skor 0–100):   "
        "🟢 Rendah (< 40): Pemantauan rutin   |   "
        "🟠 Sedang (40–69,9): Waspada & verifikasi   |   "
        "🔴 Tinggi (≥ 70): Prioritas darurat"
    )
    p5.font.size = PPt(15.5)
    p5.font.bold = True
    p5.font.color.rgb = NAVY

    # SLIDE 6: RULE BASE
    s6 = prs.slides.add_slide(blank_layout)
    add_header(s6, "5. Matriks Basis Aturan (Rule Base — 9 Aturan)", "Kombinasi seluruh kemungkinan nilai linguistik FRP dan Confidence")
    tbl_shape = s6.shapes.add_table(4, 4, PInches(0.9), PInches(1.85), PInches(11.5), PInches(3.2))
    tbl = tbl_shape.table
    for r_i, row in enumerate(RULE_TABLE):
        for c_i, val in enumerate(row):
            cell = tbl.cell(r_i, c_i)
            cell.text = val
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER
            p.font.size = PPt(16)
            if r_i == 0 or c_i == 0:
                p.font.bold = True
                p.font.color.rgb = WHITE
                cell.fill.solid()
                cell.fill.fore_color.rgb = NAVY
            else:
                p.font.bold = True
                cell.fill.solid()
                if "Tinggi" in val:
                    cell.fill.fore_color.rgb = PRGB(0xFE, 0xE2, 0xE2)
                    p.font.color.rgb = RED
                elif "Sedang" in val:
                    cell.fill.fore_color.rgb = PRGB(0xFE, 0xF3, 0xC7)
                    p.font.color.rgb = PRGB(0xB4, 0x53, 0x09)
                else:
                    cell.fill.fore_color.rgb = PRGB(0xDC, 0xFC, 0xE7)
                    p.font.color.rgb = PRGB(0x15, 0x80, 0x3D)

    add_bullets(
        s6,
        [
            "Contoh logika pakar: Jika FRP Rendah tetapi Confidence Tinggi (R3), risiko dinaikkan menjadi Sedang agar titik api nyata dapat segera dipantau sebelum membesar.",
            "Jika FRP Tinggi dengan Confidence Sedang/Tinggi (R8, R9), risiko langsung masuk kategori Tinggi (prioritas darurat).",
        ],
        left=0.9,
        top=5.3,
        width=11.5,
        height=1.6,
        font_size=15.5,
    )

    # SLIDE 7: CONTOH HITUNG MANUAL
    s7 = prs.slides.add_slide(blank_layout)
    add_header(s7, "6. Contoh Perhitungan Manual vs Program Python", "Studi kasus batas samar: FRP = 25 MW dan Confidence = 77%")
    add_bullets(
        s7,
        [
            "Fuzzifikasi FRP (25): Rendah = 0,25 ; Sedang = 0,60 ; Tinggi = 0",
            "Fuzzifikasi Conf (77): Rendah = 0 ; Sedang = 0,20 ; Tinggi = 0,60",
            "4 Aturan Aktif (AND = min): R2→Rendah (0,20), R3→Sedang (0,25), R5→Sedang (0,20), R6→Tinggi (0,60)",
            "Agregasi (OR = max): Rendah = 0,20 | Sedang = 0,25 | Tinggi = 0,60",
            "Defuzzifikasi Centroid:\n  • Manual 10 sampel: 253,5 / 3,75 = 67,60 (Sedang)\n  • Python 201 sampel: 62,71 (Sedang)",
        ],
        left=0.55,
        top=1.55,
        width=5.6,
        height=5.4,
        font_size=14.5,
    )
    s7.shapes.add_picture(str(IMG_DIR / "03_defuzzifikasi_centroid.png"), PInches(6.25), PInches(1.85), width=PInches(6.6))

    # SLIDE 8: DEMO APLIKASI WEB
    s8 = prs.slides.add_slide(blank_layout)
    add_header(s8, "7. Implementasi Program Python & Aplikasi Web Pemantauan", "Dibangun 100% dengan Python (NumPy + Streamlit + Folium) + GENI React.js")
    add_bullets(
        s8,
        [
            "src/fuzzy_mamdani.py: kode Mamdani ditulis eksplisit dari nol (bukan black-box).",
            "Peta Dark Mode + Heatmap + Deteksi otomatis nama Kabupaten/Kota & Provinsi terdekat.",
            "4 Jalur Data: CSV Offline, Live NASA FIRMS tanpa API Key, API MAP_KEY, & Upload CSV.",
            "Interactive Web App Pendukung (React.js — GENI): geni-indonesia.vercel.app (PM2.5, angin, & arah asap).",
        ],
        left=0.55,
        top=1.65,
        width=5.6,
        height=5.2,
        font_size=15.5,
    )
    s8.shapes.add_picture(str(IMG_DIR / "05_tampilan_web_streamlit.png"), PInches(6.45), PInches(1.38), height=PInches(5.85))

    # SLIDE 9: HASIL PENGUJIAN
    s9 = prs.slides.add_slide(blank_layout)
    add_header(s9, "8. Hasil Pengujian Dataset Resmi NASA FIRMS Indonesia", "Periode 18–25 Desember 2026: 153 Hotspot MODIS & 917 Hotspot VIIRS")
    s9.shapes.add_picture(str(IMG_DIR / "04_hasil_pengujian_modis.png"), PInches(0.65), PInches(1.45), width=PInches(12.0))
    add_bullets(
        s9,
        [
            "MODIS (153 titik): 25 Risiko Tinggi (16,3%), 35 Risiko Sedang (22,9%), 93 Risiko Rendah (60,8%).",
            "Prioritas #1 tertinggi: ±33 km dari Kolonodale (Morowali Utara, Sulteng) — FRP 238,69 MW → Skor 82,15 (Tinggi).",
        ],
        left=0.7,
        top=5.65,
        width=11.9,
        height=1.5,
        font_size=15.5,
    )

    # SLIDE 10: KESIMPULAN & PENUTUP
    s10 = prs.slides.add_slide(blank_layout)
    set_bg(s10, NAVY)
    tb10 = s10.shapes.add_textbox(PInches(0.9), PInches(0.9), PInches(11.5), PInches(6.0))
    tf10 = tb10.text_frame
    tf10.word_wrap = True
    p = tf10.paragraphs[0]
    p.text = "9. Kesimpulan & Terima Kasih"
    p.font.size = PPt(28)
    p.font.bold = True
    p.font.color.rgb = WHITE

    for line in [
        "",
        "•  Fuzzy Mamdani berhasil mengubah data mentah NASA FIRMS (FRP & Confidence) menjadi skor prioritas risiko (0–100) yang luwes dan terukur.",
        "•  Seluruh algoritma dan web pemantauan dibangun 100% dalam bahasa Python, diverifikasi hitung manual, dan dilengkapi Interactive Web App (React.js).",
        "",
        f"GitHub Repository:  {REPO_URL}",
        f"Web App Python (Streamlit):  {STREAMLIT_URL}",
        f"Interactive Web App (React.js — GENI):  {GENI_URL}  |  {GENI_REPO_URL}",
        "",
        "Kelompok 9 — TK-48-07 (Universitas Telkom)",
        "Mahardika Kusuma Adjie  |  Taufik Dista Nurhadi  |  Ripqi Aqil Nurjamil",
    ]:
        pl = tf10.add_paragraph()
        pl.text = line
        pl.font.size = PPt(15.5 if line.startswith("•") else 14.5)
        pl.font.color.rgb = PRGB(0xFC, 0xA5, 0xA5) if ("http" in line or "GitHub" in line) else PRGB(0xE2, 0xE8, 0xF0)
        pl.space_after = PPt(6)

    out_pptx = DOCS_DIR / "Slide_Presentasi_Tubes_AI_Kelompok_9.pptx"
    prs.save(out_pptx)
    print("PPTX dibuat:", out_pptx)


# =============================================================================
# 4. BUAT NASKAH VIDEO PRESENTASI (.md & .docx)
# =============================================================================
def buat_naskah_video():
    naskah_md = f"""# Naskah Video Presentasi Tugas Besar Kecerdasan Buatan
**Kelompok 9 — Kelas TK-48-07 (Universitas Telkom)**
- `101032400154` Mahardika Kusuma Adjie
- `101032400165` Taufik Dista Nurhadi
- `101032400178` Ripqi Aqil Nurjamil

**Estimasi Durasi Video:** 5–7 menit
**Tips Rekam:** Buka file `Slide_Presentasi_Tubes_AI_Kelompok_9.pptx` dan aplikasi web Streamlit (di browser) secara berdampingan. Rekam layar menggunakan Zoom (*New Meeting → Share Screen → Record*) atau OBS Studio.

---

## [SLIDE 1 — Pembukaan | ~30 detik]
"Assalamualaikum warahmatullahi wabarakatuh, selamat pagi/siang/malam Bapak/Ibu dosen dan teman-teman sekalian.
Perkenalkan, saya Ripqi Aqil Nurjamil dengan NIM 101032400178, mewakili Kelompok 9 bersama Mahardika Kusuma Adjie (101032400154) dan Taufik Dista Nurhadi (101032400165) dari kelas TK-48-07.
Pada video ini, kami akan mempresentasikan Tugas Besar mata kuliah Kecerdasan Buatan dengan topik Sistem Fuzzy berjudul:
**'Sistem Penilaian Tingkat Risiko Hotspot Kebakaran Hutan dan Lahan di Indonesia Menggunakan Fuzzy Mamdani pada Aplikasi Web Pemantauan Berbasis Data NASA FIRMS.'**"

---

## [SLIDE 2 & 3 — Masalah & Sumber Data | ~1 menit]
"Pertama, apa masalah yang ingin kami selesaikan?
Data titik panas atau *hotspot* dari satelit **NASA FIRMS** (*Fire Information for Resource Management System*) hanya menampilkan lokasi koordinat serta atribut mentah, yaitu **FRP** (*Fire Radiative Power*, yang mengukur seberapa besar energi panas api dalam satuan Megawatt) dan **Confidence** (tingkat keyakinan satelit dari 0 sampai 100 persen bahwa titik tersebut benar-benar api kebakaran).

Jika hanya ditampilkan mentah di peta, semua titik tampak setara sehingga sulit menentukan titik mana yang paling berbahaya untuk diprioritaskan. Selain itu, tingkat risiko kebakaran sifatnya samar atau tidak bisa dipotong secara kaku—misalnya FRP 29 MW dengan 30 MW tidak masuk akal jika langsung lompat kategori secara ekstrem.
Karena itu, kami menggunakan metode **Logika Fuzzy Mamdani** dengan data resmi satelit **NASA FIRMS wilayah Indonesia** (153 titik MODIS dan 917 titik VIIRS NOAA-20)."

---

## [SLIDE 4, 5, 6 — Perancangan Fuzzy Mamdani | ~1,5 menit]
"Berikut alur sistem Fuzzy Mamdani yang kami bangun dalam bahasa Python, mengikuti 4 tahap utama:
1. **Fuzzifikasi:** Mengubah nilai input mentah FRP dan Confidence menjadi derajat keanggotaan antara 0 sampai 1 pada 3 kategori linguistik: Rendah, Sedang, dan Tinggi, menggunakan kurva Trapesium dan Segitiga seperti pada grafik di Slide 5.
2. **Basis Aturan (*Rule Base*):** Pada Slide 6, kami menyusun 9 aturan (3 kali 3) berdasarkan logika kepakaran. Contohnya, jika FRP Tinggi dan Confidence Tinggi maka Risiko Tinggi. Jika FRP Rendah tapi Confidence Tinggi, risikonya tetap dinaikkan ke Sedang agar bisa dipantau sebelum membesar.
3. **Inferensi Mamdani:** Untuk kata DAN (`AND`), diambil nilai terkecil (`min`). Lalu kurva output dipotong setinggi nilai aturan tersebut (*clipping*), dan semua hasil aturan digabungkan dengan nilai terbesar (`max`).
4. **Defuzzifikasi Centroid:** Area gabungan tadi dicari titik pusat keseimbangannya (*Center of Gravity*) untuk menghasilkan satu skor risiko akhir skala 0 sampai 100, lalu dibagi menjadi: Hijau Risiko Rendah (< 40), Oranye Risiko Sedang (40–69,9), dan Merah Risiko Tinggi (≥ 70)."

---

## [SLIDE 7 — Contoh Perhitungan Manual | ~1 menit]
"Untuk memverifikasi kebenaran program, kami melakukan perhitungan manual pada satu kasus batas samar: **FRP = 25 MW** dan **Confidence = 77%**.
- Dari fuzzifikasi diperoleh FRP Rendah 0,25 dan Sedang 0,60; sedangkan Confidence Sedang 0,20 dan Tinggi 0,60.
- Ada 4 aturan aktif (R2, R3, R5, R6). Setelah operasi `min` dan agregasi `max`, diperoleh batas pemotongan output: Rendah 0,20, Sedang 0,25, dan Tinggi 0,60.
- Dengan metode Centroid 10 titik sampel manual (x = 10 sampai 100), diperoleh skor **67,60**, sedangkan program Python dengan 201 titik sampel halus menghasilkan **62,71**—keduanya konsisten berada di kategori **Risiko Sedang**."

---

## [SLIDE 8 & LIVE DEMO — Bedah Singkat Kode Python + Demo Aplikasi Web | ~2 menit]
*(Pindah layar ke browser membuka aplikasi web Streamlit, lalu sekilas tunjukkan file `src/fuzzy_mamdani.py` di GitHub / VS Code)*

"Sekarang saya akan tunjukkan implementasi program Python dan demo aplikasi web pemantauannya.
- Pertama, seluruh perhitungan Fuzzy Mamdani kami tulis langsung menggunakan **Python dan NumPy dari nol** di file `src/fuzzy_mamdani.py`—mulai dari fungsi `fungsi_segitiga`, `fungsi_trapesium`, `fuzzifikasi_frp`, `inferensi_mamdani`, sampai `defuzzifikasi_centroid`, sehingga tidak bergantung pada library *black-box*.
- Kedua, di aplikasi web berbasis **Streamlit** ini, pada sidebar kiri tersedia **4 jalur muat data**: dataset resmi NASA FIRMS offline, **Live NASA FIRMS Resmi tanpa API key**, Live API dengan MAP_KEY, serta Upload file CSV sendiri.
- Di **Tab 1 (Peta Pemantauan Risiko)**, terlihat 153 titik panas MODIS Indonesia yang sudah diberi warna sesuai skor Fuzzy: 25 titik Merah (Risiko Tinggi), 35 Oranye (Sedang), dan 93 Hijau (Rendah). Jika kita klik salah satu titik merah, muncul detail wilayah, FRP, Confidence, **Skor Risiko Fuzzy**, dan rekomendasi tindakannya.
- Di **Tab 2 (Ranking Berbahaya)**, seluruh titik otomatis diurutkan dari yang paling berbahaya—peringkat 1 adalah hotspot di Sulawesi dengan FRP 238,69 MW dan Confidence 100%, menghasilkan skor risiko **82,15 (Tinggi)**—dan hasilnya bisa diunduh ke CSV.
- Di **Tab 3 (Bedah Proses & Simulator Fuzzy)**, kita bisa menggeser slider FRP dan Confidence secara bebas—misalnya 25 MW dan 77%—dan sistem langsung menampilkan grafik fuzzifikasi, daftar aturan aktif, serta grafik area clipping dan titik Centroid-nya secara transparan."

---

## [SLIDE 9 & 10 — Kesimpulan & Penutup | ~30 detik]
"Sebagai kesimpulan, sistem penilaian risiko berbasis Fuzzy Mamdani ini berhasil mengatasi masalah data mentah NASA FIRMS sehingga titik paling berbahaya dapat langsung dikenali dan diprioritaskan. Seluruh kode Python, dataset, dan notebook Colab dapat diakses di repository GitHub kami di `{REPO_URL}`.
Sekian presentasi dari Kelompok 9. Terima kasih atas perhatiannya, wassalamualaikum warahmatullahi wabarakatuh."
"""
    md_path = DOCS_DIR / "Naskah_Video_Presentasi_Kelompok_9.md"
    md_path.write_text(naskah_md, encoding="utf-8")

    # Juga simpan versi .docx agar mudah dibaca di HP / Word
    doc = Document()
    doc.add_heading("Naskah Video Presentasi Tugas Besar Kecerdasan Buatan (Kelompok 9)", level=1)
    for blok in naskah_md.split("\n\n"):
        clean = blok.strip()
        if not clean or clean.startswith("# "):
            continue
        if clean.startswith("## "):
            doc.add_heading(clean.replace("## ", ""), level=2)
        else:
            doc.add_paragraph(clean.replace("**", ""))
    docx_path = DOCS_DIR / "Naskah_Video_Presentasi_Kelompok_9.docx"
    doc.save(docx_path)
    print("Naskah dibuat:", md_path, "dan", docx_path)


if __name__ == "__main__":
    buat_laporan_docx()
    buat_laporan_pdf()
    buat_slide_pptx()
    buat_naskah_video()
    print("SEMUA DOKUMEN BERHASIL DIBUAT!")
