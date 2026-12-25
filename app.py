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
        .main-header {
            background: linear-gradient(135deg, #1E293B 0%, #7F1D1D 100%);
            padding: 1.4rem 1.8rem;
            border-radius: 12px;
            color: white;
            margin-bottom: 1.2rem;
        }
        .main-header h1 {
            font-size: 1.65rem;
            margin: 0 0 0.35rem 0;
            color: #FFFFFF;
        }
        .main-header p {
            margin: 0;
            color: #E2E8F0;
            font-size: 0.94rem;
        }
        .kpi-card {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 10px;
            padding: 0.95rem 1.1rem;
            box-shadow: 0 1px 3px rgba(0,0,0,0.05);
        }
        .kpi-title {
            font-size: 0.82rem;
            color: #64748B;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.03em;
        }
        .kpi-value {
            font-size: 1.85rem;
            font-weight: 800;
            margin-top: 0.2rem;
        }
        .kpi-sub {
            font-size: 0.78rem;
            color: #64748B;
            margin-top: 0.1rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


# =============================================================================
# CACHE LOADER
# =============================================================================
@st.cache_data(show_spinner=False)
def cached_default(pilihan: str) -> pd.DataFrame:
    return muat_dataset_default(pilihan)


@st.cache_data(ttl=600, show_spinner=False)
def cached_live_publik(nama_feed: str):
    return muat_live_nasa_firms_publik(nama_feed)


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
        df_hotspot = cached_default(pilihan_ds)
        info_sumber = f"Dataset Lokal Resmi NASA FIRMS — {pilihan_ds}"

    elif mode_data == "Live NASA FIRMS Resmi (Tanpa API Key)":
        pilihan_feed = st.selectbox("Pilih Satelit & Rentang Waktu:", list(NASA_FIRMS_PUBLIC_FEEDS.keys()))
        if st.button("🔄 Ambil Data Terbaru dari NASA", use_container_width=True, type="primary"):
            st.cache_data.clear()
        try:
            with st.spinner("Mengunduh data langsung dari server NASA FIRMS..."):
                df_hotspot, url_used = cached_live_publik(pilihan_feed)
            info_sumber = f"Live NASA FIRMS — {pilihan_feed}"
            st.success(f"Berhasil memuat {len(df_hotspot)} titik panas Indonesia!")
        except Exception as err:
            st.error(f"Gagal mengakses server NASA FIRMS: {err}")
            st.info("Otomatis beralih ke dataset bawaan agar aplikasi tetap berjalan.")
            fallback = list(DEFAULT_DATASETS.keys())[0]
            df_hotspot = cached_default(fallback)
            info_sumber = f"Fallback Offline — {fallback}"

    elif mode_data == "Live NASA FIRMS API (Pakai MAP_KEY)":
        st.caption(
            "Dapatkan MAP_KEY gratis di [firms.modaps.eosdis.nasa.gov/api/map_key](https://firms.modaps.eosdis.nasa.gov/api/map_key/)."
        )
        map_key = st.text_input("Masukkan NASA FIRMS MAP_KEY:", type="password")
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
            st.info("Masukkan MAP_KEY lalu klik tombol di atas. Menampilkan dataset bawaan sementara.")
            fallback = list(DEFAULT_DATASETS.keys())[0]
            df_hotspot = cached_default(fallback)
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
            df_hotspot = cached_default(fallback)
            info_sumber = f"Preview Offline — {fallback}"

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
st.caption(f"📡 **Sumber aktif:** {info_sumber}")

total_pt = len(df_filtered)
n_tinggi = int((df_filtered["kategori_risiko"] == "Tinggi").sum()) if total_pt else 0
n_sedang = int((df_filtered["kategori_risiko"] == "Sedang").sum()) if total_pt else 0
n_rendah = int((df_filtered["kategori_risiko"] == "Rendah").sum()) if total_pt else 0
skor_max = float(df_filtered["skor_risiko"].max()) if total_pt else 0.0

c1, c2, c3, c4 = st.columns(4)
with c1:
    st.markdown(
        f"""<div class="kpi-card">
            <div class="kpi-title">Total Hotspot Terpantau</div>
            <div class="kpi-value" style="color:#0F172A;">{total_pt:,}</div>
            <div class="kpi-sub">Skor tertinggi: {skor_max:.2f} / 100</div>
        </div>""",
        unsafe_allow_html=True,
    )
with c2:
    pct_t = (n_tinggi / total_pt * 100) if total_pt else 0
    st.markdown(
        f"""<div class="kpi-card" style="border-left: 5px solid #DC2626;">
            <div class="kpi-title">🔴 Risiko Tinggi (≥ 70)</div>
            <div class="kpi-value" style="color:#DC2626;">{n_tinggi:,}</div>
            <div class="kpi-sub">{pct_t:.1f}% — Prioritas Darurat</div>
        </div>""",
        unsafe_allow_html=True,
    )
with c3:
    pct_s = (n_sedang / total_pt * 100) if total_pt else 0
    st.markdown(
        f"""<div class="kpi-card" style="border-left: 5px solid #F59E0B;">
            <div class="kpi-title">🟠 Risiko Sedang (40–69,9)</div>
            <div class="kpi-value" style="color:#D97706;">{n_sedang:,}</div>
            <div class="kpi-sub">{pct_s:.1f}% — Waspada &amp; Verifikasi</div>
        </div>""",
        unsafe_allow_html=True,
    )
with c4:
    pct_r = (n_rendah / total_pt * 100) if total_pt else 0
    st.markdown(
        f"""<div class="kpi-card" style="border-left: 5px solid #16A34A;">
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
# TAB 1: PETA PEMANTAUAN RISIKO INDONESIA
# -----------------------------------------------------------------------------
with tab_peta:
    st.subheader("Peta Sebaran Tingkat Risiko Hotspot di Indonesia")
    st.caption(
        "Klik titik mana saja pada peta untuk melihat detail FRP, Confidence, **Skor Risiko Fuzzy Mamdani**, dan rekomendasi penanganan."
    )

    if df_filtered.empty:
        st.warning("Tidak ada titik panas yang cocok dengan filter saat ini.")
    else:
        col_map_opt1, col_map_opt2 = st.columns([2, 3])
        with col_map_opt1:
            gaya_peta = st.selectbox(
                "Tampilan Dasar Peta:",
                ["OpenStreetMap", "Satelit (Esri World Imagery)", "Peta Medan (Esri World Street)"],
                index=0,
            )
        with col_map_opt2:
            batas_marker = st.slider(
                "Maksimum titik ditampilkan di peta (diambil dari skor risiko tertinggi):",
                min_value=50,
                max_value=min(1000, max(50, len(df_filtered))),
                value=min(300, len(df_filtered)),
                step=50,
            )

        df_map = df_filtered.head(batas_marker)

        if gaya_peta == "OpenStreetMap":
            peta = folium.Map(
                location=[-2.2, 118.0],
                zoom_start=5,
                tiles="OpenStreetMap",
                control_scale=True,
            )
        elif gaya_peta == "Satelit (Esri World Imagery)":
            peta = folium.Map(
                location=[-2.2, 118.0],
                zoom_start=5,
                tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
                attr="Tiles &copy; Esri",
                control_scale=True,
            )
        else:
            peta = folium.Map(
                location=[-2.2, 118.0],
                zoom_start=5,
                tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}",
                attr="Tiles &copy; Esri",
                control_scale=True,
            )

        # Render titik dari risiko rendah dulu agar titik merah (tinggi) selalu berada di paling atas
        df_plot = df_map.sort_values(by="skor_risiko", ascending=True)
        for _, row in df_plot.iterrows():
            warna = row["warna_risiko"]
            radius = 5 + (row["skor_risiko"] / 100.0) * 6.5
            popup_html = f"""
            <div style="font-family: sans-serif; font-size: 12.5px; width: 250px;">
                <div style="font-weight:700; font-size:13.5px; color:{warna}; margin-bottom:4px;">
                    #{int(row['peringkat'])} — Risiko {row['kategori_risiko']} ({row['skor_risiko']:.2f}/100)
                </div>
                <table style="width:100%; border-collapse:collapse;">
                    <tr><td><b>Wilayah</b></td><td>: {row['wilayah']}</td></tr>
                    <tr><td><b>Koordinat</b></td><td>: {row['latitude']:.4f}, {row['longitude']:.4f}</td></tr>
                    <tr><td><b>FRP</b></td><td>: {row['frp']:.2f} MW</td></tr>
                    <tr><td><b>Confidence</b></td><td>: {row['confidence_asli']} ({row['confidence_num']:.0f}%)</td></tr>
                    <tr><td><b>Waktu</b></td><td>: {row['acq_date']} {row['acq_time_fmt']}</td></tr>
                    <tr><td><b>Satelit</b></td><td>: {row['satellite_nama']}</td></tr>
                </table>
                <div style="margin-top:6px; padding:5px; background:#F8FAFC; border-left:3px solid {warna}; font-size:11.5px;">
                    {row['rekomendasi']}
                </div>
            </div>
            """
            folium.CircleMarker(
                location=[row["latitude"], row["longitude"]],
                radius=radius,
                color="#FFFFFF",
                weight=0.8,
                fill=True,
                fill_color=warna,
                fill_opacity=0.85,
                popup=folium.Popup(popup_html, max_width=280),
                tooltip=f"#{int(row['peringkat'])} {row['wilayah']} | Skor: {row['skor_risiko']:.1f} ({row['kategori_risiko']}) | FRP: {row['frp']:.1f} MW",
            ).add_to(peta)

        st_folium(
            peta,
            width=None,
            height=530,
            returned_objects=[],
            key=f"peta_indo_{gaya_peta}_{len(df_map)}",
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
            "wilayah",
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
                "peringkat": "Peringkat",
                "wilayah": "Wilayah",
                "acq_date": "Tanggal",
                "acq_time_fmt": "Waktu",
                "latitude": "Latitude",
                "longitude": "Longitude",
                "frp": "FRP (MW)",
                "confidence_num": "Confidence (%)",
                "skor_risiko": "Skor Fuzzy",
                "kategori_risiko": "Kategori Risiko",
                "satellite_nama": "Satelit",
            }
        )

        st.dataframe(
            df_tabel,
            use_container_width=True,
            height=340,
            hide_index=True,
        )

        csv_out = df_tabel.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="⬇️ Unduh Hasil Penilaian Risiko (CSV)",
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
            fig_bar.update_layout(height=360, margin=dict(t=45, b=20, l=20, r=20))
            st.plotly_chart(fig_bar, use_container_width=True)

        with col_g2:
            fig_sc = px.scatter(
                df_filtered,
                x="frp",
                y="confidence_num",
                color="kategori_risiko",
                size="skor_risiko",
                hover_data=["wilayah", "acq_date", "skor_risiko"],
                title="FRP vs Confidence per Kategori Risiko",
                labels={
                    "frp": "FRP — Fire Radiative Power (MW)",
                    "confidence_num": "Confidence (%)",
                    "kategori_risiko": "Kategori",
                },
                color_discrete_map={"Rendah": "#16A34A", "Sedang": "#F59E0B", "Tinggi": "#DC2626"},
            )
            fig_sc.update_layout(height=360, margin=dict(t=45, b=20, l=20, r=20))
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

    if mode_sim == "Pilih dari Titik Hotspot Dataset" and not df_filtered.empty:
        opsi_titik = {
            f"Peringkat #{int(r['peringkat'])} — {r['wilayah']} | FRP={r['frp']:.1f} MW, Conf={r['confidence_num']:.0f}% (Skor {r['skor_risiko']:.2f})": (
                float(r["frp"]),
                float(r["confidence_num"]),
            )
            for _, r in df_filtered.head(50).iterrows()
        }
        pilihan_t = st.selectbox("Pilih salah satu hotspot (Top 50):", list(opsi_titik.keys()))
        frp_sim, conf_sim = opsi_titik[pilihan_t]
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
        <div style="background:#F8FAFC; border:1px solid #CBD5E1; border-left:6px solid {hasil['warna']};
                    padding:1rem 1.2rem; border-radius:10px; margin:0.6rem 0 1rem 0;">
            <div style="font-size:1.15rem; font-weight:800; color:{hasil['warna']};">
                Hasil Penilaian: Skor Risiko = {hasil['skor_risiko']:.2f} / 100 — Kategori {hasil['kategori'].upper()}
            </div>
            <div style="font-size:0.9rem; color:#334155; margin-top:0.25rem;">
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
        - **NASA FIRMS (*Fire Information for Resource Management System*):** Layanan satelit resmi NASA yang menyediakan data titik panas kebakaran secara *Near Real-Time*.
        - **FRP (*Fire Radiative Power*):** Daya radiasi panas api dalam satuan **Megawatt (MW)**; menunjukkan seberapa kuat/besar intensitas kebakaran.
        - **Confidence (Tingkat Kepercayaan):** Tingkat keyakinan satelit (`0–100%`) bahwa anomali suhu yang terdeteksi benar-benar api kebakaran.
        - **Fuzzifikasi:** Mengubah nilai input numerik (*crisp*) menjadi derajat keanggotaan `[0, 1]` pada himpunan linguistik (*Rendah, Sedang, Tinggi*).
        - **Inferensi Mamdani (Min-Max & Clipping):** Mengevaluasi aturan `IF–THEN` menggunakan operator `AND = min`, memotong grafik output (*clipping*), lalu menggabungkannya dengan operator `OR = max`.
        - **Defuzzifikasi Centroid (*Center of Gravity*):** Menghitung titik pusat keseimbangan area hasil agregasi untuk menghasilkan **Skor Risiko akhir (`0–100`)**.
        """
    )
