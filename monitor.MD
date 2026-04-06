Act as an Expert Python Developer specializing in Streamlit, Pandas, Pydeck, and Plotly. 

Tugas Anda adalah membuat kode lengkap untuk sebuah Dashboard Geospasial bernama "GeoLogix: Survei & Pelacakan Berkas Terintegrasi". Dashboard ini harus berjalan di Streamlit dengan konfigurasi `layout="wide"` dan menggunakan tema gelap (Dark Theme).

Gunakan data dummy (mock data) menggunakan Pandas agar dashboard bisa langsung di-run. Buat fungsi terpisah untuk mengambil data, dan berikan komentar di mana saya nantinya harus menyisipkan koneksi ke Google Sheets (misalnya menggunakan library `streamlit-gsheets-connection`).

Berikut adalah spesifikasi detail layout dan fungsionalitasnya:

**1. STRUKTUR LAYOUT UTAMA**
Gunakan `st.columns([1, 2, 1])` untuk membagi layar menjadi 3 kolom utama (Kiri, Tengah, Kanan). Header dashboard berada di paling atas.

**2. KOLOM KIRI: METRIK KINERJA UTAMA (KPI)**
Gunakan Plotly (`plotly.express` atau `plotly.graph_objects`) atau native Streamlit untuk membuat visualisasi berikut:
* **Efisiensi Alur Berkas:** Buat Gauge Chart / Donut Chart setengah lingkaran yang menunjukkan angka "92%".
* **Kecepatan Proses Ukur:** Buat Line Chart (Area Chart dengan warna cyan/biru terang di bawah garis) yang menunjukkan tren dari bulan Jan - Jun.
* **Target Bulanan:** Gunakan `st.progress` untuk 3 baris target: Target 1 (100%), Target 2 (92%), Target 3 (20%).
* **Distribusi Berkas:** Buat Donut Chart dengan legend di sebelahnya: Pengukuran Baru (Biru), Validasi (Hijau Tosca), Sertifikasi (Hijau Muda).

**3. KOLOM TENGAH: PETA INTERAKTIF & TABEL DATA**
Bagian ini adalah *core* dari dashboard.
* **Map Layer Toggles:** Di atas peta atau menggunakan `st.expander`, buat sekumpulan checkbox/toggle untuk mengatur layer peta (Data Pengukuran, Kontur Tanah, Status Berkas, Sertifikasi).
* **Pydeck Map:** Gunakan `pydeck` (pdk) untuk merender peta interaktif dengan `map_style='dark'`.
    * Buat `ScatterplotLayer` untuk titik-titik lokasi dengan warna yang berbeda (Merah, Hijau, Biru, Oranye) berdasarkan status berkas.
    * Buat `PolygonLayer` untuk menggambar batas area/persil tanah (hanya garis luar transparan hijau muda).
    * (Opsional/Lanjutan) Jika memungkinkan, tambahkan efek animasi radar melingkar atau titik yang berkedip.
    * Atur `initial_view_state` untuk fokus pada area pemetaan dengan zoom level sekitar 14-15.
* **Tabel Rangkuman Status Berkas:** Di bawah peta, gunakan `st.dataframe` atau `st.data_editor` untuk menampilkan tabel Pandas dengan kolom: ID Berkas, Pemohon, Lokasi, Status Saat Ini (gunakan formatting warna/icon), Est. Selesai.

**4. KOLOM KANAN: ANALISIS & BEBAN KERJA**
* **Analisis Hambatan (Bottlenecks):** Buat visualisasi step-by-step atau timeline vertikal. Tampilkan 4 langkah: Pengukuran Baru, Status Hambatan (beri warning icon merah/kuning), Analisis Hambatan, Berkas Selesai. Anda bisa menggunakan markdown dengan HTML/CSS styling bawaan Streamlit atau Plotly table/timeline.
* **Peta Beban Kerja Tim:** Buat Grouped Bar Chart (Plotly) membandingkan "Survei Harian" (Biru) dan "Beban Kerja" (Hijau) untuk 5 tim survei (Survey Team 1, Team 2, dst).

**5. ATURAN TAMBAHAN UNTUK AI:**
* Gunakan styling CSS kustom via `st.markdown` jika diperlukan untuk membuat background container agak gelap/abu-abu seperti di desain.
* Pastikan semua library di-import dengan benar (`streamlit`, `pandas`, `pydeck`, `plotly.express`).
* Tulis kode dalam 1 file `app.py` yang utuh dan clean.
* Berikan instruksi singkat di akhir kode tentang cara menjalankan file tersebut dan library apa saja yang harus di-install di `requirements.txt`.