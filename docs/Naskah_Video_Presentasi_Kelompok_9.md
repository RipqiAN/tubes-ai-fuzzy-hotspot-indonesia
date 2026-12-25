# Naskah Video Presentasi Tugas Besar Kecerdasan Buatan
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
"Sebagai kesimpulan, sistem penilaian risiko berbasis Fuzzy Mamdani ini berhasil mengatasi masalah data mentah NASA FIRMS sehingga titik paling berbahaya dapat langsung dikenali dan diprioritaskan. Seluruh kode Python, dataset, dan notebook Colab dapat diakses di repository GitHub kami di `https://github.com/RipqiAN/tubes-ai-fuzzy-hotspot-indonesia`.
Sekian presentasi dari Kelompok 9. Terima kasih atas perhatiannya, wassalamualaikum warahmatullahi wabarakatuh."
