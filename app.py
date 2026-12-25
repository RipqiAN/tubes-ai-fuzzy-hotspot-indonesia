"""
Aplikasi Web Pemantauan & Penilaian Tingkat Risiko Hotspot Kebakaran Hutan
dan Lahan di Indonesia Menggunakan Fuzzy Mamdani Berbasis Data NASA FIRMS.

Jalankan lokal:
    streamlit run app.py

Kelompok 9 - Kecerdasan Buatan (TK-48-07, Universitas Telkom)
- 101032400154 Mahardika Kusuma Adjie
- 101032400165 Taufik Dista Nurhadi
- 101032400178 Ripqi Aqil Nurjamil
"""

from __future__ import annotations
import pandas as pd
import plotly.express as px
import folium
from folium.plugins import HeatMap
import streamlit as st
from streamlit_folium import st_folium

from src.fuzzy_mamdani import (
    RULE_BASE,
    evaluasi_risiko_hotspot,
    hitung_centroid_10_sampel,
)
from src.data_loader import (
    DEFAULT_DATASETS,
    NASA_FIRMS_PUBLIC_FEEDS,
    muat_dataset_default,
    muat_live_nasa_firms_publik,
    muat_live_nasa_firms_api,
    proses_dataframe_hotspot,
)
from src.lokasi_indonesia import ZOOM_KAWASAN, reverse_geocode_osm
from src.visualisasi import (
    plot_semua_fungsi_keanggotaan,
    plot_defuzzifikasi_mamdani,
)


# =============================================================================
# KONFIGURASI HALAMAN
# =============================================================================
st.set_page_config(
    page_title="Pemantauan Risiko Hotspot Indonesia — Fuzzy Mamdani",
    page_icon="🔥",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
        :root { color-scheme: dark; }
        html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
        .stApp { background: radial-gradient(ellipse at 8% 0%, #17243b 0%, #0b1220 42%, #080e19 100%); color: #e5edf8; }
        [data-testid="stHeader"] { background: rgba(8,14,25,.72); }
        [data-testid="stSidebar"] { background: linear-gradient(180deg,#101a2b,#0b1220); border-right: 1px solid rgba(148,163,184,.14); }
        .block-container { max-width: 1500px; padding-top: 1.4rem; padding-bottom: 2rem; }
        .main-header { background: linear-gradient(105deg,rgba(127,29,29,.96),rgba(220,38,38,.92) 52%,rgba(249,115,22,.9)); padding: 1.15rem 1.55rem; border-radius: 16px; color: white; margin-bottom: 1.05rem; box-shadow: 0 12px 30px rgba(220,38,38,.14); border: 1px solid rgba(255,255,255,.18); }
        .main-header h1 {
            font-size: 1.35rem;
            margin: 0 0 0.3rem 0;
            color: #FFFFFF;
        }
        .main-header p {
            margin: 0;
            color: #E2E8F0;
            font-size: 0.93rem;
        }
        .kpi-card { background: rgba(19,31,49,.76); backdrop-filter: blur(12px); border: 1px solid rgba(148,163,184,.18); border-radius: 15px; padding: 1rem 1.1rem; box-shadow: 0 8px 22px rgba(0,0,0,.14); transition: transform .22s ease, box-shadow .22s ease, border-color .22s ease; min-height: 138px; height: 100%; display: flex; flex-direction: column; justify-content: space-between; }
        .kpi-card:hover { transform: translateY(-4px); border-color: rgba(148,163,184,.38); box-shadow: 0 12px 28px rgba(0,0,0,.25), 0 0 20px var(--risk-glow,rgba(56,189,248,.12)); }
        .kpi-title {
            font-size: 0.8rem;
            color: #9aabc1;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.03em;
        }
        .kpi-value {
            font-size: 2.15rem;
            font-weight: 800;
            margin-top: 0.18rem;
        }
        .kpi-sub {
            font-size: 0.78rem;
            color: #9aabc1;
            margin-top: 0.1rem;
        }
        [data-testid="stTabs"] [role="tablist"] { gap: .45rem; border-bottom: 1px solid rgba(148,163,184,.14); }
        [data-testid="stTabs"] button[role="tab"] { border: 1px solid transparent; border-radius: 999px; padding: .5rem .9rem; color: #a9b8cc; transition: all .2s ease; }
        [data-testid="stTabs"] button[role="tab"]:hover { background: rgba(148,163,184,.1); color: #fff; }
        [data-testid="stTabs"] button[role="tab"][aria-selected="true"] { color: #fff; background: linear-gradient(110deg,rgba(220,38,38,.22),rgba(249,115,22,.16)); border-color: rgba(248,113,113,.35); }
        [data-testid="stMarkdownContainer"] p, [data-testid="stCaptionContainer"] { color: #adbbcf; }
        h1,h2,h3,h4 { color: #edf4ff !important; letter-spacing: -.025em; }
        [data-testid="stDataFrame"], [data-testid="stTable"] { border: 1px solid rgba(148,163,184,.16); border-radius: 12px; overflow: hidden; }
        * { scrollbar-width: thin; scrollbar-color: #394960 transparent; }
        ::-webkit-scrollbar { width: 7px; height: 7px; } ::-webkit-scrollbar-thumb { background: #394960; border-radius: 8px; }
        .source-badge { display:inline-flex; align-items:center; gap:.55rem; color:#d9e5f5; background:rgba(19,31,49,.72); border:1px solid rgba(148,163,184,.18); border-radius:999px; padding:.42rem .78rem; font-size:.78rem; margin:0 0 .8rem; }
        .source-dot { width:8px; height:8px; border-radius:50%; background:#38bdf8; box-shadow:0 0 10px currentColor; animation: sourcePulse 2s ease-in-out infinite; }
        @keyframes sourcePulse { 50% { opacity:.48; transform:scale(.78); } }
        @keyframes riskPulse { 0%,100% { transform:scale(.82); opacity:.38; } 50% { transform:scale(1.45); opacity:.12; } }
    </style>
    """,
    unsafe_allow_html=True,
)


# =============================================================================
# CACHE LOADER (v2: mencakup kolom lokasi_terdekat & provinsi)
# =============================================================================
@st.cache_data(show_spinner=False)
def cached_default(pilihan: str, _schema_v: int = 2) -> pd.DataFrame:
    return muat_dataset_default(pilihan)


@st.cache_data(ttl=600, show_spinner=False)
def cached_live_publik(nama_feed: str, _schema_v: int = 2):
    return muat_live_nasa_firms_publik(nama_feed)


def get_saved_map_key() -> str:
    """Membaca NASA_FIRMS_MAP_KEY dari Streamlit Secrets jika telah dikonfigurasi."""
    try:
        return str(st.secrets.get("NASA_FIRMS_MAP_KEY", "")).strip()
    except Exception:
        return ""


# =============================================================================
# HEADER UTAMA
# =============================================================================
st.markdown(
    """
    <div class="main-header">
        <h1>🔥 Sistem Penilaian Tingkat Risiko Hotspot Kebakaran Hutan &amp; Lahan Indonesia</h1>
        <p>Menggunakan Metode <b>Fuzzy Mamdani (Centroid)</b> berbasis Data Satelit <b>NASA FIRMS</b> &nbsp;|&nbsp;
        Kelompok 9 (TK-48-07) — Universitas Telkom</p>
    </div>
    """,
    unsafe_allow_html=True,
)


# =============================================================================
# SIDEBAR: PILIHAN SUMBER DATA & FILTER
# =============================================================================
with st.sidebar:
    st.header("⚙️ Sumber Data NASA FIRMS")
    mode_data = st.radio(
        "Pilih cara memuat data hotspot:",
        [
            "Dataset Bawaan (Offline / Siap Demo)",
            "Live NASA FIRMS Resmi (Tanpa API Key)",
            "Live NASA FIRMS API (Pakai MAP_KEY)",
            "Upload File CSV NASA FIRMS",
        ],
        index=0,
    )

    df_hotspot = pd.DataFrame()
    info_sumber = ""

    if mode_data == "Dataset Bawaan (Offline / Siap Demo)":
        pilihan_ds = st.selectbox("Pilih Dataset:", list(DEFAULT_DATASETS.keys()))
        df_hotspot = cached_default(pilihan_ds, _schema_v=2)
        info_sumber = f"Dataset Lokal Resmi NASA FIRMS — {pilihan_ds}"

    elif mode_data == "Live NASA FIRMS Resmi (Tanpa API Key)":
        pilihan_feed = st.selectbox("Pilih Satelit & Rentang Waktu:", list(NASA_FIRMS_PUBLIC_FEEDS.keys()))
        if st.button("🔄 Ambil Data Terbaru dari NASA", use_container_width=True, type="primary"):
            st.cache_data.clear()
        try:
            with st.spinner("Mengunduh data langsung dari server NASA FIRMS..."):
                df_hotspot, url_used = cached_live_publik(pilihan_feed, _schema_v=2)
            info_sumber = f"Live NASA FIRMS (Near Real-Time) — {pilihan_feed}"
            st.success(f"Berhasil memuat {len(df_hotspot)} titik panas Indonesia!")
        except Exception as err:
            st.error(f"Gagal mengakses server NASA FIRMS: {err}")
            st.info("Otomatis beralih ke dataset bawaan agar aplikasi tetap berjalan.")
            fallback = list(DEFAULT_DATASETS.keys())[0]
            df_hotspot = cached_default(fallback, _schema_v=2)
            info_sumber = f"Fallback Offline — {fallback}"

    elif mode_data == "Live NASA FIRMS API (Pakai MAP_KEY)":
        saved_key = get_saved_map_key()
        if saved_key:
            st.success("🔑 MAP_KEY tersimpan aman di Streamlit Secrets.")
        else:
            st.caption(
                "Dapatkan MAP_KEY gratis di [firms.modaps.eosdis.nasa.gov/api/map_key](https://firms.modaps.eosdis.nasa.gov/api/map_key/)."
            )
        map_key = st.text_input("Masukkan NASA FIRMS MAP_KEY:", value=saved_key, type="password")
        source_api = st.selectbox("Sumber Satelit:", ["MODIS_NRT", "VIIRS_NOAA20_NRT", "VIIRS_SNPP_NRT"])
        hari_api = st.slider("Rentang Hari Terakhir:", min_value=1, max_value=10, value=5)
        if st.button("📡 Tarik Data via API", use_container_width=True, type="primary"):
            try:
                with st.spinner("Menghubungi NASA FIRMS Area API..."):
                    df_api, _ = muat_live_nasa_firms_api(map_key, source=source_api, day_range=hari_api)
                st.session_state["df_api"] = df_api
                st.session_state["info_api"] = f"Live NASA FIRMS API ({source_api}, {hari_api} hari)"
                st.success(f"Berhasil menarik {len(df_api)} hotspot Indonesia!")
            except Exception as err:
                st.error(f"Gagal menarik API: {err}")

        if "df_api" in st.session_state:
            df_hotspot = st.session_state["df_api"]
            info_sumber = st.session_state["info_api"]
        else:
            st.info("Klik tombol 'Tarik Data via API' di atas. Menampilkan dataset bawaan sementara.")
            fallback = list(DEFAULT_DATASETS.keys())[0]
            df_hotspot = cached_default(fallback, _schema_v=2)
            info_sumber = f"Preview Offline — {fallback}"

    else:
        file_csv = st.file_uploader("Upload file .csv dari NASA FIRMS", type=["csv"])
        filter_id = st.checkbox("Saring khusus koordinat Indonesia", value=True)
        if file_csv is not None:
            try:
                df_raw_up = pd.read_csv(file_csv)
                df_hotspot = proses_dataframe_hotspot(df_raw_up, filter_indonesia=filter_id)
                info_sumber = f"Upload CSV: {file_csv.name}"
                st.success(f"Berhasil memproses {len(df_hotspot)} titik hotspot!")
            except Exception as err:
                st.error(f"Format CSV tidak sesuai: {err}")
        else:
            st.info("Unggah file CSV NASA FIRMS (harus memuat kolom latitude, longitude, frp, confidence).")
            fallback = list(DEFAULT_DATASETS.keys())[0]
            df_hotspot = cached_default(fallback, _schema_v=2)
            info_sumber = f"Preview Offline — {fallback}"

    # Safety guard: pastikan kolom lokasi_terdekat & provinsi selalu ada (anti-stale cache)
    if not df_hotspot.empty and ("lokasi_terdekat" not in df_hotspot.columns or "provinsi" not in df_hotspot.columns):
        from src.lokasi_indonesia import cari_lokasi_terdekat_batch
        k_l, p_l, j_l, lbl_l = cari_lokasi_terdekat_batch(
            df_hotspot["latitude"].to_numpy(), df_hotspot["longitude"].to_numpy()
        )
        df_hotspot = df_hotspot.copy()
        df_hotspot["kota_terdekat"] = k_l
        df_hotspot["provinsi"] = p_l
        df_hotspot["jarak_kota_km"] = j_l
        df_hotspot["lokasi_terdekat"] = lbl_l

    st.divider()
    st.header("🔍 Filter Pemantauan")

    if not df_hotspot.empty:
        pilihan_risiko = st.multiselect(
            "Kategori Risiko Fuzzy:",
            options=["Tinggi", "Sedang", "Rendah"],
            default=["Tinggi", "Sedang", "Rendah"],
        )
        semua_wilayah = sorted(df_hotspot["wilayah"].unique().tolist())
        pilihan_wilayah = st.multiselect(
            "Kawasan Wilayah:",
            options=semua_wilayah,
            default=semua_wilayah,
        )
        max_frp_slider = max(10.0, float(df_hotspot["frp"].max()))
        min_frp = st.slider(
            "Batas Minimum FRP (MW):",
            min_value=0.0,
            max_value=min(100.0, max_frp_slider),
            value=0.0,
            step=1.0,
        )

        df_filtered = df_hotspot[
            (df_hotspot["kategori_risiko"].isin(pilihan_risiko))
            & (df_hotspot["wilayah"].isin(pilihan_wilayah))
            & (df_hotspot["frp"] >= min_frp)
        ].copy()
    else:
        df_filtered = df_hotspot.copy()

    st.divider()
    st.caption(
        "**Kelompok 9 — Kecerdasan Buatan**\n"
        "- `101032400154` Mahardika Kusuma Adjie\n"
        "- `101032400165` Taufik Dista Nurhadi\n"
        "- `101032400178` Ripqi Aqil Nurjamil"
    )


# =============================================================================
# KARTU KPI RINGKASAN
# =============================================================================
source_online = info_sumber.startswith("Live NASA FIRMS")
source_label = "AKTIF · " + info_sumber
source_color = "#34d399" if source_online else "#94a3b8"
st.markdown(f'<div class="source-badge"><span class="source-dot" style="color:{source_color};background:{source_color}"></span><span><b>Sumber data</b> &nbsp;{source_label}</span></div>', unsafe_allow_html=True)

total_pt = len(df_filtered)
n_tinggi = int((df_filtered["kategori_risiko"] == "Tinggi").sum()) if total_pt else 0
n_sedang = int((df_filtered["kategori_risiko"] == "Sedang").sum()) if total_pt else 0
n_rendah = int((df_filtered["kategori_risiko"] == "Rendah").sum()) if total_pt else 0
skor_max = float(df_filtered["skor_risiko"].max()) if total_pt else 0.0

c1, c2, c3, c4 = st.columns(4)
with c1:
    st.markdown(
        f"""<div class="kpi-card" style="--risk-glow:rgba(56,189,248,.2)">
            <div class="kpi-title">Total Hotspot Terpantau</div>
            <div class="kpi-value" style="color:#eaf2ff;">{total_pt:,}</div>
            <div class="kpi-sub">Skor tertinggi: {skor_max:.2f} / 100</div>
        </div>""",
        unsafe_allow_html=True,
    )
with c2:
    pct_t = (n_tinggi / total_pt * 100) if total_pt else 0
    st.markdown(
        f"""<div class="kpi-card" style="border-left: 3px solid #ef4444;--risk-glow:rgba(239,68,68,.25)">
            <div class="kpi-title">🔴 Risiko Tinggi (≥ 70)</div>
            <div class="kpi-value" style="color:#DC2626;">{n_tinggi:,}</div>
            <div class="kpi-sub">{pct_t:.1f}% — Prioritas Darurat</div>
        </div>""",
        unsafe_allow_html=True,
    )
with c3:
    pct_s = (n_sedang / total_pt * 100) if total_pt else 0
    st.markdown(
        f"""<div class="kpi-card" style="border-left: 3px solid #f59e0b;--risk-glow:rgba(245,158,11,.22)">
            <div class="kpi-title">🟠 Risiko Sedang (40–69,9)</div>
            <div class="kpi-value" style="color:#D97706;">{n_sedang:,}</div>
            <div class="kpi-sub">{pct_s:.1f}% — Waspada &amp; Verifikasi</div>
        </div>""",
        unsafe_allow_html=True,
    )
with c4:
    pct_r = (n_rendah / total_pt * 100) if total_pt else 0
    st.markdown(
        f"""<div class="kpi-card" style="border-left: 3px solid #22c55e;--risk-glow:rgba(34,197,94,.2)">
            <div class="kpi-title">🟢 Risiko Rendah (&lt; 40)</div>
            <div class="kpi-value" style="color:#16A34A;">{n_rendah:,}</div>
            <div class="kpi-sub">{pct_r:.1f}% — Pemantauan Rutin</div>
        </div>""",
        unsafe_allow_html=True,
    )

st.write("")

# =============================================================================
# 4 TAB UTAMA APLIKASI
# =============================================================================
tab_peta, tab_ranking, tab_simulator, tab_teori = st.tabs(
    [
        "🗺️ Peta Pemantauan Risiko",
        "📊 Ranking Berbahaya & Analisis",
        "🧠 Bedah Proses & Simulator Fuzzy",
        "📘 Aturan Fuzzy & Kamus Istilah",
    ]
)


# -----------------------------------------------------------------------------
# TAB 1: PETA PEMANTAUAN RISIKO INDONESIA (DARK MODE + HEATMAP + LOKASI + ZOOM)
# -----------------------------------------------------------------------------
with tab_peta:
    st.subheader("Peta Sebaran Tingkat Risiko Hotspot di Indonesia")
    st.caption(
        "Arahkan kursor atau klik titik mana saja untuk melihat **nama kabupaten/kota terdekat**, FRP, Confidence, **Skor Risiko Fuzzy Mamdani**, dan rekomendasi penanganan."
    )

    if df_filtered.empty:
        st.warning("Tidak ada titik panas yang cocok dengan filter saat ini.")
    else:
        col_m1, col_m2, col_m3 = st.columns([2.2, 2.0, 2.2])
        with col_m1:
            gaya_peta = st.selectbox(
                "Tampilan Dasar Peta:",
                [
                    "Peta Gelap (Dark Mode — Esri)",
                    "OpenStreetMap (Terang)",
                    "Satelit (Esri World Imagery)",
                    "Peta Medan (Esri World Street)",
                ],
                index=0,
            )
        with col_m2:
            fokus_pulau = st.selectbox(
                "Zoom Cepat Kawasan:",
                list(ZOOM_KAWASAN.keys()),
                index=0,
            )
        with col_m3:
            st.markdown("<div style='font-size:0.86rem; font-weight:500; margin-bottom:0.35rem;'>Layer Peta Aktif:</div>", unsafe_allow_html=True)
            c_l1, c_l2 = st.columns(2)
            with c_l1:
                tampil_heatmap = st.checkbox("🔥 Heatmap", value=True)
            with c_l2:
                tampil_marker = st.checkbox("📍 Titik Risiko", value=True)

        batas_marker = st.slider(
            "Maksimum titik ditampilkan di peta (diambil dari skor risiko tertinggi):",
            min_value=50,
            max_value=min(1000, max(50, len(df_filtered))),
            value=min(350, len(df_filtered)),
            step=50,
        )

        df_map = df_filtered.head(batas_marker)
        center_lat, center_lon, zoom_init = ZOOM_KAWASAN[fokus_pulau]

        if gaya_peta == "Peta Gelap (Dark Mode — Esri)":
            peta = folium.Map(
                location=[center_lat, center_lon],
                zoom_start=zoom_init,
                tiles="https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Base/MapServer/tile/{z}/{y}/{x}",
                attr="Tiles &copy; Esri — Dark Gray Canvas",
                control_scale=True,
            )
            # Tambahkan layer label nama kota/wilayah tipis di atas peta gelap
            folium.TileLayer(
                tiles="https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Reference/MapServer/tile/{z}/{y}/{x}",
                attr="Labels &copy; Esri",
                name="Label Wilayah",
                overlay=True,
                control=False,
            ).add_to(peta)
        elif gaya_peta == "OpenStreetMap (Terang)":
            peta = folium.Map(
                location=[center_lat, center_lon],
                zoom_start=zoom_init,
                tiles="OpenStreetMap",
                control_scale=True,
            )
        elif gaya_peta == "Satelit (Esri World Imagery)":
            peta = folium.Map(
                location=[center_lat, center_lon],
                zoom_start=zoom_init,
                tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
                attr="Tiles &copy; Esri World Imagery",
                control_scale=True,
            )
        else:
            peta = folium.Map(
                location=[center_lat, center_lon],
                zoom_start=zoom_init,
                tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}",
                attr="Tiles &copy; Esri World Street",
                control_scale=True,
            )

        # Layer Heatmap Kepadatan & Intensitas Risiko Api
        if tampil_heatmap and not df_map.empty:
            heat_data = [
                [
                    float(r["latitude"]),
                    float(r["longitude"]),
                    max(0.2, float(r["skor_risiko"]) / 100.0),
                ]
                for _, r in df_map.iterrows()
            ]
            HeatMap(
                heat_data,
                name="Heatmap Intensitas Risiko",
                radius=18,
                blur=15,
                min_opacity=0.35,
                gradient={
                    0.25: "#22C55E",
                    0.50: "#FACC15",
                    0.75: "#F97316",
                    1.00: "#DC2626",
                },
            ).add_to(peta)

        # Layer Marker Titik Berwarna Risiko Fuzzy
        if tampil_marker:
            df_plot = df_map.sort_values(by="skor_risiko", ascending=True)
            for _, row in df_plot.iterrows():
                warna = row["warna_risiko"]
                radius = 4.8 + (row["skor_risiko"] / 100.0) * 6.5
                popup_html = f"""
                <div style="font-family: sans-serif; font-size: 12.5px; width: 270px;">
                    <div style="font-weight:700; font-size:13.5px; color:{warna}; margin-bottom:4px;">
                        #{int(row['peringkat'])} — Risiko {row['kategori_risiko']} ({row['skor_risiko']:.2f}/100)
                    </div>
                    <div style="font-weight:600; color:#0F172A; margin-bottom:5px;">
                        📍 {row['lokasi_terdekat']}
                    </div>
                    <table style="width:100%; border-collapse:collapse;">
                        <tr><td><b>Kawasan</b></td><td>: {row['wilayah']}</td></tr>
                        <tr><td><b>Koordinat</b></td><td>: {row['latitude']:.4f}, {row['longitude']:.4f}</td></tr>
                        <tr><td><b>FRP</b></td><td>: {row['frp']:.2f} MW</td></tr>
                        <tr><td><b>Confidence</b></td><td>: {row['confidence_asli']} ({row['confidence_num']:.0f}%)</td></tr>
                        <tr><td><b>Waktu</b></td><td>: {row['acq_date']} {row['acq_time_fmt']}</td></tr>
                        <tr><td><b>Satelit</b></td><td>: {row['satellite_nama']}</td></tr>
                    </table>
                    <div style="margin-top:6px; padding:6px; background:#F8FAFC; border-left:3px solid {warna}; font-size:11.5px; color:#1E293B;">
                        {row['rekomendasi']}
                    </div>
                </div>
                """
                folium.CircleMarker(
                    location=[row["latitude"], row["longitude"]],
                    radius=radius,
                    color="#FFFFFF",
                    weight=0.9,
                    fill=True,
                    fill_color=warna,
                    fill_opacity=0.88,
                    popup=folium.Popup(popup_html, max_width=295),
                    tooltip=(
                        f"#{int(row['peringkat'])} {row['lokasi_terdekat']} | "
                        f"Skor: {row['skor_risiko']:.1f} ({row['kategori_risiko']}) | FRP: {row['frp']:.1f} MW"
                    ),
                ).add_to(peta)
                if row["kategori_risiko"] == "Tinggi":
                    pulse_icon = folium.DivIcon(
                        html=(f'<div style="width:24px;height:24px;border:2px solid {warna};'
                              'border-radius:50%;background:rgba(239,68,68,.14);'
                              'animation:riskPulse 2.8s ease-out infinite;box-shadow:0 0 12px rgba(239,68,68,.45)"></div>'),
                        icon_size=(24, 24), icon_anchor=(12, 12),
                    )
                    folium.Marker(
                        location=[row["latitude"], row["longitude"]],
                        icon=pulse_icon, interactive=False,
                    ).add_to(peta)

        # Panel Legenda Mengambang di Sudut Kanan Atas Peta + animasi radar pulse di dalam iframe Folium
        legenda_html = """
        <style>
            @keyframes riskPulse {
                0%, 100% { transform: scale(0.82); opacity: 0.45; }
                50% { transform: scale(1.55); opacity: 0.10; }
            }
        </style>
        <div style="position: fixed; top: 14px; right: 14px; z-index: 9999;
                    background: rgba(15, 23, 42, 0.88); color: #F8FAFC;
                    padding: 10px 13px; border-radius: 9px; font-family: sans-serif;
                    font-size: 11.5px; border: 1px solid rgba(255,255,255,0.18);
                    box-shadow: 0 4px 12px rgba(0,0,0,0.35); line-height: 1.55;">
            <div style="font-weight: 700; margin-bottom: 4px; font-size: 12px;">🔥 Legenda Risiko Fuzzy Mamdani</div>
            <div><span style="display:inline-block;width:10px;height:10px;border-radius:50%;background:#DC2626;margin-right:6px;"></span><b>Tinggi (≥ 70)</b> — Prioritas Darurat</div>
            <div><span style="display:inline-block;width:10px;height:10px;border-radius:50%;background:#F59E0B;margin-right:6px;"></span><b>Sedang (40–69,9)</b> — Waspada &amp; Verifikasi</div>
            <div><span style="display:inline-block;width:10px;height:10px;border-radius:50%;background:#16A34A;margin-right:6px;"></span><b>Rendah (&lt; 40)</b> — Pemantauan Rutin</div>
            <div style="margin-top:5px; padding-top:4px; border-top:1px solid rgba(255,255,255,0.15); font-size:10.5px; color:#CBD5E1;">
                Heatmap: <span style="background:linear-gradient(90deg,#22C55E,#FACC15,#F97316,#DC2626);padding:0 26px;border-radius:3px;">&nbsp;</span> Padat / Tinggi
            </div>
        </div>
        """
        peta.get_root().html.add_child(folium.Element(legenda_html))

        st_folium(
            peta,
            width=None,
            height=545,
            returned_objects=[],
            key=f"peta_indo_{gaya_peta}_{fokus_pulau}_{tampil_heatmap}_{tampil_marker}_{len(df_map)}",
        )


# -----------------------------------------------------------------------------
# TAB 2: RANKING TITIK PALING BERBAHAYA & GRAFIK ANALISIS
# -----------------------------------------------------------------------------
with tab_ranking:
    st.subheader("Daftar Prioritas Hotspot Paling Berbahaya (Urut Skor Risiko Fuzzy)")
    if df_filtered.empty:
        st.warning("Tidak ada data untuk ditampilkan.")
    else:
        kolom_tampil = [
            "peringkat",
            "lokasi_terdekat",
            "provinsi",
            "acq_date",
            "acq_time_fmt",
            "latitude",
            "longitude",
            "frp",
            "confidence_num",
            "skor_risiko",
            "kategori_risiko",
            "satellite_nama",
        ]
        df_tabel = df_filtered[kolom_tampil].rename(
            columns={
                "peringkat": "Rank",
                "lokasi_terdekat": "Lokasi Terdekat",
                "provinsi": "Provinsi",
                "acq_date": "Tanggal",
                "acq_time_fmt": "Waktu",
                "latitude": "Latitude",
                "longitude": "Longitude",
                "frp": "FRP (MW)",
                "confidence_num": "Confidence (%)",
                "skor_risiko": "Skor Fuzzy",
                "kategori_risiko": "Kategori",
                "satellite_nama": "Satelit",
            }
        )

        st.dataframe(
            df_tabel,
            use_container_width=True,
            height=350,
            hide_index=True,
        )

        csv_out = df_tabel.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="⬇️ Unduh Hasil Penilaian Risiko + Nama Lokasi (CSV)",
            data=csv_out,
            file_name="hasil_penilaian_risiko_fuzzy_indonesia.csv",
            mime="text/csv",
        )

        st.divider()
        col_g1, col_g2 = st.columns(2)
        with col_g1:
            df_wil = (
                df_filtered.groupby(["wilayah", "kategori_risiko"])
                .size()
                .reset_index(name="jumlah")
            )
            fig_bar = px.bar(
                df_wil,
                x="wilayah",
                y="jumlah",
                color="kategori_risiko",
                title="Sebaran Risiko per Kawasan",
                labels={"wilayah": "Kawasan", "jumlah": "Jumlah Hotspot", "kategori_risiko": "Kategori"},
                color_discrete_map={"Rendah": "#16A34A", "Sedang": "#F59E0B", "Tinggi": "#DC2626"},
                barmode="stack",
            )
            fig_bar.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(13,22,36,.5)", font=dict(family="Inter, sans-serif", color="#cbd5e1"), height=360, margin=dict(t=45, b=20, l=20, r=20), legend_title_text="Risiko")
            st.plotly_chart(fig_bar, use_container_width=True)

        with col_g2:
            fig_sc = px.scatter(
                df_filtered,
                x="frp",
                y="confidence_num",
                color="kategori_risiko",
                size="skor_risiko",
                hover_data=["lokasi_terdekat", "acq_date", "skor_risiko"],
                title="FRP vs Confidence per Kategori Risiko",
                labels={
                    "frp": "FRP — Fire Radiative Power (MW)",
                    "confidence_num": "Confidence (%)",
                    "kategori_risiko": "Kategori",
                },
                color_discrete_map={"Rendah": "#16A34A", "Sedang": "#F59E0B", "Tinggi": "#DC2626"},
            )
            fig_sc.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(13,22,36,.5)", font=dict(family="Inter, sans-serif", color="#cbd5e1"), height=360, margin=dict(t=45, b=20, l=20, r=20), legend_title_text="Risiko")
            st.plotly_chart(fig_sc, use_container_width=True)


# -----------------------------------------------------------------------------
# TAB 3: BEDAH PROSES & SIMULATOR FUZZY MAMDANI (TRANSPARAN!)
# -----------------------------------------------------------------------------
with tab_simulator:
    st.subheader("Bedah Perhitungan Fuzzy Mamdani Langkah demi Langkah")
    st.write(
        "Uji langsung proses **Fuzzifikasi → Inferensi (Min-Max) → Clipping & Agregasi → Defuzzifikasi Centroid** "
        "dengan memilih titik dari dataset atau menggeser nilai input secara manual."
    )

    mode_sim = st.radio(
        "Sumber input simulasi:",
        ["Input Manual (Geser Slider)", "Pilih dari Titik Hotspot Dataset"],
        horizontal=True,
    )

    titik_terpilih_meta = None
    if mode_sim == "Pilih dari Titik Hotspot Dataset" and not df_filtered.empty:
        opsi_titik = {
            f"#{int(r['peringkat'])} — {r['lokasi_terdekat']} | FRP={r['frp']:.1f} MW, Conf={r['confidence_num']:.0f}% (Skor {r['skor_risiko']:.2f})": r
            for _, r in df_filtered.head(50).iterrows()
        }
        pilihan_t = st.selectbox("Pilih salah satu hotspot (Top 50):", list(opsi_titik.keys()))
        titik_terpilih_meta = opsi_titik[pilihan_t]
        frp_sim = float(titik_terpilih_meta["frp"])
        conf_sim = float(titik_terpilih_meta["confidence_num"])

        col_geo1, col_geo2 = st.columns([3, 1.5])
        with col_geo1:
            st.info(
                f"📍 **Lokasi Terdekat:** {titik_terpilih_meta['lokasi_terdekat']} "
                f"(Koordinat: `{titik_terpilih_meta['latitude']:.4f}, {titik_terpilih_meta['longitude']:.4f}`)"
            )
        with col_geo2:
            if st.button("🔍 Cek Kecamatan/Desa (OSM)", use_container_width=True):
                try:
                    with st.spinner("Mencari alamat detail OpenStreetMap..."):
                        alamat_osm = reverse_geocode_osm(
                            float(titik_terpilih_meta["latitude"]),
                            float(titik_terpilih_meta["longitude"]),
                        )
                    st.success(f"Alamat Detail: {alamat_osm}")
                except Exception as err:
                    st.warning(f"Layanan Nominatim sedang sibuk ({err}). Gunakan lokasi terdekat di atas.")
    else:
        col_s1, col_s2 = st.columns(2)
        with col_s1:
            frp_sim = st.slider(
                "FRP — Fire Radiative Power (MW):",
                min_value=0.0,
                max_value=120.0,
                value=25.0,
                step=0.5,
                help="Default 25.0 MW sesuai contoh perhitungan manual di laporan.",
            )
        with col_s2:
            conf_sim = st.slider(
                "Confidence — Tingkat Kepercayaan Satelit (%):",
                min_value=0.0,
                max_value=100.0,
                value=77.0,
                step=1.0,
                help="Default 77% sesuai contoh perhitungan manual di laporan.",
            )

    hasil = evaluasi_risiko_hotspot(frp_sim, conf_sim)
    sampel10, skor10 = hitung_centroid_10_sampel(hasil["alpha_output"])

    # Ringkasan hasil simulasi
    st.markdown(
        f"""
        <div style="background:rgba(19,31,49,.82); border:1px solid rgba(148,163,184,.22); border-left:4px solid {hasil['warna']};
                    padding:1rem 1.2rem; border-radius:10px; margin:0.6rem 0 1rem 0;">
            <div style="font-size:1.15rem; font-weight:800; color:{hasil['warna']};">
                Hasil Penilaian: Skor Risiko = {hasil['skor_risiko']:.2f} / 100 — Kategori {hasil['kategori'].upper()}
            </div>
            <div style="font-size:0.9rem; color:#cbd5e1; margin-top:0.25rem;">
                Input: <b>FRP = {hasil['frp']:.1f} MW</b> &nbsp;|&nbsp; <b>Confidence = {hasil['confidence']:.1f}%</b>
                &nbsp;|&nbsp; Estimasi Manual 10 Sampel (gaya slide kuliah): <b>{skor10:.2f}</b><br/>
                <i>Rekomendasi: {hasil['rekomendasi']}</i>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Tahap 1: Fuzzifikasi
    st.markdown("### 1️⃣ Tahap Fuzzifikasi (Derajat Keanggotaan Input)")
    col_f1, col_f2 = st.columns(2)
    with col_f1:
        df_mu_f = pd.DataFrame(
            [{"Himpunan FRP": k, "Derajat Keanggotaan (μ)": v} for k, v in hasil["mu_frp"].items()]
        )
        st.dataframe(df_mu_f, use_container_width=True, hide_index=True)
    with col_f2:
        df_mu_c = pd.DataFrame(
            [{"Himpunan Confidence": k, "Derajat Keanggotaan (μ)": v} for k, v in hasil["mu_conf"].items()]
        )
        st.dataframe(df_mu_c, use_container_width=True, hide_index=True)

    fig_mf = plot_semua_fungsi_keanggotaan(
        frp_val=hasil["frp"], conf_val=hasil["confidence"], skor_val=hasil["skor_risiko"]
    )
    st.pyplot(fig_mf, use_container_width=True)

    # Tahap 2: Inferensi
    st.markdown("### 2️⃣ Tahap Inferensi Mamdani (Aturan Aktif & Agregasi OR)")
    if hasil["aturan_aktif"]:
        df_aktif = pd.DataFrame(hasil["aturan_aktif"])[
            ["kode", "aturan", "mu_frp", "mu_conf", "alpha"]
        ].rename(
            columns={
                "kode": "Kode",
                "aturan": "Aturan Fuzzy (IF ... AND ... THEN ...)",
                "mu_frp": "μ(FRP)",
                "mu_conf": "μ(Conf)",
                "alpha": "α = min(μ_FRP, μ_Conf)",
            }
        )
        st.dataframe(df_aktif, use_container_width=True, hide_index=True)

    st.write(
        "**Nilai Pemotongan (*Clipping*) Hasil Agregasi (`OR = max`) per Kategori Output:** "
        f"Rendah = `{hasil['alpha_output']['Rendah']:.4f}` | "
        f"Sedang = `{hasil['alpha_output']['Sedang']:.4f}` | "
        f"Tinggi = `{hasil['alpha_output']['Tinggi']:.4f}`"
    )

    # Tahap 3: Defuzzifikasi Centroid
    st.markdown("### 3️⃣ Tahap Defuzzifikasi (Metode Centroid / Center of Gravity)")
    fig_defuz = plot_defuzzifikasi_mamdani(hasil)
    st.pyplot(fig_defuz, use_container_width=True)

    with st.expander("Lihat Detail Perbandingan Hitung Manual 10 Sampel (x = 10, 20, ..., 100)"):
        df_s10 = pd.DataFrame(sampel10, columns=["Titik Sampel (x)", "μ_agregasi(x)"])
        df_s10["x * μ(x)"] = (df_s10["Titik Sampel (x)"] * df_s10["μ_agregasi(x)"]).round(4)
        st.dataframe(df_s10, use_container_width=True, hide_index=True)
        st.latex(r"x' = \frac{\sum (x \cdot \mu(x))}{\sum \mu(x)}")
        st.write(
            f"- **Centroid 10 titik sampel (hitung manual):** `{skor10:.2f}`\n"
            f"- **Centroid 201 titik sampel (program Python):** `{hasil['skor_risiko']:.2f}`\n"
            f"*(Semakin banyak titik sampel diskrit yang diambil, posisi titik pusat massa semakin akurat.)*"
        )


# -----------------------------------------------------------------------------
# TAB 4: BASIS ATURAN & KAMUS ISTILAH
# -----------------------------------------------------------------------------
with tab_teori:
    st.subheader("Matriks Basis Aturan (Rule Base) — 9 Aturan Fuzzy Mamdani")
    df_matriks = pd.DataFrame(
        {
            "FRP \\ Confidence": ["FRP Rendah", "FRP Sedang", "FRP Tinggi"],
            "Confidence Rendah": ["Rendah (R1)", "Rendah (R4)", "Sedang (R7)"],
            "Confidence Sedang": ["Rendah (R2)", "Sedang (R5)", "Tinggi (R8)"],
            "Confidence Tinggi": ["Sedang (R3)", "Tinggi (R6)", "Tinggi (R9)"],
        }
    )
    st.table(df_matriks)

    df_rules_full = pd.DataFrame(
        [
            {
                "Kode": kode,
                "Aturan Lengkap": f"IF FRP = {f} AND Confidence = {c} THEN Tingkat Risiko = {o}",
            }
            for kode, f, c, o in RULE_BASE
        ]
    )
    st.dataframe(df_rules_full, use_container_width=True, hide_index=True)

    st.subheader("Kamus Singkat Istilah Sistem")
    st.markdown(
        """
        - **NASA FIRMS (*Fire Information for Resource Management System*):** Layanan satelit resmi NASA yang menyediakan data titik panas kebakaran secara *Near Real-Time* (keterlambatan wajar ±1–3 jam sejak satelit melintas di atas Indonesia).
        - **FRP (*Fire Radiative Power*):** Daya radiasi panas api dalam satuan **Megawatt (MW)**; menunjukkan seberapa kuat/besar intensitas kebakaran.
        - **Confidence (Tingkat Kepercayaan):** Tingkat keyakinan satelit (`0–100%`) bahwa anomali suhu yang terdeteksi benar-benar api kebakaran.
        - **Fuzzifikasi:** Mengubah nilai input numerik (*crisp*) menjadi derajat keanggotaan `[0, 1]` pada himpunan linguistik (*Rendah, Sedang, Tinggi*).
        - **Inferensi Mamdani (Min-Max & Clipping):** Mengevaluasi aturan `IF–THEN` menggunakan operator `AND = min`, memotong grafik output (*clipping*), lalu menggabungkannya dengan operator `OR = max`.
        - **Defuzzifikasi Centroid (*Center of Gravity*):** Menghitung titik pusat keseimbangan area hasil agregasi untuk menghasilkan **Skor Risiko akhir (`0–100`)**.
        """
    )
