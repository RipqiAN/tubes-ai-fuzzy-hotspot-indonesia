"""
Generator Laporan Tugas Besar Kecerdasan Buatan Format IEEE 2-Kolom (.pdf & .docx)
Mengikuti Template_Laporan_Tubes_AI_2025_2026_Fuzzy.docx & Laporan_Tubes_GA_Kelompok_10.pdf.
- Seluruh huruf 100% hitam pekat (#000000) gaya makalah IEEE resmi
- Seluruh tabel berukuran fixed pas di dalam 1 kolom (anti-terpotong di PDF, Word, & Google Docs)
"""

from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (
    BaseDocTemplate,
    PageTemplate,
    Frame,
    NextPageTemplate,
    FrameBreak,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    Image as RLImage,
    KeepTogether,
)

from src.data_loader import muat_dataset_default


ROOT = Path("/home/antigravity/tubes-ai-fuzzy-hotspot")
DOCS_DIR = ROOT / "docs"
IMG_DIR = DOCS_DIR / "images"

JUDUL = (
    "Sistem Penilaian Tingkat Risiko Hotspot Kebakaran Hutan dan Lahan di Indonesia "
    "Menggunakan Fuzzy Mamdani pada Aplikasi Web Pemantauan Berbasis Data NASA FIRMS"
)
REPO_URL = "https://github.com/RipqiAN/tubes-ai-fuzzy-hotspot-indonesia"
STREAMLIT_URL = "https://tubes-ai-fuzzy-hotspot-indonesia-uijndgjmlvsbtxzrgaohcr.streamlit.app/"
GENI_URL = "https://geni-indonesia.vercel.app/"
GENI_REPO_URL = "https://github.com/dikzxz/geni-indonesia"
DRIVE_URL = "https://drive.google.com/drive/folders/1N4VphfpvLYUFeG4ffV4ePxtU1f8zteYW"
COLAB_URL = "https://colab.research.google.com/drive/1J6dVBj6q9LxsOg4SeHG1OUG24QvghZkc"
VIDEO_URL = "https://drive.google.com/file/d/1CjvZscrVjCYgzmOIyeOyLxUcQviDEHMu/view"

df_modis = muat_dataset_default("MODIS Indonesia (7 Hari — 153 Hotspot)")
df_viirs = muat_dataset_default("VIIRS NOAA-20 Indonesia (7 Hari — 917 Hotspot)")

TOP5_ROWS = []
for _, r in df_modis.head(5).iterrows():
    lokasi_ringkas = str(r["kota_terdekat"]) + ", " + str(r["provinsi"])
    TOP5_ROWS.append(
        [
            str(int(r["peringkat"])),
            lokasi_ringkas,
            f"{r['frp']:.1f}",
            f"{r['confidence_num']:.0f}%",
            f"{r['skor_risiko']:.2f}",
            str(r["kategori_risiko"]),
        ]
    )

ABSTRAK = (
    "Data titik panas (hotspot) kebakaran hutan dan lahan dari layanan satelit NASA FIRMS hanya menyajikan "
    "koordinat lokasi beserta atribut mentah seperti Fire Radiative Power (FRP) dan Confidence, sehingga seluruh "
    "titik pada peta pemantauan tampak setara dan menyulitkan penentuan prioritas bahaya. Karena batas tingkat "
    "risiko bersifat samar dan tidak tepat dipotong dengan aturan tegas (crisp), penelitian ini merancang dan "
    "mengimplementasikan Sistem Berbasis Pengetahuan Fuzzy model Mamdani berbasis bahasa Python untuk menghitung "
    "skor risiko (0–100) serta kategori bahaya (Rendah, Sedang, Tinggi) yang ditampilkan pada aplikasi web pemantauan "
    "interaktif (Streamlit + Folium). Sistem memakai dua variabel input (FRP dan Confidence), kurva keanggotaan "
    "trapesium dan segitiga yang saling tumpang tindih, sembilan aturan inferensi Mamdani (AND = min, Clipping, "
    "Agregasi OR = max), serta defuzzifikasi Centroid dengan 201 titik sampel diskrit. Pengujian verifikasi pada "
    "dua studi kasus berbeda menunjukkan konsistensi tinggi antara perhitungan manual (10 titik sampel) dan program "
    "Python (201 titik sampel): Studi Kasus 1 (FRP 25 MW, Confidence 77%) menghasilkan skor 67,60 vs 62,71 (Risiko "
    "Sedang), sedangkan Studi Kasus 2 (FRP 55 MW, Confidence 85%) menghasilkan 82,22 vs 80,02 (Risiko Tinggi). "
    "Pengujian pada data resmi NASA FIRMS Indonesia (18–25 Desember 2026) sebanyak 153 titik MODIS mengklasifikasikan "
    "25 titik Risiko Tinggi (16,3%), 35 Risiko Sedang (22,9%), dan 93 Risiko Rendah (60,8%), serta teruji pada 917 "
    "titik VIIRS NOAA-20. Sebagai pelengkap antarmuka pemantauan interaktif, kelompok turut menyertakan aplikasi "
    "web berbasis React.js (GENI)."
)

KATA_KUNCI = "Sistem Fuzzy; Mamdani; Defuzzifikasi Centroid; NASA FIRMS; Hotspot Karhutla; Streamlit; Python."

KONTRIBUSI = [
    (
        "101032400178",
        "Ripqi Aqil Nurjamil",
        "Perancangan model Fuzzy Mamdani (kurva keanggotaan, 9 aturan, verifikasi 2 studi kasus hitung manual), "
        "implementasi inti Python (fuzzy_mamdani.py, data_loader.py, lokasi_indonesia.py, visualisasi.py), "
        "pembangunan & deployment web Streamlit Cloud, pembuatan Notebook Google Colab, manajemen repository GitHub, "
        "penyusunan laporan IEEE & slide presentasi, serta presentasi video bagian metode Fuzzy, demo live, bedah kode, dan hasil pengujian.",
    ),
    (
        "101032400154",
        "Mahardika Kusuma Adjie",
        "Perumusan topik, judul, dan deskripsi masalah, pembuatan aplikasi web pemantauan interaktif pendukung "
        "berbasis React.js (GENI), redesign antarmuka UI Dark Mode Command Center pada Streamlit (app.py), "
        "penyediaan NASA FIRMS API key, serta presentasi video bagian pembukaan, demo GENI, latar belakang, dan sumber data.",
    ),
    (
        "101032400165",
        "Taufik Dista Nurhadi",
        "Membantu peninjauan dokumen/slide serta membawakan presentasi video bagian kesimpulan dan penutup.",
    ),
]

DEKLARASI_AI = (
    "Artificial Intelligence Tool: Google Gemini / Antigravity, OpenCode; "
    "Conceptualization: Membantu brainstorming struktur rancangan kurva keanggotaan, basis aturan, dan alur presentasi; "
    "Methodology & Coding Assistance: Membantu penataan struktur modul Python (Streamlit, Folium, Matplotlib, Haversine), "
    "redesign CSS antarmuka Dark Mode, serta verifikasi perhitungan otomatis; "
    "Writing—Review & Editing: Membantu perapian tata bahasa, pemformatan laporan ilmiah dua kolom sesuai template dosen, "
    "dan penyusunan poin slide presentasi. Seluruh konsep metode Fuzzy Mamdani, verifikasi perhitungan manual, "
    "pengujian pada data resmi NASA FIRMS, dan presentasi dikuasai serta diverifikasi langsung oleh anggota kelompok."
)


# =============================================================================
# 1. BUAT PDF FORMAT IEEE 2-KOLOM (100% HURUF HITAM PEKAT, SEMUA TABEL MUAT LEGA)
# =============================================================================
def buat_pdf_ieee():
    out_pdf = DOCS_DIR / "Laporan_Tubes_AI_Kelompok_9_Fuzzy_Mamdani.pdf"
    W, H = A4
    margin_x = 1.6 * cm
    margin_top = 1.65 * cm
    margin_bot = 1.65 * cm
    gutter = 0.55 * cm
    col_w = (W - 2 * margin_x - gutter) / 2.0

    # Halaman 1: Header 1 kolom cukup tinggi agar Abstrak + Kata kunci 100% masuk penuh di atas
    header_h = 10.3 * cm
    p1_bot_h = H - margin_top - margin_bot - header_h - 0.15 * cm

    frame_p1_top = Frame(margin_x, H - margin_top - header_h, W - 2 * margin_x, header_h, id="p1_top", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    frame_p1_l = Frame(margin_x, margin_bot, col_w, p1_bot_h, id="p1_left", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    frame_p1_r = Frame(margin_x + col_w + gutter, margin_bot, col_w, p1_bot_h, id="p1_right", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)

    full_h = H - margin_top - margin_bot
    frame_l = Frame(margin_x, margin_bot, col_w, full_h, id="left", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    frame_r = Frame(margin_x + col_w + gutter, margin_bot, col_w, full_h, id="right", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)

    def draw_page_num(canvas, doc):
        canvas.saveState()
        canvas.setFont("Times-Roman", 9)
        canvas.setFillColor(colors.black)
        canvas.drawCentredString(W / 2.0, 0.95 * cm, str(doc.page))
        canvas.restoreState()

    doc = BaseDocTemplate(str(out_pdf), pagesize=A4)
    doc.addPageTemplates(
        [
            PageTemplate(id="FirstPage", frames=[frame_p1_top, frame_p1_l, frame_p1_r], onPage=draw_page_num),
            PageTemplate(id="TwoCol", frames=[frame_l, frame_r], onPage=draw_page_num),
        ]
    )

    BLACK = colors.black
    s_title = ParagraphStyle("IEEE_Title", fontName="Times-Bold", fontSize=14.5, leading=18, alignment=1, textColor=BLACK, spaceAfter=6)
    s_author = ParagraphStyle("IEEE_Author", fontName="Times-Bold", fontSize=9.3, leading=11.5, alignment=1, textColor=BLACK)
    s_affil = ParagraphStyle("IEEE_Affil", fontName="Times-Italic", fontSize=8.7, leading=11, alignment=1, textColor=BLACK, spaceAfter=7)
    s_abs = ParagraphStyle("IEEE_Abs", fontName="Times-Roman", fontSize=8.5, leading=11.0, alignment=4, textColor=BLACK, spaceAfter=3.5)
    s_h1 = ParagraphStyle("IEEE_H1", fontName="Times-Bold", fontSize=10, leading=12.5, alignment=1, textColor=BLACK, spaceBefore=7, spaceAfter=3.5)
    s_h2 = ParagraphStyle("IEEE_H2", fontName="Times-BoldItalic", fontSize=9.2, leading=11.5, alignment=0, textColor=BLACK, spaceBefore=5, spaceAfter=2.5)
    s_body = ParagraphStyle("IEEE_Body", fontName="Times-Roman", fontSize=8.7, leading=11.5, alignment=4, textColor=BLACK, spaceAfter=4)
    s_eq = ParagraphStyle("IEEE_Eq", fontName="Times-Italic", fontSize=8.4, leading=11, alignment=1, textColor=BLACK, spaceBefore=2.5, spaceAfter=3.5)
    s_cap = ParagraphStyle("IEEE_Cap", fontName="Times-Italic", fontSize=7.8, leading=9.8, alignment=1, textColor=BLACK, spaceBefore=2, spaceAfter=5)
    s_tcap = ParagraphStyle("IEEE_TCap", fontName="Times-Bold", fontSize=7.9, leading=9.8, alignment=1, textColor=BLACK, spaceBefore=4, spaceAfter=2)
    s_small = ParagraphStyle("IEEE_Small", fontName="Times-Roman", fontSize=7.7, leading=9.8, alignment=0, textColor=BLACK, spaceAfter=2)
    s_cell = ParagraphStyle("IEEE_Cell", fontName="Times-Roman", fontSize=7.1, leading=8.6, alignment=0, textColor=BLACK)
    s_cell_c = ParagraphStyle("IEEE_CellC", fontName="Times-Roman", fontSize=7.1, leading=8.6, alignment=1, textColor=BLACK)
    s_th = ParagraphStyle("IEEE_TH", fontName="Times-Bold", fontSize=7.2, leading=8.6, alignment=1, textColor=BLACK)
    s_ai = ParagraphStyle("IEEE_AI", fontName="Times-Roman", fontSize=7.4, leading=9.5, alignment=4, textColor=BLACK)

    def make_tbl(headers, rows, widths, center_cols=None):
        center_cols = set(center_cols or [])
        data = [[Paragraph(h, s_th) for h in headers]]
        for row in rows:
            r_cells = []
            for idx, val in enumerate(row):
                if isinstance(val, Paragraph):
                    r_cells.append(val)
                else:
                    r_cells.append(Paragraph(str(val), s_cell_c if idx in center_cols else s_cell))
            data.append(r_cells)
        t = Table(data, colWidths=widths, repeatRows=1)
        t.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E5E7EB")),
                    ("TEXTCOLOR", (0, 0), (-1, -1), BLACK),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("GRID", (0, 0), (-1, -1), 0.5, BLACK),
                    ("LEFTPADDING", (0, 0), (-1, -1), 3),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 3),
                    ("TOPPADDING", (0, 0), (-1, -1), 2.5),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
                ]
            )
        )
        return t

    story = []
    # --- HEADER 1-KOLOM HALAMAN 1 ---
    story.append(Paragraph(JUDUL, s_title))
    auth_tbl = Table(
        [
            [
                Paragraph("<b>Mahardika Kusuma Adjie¹</b><br/><i>101032400154</i>", s_author),
                Paragraph("<b>Taufik Dista Nurhadi²</b><br/><i>101032400165</i>", s_author),
                Paragraph("<b>Ripqi Aqil Nurjamil³</b><br/><i>101032400178</i>", s_author),
            ]
        ],
        colWidths=[(W - 2 * margin_x) / 3.0] * 3,
    )
    auth_tbl.setStyle(TableStyle([("ALIGN", (0, 0), (-1, -1), "CENTER"), ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]))
    story.append(auth_tbl)
    story.append(Paragraph("¹²³Program Studi S1 Teknik Komputer, Fakultas Teknik Elektro, Universitas Telkom, Bandung, Indonesia", s_affil))
    story.append(Paragraph(f"<b>Abstrak—</b>{ABSTRAK}", s_abs))
    story.append(Paragraph(f"<b>Kata kunci—</b><i>{KATA_KUNCI}</i>", s_abs))
    story.append(NextPageTemplate("TwoCol"))
    story.append(FrameBreak())

    # --- I. DESKRIPSI MASALAH ---
    story.append(Paragraph("I. DESKRIPSI MASALAH", s_h1))
    story.append(
        Paragraph(
            "Kebakaran hutan dan lahan (karhutla) merupakan ancaman ekologis dan kesehatan masyarakat yang berulang di "
            "berbagai wilayah Indonesia, khususnya Kalimantan, Sulawesi, dan Sumatera. Untuk mendeteksi kemunculan titik "
            "panas (<i>hotspot</i>) secara cepat, layanan penginderaan jauh satelit seperti <b>NASA FIRMS</b> (<i>Fire Information "
            "for Resource Management System</i>) menyediakan data <i>Near Real-Time</i> (keterlambatan wajar ±1–3 jam sejak "
            "lintasan satelit MODIS dan VIIRS) yang juga menjadi rujukan berbagai portal pemantauan seperti SiPongi+ Kementerian Kehutanan [1], [2].",
            s_body,
        )
    )
    story.append(
        Paragraph(
            "Meskipun demikian, data mentah hotspot NASA FIRMS hanya menyajikan koordinat geografis beserta atribut numerik "
            "mentah seperti <b>FRP</b> (<i>Fire Radiative Power</i>, satuan Megawatt/MW yang menunjukkan kekuatan energi radiasi api) "
            "dan <b>Confidence</b> (tingkat keyakinan deteksi satelit, 0–100%). Ketika ditampilkan mentah di peta, seluruh titik "
            "tampak setara sehingga petugas maupun masyarakat kesulitan menentukan titik mana yang paling berbahaya dan harus "
            "diprioritaskan terlebih dahulu.",
            s_body,
        )
    )
    story.append(
        Paragraph(
            "Di sisi lain, penilaian tingkat bahaya kebakaran bersifat samar (<i>fuzzy</i>) dan tidak akurat bila dipotong dengan "
            "aturan himpunan tegas (<i>crisp set</i>) secara kaku. Sebagai ilustrasi, selisih kecil pada batas ambang (misal FRP "
            "29,9 MW dibanding 30,0 MW) tidak seharusnya menimbulkan lonjakan status bahaya secara ekstrem. Oleh sebab itu, "
            "diperlukan sistem penilaian tingkat risiko berbasis <b>Sistem Berbasis Pengetahuan Fuzzy (Model Mamdani)</b> dalam "
            "bahasa Python yang memetakan kombinasi FRP dan Confidence menjadi skor risiko numerik (0–100) serta ditampilkan pada "
            "aplikasi web pemantauan interaktif.",
            s_body,
        )
    )

    # --- II. SOLUSI BERBASIS FUZZY ---
    story.append(Paragraph("II. SOLUSI BERBASIS FUZZY", s_h1))
    story.append(
        Paragraph(
            "Logika fuzzy yang diperkenalkan Lotfi A. Zadeh [3] memodelkan ketidakpastian melalui derajat keanggotaan μ(x) ∈ [0, 1]. "
            "Model <b>Mamdani</b> dipilih dibanding model Sugeno karena penalarannya mendekati intuisi manusia dan memberikan "
            "ketelitian pemeringkatan skor yang baik untuk sistem pendukung keputusan risiko [4], [5].",
            s_body,
        )
    )

    story.append(Paragraph("A. Fuzzifikasi", s_h2))
    story.append(
        Paragraph(
            "Modul fuzzifikasi mengubah dua masukan tegas—<b>FRP (MW)</b> pada semesta [0, ∞) dan <b>Confidence (%)</b> pada "
            "semesta [0, 100]—serta mendefinisikan satu keluaran <b>Tingkat Risiko</b> pada semesta [0, 100]. Masing-masing "
            "variabel memiliki tiga nilai linguistik: <i>Rendah</i>, <i>Sedang</i>, dan <i>Tinggi</i>. Untuk data satelit VIIRS "
            "yang memiliki confidence kategorikal, dilakukan pemetaan numerik sesuai ambang NASA/SiPongi (<i>low</i>=25%, "
            "<i>nominal</i>=65%, <i>high</i>=95%). Kurva fungsi keanggotaan memakai kurva <b>Segitiga</b> (1) dan <b>Trapesium</b> (2):",
            s_body,
        )
    )
    story.append(Paragraph("μ_segitiga(x; a,b,c) = max(0, min((x−a)/(b−a), (c−x)/(c−b)))   (1)", s_eq))
    story.append(Paragraph("μ_trapesium(x; a,b,c,d) = max(0, min((x−a)/(b−a), 1, (d−x)/(d−c)))   (2)", s_eq))

    story.append(Paragraph("Tabel 1. Parameter Fungsi Keanggotaan Input & Output", s_tcap))
    story.append(
        make_tbl(
            ["Variabel", "Himpunan", "Kurva", "Titik Parameter"],
            [
                ["FRP (MW)", "Rendah", "Trap. Kiri", "(0, 0, 10, 30)"],
                ["FRP (MW)", "Sedang", "Segitiga", "(10, 35, 60)"],
                ["FRP (MW)", "Tinggi", "Trap. Kanan", "(40, 70, ∞, ∞)"],
                ["Confidence (%)", "Rendah", "Trap. Kiri", "(0, 0, 30, 50)"],
                ["Confidence (%)", "Sedang", "Trapesium", "(30, 50, 65, 80)"],
                ["Confidence (%)", "Tinggi", "Trap. Kanan", "(65, 85, 100, 100)"],
                ["Risiko (0–100)", "Rendah", "Trap. Kiri", "(0, 0, 25, 45)"],
                ["Risiko (0–100)", "Sedang", "Segitiga", "(25, 50, 75)"],
                ["Risiko (0–100)", "Tinggi", "Trap. Kanan", "(55, 75, 100, 100)"],
            ],
            [2.2 * cm, 1.45 * cm, 1.85 * cm, col_w - 5.5 * cm],
            center_cols={1, 2},
        )
    )
    story.append(Spacer(1, 0.12 * cm))
    story.append(RLImage(str(IMG_DIR / "01_fungsi_keanggotaan.png"), width=col_w, height=col_w * 0.29))
    story.append(Paragraph("Gambar 1. Grafik Fungsi Keanggotaan Input (FRP, Confidence) dan Output (Tingkat Risiko).", s_cap))

    story.append(Paragraph("B. Rule Inferensi", s_h2))
    story.append(
        Paragraph(
            "Disusun 3 × 3 = 9 aturan logika kepakaran (Tabel 2). Operator <b>AND</b> menggunakan fungsi <i>minimum</i> "
            "(α = min(μ_FRP, μ_Conf)). Kurva output dipotong rata setinggi α (<i>Clipping</i>), lalu aturan dengan konsekuen "
            "serupa maupun seluruh potongan output digabungkan menggunakan operator <b>OR</b> (<i>maximum</i> / Agregasi).",
            s_body,
        )
    )
    story.append(Paragraph("Tabel 2. Matriks Basis Aturan (Rule Base) Fuzzy Mamdani", s_tcap))
    w4 = col_w / 4.0
    story.append(
        make_tbl(
            ["FRP \\ Conf", "Conf Rendah", "Conf Sedang", "Conf Tinggi"],
            [
                ["<b>FRP Rendah</b>", "Rendah (R1)", "Rendah (R2)", "Sedang (R3)"],
                ["<b>FRP Sedang</b>", "Rendah (R4)", "Sedang (R5)", "Tinggi (R6)"],
                ["<b>FRP Tinggi</b>", "Sedang (R7)", "Tinggi (R8)", "Tinggi (R9)"],
            ],
            [w4] * 4,
            center_cols={0, 1, 2, 3},
        )
    )
    story.append(Spacer(1, 0.1 * cm))

    story.append(Paragraph("C. Defuzzifikasi", s_h2))
    story.append(
        Paragraph(
            "Defuzzifikasi menggunakan metode <b>Centroid (Center of Gravity)</b> pada model Mamdani untuk menghitung titik "
            "pusat keseimbangan area hasil agregasi menjadi satu nilai crisp x' pada rentang [0, 100]:",
            s_body,
        )
    )
    story.append(Paragraph("x' = [ Σ (x_i · μ_agregasi(x_i)) ] / [ Σ μ_agregasi(x_i) ]   (3)", s_eq))
    story.append(
        Paragraph(
            "Sesuai kaidah aproksimasi diskrit Centroid [5], semakin banyak titik sampel yang diambil maka posisi titik pusat "
            "massa semakin presisi. Pada <b>perhitungan manual</b> digunakan <b>10 titik sampel</b> (x = 10, 20, ..., 100), "
            "sedangkan pada <b>program Python</b> digunakan <b>201 titik sampel rapat</b> (x = 0,0; 0,5; ...; 100,0). Kategori "
            "keputusan akhir ditetapkan: <b>Rendah</b> (&lt; 40), <b>Sedang</b> (40–69,99), dan <b>Tinggi</b> (≥ 70).",
            s_body,
        )
    )

    # --- III. HASIL PENGUJIAN PROGRAM DAN ANALISIS ---
    story.append(Paragraph("III. HASIL PENGUJIAN PROGRAM DAN ANALISIS", s_h1))
    story.append(
        Paragraph(
            "Skema pengujian mencakup dua tahap: (1) verifikasi ketepatan implementasi program Python (src/fuzzy_mamdani.py "
            "yang ditulis eksplisit dari nol dengan NumPy tanpa pustaka fuzzy <i>black-box</i>) terhadap perhitungan manual pada "
            "<b>dua studi kasus berbeda</b>; serta (2) pengujian skala penuh terhadap data resmi NASA FIRMS wilayah Indonesia "
            "periode 18–25 Desember 2026 pada aplikasi web pemantauan.",
            s_body,
        )
    )

    story.append(Paragraph("A. Studi Kasus 1 (Kasus Batas Samar — Risiko Sedang)", s_h2))
    story.append(
        Paragraph(
            "<b>Deskripsi &amp; Input:</b> Titik panas pada zona transisi dengan intensitas api sedang namun keyakinan satelit "
            "cukup tinggi: <b>FRP = 25 MW</b> dan <b>Confidence = 77%</b>.<br/>"
            "• <b>Fuzzifikasi:</b> μ_FRP(Rendah) = (30−25)/20 = <b>0,25</b>; μ_FRP(Sedang) = (25−10)/25 = <b>0,60</b>; "
            "μ_FRP(Tinggi) = 0. μ_Conf(Rendah) = 0; μ_Conf(Sedang) = (80−77)/15 = <b>0,20</b>; μ_Conf(Tinggi) = (77−65)/20 = <b>0,60</b>.<br/>"
            "• <b>Inferensi (4 aturan aktif):</b> R2→Rendah = min(0,25; 0,20) = 0,20; R3→Sedang = min(0,25; 0,60) = 0,25; "
            "R5→Sedang = min(0,60; 0,20) = 0,20; R6→Tinggi = min(0,60; 0,60) = 0,60.<br/>"
            "• <b>Agregasi (OR = max):</b> Rendah = <b>0,20</b>; Sedang = max(0,25; 0,20) = <b>0,25</b>; Tinggi = <b>0,60</b>.<br/>"
            "• <b>Centroid Manual (10 sampel):</b> [(10+20+30)·0,20 + (40+50+60)·0,25 + (70+80+90+100)·0,60] / 3,75 = 253,5 / 3,75 = <b>67,60</b>.",
            s_body,
        )
    )
    story.append(Paragraph("Tabel 3. Perbandingan Hasil Studi Kasus 1 (FRP 25 MW, Conf 77%)", s_tcap))
    story.append(
        make_tbl(
            ["Metode Uji", "Sampel x", "Skor", "Kategori", "Status"],
            [
                ["Hitung Manual", "10 titik", "67,60", "Sedang", "Acuan"],
                ["Program Python", "201 titik", "62,71", "Sedang", "Konsisten"],
            ],
            [2.45 * cm, 1.45 * cm, 1.3 * cm, 1.5 * cm, col_w - 6.7 * cm],
            center_cols={1, 2, 3, 4},
        )
    )
    story.append(Spacer(1, 0.1 * cm))
    story.append(RLImage(str(IMG_DIR / "03_defuzzifikasi_centroid.png"), width=col_w, height=col_w * 0.48))
    story.append(Paragraph("Gambar 2. Grafik Clipping, Agregasi, dan Titik Centroid Studi Kasus 1 (Skor 62,71 — Sedang).", s_cap))

    story.append(Paragraph("B. Studi Kasus 2 (Intensitas Kuat &amp; Yakin — Risiko Tinggi)", s_h2))
    story.append(
        Paragraph(
            "<b>Deskripsi &amp; Input:</b> Titik panas aktif dengan energi panas kuat pada area overlap Sedang–Tinggi dan "
            "keyakinan penuh: <b>FRP = 55 MW</b> dan <b>Confidence = 85%</b>.<br/>"
            "• <b>Fuzzifikasi:</b> μ_FRP(Rendah) = 0; μ_FRP(Sedang) = (60−55)/25 = <b>0,20</b>; μ_FRP(Tinggi) = (55−40)/30 = <b>0,50</b>. "
            "μ_Conf(Tinggi) = <b>1,00</b> (Rendah=0, Sedang=0).<br/>"
            "• <b>Inferensi (2 aturan aktif):</b> R6 (Sedang &amp; Tinggi → Tinggi) = min(0,20; 1,00) = 0,20; "
            "R9 (Tinggi &amp; Tinggi → Tinggi) = min(0,50; 1,00) = 0,50.<br/>"
            "• <b>Agregasi (OR = max):</b> Rendah = 0; Sedang = 0; Tinggi = max(0,20; 0,50) = <b>0,50</b>.<br/>"
            "• <b>Centroid Manual (10 sampel):</b> Pada x=60 (μ=0,25) dan x=70,80,90,100 (μ=0,50) diperoleh (15 + 170) / 2,25 = <b>82,22</b>.",
            s_body,
        )
    )
    story.append(Paragraph("Tabel 4. Perbandingan Hasil Studi Kasus 2 (FRP 55 MW, Conf 85%)", s_tcap))
    story.append(
        make_tbl(
            ["Metode Uji", "Sampel x", "Skor", "Kategori", "Status"],
            [
                ["Hitung Manual", "10 titik", "82,22", "Tinggi", "Acuan"],
                ["Program Python", "201 titik", "80,02", "Tinggi", "Konsisten"],
            ],
            [2.45 * cm, 1.45 * cm, 1.3 * cm, 1.5 * cm, col_w - 6.7 * cm],
            center_cols={1, 2, 3, 4},
        )
    )
    story.append(Spacer(1, 0.1 * cm))
    story.append(RLImage(str(IMG_DIR / "06_studi_kasus_2_centroid.png"), width=col_w, height=col_w * 0.48))
    story.append(Paragraph("Gambar 3. Grafik Clipping, Agregasi, dan Titik Centroid Studi Kasus 2 (Skor 80,02 — Tinggi).", s_cap))

    story.append(
        Paragraph(
            "<b>Analisis Verifikasi:</b> Pada kedua studi kasus, hasil program Python 100% konsisten menghasilkan kategori yang "
            "sama dengan perhitungan manual. Selisih kecil skor (2,20–4,89 poin) wajar terjadi akibat perbedaan kerapatan "
            "diskritisasi 10 titik vs 201 titik (titik 0 dan kemiringan kurva terhitung penuh di Python).",
            s_body,
        )
    )

    story.append(Paragraph("C. Pengujian Dataset NASA FIRMS Indonesia &amp; Web Pemantauan", s_h2))
    n_m = len(df_modis)
    m_t = int((df_modis["kategori_risiko"] == "Tinggi").sum())
    m_s = int((df_modis["kategori_risiko"] == "Sedang").sum())
    m_r = int((df_modis["kategori_risiko"] == "Rendah").sum())
    n_v = len(df_viirs)
    v_t = int((df_viirs["kategori_risiko"] == "Tinggi").sum())
    v_s = int((df_viirs["kategori_risiko"] == "Sedang").sum())
    v_r = int((df_viirs["kategori_risiko"] == "Rendah").sum())

    story.append(
        Paragraph(
            f"Pengujian pada data resmi NASA FIRMS Indonesia (18–25 Desember 2026) mencakup <b>{n_m} titik MODIS</b> "
            f"(<b>{m_t} Tinggi / {m_t/n_m*100:.1f}%</b>, <b>{m_s} Sedang / {m_s/n_m*100:.1f}%</b>, <b>{m_r} Rendah / {m_r/n_m*100:.1f}%</b>) "
            f"serta <b>{n_v} titik VIIRS NOAA-20</b> ({v_t} Tinggi, {v_s} Sedang, {v_r} Rendah). Modul geolokasi Haversine "
            "(src/lokasi_indonesia.py) otomatis memetakan tiap koordinat ke kabupaten/kota terdekat di Indonesia.",
            s_body,
        )
    )
    story.append(Paragraph("Tabel 5. Top 5 Hotspot Paling Berbahaya (MODIS Indonesia)", s_tcap))
    story.append(
        make_tbl(
            ["#", "Lokasi Terdekat", "FRP", "Conf", "Skor", "Kat."],
            TOP5_ROWS,
            [0.5 * cm, col_w - 4.35 * cm, 0.95 * cm, 0.9 * cm, 0.95 * cm, 1.05 * cm],
            center_cols={0, 2, 3, 4, 5},
        )
    )
    story.append(Spacer(1, 0.1 * cm))
    story.append(RLImage(str(IMG_DIR / "04_hasil_pengujian_modis.png"), width=col_w, height=col_w * 0.35))
    story.append(Paragraph("Gambar 4. Distribusi Kategori Risiko & Scatter Plot FRP vs Confidence (n = 153 MODIS Indonesia).", s_cap))

    story.append(
        Paragraph(
            "Aplikasi web pemantauan utama dibangun 100% dalam Python menggunakan <b>Streamlit + Folium + Plotly</b> "
            "(mendukung data offline CSV, <i>Live NASA FIRMS</i> tanpa API key, NASA API <i>MAP_KEY</i> via Streamlit Secrets, "
            "upload CSV, Heatmap, Dark Mode, serta Simulator Bedah Proses Fuzzy). Sebagai pelengkap antarmuka pemantauan "
            "interaktif (kualitas udara PM2.5, angin, &amp; arah asap), kelompok turut menyertakan <b>Interactive Web App (React.js) — GENI</b>.",
            s_body,
        )
    )
    story.append(RLImage(str(IMG_DIR / "05_tampilan_web_streamlit.png"), width=col_w * 0.93, height=col_w * 0.78))
    story.append(Paragraph("Gambar 5. Tampilan Dashboard Web Pemantauan Dark Mode Command Center (Streamlit + Folium).", s_cap))

    # --- IV. KESIMPULAN ---
    story.append(Paragraph("IV. KESIMPULAN", s_h1))
    story.append(
        Paragraph(
            "Sistem penilaian tingkat risiko hotspot kebakaran hutan dan lahan di Indonesia berbasis <b>Fuzzy Mamdani</b> "
            "(2 variabel input FRP &amp; Confidence, 9 aturan, defuzzifikasi Centroid 201 titik sampel) berhasil diimplementasikan "
            "secara transparan dalam bahasa Python tanpa pustaka fuzzy <i>black-box</i>. Verifikasi dua studi kasus membuktikan "
            "kesesuaian penuh antara perhitungan manual dan program (Studi Kasus 1: Sedang; Studi Kasus 2: Tinggi), sementara "
            "pengujian pada 153 titik MODIS dan 917 titik VIIRS resmi NASA FIRMS mampu memisahkan serta memeringkat titik paling "
            "berbahaya di Indonesia pada aplikasi web pemantauan interaktif.",
            s_body,
        )
    )

    # --- DESKRIPSI MATA KULIAH ---
    story.append(Paragraph("DESKRIPSI MATA KULIAH", s_h1))
    story.append(
        Paragraph(
            f"• <b>Kode / Nama MK:</b> ACK3BAA3 / Kecerdasan Buatan (3 SKS)<br/>"
            f"• <b>Dosen Pengampu:</b> Dr. Budhi Irawan, S.Si., M.T.<br/>"
            f"• <b>Kelas / Prodi:</b> TK-48-07 / S1 Teknik Komputer, FTE Universitas Telkom (2026–2027)<br/>"
            f"• <b>GitHub Utama (Python):</b> {REPO_URL}<br/>"
            f"• <b>Web App Python Live:</b> {STREAMLIT_URL}<br/>"
            f"• <b>Interactive Web App (React.js — GENI):</b> {GENI_URL} (GitHub: {GENI_REPO_URL})<br/>"
            f"• <b>Google Drive (Laporan, Slide, Video):</b> {DRIVE_URL}<br/>"
            f"• <b>Video Presentasi Final:</b> {VIDEO_URL}<br/>"
            f"• <b>Google Colab Notebook:</b> {COLAB_URL}",
            s_small,
        )
    )

    # --- TIM PENYUSUN & KONTRIBUSI ---
    contrib_rows = []
    for nim, nama, tugas in KONTRIBUSI:
        contrib_rows.append([Paragraph(f"<b>{nama}</b><br/><i>{nim}</i>", s_cell), Paragraph(tugas, s_cell)])
    story.append(
        KeepTogether(
            [
                Paragraph("TIM PENYUSUN &amp; KONTRIBUSI ANGGOTA", s_h1),
                make_tbl(["Anggota & NIM", "Tugas dan Kontribusi"], contrib_rows, [2.6 * cm, col_w - 2.6 * cm]),
            ]
        )
    )

    # --- V. REFERENSI, TOOLS, & DEKLARASI AI ---
    story.append(Paragraph("V. REFERENSI, TOOLS, &amp; DEKLARASI AI", s_h1))
    refs = [
        "[1] NASA LANCE FIRMS, \"Fire Information for Resource Management System (FIRMS) Active Fire Data & API,\" 2026. https://firms.modaps.eosdis.nasa.gov/",
        "[2] Kementerian Kehutanan RI, \"SiPongi+ Sistem Pemantauan Karhutla Indonesia,\" 2026. https://sipongi.gakkum.kehutanan.go.id/",
        "[3] D. Dubois & H. Prade, Fuzzy Sets and Systems: Theory and Applications. Academic Press, 1980.",
        "[4] Suyanto, Soft Computing: Membangun Mesin Ber-IQ Tinggi. Bandung: Penerbit Informatika, 2008.",
        "[5] B. Irawan, \"Sistem Fuzzy (Part 1 & Part 2),\" Materi Kuliah Kecerdasan Buatan, Universitas Telkom, Bandung, 2025/2026.",
        "[6] Tools yang digunakan: Python 3.12, NumPy, Pandas, Matplotlib, Plotly, Streamlit, Folium, Google Colab, GitHub, Streamlit Community Cloud, React.js/Vercel (GENI).",
    ]
    for r_txt in refs:
        story.append(Paragraph(r_txt, s_small))

    ai_box = Table([[Paragraph(f"<b>Deklarasi Penggunaan AI:</b><br/>{DEKLARASI_AI}", s_ai)]], colWidths=[col_w])
    ai_box.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.white),
                ("BOX", (0, 0), (-1, -1), 0.7, BLACK),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    story.append(Spacer(1, 0.12 * cm))
    story.append(KeepTogether([ai_box]))

    doc.build(story)
    print("PDF IEEE hitam-putih dibuat:", out_pdf)


# =============================================================================
# 2. BUAT DOCX FORMAT IEEE 2-KOLOM (FIXED COLUMN WIDTH TABLES — ANTI TERPOTONG!)
# =============================================================================
def set_two_columns(section, cols=2):
    sectPr = section._sectPr
    cols_el = sectPr.xpath("./w:cols")
    el = cols_el[0] if cols_el else OxmlElement("w:cols")
    if not cols_el:
        sectPr.append(el)
    el.set(qn("w:num"), str(cols))
    el.set(qn("w:space"), "320")


def set_cell_width_and_shading(cell, width_inches, fill_hex=None):
    tcPr = cell._tc.get_or_add_tcPr()
    tcW = OxmlElement("w:tcW")
    tcW.set(qn("w:w"), str(int(width_inches * 1440)))
    tcW.set(qn("w:type"), "dxa")
    tcPr.append(tcW)
    tcMar = parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        '<w:top w:w="40" w:type="dxa"/><w:bottom w:w="40" w:type="dxa"/>'
        '<w:left w:w="55" w:type="dxa"/><w:right w:w="55" w:type="dxa"/>'
        '</w:tcMar>'
    )
    tcPr.append(tcMar)
    if fill_hex:
        shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
        tcPr.append(shd)


def buat_docx_ieee():
    doc = Document()
    s0 = doc.sections[0]
    s0.page_width = Inches(8.27)   # A4
    s0.page_height = Inches(11.69)
    s0.top_margin = Inches(0.65)
    s0.bottom_margin = Inches(0.65)
    s0.left_margin = Inches(0.60)
    s0.right_margin = Inches(0.60)
    # Lebar 1 kolom di A4: (8.27 - 1.20 - 0.22) / 2 = 3.42 inci -> pakai tabel max 3.30 inci!
    COL_IN = 3.30
    BLACK_RGB = RGBColor(0x00, 0x00, 0x00)

    style_n = doc.styles["Normal"]
    style_n.font.name = "Times New Roman"
    style_n.font.size = Pt(9.0)
    style_n.font.color.rgb = BLACK_RGB

    def add_run_black(p, txt, size=9.0, bold=False, italic=False):
        r = p.add_run(txt)
        r.font.name = "Times New Roman"
        r.font.size = Pt(size)
        r.bold = bold
        r.italic = italic
        r.font.color.rgb = BLACK_RGB
        return r

    # Judul & Penulis (1 kolom penuh)
    pt = doc.add_paragraph()
    pt.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_run_black(pt, JUDUL, size=14.5, bold=True)

    pa = doc.add_paragraph()
    pa.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_run_black(
        pa,
        "Mahardika Kusuma Adjie¹ (101032400154)  |  Taufik Dista Nurhadi² (101032400165)  |  Ripqi Aqil Nurjamil³ (101032400178)\n",
        size=9.5,
        bold=True,
    )
    add_run_black(
        pa,
        "¹²³Program Studi S1 Teknik Komputer, Fakultas Teknik Elektro, Universitas Telkom, Bandung, Indonesia",
        size=8.8,
        italic=True,
    )

    p_abs = doc.add_paragraph()
    p_abs.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    add_run_black(p_abs, "Abstrak—", size=8.8, bold=True)
    add_run_black(p_abs, ABSTRAK, size=8.8)

    p_kw = doc.add_paragraph()
    add_run_black(p_kw, "Kata kunci—", size=8.8, bold=True)
    add_run_black(p_kw, KATA_KUNCI, size=8.8, italic=True)

    # Mulai section 2-kolom
    s2 = doc.add_section(WD_SECTION.CONTINUOUS)
    s2.page_width = Inches(8.27)
    s2.page_height = Inches(11.69)
    s2.top_margin = Inches(0.65)
    s2.bottom_margin = Inches(0.65)
    s2.left_margin = Inches(0.60)
    s2.right_margin = Inches(0.60)
    set_two_columns(s2, 2)

    def h1(txt):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(3)
        add_run_black(p, txt, size=10.0, bold=True)

    def h2(txt):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(5)
        p.paragraph_format.space_after = Pt(2)
        add_run_black(p, txt, size=9.2, bold=True, italic=True)

    def body(txt, align=WD_ALIGN_PARAGRAPH.JUSTIFY, size=8.8, italic=False):
        p = doc.add_paragraph()
        p.alignment = align
        p.paragraph_format.space_after = Pt(3.5)
        add_run_black(p, txt, size=size, italic=italic)

    def tcap(txt):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(2)
        add_run_black(p, txt, size=8.0, bold=True)

    def add_fixed_tbl(headers, rows, col_ratios):
        t = doc.add_table(rows=1 + len(rows), cols=len(headers))
        t.style = "Table Grid"
        t.autofit = False

        # Set table width fixed = COL_IN (3.30 inci) agar TIDAK PERNAH meluber keluar kolom!
        tblPr = t._tbl.tblPr
        tblW = OxmlElement("w:tblW")
        tblW.set(qn("w:w"), str(int(COL_IN * 1440)))
        tblW.set(qn("w:type"), "dxa")
        tblPr.append(tblW)
        tblLayout = OxmlElement("w:tblLayout")
        tblLayout.set(qn("w:type"), "fixed")
        tblPr.append(tblLayout)

        widths = [COL_IN * r for r in col_ratios]

        for j, h in enumerate(headers):
            cell = t.rows[0].cells[j]
            cell.text = ""
            set_cell_width_and_shading(cell, widths[j], fill_hex="E5E7EB")
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            add_run_black(p, h, size=7.3, bold=True)

        for i, row in enumerate(rows):
            for j, val in enumerate(row):
                cell = t.rows[i + 1].cells[j]
                cell.text = ""
                set_cell_width_and_shading(cell, widths[j], fill_hex=None)
                p = cell.paragraphs[0]
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(0)
                add_run_black(p, str(val), size=7.2)

        sp = doc.add_paragraph()
        sp.paragraph_format.space_after = Pt(2)

    h1("I. DESKRIPSI MASALAH")
    body(
        "Kebakaran hutan dan lahan (karhutla) merupakan ancaman berulang di Indonesia. Data titik panas (hotspot) dari "
        "NASA FIRMS hanya menyajikan koordinat lokasi dan atribut mentah seperti FRP (Fire Radiative Power, MW) dan "
        "Confidence (%), sehingga seluruh titik tampak setara dan sulit ditentukan prioritas bahayanya. Karena batas tingkat "
        "risiko bersifat samar dan tidak tepat dipotong secara kaku (crisp), dibangun sistem penilaian tingkat risiko berbasis "
        "Fuzzy Mamdani (Python) pada aplikasi web pemantauan interaktif."
    )

    h1("II. SOLUSI BERBASIS FUZZY")
    h2("A. Fuzzifikasi")
    body(
        "Sistem menerima 2 input (FRP [0, ∞) MW dan Confidence [0, 100]%) serta menghasilkan 1 output (Tingkat Risiko [0, 100]) "
        "dengan tiga nilai linguistik (Rendah, Sedang, Tinggi) menggunakan kurva Segitiga (1) dan Trapesium (2):\n"
        "μ_segitiga(x; a,b,c) = max(0, min((x−a)/(b−a), (c−x)/(c−b)))   (1)\n"
        "μ_trapesium(x; a,b,c,d) = max(0, min((x−a)/(b−a), 1, (d−x)/(d−c)))   (2)"
    )
    tcap("Tabel 1. Parameter Fungsi Keanggotaan Input & Output")
    add_fixed_tbl(
        ["Variabel", "Himpunan", "Kurva", "Titik Parameter"],
        [
            ["FRP (MW)", "Rendah", "Trap. Kiri", "(0, 0, 10, 30)"],
            ["FRP (MW)", "Sedang", "Segitiga", "(10, 35, 60)"],
            ["FRP (MW)", "Tinggi", "Trap. Kanan", "(40, 70, ∞, ∞)"],
            ["Confidence (%)", "Rendah", "Trap. Kiri", "(0, 0, 30, 50)"],
            ["Confidence (%)", "Sedang", "Trapesium", "(30, 50, 65, 80)"],
            ["Confidence (%)", "Tinggi", "Trap. Kanan", "(65, 85, 100, 100)"],
            ["Risiko (0–100)", "Rendah", "Trap. Kiri", "(0, 0, 25, 45)"],
            ["Risiko (0–100)", "Sedang", "Segitiga", "(25, 50, 75)"],
            ["Risiko (0–100)", "Tinggi", "Trap. Kanan", "(55, 75, 100, 100)"],
        ],
        [0.27, 0.19, 0.22, 0.32],
    )
    doc.add_picture(str(IMG_DIR / "01_fungsi_keanggotaan.png"), width=Inches(COL_IN))
    body("Gambar 1. Grafik Fungsi Keanggotaan Input (FRP, Confidence) dan Output (Tingkat Risiko).", align=WD_ALIGN_PARAGRAPH.CENTER, size=7.8, italic=True)

    h2("B. Rule Inferensi")
    body("Disusun 3 × 3 = 9 aturan Fuzzy Mamdani menggunakan operator AND = min, Clipping, dan Agregasi OR = max.")
    tcap("Tabel 2. Matriks Basis Aturan (Rule Base) Fuzzy Mamdani")
    add_fixed_tbl(
        ["FRP \\ Conf", "Conf Rendah", "Conf Sedang", "Conf Tinggi"],
        [
            ["FRP Rendah", "Rendah (R1)", "Rendah (R2)", "Sedang (R3)"],
            ["FRP Sedang", "Rendah (R4)", "Sedang (R5)", "Tinggi (R6)"],
            ["FRP Tinggi", "Sedang (R7)", "Tinggi (R8)", "Tinggi (R9)"],
        ],
        [0.25, 0.25, 0.25, 0.25],
    )

    h2("C. Defuzzifikasi")
    body(
        "Defuzzifikasi memakai metode Centroid (Center of Gravity): x' = Σ(x · μ(x)) / Σ μ(x) (3). Perhitungan manual "
        "memakai 10 titik sampel (x = 10..100), sedangkan program Python memakai 201 titik sampel rapat (step 0,5). "
        "Kategori akhir: Rendah (< 40), Sedang (40–69,99), dan Tinggi (≥ 70)."
    )

    h1("III. HASIL PENGUJIAN PROGRAM DAN ANALISIS")
    h2("A. Studi Kasus 1 (FRP = 25 MW, Confidence = 77%)")
    body(
        "Fuzzifikasi: FRP Rendah 0,25 & Sedang 0,60; Conf Sedang 0,20 & Tinggi 0,60. Empat aturan aktif (R2=0,20; R3=0,25; "
        "R5=0,20; R6=0,60) menghasilkan agregasi Rendah=0,20, Sedang=0,25, Tinggi=0,60. Centroid manual (10 titik) = 67,60 "
        "vs Python (201 titik) = 62,71 — keduanya konsisten kategori Risiko Sedang."
    )
    tcap("Tabel 3. Perbandingan Studi Kasus 1 (FRP 25 MW, Conf 77%)")
    add_fixed_tbl(
        ["Metode Uji", "Sampel", "Skor", "Kategori", "Status"],
        [
            ["Hitung Manual", "10 titik", "67,60", "Sedang", "Acuan"],
            ["Program Python", "201 titik", "62,71", "Sedang", "Konsisten"],
        ],
        [0.29, 0.17, 0.15, 0.18, 0.21],
    )
    doc.add_picture(str(IMG_DIR / "03_defuzzifikasi_centroid.png"), width=Inches(COL_IN))
    body("Gambar 2. Grafik Defuzzifikasi Centroid Studi Kasus 1 (Skor 62,71 — Sedang).", align=WD_ALIGN_PARAGRAPH.CENTER, size=7.8, italic=True)

    h2("B. Studi Kasus 2 (FRP = 55 MW, Confidence = 85%)")
    body(
        "Fuzzifikasi: FRP Sedang 0,20 & Tinggi 0,50; Conf Tinggi 1,00. Dua aturan aktif (R6=0,20; R9=0,50) menghasilkan "
        "agregasi Tinggi=0,50. Centroid manual (10 titik) = 82,22 vs Python (201 titik) = 80,02 — keduanya konsisten kategori Risiko Tinggi."
    )
    tcap("Tabel 4. Perbandingan Studi Kasus 2 (FRP 55 MW, Conf 85%)")
    add_fixed_tbl(
        ["Metode Uji", "Sampel", "Skor", "Kategori", "Status"],
        [
            ["Hitung Manual", "10 titik", "82,22", "Tinggi", "Acuan"],
            ["Program Python", "201 titik", "80,02", "Tinggi", "Konsisten"],
        ],
        [0.29, 0.17, 0.15, 0.18, 0.21],
    )
    doc.add_picture(str(IMG_DIR / "06_studi_kasus_2_centroid.png"), width=Inches(COL_IN))
    body("Gambar 3. Grafik Defuzzifikasi Centroid Studi Kasus 2 (Skor 80,02 — Tinggi).", align=WD_ALIGN_PARAGRAPH.CENTER, size=7.8, italic=True)

    h2("C. Pengujian Dataset Resmi NASA FIRMS Indonesia & Aplikasi Web")
    body(
        f"Pengujian 153 hotspot MODIS Indonesia (18–25 Des 2026) menghasilkan 25 Risiko Tinggi (16,3%), 35 Sedang (22,9%), "
        f"dan 93 Rendah (60,8%), serta teruji pada 917 hotspot VIIRS NOAA-20. Aplikasi web utama Python (Streamlit + Folium) "
        f"dilengkapi Interactive Web App pendukung React.js (GENI)."
    )
    tcap("Tabel 5. Top 5 Hotspot Paling Berbahaya (MODIS Indonesia)")
    add_fixed_tbl(
        ["#", "Lokasi Terdekat", "FRP", "Conf", "Skor", "Kat."],
        TOP5_ROWS,
        [0.07, 0.43, 0.13, 0.12, 0.12, 0.13],
    )
    doc.add_picture(str(IMG_DIR / "04_hasil_pengujian_modis.png"), width=Inches(COL_IN))
    body("Gambar 4. Distribusi Risiko & Scatter Plot FRP vs Confidence (MODIS Indonesia).", align=WD_ALIGN_PARAGRAPH.CENTER, size=7.8, italic=True)
    doc.add_picture(str(IMG_DIR / "05_tampilan_web_streamlit.png"), width=Inches(COL_IN * 0.95))
    body("Gambar 5. Tampilan Web Pemantauan Dark Mode Command Center (Streamlit + Folium).", align=WD_ALIGN_PARAGRAPH.CENTER, size=7.8, italic=True)

    h1("IV. KESIMPULAN")
    body(
        "Sistem penilaian risiko hotspot berbasis Fuzzy Mamdani dalam bahasa Python berhasil membedakan tingkat bahaya "
        "data mentah NASA FIRMS secara akurat, konsisten dengan verifikasi manual dua studi kasus, dan mudah dipantau "
        "melalui aplikasi web interaktif."
    )

    h1("DESKRIPSI MATA KULIAH")
    body(
        f"• Kode/Nama MK: ACK3BAA3 / Kecerdasan Buatan (3 SKS)\n"
        f"• Dosen Pengampu: Dr. Budhi Irawan, S.Si., M.T.\n"
        f"• Kelas / Prodi: TK-48-07 / S1 Teknik Komputer, FTE Telkom University (2026–2027)\n"
        f"• GitHub Utama: {REPO_URL}\n"
        f"• Web App Python: {STREAMLIT_URL}\n"
        f"• Interactive Web App (React.js — GENI): {GENI_URL} (GitHub: {GENI_REPO_URL})\n"
        f"• Google Drive: {DRIVE_URL}\n"
        f"• Video Presentasi Final: {VIDEO_URL}\n"
        f"• Google Colab: {COLAB_URL}",
        align=WD_ALIGN_PARAGRAPH.LEFT,
        size=7.9,
    )

    h1("TIM PENYUSUN & KONTRIBUSI ANGGOTA")
    add_fixed_tbl(
        ["Anggota & NIM", "Tugas dan Kontribusi"],
        [[f"{nama}\n({nim})", tugas] for nim, nama, tugas in KONTRIBUSI],
        [0.32, 0.68],
    )

    h1("V. REFERENSI, TOOLS, & DEKLARASI AI")
    body(
        "[1] NASA LANCE FIRMS (https://firms.modaps.eosdis.nasa.gov/)\n"
        "[2] SiPongi+ Kementerian Kehutanan RI (https://sipongi.gakkum.kehutanan.go.id/)\n"
        "[3] D. Dubois & H. Prade (1980), Fuzzy Sets and Systems.\n"
        "[4] Suyanto (2008), Soft Computing: Membangun Mesin Ber-IQ Tinggi.\n"
        "[5] B. Irawan (2025/2026), Materi Kuliah Sistem Fuzzy, Universitas Telkom.\n"
        "[6] Tools: Python 3.12, NumPy, Pandas, Matplotlib, Plotly, Streamlit, Folium, Google Colab, GitHub, React.js/Vercel.\n\n"
        f"Deklarasi Penggunaan AI: {DEKLARASI_AI}",
        align=WD_ALIGN_PARAGRAPH.LEFT,
        size=7.9,
    )

    out_docx = DOCS_DIR / "Laporan_Tubes_AI_Kelompok_9_Fuzzy_Mamdani.docx"
    doc.save(out_docx)
    print("DOCX IEEE hitam-putih fixed-table dibuat:", out_docx)


if __name__ == "__main__":
    buat_pdf_ieee()
    buat_docx_ieee()
