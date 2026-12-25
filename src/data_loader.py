"""
Modul Pemuat dan Pemroses Data Hotspot NASA FIRMS Wilayah Indonesia
===================================================================
Mendukung 3 jalur sumber data:
  1. Dataset CSV Bawaan (hasil unduhan resmi NASA FIRMS Indonesia, siap offline)
  2. Live Data NASA FIRMS Resmi (langsung dari feed publik NASA FIRMS Asia Tenggara,
     tanpa perlu API key, otomatis difilter ke wilayah Indonesia)
  3. Live Data NASA FIRMS API (opsional menggunakan MAP_KEY gratis dari NASA)
  4. Upload file CSV NASA FIRMS secara manual oleh pengguna
"""

from __future__ import annotations
from io import StringIO
from pathlib import Path
from typing import Optional, Tuple
import pandas as pd
import requests

from src.fuzzy_mamdani import evaluasi_risiko_hotspot, konversi_confidence
from src.lokasi_indonesia import cari_lokasi_terdekat_batch


DATA_DIR = Path(__file__).resolve().parent.parent / "data"

# Feed CSV publik resmi NASA FIRMS (Near Real-Time / NRT) untuk wilayah Asia Tenggara
NASA_FIRMS_PUBLIC_FEEDS = {
    "MODIS (7 Hari Terakhir — Confidence Numerik 0-100%)": (
        "https://firms.modaps.eosdis.nasa.gov/data/active_fire/modis-c6.1/csv/MODIS_C6_1_SouthEast_Asia_7d.csv"
    ),
    "MODIS (48 Jam Terakhir)": (
        "https://firms.modaps.eosdis.nasa.gov/data/active_fire/modis-c6.1/csv/MODIS_C6_1_SouthEast_Asia_48h.csv"
    ),
    "MODIS (24 Jam Terakhir)": (
        "https://firms.modaps.eosdis.nasa.gov/data/active_fire/modis-c6.1/csv/MODIS_C6_1_SouthEast_Asia_24h.csv"
    ),
    "VIIRS NOAA-20 (7 Hari Terakhir — Resolusi 375m)": (
        "https://firms.modaps.eosdis.nasa.gov/data/active_fire/noaa-20-viirs-c2/csv/J1_VIIRS_C2_SouthEast_Asia_7d.csv"
    ),
    "VIIRS NOAA-20 (24 Jam Terakhir)": (
        "https://firms.modaps.eosdis.nasa.gov/data/active_fire/noaa-20-viirs-c2/csv/J1_VIIRS_C2_SouthEast_Asia_24h.csv"
    ),
}

DEFAULT_DATASETS = {
    "MODIS Indonesia (7 Hari — 153 Hotspot)": DATA_DIR / "nasa_firms_indonesia_modis_7d.csv",
    "VIIRS NOAA-20 Indonesia (7 Hari — 917 Hotspot)": DATA_DIR / "nasa_firms_indonesia_viirs_7d.csv",
}


def klasifikasi_wilayah_indonesia(lat: float, lon: float) -> Optional[str]:
    """
    Menyaring koordinat agar berada di dalam wilayah Indonesia dan
    mengelompokkannya berdasarkan kawasan pulau utama.
    Mengembalikan None jika koordinat berada di luar Indonesia
    (misal Semenanjung Malaysia, Sarawak/Sabah, Singapura, Timor-Leste, PNG).
    """
    if not (-11.0 <= lat <= 6.0 and 95.0 <= lon <= 141.0):
        return None

    # Saring Semenanjung Malaysia & Singapura di timur Selat Malaka
    if lon < 105.0 and lat > 1.2 and lon > 100.0:
        lon_max = 103.3 - (lat - 1.2) * 1.15
        if lon > lon_max:
            return None

    # Saring Sarawak, Brunei, dan Sabah di utara Kalimantan
    if 108.5 <= lon <= 119.5 and lat > 1.0:
        if lon < 114.5 and lat > 1.6:
            return None
        if 114.5 <= lon <= 119.5 and lat > 4.25:
            return None
        if 111.0 <= lon < 115.0 and lat > 1.6 + (lon - 111.0) * 0.65:
            return None

    # Saring Filipina Selatan (Mindanao)
    if lon > 119.5 and lat > 4.8:
        return None

    # Saring Timor-Leste
    if -9.5 <= lat <= -8.15 and 125.0 <= lon <= 127.3:
        return None

    # Klasifikasi kawasan pulau utama di Indonesia
    if lon < 106.0 and lat > -6.0:
        return "Sumatera"
    if 105.0 <= lon <= 115.8 and lat <= -5.8:
        return "Jawa & Bali"
    if 115.8 < lon <= 127.5 and lat <= -7.5:
        return "Nusa Tenggara"
    if 108.0 <= lon <= 119.2 and -4.5 <= lat <= 4.3:
        return "Kalimantan"
    if 118.5 <= lon <= 125.5 and -6.0 <= lat <= 2.5:
        return "Sulawesi"
    if 125.5 < lon <= 134.5 and -8.5 <= lat <= 3.0:
        return "Maluku"
    if lon > 130.0:
        return "Papua"
    return "Indonesia Lainnya"


def proses_dataframe_hotspot(df_raw: pd.DataFrame, filter_indonesia: bool = True) -> pd.DataFrame:
    """
    Membersihkan DataFrame NASA FIRMS dan menghitung Skor Risiko Fuzzy Mamdani
    untuk setiap baris titik panas.
    """
    df = df_raw.copy()
    df.columns = [c.strip().lower() for c in df.columns]

    wajib = {"latitude", "longitude", "frp", "confidence"}
    kurang = wajib - set(df.columns)
    if kurang:
        raise ValueError(
            f"Kolom wajib NASA FIRMS tidak ditemukan di CSV: {', '.join(sorted(kurang))}"
        )

    df["latitude"] = pd.to_numeric(df["latitude"], errors="coerce")
    df["longitude"] = pd.to_numeric(df["longitude"], errors="coerce")
    df["frp"] = pd.to_numeric(df["frp"], errors="coerce")
    df = df.dropna(subset=["latitude", "longitude", "frp"]).copy()

    # Tentukan wilayah Indonesia
    if "wilayah" not in df.columns or filter_indonesia:
        df["wilayah"] = [
            klasifikasi_wilayah_indonesia(lat, lon)
            for lat, lon in zip(df["latitude"], df["longitude"])
        ]
        if filter_indonesia:
            df = df[df["wilayah"].notna()].copy()
        else:
            df["wilayah"] = df["wilayah"].fillna("Luar Batas Default")

    if df.empty:
        return df

    # Simpan confidence asli dan versi numerik (0-100)
    df["confidence_asli"] = df["confidence"].astype(str)
    df["confidence_num"] = df["confidence"].apply(konversi_confidence)

    # Normalisasi kolom waktu & satelit jika tersedia
    if "acq_date" not in df.columns:
        df["acq_date"] = "-"
    if "acq_time" in df.columns:
        df["acq_time_fmt"] = (
            df["acq_time"].astype(str).str.zfill(4).str.slice(0, 2)
            + ":"
            + df["acq_time"].astype(str).str.zfill(4).str.slice(2, 4)
            + " UTC"
        )
    else:
        df["acq_time_fmt"] = "-"

    if "satellite" not in df.columns:
        df["satellite"] = "NASA"
    else:
        sat_map = {"T": "MODIS Terra", "A": "MODIS Aqua", "N": "VIIRS S-NPP", "1": "VIIRS NOAA-20", "N20": "VIIRS NOAA-20", "N21": "VIIRS NOAA-21"}
        df["satellite_nama"] = df["satellite"].astype(str).map(lambda s: sat_map.get(s.strip(), s.strip()))

    if "satellite_nama" not in df.columns:
        df["satellite_nama"] = df["satellite"].astype(str)

    # Jalankan evaluasi Fuzzy Mamdani untuk seluruh hotspot
    skor_list = []
    kategori_list = []
    warna_list = []
    rekomendasi_list = []

    for frp_v, conf_v in zip(df["frp"], df["confidence_num"]):
        hasil = evaluasi_risiko_hotspot(frp_v, conf_v)
        skor_list.append(hasil["skor_risiko"])
        kategori_list.append(hasil["kategori"])
        warna_list.append(hasil["warna"])
        rekomendasi_list.append(hasil["rekomendasi"])

    df["skor_risiko"] = skor_list
    df["kategori_risiko"] = kategori_list
    df["warna_risiko"] = warna_list
    df["rekomendasi"] = rekomendasi_list

    # Tambahkan nama lokasi terdekat (Kabupaten/Kota & Provinsi Indonesia) secara instan
    kota_l, prov_l, jarak_l, label_l = cari_lokasi_terdekat_batch(
        df["latitude"].to_numpy(), df["longitude"].to_numpy()
    )
    df["kota_terdekat"] = kota_l
    df["provinsi"] = prov_l
    df["jarak_kota_km"] = jarak_l
    df["lokasi_terdekat"] = label_l

    # Urutkan dari skor risiko tertinggi (paling berbahaya di atas)
    df = df.sort_values(by=["skor_risiko", "frp"], ascending=[False, False]).reset_index(drop=True)
    df.insert(0, "peringkat", range(1, len(df) + 1))
    return df


def muat_dataset_default(pilihan: str) -> pd.DataFrame:
    """Memuat dataset CSV NASA FIRMS bawaan yang sudah tersimpan di folder data/."""
    path = DEFAULT_DATASETS[pilihan]
    df_raw = pd.read_csv(path)
    return proses_dataframe_hotspot(df_raw, filter_indonesia=False)


def muat_live_nasa_firms_publik(nama_feed: str, timeout: int = 20) -> Tuple[pd.DataFrame, str]:
    """Menarik data CSV langsung dari feed publik NASA FIRMS tanpa memerlukan API key."""
    url = NASA_FIRMS_PUBLIC_FEEDS[nama_feed]
    resp = requests.get(url, timeout=timeout)
    resp.raise_for_status()
    df_raw = pd.read_csv(StringIO(resp.text))
    df_processed = proses_dataframe_hotspot(df_raw, filter_indonesia=True)
    return df_processed, url


def muat_live_nasa_firms_api(
    map_key: str,
    source: str = "MODIS_NRT",
    day_range: int = 5,
    timeout: int = 20,
) -> Tuple[pd.DataFrame, str]:
    """
    Menarik data real-time dari NASA FIRMS Area API menggunakan MAP_KEY pengguna.
    Bounding box Indonesia: 95,-11,141,6 (lon_min,lat_min,lon_max,lat_max).
    """
    key_clean = map_key.strip()
    if not key_clean:
        raise ValueError("MAP_KEY tidak boleh kosong.")

    url = (
        f"https://firms.modaps.eosdis.nasa.gov/api/area/csv/"
        f"{key_clean}/{source}/95,-11,141,6/{int(day_range)}"
    )
    resp = requests.get(url, timeout=timeout)
    resp.raise_for_status()

    if "Invalid MAP_KEY" in resp.text or "error" in resp.text[:120].lower():
        raise ValueError(f"Respon NASA FIRMS API: {resp.text[:200]}")

    df_raw = pd.read_csv(StringIO(resp.text))
    df_processed = proses_dataframe_hotspot(df_raw, filter_indonesia=True)
    return df_processed, url
