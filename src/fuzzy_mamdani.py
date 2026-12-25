"""
Modul Sistem Berbasis Pengetahuan Fuzzy (Model Mamdani)
=======================================================
Penilaian Tingkat Risiko Hotspot Kebakaran Hutan dan Lahan di Indonesia
berbasis data NASA FIRMS (atribut FRP dan Confidence).

Implementasi ditulis secara eksplisit menggunakan Python + NumPy (tanpa library
fuzzy black-box) agar setiap tahapan — Fuzzifikasi, Inferensi (Clipping &
Agregasi), dan Defuzzifikasi (Centroid / Center of Gravity) — transparan dan
mudah dipelajari sesuai materi kuliah Kecerdasan Buatan Telkom University.

Kelompok 9 - Kecerdasan Buatan (TK-48-07)
- 101032400154 Mahardika Kusuma Adjie
- 101032400165 Taufik Dista Nurhadi
- 101032400178 Ripqi Aqil Nurjamil
"""

from __future__ import annotations
from typing import Dict, List, Tuple, Union
import numpy as np


# =============================================================================
# 1. FUNGSI KEANGGOTAAN DASAR (Segitiga & Trapesium)
# =============================================================================

def fungsi_segitiga(x: Union[float, np.ndarray], a: float, b: float, c: float) -> Union[float, np.ndarray]:
    """
    Menghitung derajat keanggotaan kurva Segitiga dengan titik (a, b, c):
      - 0             jika x <= a atau x >= c
      - (x - a)/(b-a) jika a < x < b
      - 1             jika x == b
      - (c - x)/(c-b) jika b < x < c
    """
    x_arr = np.asarray(x, dtype=float)
    mu = np.zeros_like(x_arr, dtype=float)

    # Sisi naik (a < x < b)
    if b > a:
        naik = (x_arr > a) & (x_arr < b)
        mu[naik] = (x_arr[naik] - a) / (b - a)

    # Puncak (x == b)
    mu[x_arr == b] = 1.0

    # Sisi turun (b < x < c)
    if c > b:
        turun = (x_arr > b) & (x_arr < c)
        mu[turun] = (c - x_arr[turun]) / (c - b)

    return float(mu) if np.ndim(x) == 0 else mu


def fungsi_trapesium(
    x: Union[float, np.ndarray], a: float, b: float, c: float, d: float
) -> Union[float, np.ndarray]:
    """
    Menghitung derajat keanggotaan kurva Trapesium dengan titik (a, b, c, d):
      - Mendukung bahu kiri  (a == b, misal [0, 0, 10, 30])
      - Mendukung bahu kanan (c == d, misal [40, 70, 100, 100])
      - Mendukung trapesium penuh (a < b <= c < d)
    """
    x_arr = np.asarray(x, dtype=float)
    mu = np.zeros_like(x_arr, dtype=float)

    # Sisi naik (a < x < b)
    if b > a:
        naik = (x_arr > a) & (x_arr < b)
        mu[naik] = (x_arr[naik] - a) / (b - a)

    # Bagian datar puncak (b <= x <= c)
    puncak = (x_arr >= b) & (x_arr <= c)
    mu[puncak] = 1.0

    # Sisi turun (c < x < d)
    if d > c:
        turun = (x_arr > c) & (x_arr < d)
        mu[turun] = (d - x_arr[turun]) / (d - c)

    return float(mu) if np.ndim(x) == 0 else mu


# =============================================================================
# 2. PARAMETER FUNGSI KEANGGOTAAN INPUT & OUTPUT
# =============================================================================

# Input 1: FRP (Fire Radiative Power, satuan Megawatt / MW)
# Rentang semesta: [0, inf) — nilai FRP >= 70 MW dianggap penuh pada 'Tinggi'
FRP_PARAMS = {
    "Rendah": ("trapesium", (0.0, 0.0, 10.0, 30.0)),
    "Sedang": ("segitiga", (10.0, 35.0, 60.0)),
    "Tinggi": ("trapesium", (40.0, 70.0, 1e9, 1e9)),
}

# Input 2: Confidence (Tingkat Kepercayaan Satelit, satuan persen 0 - 100%)
# Selaras dengan ambang NASA FIRMS / SiPongi (<30% rendah, 30-79% sedang, >=80% tinggi)
CONF_PARAMS = {
    "Rendah": ("trapesium", (0.0, 0.0, 30.0, 50.0)),
    "Sedang": ("trapesium", (30.0, 50.0, 65.0, 80.0)),
    "Tinggi": ("trapesium", (65.0, 85.0, 100.0, 100.0)),
}

# Output: Tingkat Risiko Kebakaran (Skor 0 - 100)
RISIKO_PARAMS = {
    "Rendah": ("trapesium", (0.0, 0.0, 25.0, 45.0)),
    "Sedang": ("segitiga", (25.0, 50.0, 75.0)),
    "Tinggi": ("trapesium", (55.0, 75.0, 100.0, 100.0)),
}

# =============================================================================
# 3. BASIS ATURAN (RULE BASE) — 3 x 3 = 9 ATURAN
# Format: (kode_aturan, frp_label, conf_label, output_risiko)
# =============================================================================

RULE_BASE: List[Tuple[str, str, str, str]] = [
    ("R1", "Rendah", "Rendah", "Rendah"),
    ("R2", "Rendah", "Sedang", "Rendah"),
    ("R3", "Rendah", "Tinggi", "Sedang"),
    ("R4", "Sedang", "Rendah", "Rendah"),
    ("R5", "Sedang", "Sedang", "Sedang"),
    ("R6", "Sedang", "Tinggi", "Tinggi"),
    ("R7", "Tinggi", "Rendah", "Sedang"),
    ("R8", "Tinggi", "Sedang", "Tinggi"),
    ("R9", "Tinggi", "Tinggi", "Tinggi"),
]


def _eval_mf(x: Union[float, np.ndarray], jenis: str, params: tuple) -> Union[float, np.ndarray]:
    if jenis == "segitiga":
        return fungsi_segitiga(x, *params)
    if jenis == "trapesium":
        return fungsi_trapesium(x, *params)
    raise ValueError(f"Jenis fungsi keanggotaan tidak dikenal: {jenis}")


def konversi_confidence(nilai_conf: Union[str, int, float]) -> float:
    """
    Mengonversi atribut confidence NASA FIRMS ke skala numerik [0, 100]:
      - Satelit MODIS sudah berupa angka 0..100
      - Satelit VIIRS berupa teks ('l'/'low', 'n'/'nominal', 'h'/'high'):
          low     -> 25.0
          nominal -> 65.0
          high    -> 95.0
    """
    if isinstance(nilai_conf, (int, float, np.number)):
        return float(np.clip(float(nilai_conf), 0.0, 100.0))

    teks = str(nilai_conf).strip().lower()
    mapping = {
        "l": 25.0,
        "low": 25.0,
        "n": 65.0,
        "nominal": 65.0,
        "m": 65.0,
        "medium": 65.0,
        "h": 95.0,
        "high": 95.0,
    }
    if teks in mapping:
        return mapping[teks]

    try:
        return float(np.clip(float(teks), 0.0, 100.0))
    except ValueError:
        return 50.0


# =============================================================================
# 4. TAHAP 1: MODUL FUZZIFIKASI
# =============================================================================

def fuzzifikasi_frp(frp: float) -> Dict[str, float]:
    """Mengubah nilai crisp FRP (MW) menjadi derajat keanggotaan fuzzy."""
    frp_val = max(0.0, float(frp))
    return {
        label: round(float(_eval_mf(frp_val, jenis, params)), 6)
        for label, (jenis, params) in FRP_PARAMS.items()
    }


def fuzzifikasi_confidence(confidence: Union[float, str]) -> Dict[str, float]:
    """Mengubah nilai crisp Confidence (0-100%) menjadi derajat keanggotaan fuzzy."""
    conf_val = konversi_confidence(confidence)
    return {
        label: round(float(_eval_mf(conf_val, jenis, params)), 6)
        for label, (jenis, params) in CONF_PARAMS.items()
    }


# =============================================================================
# 5. TAHAP 2: MODUL INFERENSI (MAMDANI MIN-MAX)
# =============================================================================

def inferensi_mamdani(
    mu_frp: Dict[str, float], mu_conf: Dict[str, float]
) -> Tuple[List[Dict], Dict[str, float]]:
    """
    Mengevaluasi seluruh 9 aturan fuzzy:
      - Operator AND menggunakan min(mu_frp, mu_conf) -> alpha-predikat
      - Agregasi aturan dengan konsekuen sama (OR) menggunakan max(alpha)

    Returns:
        aturan_aktif: daftar detail aturan yang memiliki alpha > 0
        alpha_output: dict derajat keanggotaan clipping untuk tiap himpunan output
                      {'Rendah': ..., 'Sedang': ..., 'Tinggi': ...}
    """
    aturan_aktif: List[Dict] = []
    alpha_output: Dict[str, float] = {"Rendah": 0.0, "Sedang": 0.0, "Tinggi": 0.0}

    for kode, frp_lbl, conf_lbl, out_lbl in RULE_BASE:
        derajat_frp = mu_frp[frp_lbl]
        derajat_conf = mu_conf[conf_lbl]
        alpha = min(derajat_frp, derajat_conf)  # Operasi AND = min

        if alpha > 0.0:
            aturan_aktif.append(
                {
                    "kode": kode,
                    "aturan": f"IF FRP = {frp_lbl} AND Confidence = {conf_lbl} THEN Risiko = {out_lbl}",
                    "frp_label": frp_lbl,
                    "conf_label": conf_lbl,
                    "mu_frp": derajat_frp,
                    "mu_conf": derajat_conf,
                    "output_label": out_lbl,
                    "alpha": round(alpha, 6),
                }
            )
            # Operasi OR (agregasi untuk himpunan output yang sama) = max
            alpha_output[out_lbl] = max(alpha_output[out_lbl], alpha)

    return aturan_aktif, alpha_output


# =============================================================================
# 6. TAHAP 3: CLIPPING, AGREGASI, DAN DEFUZZIFIKASI (CENTROID)
# =============================================================================

def agregasi_mamdani(
    alpha_output: Dict[str, float], num_points: int = 201
) -> Tuple[np.ndarray, Dict[str, np.ndarray], np.ndarray]:
    """
    Melakukan pemotongan (clipping) pada setiap fungsi keanggotaan output
    menggunakan nilai alpha_output, lalu menggabungkannya dengan operator OR (max).
    """
    x_grid = np.linspace(0.0, 100.0, num_points)
    kurva_clipped: Dict[str, np.ndarray] = {}

    for label, (jenis, params) in RISIKO_PARAMS.items():
        mu_asli = _eval_mf(x_grid, jenis, params)
        # Metode Clipping Mamdani: potong setinggi alpha_output[label]
        kurva_clipped[label] = np.minimum(mu_asli, alpha_output[label])

    # Agregasi / Komposisi (OR = max dari seluruh kurva terpotong)
    mu_agregasi = np.maximum.reduce(list(kurva_clipped.values()))
    return x_grid, kurva_clipped, mu_agregasi


def defuzzifikasi_centroid(x_grid: np.ndarray, mu_agregasi: np.ndarray) -> float:
    """
    Menghitung nilai crisp akhir menggunakan metode Centroid (Center of Gravity):
        x' = sum(x * mu(x)) / sum(mu(x))
    """
    total_mu = float(np.sum(mu_agregasi))
    if total_mu == 0.0:
        return 0.0
    centroid = float(np.sum(x_grid * mu_agregasi) / total_mu)
    return round(centroid, 2)


def kategori_risiko(skor: float) -> Tuple[str, str, str]:
    """
    Mengelompokkan skor crisp [0, 100] menjadi kategori risiko, warna hex,
    dan rekomendasi tindakan pemantauan.
    """
    if skor >= 70.0:
        return (
            "Tinggi",
            "#DC2626",  # Merah
            "Prioritas tinggi: segera lakukan verifikasi lapangan dan siaga pemadaman.",
        )
    if skor >= 40.0:
        return (
            "Sedang",
            "#F59E0B",  # Oranye/Kuning Tua
            "Waspada: pantau intensif perkembangan hotspot dan siapkan tim verifikasi.",
        )
    return (
        "Rendah",
        "#16A34A",  # Hijau
        "Pemantauan rutin: indikasi awal atau intensitas panas masih rendah.",
    )


# =============================================================================
# 7. FUNGSI UTAMA EVALUASI SATU TITIK HOTSPOT
# =============================================================================

def evaluasi_risiko_hotspot(
    frp: float, confidence: Union[float, str], num_points: int = 201
) -> Dict:
    """
    Menjalankan seluruh alur Sistem Berbasis Pengetahuan Fuzzy Mamdani
    (Fuzzifikasi -> Inferensi -> Clipping & Agregasi -> Defuzzifikasi Centroid)
    untuk satu titik hotspot NASA FIRMS.
    """
    frp_val = max(0.0, float(frp))
    conf_val = konversi_confidence(confidence)

    # 1. Fuzzifikasi
    mu_frp = fuzzifikasi_frp(frp_val)
    mu_conf = fuzzifikasi_confidence(conf_val)

    # 2. Inferensi Mamdani
    aturan_aktif, alpha_output = inferensi_mamdani(mu_frp, mu_conf)

    # 3. Clipping & Agregasi
    x_grid, kurva_clipped, mu_agregasi = agregasi_mamdani(alpha_output, num_points=num_points)

    # 4. Defuzzifikasi Centroid
    skor = defuzzifikasi_centroid(x_grid, mu_agregasi)
    kategori, warna, rekomendasi = kategori_risiko(skor)

    return {
        "frp": frp_val,
        "confidence": conf_val,
        "mu_frp": mu_frp,
        "mu_conf": mu_conf,
        "aturan_aktif": aturan_aktif,
        "alpha_output": alpha_output,
        "x_grid": x_grid,
        "kurva_clipped": kurva_clipped,
        "mu_agregasi": mu_agregasi,
        "skor_risiko": skor,
        "kategori": kategori,
        "warna": warna,
        "rekomendasi": rekomendasi,
    }


def hitung_centroid_10_sampel(alpha_output: Dict[str, float]) -> Tuple[List[Tuple[int, float]], float]:
    """
    Helper edukasi untuk perhitungan manual bergaya slide dosen
    (10 titik sampel diskrit: x = 10, 20, 30, ..., 100).
    """
    sampel_x = np.arange(10, 101, 10, dtype=float)
    mu_vals = np.zeros_like(sampel_x)
    for label, (jenis, params) in RISIKO_PARAMS.items():
        mu_asli = _eval_mf(sampel_x, jenis, params)
        mu_vals = np.maximum(mu_vals, np.minimum(mu_asli, alpha_output[label]))

    pasangan = [(int(x), round(float(m), 4)) for x, m in zip(sampel_x, mu_vals)]
    total_mu = float(np.sum(mu_vals))
    hasil = round(float(np.sum(sampel_x * mu_vals) / total_mu), 2) if total_mu > 0 else 0.0
    return pasangan, hasil


if __name__ == "__main__":
    # Pengujian cepat pada 3 skenario representatif
    contoh = [
        ("Hotspot A (Api kecil, keyakinan rendah)", 8.0, 25.0),
        ("Hotspot B (Kasus batas samar / ambigu)", 25.0, 75.0),
        ("Hotspot C (Api besar, keyakinan tinggi)", 85.0, 92.0),
    ]
    print("=== PENGUJIAN MODUL FUZZY MAMDANI HOTSPOT INDONESIA ===")
    for nama, f_val, c_val in contoh:
        res = evaluasi_risiko_hotspot(f_val, c_val)
        _, skor_10 = hitung_centroid_10_sampel(res["alpha_output"])
        print(f"\n{nama} -> FRP={f_val} MW, Confidence={c_val}%")
        print(f"  Fuzzifikasi FRP        : {res['mu_frp']}")
        print(f"  Fuzzifikasi Confidence : {res['mu_conf']}")
        print(f"  Alpha Output (Clipping): {res['alpha_output']}")
        print(f"  Skor Centroid (201 pt) : {res['skor_risiko']} ({res['kategori']})")
        print(f"  Skor Manual  (10 pt)   : {skor_10}")
