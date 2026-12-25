# 🔥 Sistem Penilaian Tingkat Risiko Hotspot Kebakaran Hutan dan Lahan di Indonesia Menggunakan Fuzzy Mamdani

Aplikasi web pemantauan dan penilaian tingkat risiko titik panas (*hotspot*) kebakaran hutan dan lahan di wilayah Indonesia menggunakan metode **Sistem Berbasis Pengetahuan Fuzzy (Model Mamdani — Defuzzifikasi Centroid)** berbasis data satelit resmi **NASA FIRMS**.

Dibuat untuk **Tugas Besar Mata Kuliah Kecerdasan Buatan** — Prodi S1 Teknik Komputer, Fakultas Teknik Elektro, Universitas Telkom.

## 👥 Anggota Kelompok 9 (TK-48-07)

| NIM | Nama Anggota |
| :---: | :--- |
| `101032400154` | Mahardika Kusuma Adjie |
| `101032400165` | Taufik Dista Nurhadi |
| `101032400178` | Ripqi Aqil Nurjamil |

---

## 🔗 Tautan Aplikasi Live
- **Aplikasi Web Utama — Python (Streamlit + Fuzzy Mamdani):** https://tubes-ai-fuzzy-hotspot-indonesia-uijndgjmlvsbtxzrgaohcr.streamlit.app/
- **Interactive Web App Pendukung — React.js (GENI):** https://geni-indonesia.vercel.app/ (GitHub: https://github.com/dikzxz/geni-indonesia)

---

## 🎯 Deskripsi Masalah
Data titik panas (*hotspot*) dari **NASA FIRMS** hanya menampilkan koordinat lokasi dan atribut mentah seperti **FRP (*Fire Radiative Power*)** dan **Confidence (Tingkat Kepercayaan)**, sehingga seluruh titik tampak setara dan sulit ditentukan mana yang paling berbahaya untuk diprioritaskan. Karena batas tingkat risiko bersifat samar (*fuzzy*) dan tidak dapat dipotong secara kaku, dibangun sistem penilaian risiko berbasis **Fuzzy Mamdani** yang divisualisasikan pada aplikasi web pemantauan interaktif.

---

## 🧠 Ringkasan Metode Fuzzy Mamdani
Implementasi ditulis secara transparan dengan **Python + NumPy dari nol** di [`src/fuzzy_mamdani.py`](src/fuzzy_mamdani.py):

1. **Variabel Input & Output:**
   - **Input 1 — FRP (MW):** `Rendah` Trapesium `(0, 0, 10, 30)`, `Sedang` Segitiga `(10, 35, 60)`, `Tinggi` Trapesium `(40, 70, ∞, ∞)`
   - **Input 2 — Confidence (%):** `Rendah` Trapesium `(0, 0, 30, 50)`, `Sedang` Trapesium `(30, 50, 65, 80)`, `Tinggi` Trapesium `(65, 85, 100, 100)`
   - **Output — Tingkat Risiko (`0–100`):** `Rendah` Trapesium `(0, 0, 25, 45)`, `Sedang` Segitiga `(25, 50, 75)`, `Tinggi` Trapesium `(55, 75, 100, 100)`
2. **Basis Aturan (*Rule Base*):** 9 aturan (`3 × 3`) menggunakan inferensi **Mamdani Min-Max** (`AND = min`, *Clipping*, agregasi `OR = max`).
3. **Defuzzifikasi:** Metode **Centroid (*Center of Gravity*)** $x' = \frac{\sum (x \cdot \mu(x))}{\sum \mu(x)}$.
4. **Kategori Akhir:**
   - 🟢 **Risiko Rendah:** `< 40`
   - 🟠 **Risiko Sedang:** `40 – 69,99`
   - 🔴 **Risiko Tinggi:** `≥ 70`

---

## ✨ Fitur Utama Aplikasi Web (`app.py`)
- **4 Jalur Sumber Data NASA FIRMS:**
  1. Dataset Bawaan Offline (153 titik MODIS 7 hari & 917 titik VIIRS NOAA-20 7 hari wilayah Indonesia — anti-gagal saat presentasi)
  2. **Live NASA FIRMS Resmi (Tanpa API Key)** — tarik langsung data satelit terbaru Asia Tenggara & filter otomatis wilayah Indonesia
  3. **Live NASA FIRMS API (`MAP_KEY`)** — opsional dengan kunci API NASA FIRMS
  4. **Upload File CSV NASA FIRMS** sendiri
- **Peta Pemantauan Interaktif Indonesia (Folium)** dengan kode warna risiko & popup detail rekomendasi tindakan
- **Ranking Prioritas Titik Paling Berbahaya** + ekspor hasil penilaian ke CSV + grafik analisis Plotly
- **Bedah Proses & Simulator Fuzzy Mamdani Interaktif** (grafik Fuzzifikasi, aturan aktif, area Clipping & Agregasi, dan titik Centroid)

---

## 📂 Struktur Folder
```text
tubes-ai-fuzzy-hotspot/
├── app.py                                      # Aplikasi web pemantauan Streamlit
├── requirements.txt                            # Daftar pustaka Python
├── src/
│   ├── fuzzy_mamdani.py                        # Mesin inti Fuzzy Mamdani (Python murni + NumPy)
│   ├── data_loader.py                          # Pemuat data NASA FIRMS (CSV, Live Feed, API)
│   └── visualisasi.py                          # Generator grafik fungsi keanggotaan & Centroid
├── data/
│   ├── nasa_firms_indonesia_modis_7d.csv       # Dataset resmi NASA FIRMS MODIS Indonesia (153 titik)
│   └── nasa_firms_indonesia_viirs_7d.csv       # Dataset resmi NASA FIRMS VIIRS Indonesia (917 titik)
├── notebooks/
│   └── Simulasi_Fuzzy_Mamdani_NASA_FIRMS.ipynb # Notebook eksperimen (siap buka di Google Colab)
└── docs/
    └── images/                                 # Grafik fungsi keanggotaan, Centroid, dan hasil uji
```

---

## 🚀 Cara Menjalankan Aplikasi

### Opsi A — Menjalankan di Laptop (Lokal)
1. Pastikan **Python 3.10+** sudah terpasang.
2. Clone repository ini dan pasang pustaka yang dibutuhkan:
   ```bash
   git clone https://github.com/RipqiAN/tubes-ai-fuzzy-hotspot-indonesia.git
   cd tubes-ai-fuzzy-hotspot-indonesia
   pip install -r requirements.txt
   ```
3. Jalankan aplikasi web Streamlit:
   ```bash
   streamlit run app.py
   ```
4. Browser akan otomatis terbuka di `http://localhost:8501`.

### Opsi B — Jalankan Cepat di Google Colab (Tanpa Install)
Buka file [`notebooks/Simulasi_Fuzzy_Mamdani_NASA_FIRMS.ipynb`](notebooks/Simulasi_Fuzzy_Mamdani_NASA_FIRMS.ipynb) melalui Google Colab untuk melihat kode Fuzzy Mamdani, verifikasi perhitungan manual, grafik, dan pengujian langsung pada data NASA FIRMS.
