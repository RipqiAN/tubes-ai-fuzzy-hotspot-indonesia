"""
Modul Penentuan Nama Lokasi Terdekat (Kabupaten/Kota & Provinsi) di Indonesia
=============================================================================
Menggunakan daftar 130+ kota/kabupaten utama & wilayah rawan karhutla di seluruh
Indonesia dengan perhitungan jarak Haversine ter-vektorisasi (NumPy) sehingga
sangat cepat (<10 ms untuk 1.000+ titik) dan bekerja 100% offline tanpa batas API.

Tersedia juga fungsi opsional `reverse_geocode_osm` (OpenStreetMap Nominatim)
untuk melihat detail kecamatan/desa pada 1 titik terpilih.
"""

from __future__ import annotations
from typing import Dict, List, Tuple
import numpy as np
import requests


# (Nama Kota/Kabupaten, Provinsi, Latitude, Longitude)
KOTA_INDONESIA: List[Tuple[str, str, float, float]] = [
    # --- SUMATERA ---
    ("Banda Aceh", "Aceh", 5.5483, 95.3238),
    ("Lhokseumawe", "Aceh", 5.1801, 97.1507),
    ("Meulaboh (Aceh Barat)", "Aceh", 4.1363, 96.1285),
    ("Subulussalam", "Aceh", 2.6416, 97.9977),
    ("Medan", "Sumatera Utara", 3.5952, 98.6722),
    ("Pematangsiantar", "Sumatera Utara", 2.9595, 99.0687),
    ("Padangsidimpuan", "Sumatera Utara", 1.3795, 99.2720),
    ("Rantauprapat (Labuhanbatu)", "Sumatera Utara", 2.0968, 99.8260),
    ("Gunungsitoli (Nias)", "Sumatera Utara", 1.2833, 97.6167),
    ("Pekanbaru", "Riau", 0.5071, 101.4478),
    ("Dumai", "Riau", 1.6671, 101.4432),
    ("Bengkalis", "Riau", 1.4797, 102.1194),
    ("Rengat (Indragiri Hulu)", "Riau", -0.3712, 102.5482),
    ("Tembilahan (Indragiri Hilir)", "Riau", -0.3186, 103.1636),
    ("Siak Sri Indrapura", "Riau", 0.7995, 102.0472),
    ("Pelalawan (Pangkalan Kerinci)", "Riau", 0.4026, 101.8562),
    ("Rokan Hilir (Bagansiapiapi)", "Riau", 2.1597, 100.8065),
    ("Batam", "Kepulauan Riau", 1.0456, 104.0305),
    ("Tanjungpinang", "Kepulauan Riau", 0.9188, 104.4554),
    ("Padang", "Sumatera Barat", -0.9471, 100.4172),
    ("Bukittinggi", "Sumatera Barat", -0.3056, 100.3692),
    ("Dharmasraya", "Sumatera Barat", -1.0480, 101.5535),
    ("Jambi", "Jambi", -1.6101, 103.6131),
    ("Muaro Jambi", "Jambi", -1.5522, 103.8214),
    ("Tanjung Jabung Timur", "Jambi", -1.1325, 103.8350),
    ("Muara Bungo", "Jambi", -1.4954, 102.1170),
    ("Sarolangun", "Jambi", -2.3046, 102.7160),
    ("Palembang", "Sumatera Selatan", -2.9761, 104.7754),
    ("Ogan Komering Ilir (Kayuagung)", "Sumatera Selatan", -3.3900, 104.8370),
    ("Musi Banyuasin (Sekayu)", "Sumatera Selatan", -2.8850, 103.8360),
    ("Banyuasin", "Sumatera Selatan", -2.8833, 104.3833),
    ("Muara Enim", "Sumatera Selatan", -3.6500, 103.7700),
    ("Lubuklinggau", "Sumatera Selatan", -3.2967, 102.8617),
    ("Pangkalpinang", "Bangka Belitung", -2.1316, 106.1169),
    ("Tanjungpandan (Belitung)", "Bangka Belitung", -2.7411, 107.6414),
    ("Bengkulu", "Bengkulu", -3.7928, 102.2608),
    ("Mukomuko", "Bengkulu", -2.5833, 101.1167),
    ("Bandar Lampung", "Lampung", -5.4292, 105.2610),
    ("Mesuji", "Lampung", -4.0439, 105.4013),
    ("Tulang Bawang", "Lampung", -4.4783, 105.2367),
    ("Kotabumi (Lampung Utara)", "Lampung", -4.8286, 104.8819),

    # --- JAWA & BALI ---
    ("Serang", "Banten", -6.1200, 106.1503),
    ("Jakarta", "DKI Jakarta", -6.2088, 106.8456),
    ("Bandung", "Jawa Barat", -6.9175, 107.6191),
    ("Cirebon", "Jawa Barat", -6.7320, 108.5523),
    ("Tasikmalaya", "Jawa Barat", -7.3274, 108.2207),
    ("Sukabumi", "Jawa Barat", -6.9277, 106.9300),
    ("Semarang", "Jawa Tengah", -6.9667, 110.4167),
    ("Purwokerto (Banyumas)", "Jawa Tengah", -7.4243, 109.2396),
    ("Surakarta (Solo)", "Jawa Tengah", -7.5755, 110.8243),
    ("Cilacap", "Jawa Tengah", -7.7279, 109.0059),
    ("Yogyakarta", "DI Yogyakarta", -7.7956, 110.3695),
    ("Surabaya", "Jawa Timur", -7.2575, 112.7521),
    ("Malang", "Jawa Timur", -7.9666, 112.6326),
    ("Banyuwangi", "Jawa Timur", -8.2192, 114.3691),
    ("Jember", "Jawa Timur", -8.1845, 113.6681),
    ("Madiun", "Jawa Timur", -7.6298, 111.5239),
    ("Sumenep (Madura)", "Jawa Timur", -7.0083, 113.8597),
    ("Denpasar", "Bali", -8.6705, 115.2126),
    ("Singaraja (Buleleng)", "Bali", -8.1120, 115.0882),

    # --- NUSA TENGGARA ---
    ("Mataram (Lombok)", "Nusa Tenggara Barat", -8.5833, 116.1167),
    ("Sumbawa Besar", "Nusa Tenggara Barat", -8.4932, 117.4202),
    ("Bima", "Nusa Tenggara Barat", -8.4601, 118.7267),
    ("Labuan Bajo (Manggarai Barat)", "Nusa Tenggara Timur", -8.4964, 119.8877),
    ("Ende (Flores)", "Nusa Tenggara Timur", -8.8432, 121.6623),
    ("Maumere (Sikka)", "Nusa Tenggara Timur", -8.6199, 122.2111),
    ("Larantuka (Flores Timur)", "Nusa Tenggara Timur", -8.3433, 122.9800),
    ("Waingapu (Sumba Timur)", "Nusa Tenggara Timur", -9.6556, 120.2644),
    ("Kupang", "Nusa Tenggara Timur", -10.1772, 123.6070),
    ("Kalabahi (Alor)", "Nusa Tenggara Timur", -8.2194, 124.5167),

    # --- KALIMANTAN ---
    ("Pontianak", "Kalimantan Barat", -0.0263, 109.3425),
    ("Singkawang", "Kalimantan Barat", 0.9092, 108.9844),
    ("Sambas", "Kalimantan Barat", 1.3625, 109.3047),
    ("Sanggau", "Kalimantan Barat", 0.1194, 110.5889),
    ("Sintang", "Kalimantan Barat", 0.0681, 111.4981),
    ("Putussibau (Kapuas Hulu)", "Kalimantan Barat", 0.8586, 112.9272),
    ("Ketapang", "Kalimantan Barat", -1.8342, 109.9719),
    ("Nanga Pinoh (Melawi)", "Kalimantan Barat", -0.3361, 111.7478),
    ("Palangka Raya", "Kalimantan Tengah", -2.2136, 113.9108),
    ("Sampit (Kotawaringin Timur)", "Kalimantan Tengah", -2.5361, 112.9497),
    ("Pangkalan Bun (Kotawaringin Barat)", "Kalimantan Tengah", -2.6832, 111.6260),
    ("Kuala Kapuas", "Kalimantan Tengah", -3.0091, 114.3876),
    ("Pulang Pisau", "Kalimantan Tengah", -2.7481, 114.2731),
    ("Muara Teweh (Barito Utara)", "Kalimantan Tengah", -0.9522, 114.8961),
    ("Puruk Cahu (Murung Raya)", "Kalimantan Tengah", -0.6350, 114.5700),
    ("Kasongan (Katingan)", "Kalimantan Tengah", -1.8944, 113.3897),
    ("Banjarmasin", "Kalimantan Selatan", -3.3186, 114.5944),
    ("Banjarbaru", "Kalimantan Selatan", -3.4424, 114.8325),
    ("Kotabaru", "Kalimantan Selatan", -3.2356, 116.2283),
    ("Batulicin (Tanah Bumbu)", "Kalimantan Selatan", -3.4572, 115.9922),
    ("Tanjung (Tabalong)", "Kalimantan Selatan", -2.1725, 115.3886),
    ("Samarinda", "Kalimantan Timur", -0.5022, 117.1536),
    ("Balikpapan", "Kalimantan Timur", -1.2379, 116.8529),
    ("Bontang", "Kalimantan Timur", 0.1333, 117.5000),
    ("Sangatta (Kutai Timur)", "Kalimantan Timur", 0.5042, 117.5342),
    ("Tenggarong (Kutai Kartanegara)", "Kalimantan Timur", -0.4154, 116.9895),
    ("Sendawar (Kutai Barat)", "Kalimantan Timur", -0.2333, 115.7000),
    ("Tanjung Redeb (Berau)", "Kalimantan Timur", 2.1500, 117.4833),
    ("Tanah Grogot (Paser)", "Kalimantan Timur", -1.9119, 116.1972),
    ("Tanjung Selor (Bulungan)", "Kalimantan Utara", 2.8375, 117.3653),
    ("Tarakan", "Kalimantan Utara", 3.3274, 117.5785),
    ("Malinau", "Kalimantan Utara", 3.5833, 116.6333),
    ("Nunukan", "Kalimantan Utara", 4.1353, 117.6528),

    # --- SULAWESI ---
    ("Manado", "Sulawesi Utara", 1.4748, 124.8421),
    ("Bitung", "Sulawesi Utara", 1.4404, 125.1217),
    ("Kotamobagu", "Sulawesi Utara", 0.7333, 124.3167),
    ("Gorontalo", "Gorontalo", 0.5435, 123.0568),
    ("Marisa (Pohuwato)", "Gorontalo", 0.4533, 121.9500),
    ("Palu", "Sulawesi Tengah", -0.8917, 119.8707),
    ("Poso", "Sulawesi Tengah", -1.3959, 120.7524),
    ("Bungku (Morowali)", "Sulawesi Tengah", -2.5480, 121.9647),
    ("Kolonodale (Morowali Utara)", "Sulawesi Tengah", -1.9875, 121.3372),
    ("Luwuk (Banggai)", "Sulawesi Tengah", -0.9516, 122.7875),
    ("Tolitoli", "Sulawesi Tengah", 1.0386, 120.8181),
    ("Parigi Moutong", "Sulawesi Tengah", -0.8167, 120.1833),
    ("Mamuju", "Sulawesi Barat", -2.6748, 118.8885),
    ("Polewali Mandar", "Sulawesi Barat", -3.4325, 119.3436),
    ("Makassar", "Sulawesi Selatan", -5.1477, 119.4327),
    ("Parepare", "Sulawesi Selatan", -4.0135, 119.6255),
    ("Palopo", "Sulawesi Selatan", -2.9925, 120.1969),
    ("Malili (Luwu Timur)", "Sulawesi Selatan", -2.6333, 121.0947),
    ("Masamba (Luwu Utara)", "Sulawesi Selatan", -2.5567, 120.3247),
    ("Bone (Watampone)", "Sulawesi Selatan", -4.5386, 120.3279),
    ("Kendari", "Sulawesi Tenggara", -3.9985, 122.5130),
    ("Kolaka", "Sulawesi Tenggara", -4.0539, 121.5961),
    ("Baubau (Buton)", "Sulawesi Tenggara", -5.4667, 122.6333),
    ("Raha (Muna)", "Sulawesi Tenggara", -4.8414, 122.7244),
    ("Unaaha (Konawe)", "Sulawesi Tenggara", -3.8492, 122.0422),

    # --- MALUKU ---
    ("Ternate", "Maluku Utara", 0.7893, 127.3878),
    ("Sofifi (Halmahera)", "Maluku Utara", 0.7333, 127.5589),
    ("Tobelo (Halmahera Utara)", "Maluku Utara", 1.7284, 128.0095),
    ("Weda (Halmahera Tengah)", "Maluku Utara", 0.3400, 127.8780),
    ("Labuha (Halmahera Selatan)", "Maluku Utara", -0.6300, 127.4750),
    ("Sanana (Kepulauan Sula)", "Maluku Utara", -2.0544, 125.9781),
    ("Ambon", "Maluku", -3.6954, 128.1814),
    ("Masohi (Maluku Tengah)", "Maluku", -3.3011, 128.9606),
    ("Namlea (Buru)", "Maluku", -3.2450, 127.0944),
    ("Tual (Kepulauan Kei)", "Maluku", -5.6300, 132.7500),
    ("Saumlaki (Tanimbar)", "Maluku", -7.9800, 131.3000),

    # --- PAPUA ---
    ("Sorong", "Papua Barat Daya", -0.8762, 131.2558),
    ("Manokwari", "Papua Barat", -0.8615, 134.0620),
    ("Fakfak", "Papua Barat", -2.9264, 132.2961),
    ("Bintuni (Teluk Bintuni)", "Papua Barat", -2.1167, 133.5167),
    ("Kaimana", "Papua Barat", -3.6609, 133.7745),
    ("Nabire", "Papua Tengah", -3.3667, 135.4833),
    ("Timika (Mimika)", "Papua Tengah", -4.5468, 136.8874),
    ("Jayapura", "Papua", -2.5916, 140.6690),
    ("Biak", "Papua", -1.1767, 136.0820),
    ("Wamena (Jayawijaya)", "Papua Pegunungan", -4.0958, 138.9442),
    ("Merauke", "Papua Selatan", -8.4932, 140.4018),
    ("Tanah Merah (Boven Digoel)", "Papua Selatan", -6.0989, 140.2997),
    ("Agats (Asmat)", "Papua Selatan", -5.5419, 138.1333),
    ("Kepi (Mappi)", "Papua Selatan", -6.5500, 139.3167),
]

_NAMA_KOTA = [k[0] for k in KOTA_INDONESIA]
_PROV_KOTA = [k[1] for k in KOTA_INDONESIA]
_LAT_RAD = np.radians([k[2] for k in KOTA_INDONESIA])
_LON_RAD = np.radians([k[3] for k in KOTA_INDONESIA])

# Koordinat zoom cepat per kawasan pulau (lat, lon, zoom_level)
ZOOM_KAWASAN: Dict[str, Tuple[float, float, int]] = {
    "Seluruh Indonesia": (-2.2, 118.0, 5),
    "Sumatera": (0.2, 101.8, 6),
    "Kalimantan": (-0.5, 114.2, 6),
    "Sulawesi": (-2.0, 121.0, 6),
    "Jawa & Bali": (-7.4, 110.8, 7),
    "Nusa Tenggara": (-8.8, 120.2, 7),
    "Maluku": (-2.5, 128.5, 6),
    "Papua": (-4.0, 136.5, 6),
}


def cari_lokasi_terdekat_batch(
    lats: np.ndarray, lons: np.ndarray
) -> Tuple[List[str], List[str], List[float], List[str]]:
    """
    Mencari kabupaten/kota & provinsi terdekat di Indonesia untuk seluruh titik
    secara instan menggunakan rumus Haversine berbasis NumPy.

    Returns:
        kota_list, prov_list, jarak_km_list, label_lengkap_list
    """
    lat_arr = np.radians(np.asarray(lats, dtype=float))[:, None]
    lon_arr = np.radians(np.asarray(lons, dtype=float))[:, None]

    dlat = _LAT_RAD[None, :] - lat_arr
    dlon = _LON_RAD[None, :] - lon_arr

    a = np.sin(dlat / 2.0) ** 2 + np.cos(lat_arr) * np.cos(_LAT_RAD[None, :]) * np.sin(dlon / 2.0) ** 2
    dist_km = 6371.0 * 2.0 * np.arcsin(np.sqrt(np.clip(a, 0.0, 1.0)))

    idx_min = np.argmin(dist_km, axis=1)
    min_dist = dist_km[np.arange(len(idx_min)), idx_min]

    kota_list: List[str] = []
    prov_list: List[str] = []
    jarak_list: List[float] = []
    label_list: List[str] = []

    for i, km in zip(idx_min, min_dist):
        kota = _NAMA_KOTA[int(i)]
        prov = _PROV_KOTA[int(i)]
        km_r = round(float(km), 1)
        kota_list.append(kota)
        prov_list.append(prov)
        jarak_list.append(km_r)
        if km_r < 10.0:
            label_list.append(f"Sekitar {kota}, {prov} (±{km_r:.0f} km)")
        else:
            label_list.append(f"±{km_r:.0f} km dari {kota}, {prov}")

    return kota_list, prov_list, jarak_list, label_list


def reverse_geocode_osm(lat: float, lon: float, timeout: int = 8) -> str:
    """
    Opsional: mengambil alamat administratif detail (desa/kecamatan/kabupaten)
    untuk 1 titik koordinat menggunakan OpenStreetMap Nominatim.
    """
    url = "https://nominatim.openstreetmap.org/reverse"
    params = {"lat": lat, "lon": lon, "format": "json", "zoom": 12, "accept-language": "id"}
    headers = {"User-Agent": "TubesAI-FuzzyHotspotIndonesia-TelkomUniversity/1.0"}
    resp = requests.get(url, params=params, headers=headers, timeout=timeout)
    resp.raise_for_status()
    data = resp.json()
    return data.get("display_name", "Alamat detail tidak tersedia untuk titik ini.")
