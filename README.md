# 🏨 Hotel Insights: Business Intelligence Analytics Suite

[![Python](https://img.shields.io/badge/Python-3.10%2B-192F49?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-C83E4D?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Plotly](https://img.shields.io/badge/Plotly-Interactive%20Charts-263F5B?style=for-the-badge&logo=plotly&logoColor=white)](https://plotly.com/)
[![Data Model](https://img.shields.io/badge/Data%20Model-Star%20Schema-1F8A5B?style=for-the-badge)](#3-arsitektur-etl--star-schema)

Repositori proyek akhir **Business Intelligence (Kelompok 1 — S1 Teknik Informatika, Universitas Negeri Malang)** untuk menganalisis kinerja reservasi, estimasi pendapatan (*realized vs lost revenue*), risiko pembatalan (*cancellation & churn*), serta segmentasi perilaku pelanggan (**RFM & Customer Lifetime Value**) menggunakan dataset **Hotel Booking Demand**.

Seluruh aset proyek—mulai dari **dataset mentah & bersih, skrip analisis & ETL, model Star Schema, aplikasi dashboard Streamlit, laporan akhir Word (`.docx`) & PDF (`.pdf`), tangkapan layar UI, hingga Lampiran A–D**—telah disertakan lengkap dan siap pakai di dalam repositori ini sehingga anggota tim maupun dosen penguji tidak perlu mengirim berkas terpisah.

---

## 📄 Dokumen Laporan & Lampiran Resmi

| Berkas | Format | Keterangan |
| :--- | :---: | :--- |
| **[Laporan Business Intelegence_Kelompok 1.pdf](Laporan%20Business%20Intelegence_Kelompok%201.pdf)** | PDF (19 Hal.) | Laporan Proyek Akhir lengkap (Cover, BAB 1–5, gambar UI resolusi tinggi, & Lampiran) format formal *Times New Roman* 12 pt siap baca/unduh. |
| **[Laporan Business Intelegence_Kelompok 1.docx](Laporan%20Business%20Intelegence_Kelompok%201.docx)** | Word (`.docx`) | Berkas Microsoft Word sumber yang sudah terisi penuh (BAB 1.1–5.2 + Lampiran). |
| **[docs/LAPORAN_WORD_BAB_1_2_SAMPAI_5_2.md](docs/LAPORAN_WORD_BAB_1_2_SAMPAI_5_2.md)** | Markdown | Naskah referensi BAB 1.2–5.2 untuk pratinjau langsung di GitHub. |
| **[docs/lampiran/Lampiran_A_Audit_Kualitas_Data.csv](docs/lampiran/Lampiran_A_Audit_Kualitas_Data.csv)** | CSV | Rekapitulasi audit kualitas data (`119.390` raw → `87.396` baris fakta). |
| **[docs/lampiran/Lampiran_B_Evaluasi_KPI_RAG.csv](docs/lampiran/Lampiran_B_Evaluasi_KPI_RAG.csv)** | CSV | Evaluasi 6 KPI + ambang batas RAG pada *All Hotels*, *City Hotel*, & *Resort Hotel*. |
| **[docs/lampiran/Lampiran_C_Profil_RFM_Churn_LTV.csv](docs/lampiran/Lampiran_C_Profil_RFM_Churn_LTV.csv)** | CSV | Tabel lengkap 312 kohort RFM (`≥ 10` reservasi), *Churn Rate*, dan *Expected Net LTV*. |
| **[docs/lampiran/Lampiran_D_Ringkasan_Market_Segment.csv](docs/lampiran/Lampiran_D_Ringkasan_Market_Segment.csv)** | CSV | Performa volume, pembatalan, retensi, ADR, dan pendapatan di 8 segmen pasar. |

---

## 🚀 Panduan Setup & Menjalankan Dari Awal Hingga Akhir (Step-by-Step)

Panduan ini disusun agar seluruh anggota tim maupun penguji dapat membuka, menjalankan, dan memverifikasi proyek secara mulus di komputer masing-masing.

### Langkah 1 — Persiapkan Prasyarat
Pastikan di komputer sudah terpasang:
- **Python 3.10 atau lebih baru** ([python.org/downloads](https://www.python.org/downloads/) — saat instalasi di Windows, **centang *"Add python.exe to PATH"***).
- *(Opsional)* **Git** untuk *clone* repositori, atau cukup gunakan tombol **Code → Download ZIP** di halaman GitHub.

### Langkah 2 — Unduh Repositori ke Komputer Lokal
**Opsi A — Menggunakan Git (`git clone`):**
```bash
git clone https://github.com/sakhiasyam18/Insight_Hotel_BI.git
cd Insight_Hotel_BI
```

**Opsi B — Tanpa Git (Download ZIP):**
1. Klik tombol hijau **`<> Code`** di kanan atas repositori GitHub ini → pilih **`Download ZIP`**.
2. Ekstrak berkas `.zip` (misalnya ke `D:\Insight_Hotel_BI` atau folder kerja Anda).
3. Buka **PowerShell / Terminal** di dalam folder `Insight_Hotel_BI` tersebut.

### Langkah 3 — Buat Virtual Environment & Install Dependensi
Jalankan perintah berikut di terminal dari folder utama proyek (`Insight_Hotel_BI/`):

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt
```
> *Catatan PowerShell:* Jika muncul error *"running scripts is disabled on this system"*, jalankan sekali saja:
> `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser` lalu ulangi `.\.venv\Scripts\Activate.ps1`.

**Windows (Command Prompt / CMD):**
```cmd
python -m venv .venv
.venv\Scripts\activate.bat
pip install -r requirements.txt
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Langkah 4 — *(Opsional)* Jalankan Pipeline Analisis & ETL Star Schema
Seluruh dataset bersih (`02_DataCleaning/`) dan tabel Star Schema (`02_DataCleaning/star_schema/`) **sudah tersedia lengkap** di repositori. Namun, jika ingin memverifikasi atau membangun ulang dari data mentah (`01_Dataset/hotel_bookings.csv`), jalankan:
```bash
python 03_Analysis/build_star_schema.py
```
Skrip ini akan memproses `119.390` baris mentah, membersihkan duplikasi & nilai tidak valid, membangun 1 *Fact Table* + 6 *Dimension Tables* ke `02_DataCleaning/star_schema/`, serta memvalidasi `fk_integrity_ok: true` di `data_quality_audit.json`.

Anda juga dapat meninjau skrip eksplorasi bertahap `03_Analysis/01_data_understanding.py` hingga `12_business_overview_visualization.py` jika ingin memeriksa langkah *profiling* secara terpisah.

### Langkah 5 — Jalankan Dashboard Streamlit
Pastikan virtual environment (`.venv`) masih aktif, lalu jalankan:
```bash
streamlit run 04_Dashboard/app.py
```
Dashboard akan terbuka otomatis di browser pada alamat **`http://localhost:8501`**.

- Gunakan menu **Analytics Workspace** di *sidebar* kiri untuk berpindah ke 6 halaman analisis.
- Anda juga dapat membuka langsung halaman tertentu lewat parameter URL:
  - `http://localhost:8501/?tab=1` → *Executive Overview (RAG)*
  - `http://localhost:8501/?tab=2` → *Booking & Seasonality*
  - `http://localhost:8501/?tab=3` → *Revenue & Leakage*
  - `http://localhost:8501/?tab=4` → *Cancellation & Churn Risk*
  - `http://localhost:8501/?tab=5` → *Customer Behavior & RFM*
  - `http://localhost:8501/?tab=6` → *Data Quality & Star Schema*

### Troubleshooting Singkat
| Kendala | Solusi Cepat |
| :--- | :--- |
| `'python' is not recognized` di Windows | Coba ganti `python` dengan `py` (mis. `py -m venv .venv`) atau instal ulang Python dengan mencentang *Add Python to PATH*. |
| Port `8501` sudah dipakai aplikasi lain | Jalankan di port lain: `streamlit run 04_Dashboard/app.py --server.port 8502`. |
| Menghentikan server dashboard | Tekan `Ctrl + C` di terminal tempat Streamlit berjalan. |

---

## 🖥️ Pratinjau 6 Halaman Dashboard

![Executive Overview Preview](docs/images/01_executive_overview.png)

| Halaman Workspace | Fokus Analitik | Komponen Visual & Metrik Utama |
| :--- | :--- | :--- |
| **1. Executive Overview (RAG)** | Monitoring kesehatan bisnis keseluruhan | 6 Kartu KPI dengan badge **RAG (Green/Amber/Red)**, proporsi *City vs Resort Hotel*, status reservasi, ringkasan YoY, *Action Titles*, & ekspor CSV. |
| **2. Booking & Seasonality** | Tren permintaan, musiman, & *lead time* | Kurva musiman bulanan antar-tahun (2015–2017), perbandingan bulanan per hotel, jendela *lead time*, & *length of stay*. |
| **3. Revenue & Leakage** | Pendapatan terealisasi vs kerugian | Perbandingan *Gross Booked Value* vs *Realized Revenue* vs *Lost Revenue*, analisis per kanal, ADR musiman, & *toggle* outlier ADR > \$500. |
| **4. Cancellation & Churn Risk** | Diagnostik pemicu pembatalan & *no-show* | Risiko per *lead time bucket*, peringkat risiko *market segment*, efek pengaman *special requests*, & profil kebijakan deposit. |
| **5. Customer Behavior & RFM** | Segmentasi kohort, Churn, & LTV | Scoring **RFM** per profil `(Country × Market Segment × Customer Type)`, *bubble scatter*, *Expected Net LTV*, & unduh CSV tabel kohort. |
| **6. Data Quality & Star Schema** | Tata kelola data, ETL, & aturan KPI | Audit kualitas data, alur ETL 4 tahap, diagram **Star Schema**, *table inspector* interaktif, tabel aturan RAG, & matriks rekomendasi. |

<details>
<summary><b>Klik untuk melihat tangkapan layar halaman 2 s.d. 6 + Diagram ETL & Star Schema</b></summary>

- **Booking & Seasonality:** [`docs/images/03_booking_seasonality.png`](docs/images/03_booking_seasonality.png)
- **Revenue & Leakage:** [`docs/images/04_revenue_leakage.png`](docs/images/04_revenue_leakage.png)
- **Cancellation & Churn Risk:** [`docs/images/05_cancellation_churn.png`](docs/images/05_cancellation_churn.png)
- **Customer Behavior & RFM:** [`docs/images/06_customer_rfm_ltv.png`](docs/images/06_customer_rfm_ltv.png)
- **Data Quality & Star Schema:** [`docs/images/07_data_quality_star_schema.png`](docs/images/07_data_quality_star_schema.png)

</details>

---

## 📊 Ringkasan Temuan Utama (Periode Data: Jul 2015 – Aug 2017)

- **Kualitas Data & Deduplikasi:** Dari **119.390** catatan mentah, dihapus **31.994 (26,80%)** duplikat identik menjadi **87.396** reservasi unik (**City Hotel: 53.428 / 61,13%**, **Resort Hotel: 33.968 / 38,87%**), 1 ADR negatif (`-6.38`) dikonversi menjadi `NaN`, dan 3 ADR > \$500 ditandai `adr_extreme_flag`.
- **Kebocoran Pendapatan (*Revenue Leakage*):** Dari *Gross Booked Value* **\$34.461.003**, hanya **\$22.976.960 (66,68% — RAG: RED)** yang terealisasi saat *Check-Out*, sementara **\$11.484.043 (33,32%)** hilang akibat pembatalan (*Canceled*: 23.011; *No-Show*: 1.014).
- **Risiko Kanal *Online TA*:** Menyumbang 59,06% volume (51.618 reservasi), tetapi mencatat tingkat pembatalan **35,35%** dan memicu **80,92% (\$9,29 juta)** dari total kehilangan pendapatan dengan retensi tamu berulang hanya **1,12%**.
- **Kurva Risiko *Lead Time*:** Pemesanan `0–7 hari` hanya dibatalkan **8,43%**, sedangkan pemesanan `>180 hari` melonjak hingga **39,74%** (~4,7× lebih tinggi).
- **Peluang Retensi & *Special Requests*:** Tingkat *repeat guest* hanya **3,91% (RAG: RED)**. Namun, reservasi dengan **≥ 2 permintaan khusus** dibatalkan jauh lebih rendah (**20,35%**) dibanding tanpa permintaan khusus (**33,20%**).

---

## 🏗️ 3. Arsitektur ETL & Star Schema

![ETL Pipeline](docs/images/00_etl_pipeline.png)

![Star Schema Architecture](docs/images/02_star_schema_diagram.png)

| Tabel Star Schema | Tipe | Jumlah Baris | Deskripsi & Key |
| :--- | :---: | ---: | :--- |
| `fact_hotel_bookings.csv` | **Fact** | 87.396 | `booking_key` (PK), 6 Foreign Keys, metrik `is_canceled`, `lead_time`, `total_nights`, `adr`, `gross_revenue`, `realized_revenue`, `lost_revenue`. |
| `dim_hotel.csv` | Dim | 2 | `hotel_key` (PK), `hotel_name`, `hotel_category`. |
| `dim_date.csv` | Dim | 793 | `date_key` (PK `YYYYMMDD`), `full_date`, `year`, `quarter`, `month_name`, `week_number`, `day_of_week`, `season_tier`. |
| `dim_market_channel.csv` | Dim | 1.254 | `market_key` (PK), `market_segment`, `distribution_channel`, `deposit_type`, `agent`, `company`. |
| `dim_customer_profile.csv` | Dim | 1.897 | `customer_profile_key` (PK), `country`, `customer_type`, `is_repeated_guest`, `meal`, `guest_party_type`. |
| `dim_room.csv` | Dim | 75 | `room_key` (PK), `reserved_room_type`, `assigned_room_type`, `is_room_changed`. |
| `dim_reservation_status.csv` | Dim | 3 | `status_key` (PK), `reservation_status`, `is_canceled`, `outcome_group`. |

---

## 🎯 Aturan KPI RAG & Metodologi RFM / Churn / LTV

| KPI | Formula | 🟢 Green | 🟡 Amber | 🔴 Red | All Hotels | City Hotel | Resort Hotel |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Cancellation Rate** | `SUM(is_canceled) / COUNT(*) × 100%` | `< 20.0%` | `20.0% – 30.0%` | `> 30.0%` | **27.49% (AMBER)** | **30.04% (RED)** | **23.48% (AMBER)** |
| **Booking Realization** | `COUNT(Check-Out) / COUNT(*) × 100%` | `>= 80.0%` | `70.0% – 79.9%` | `< 70.0%` | **72.51% (AMBER)** | **69.96% (RED)** | **76.52% (AMBER)** |
| **Repeat Guest Rate** | `SUM(is_repeated_guest) / COUNT(*) × 100%` | `>= 8.0%` | `4.0% – 7.99%` | `< 4.0%` | **3.91% (RED)** | **3.20% (RED)** | **5.03% (AMBER)** |
| **Realized ADR** | `AVG(adr)` pada `Check-Out` (`adr >= 0`) | `>= $110.00` | `$90.00 – $109.99` | `< $90.00` | **\$103.01 (AMBER)** | **\$109.08 (AMBER)** | **\$94.24 (AMBER)** |
| **Revenue Capture** | `SUM(realized_revenue) / SUM(gross_revenue) × 100%` | `>= 80.0%` | `70.0% – 79.9%` | `< 70.0%` | **66.68% (RED)** | **64.77% (RED)** | **68.96% (RED)** |
| **No-Show Rate** | `COUNT(No-Show) / COUNT(*) × 100%` | `< 1.0%` | `1.0% – 2.0%` | `> 2.0%` | **1.16% (AMBER)** | **1.40% (AMBER)** | **0.78% (GREEN)** |

Karena dataset bersifat anonim tanpa `customer_id`, RFM dan LTV dimodelkan pada **976 kohort profil komposit** `(Country × Market Segment × Customer Type)` (**312 kohort signifikan** dengan `≥ 10` reservasi):
- **Pre-Arrival Churn Rate:** `(Canceled + No-Show) / Total Bookings × 100%` (**27,49%**)
- **Non-Retention Churn Rate:** `100% - Repeat Guest Rate` (**96,09%**)
- **Expected Net LTV per Booking:**
  $$\text{Expected Net LTV} = \left(\frac{\text{Realized Revenue}}{\text{Total Bookings}}\right) \times \frac{1}{1 - \min(\text{Repeat Rate},\ 0.85)}$$

---

## 📁 Struktur Lengkap Direktori

```text
Insight_Hotel_BI/
├── .streamlit/
│   └── config.toml                              # Tema Light / Navy / Crimson Streamlit
├── 01_Dataset/
│   └── hotel_bookings.csv                       # Dataset sumber mentah (119.390 baris)
├── 02_DataCleaning/
│   ├── hotel_bookings_deduplicated.csv          # Tahap 1 cleaning (87.396 baris)
│   ├── hotel_bookings_cleaned.csv               # Tahap 2 imputasi missing values
│   ├── hotel_bookings_final.csv                 # Tahap 3 penanganan ADR negatif & extreme flag
│   ├── hotel_bookings_eda.csv                   # Dataset bersih final untuk analitik (33 kolom)
│   └── star_schema/                             # 1 Fact + 6 Dim Tables + data_quality_audit.json
├── 03_Analysis/
│   ├── 01_data_understanding.py ... 12_business_overview_visualization.py
│   ├── duplicate_records.csv                    # Arsip catatan duplikat yang terdeteksi
│   └── build_star_schema.py                     # Pipeline ETL terpadu & generator Star Schema
├── 04_Dashboard/
│   ├── analytics.py                             # Engine KPI RAG, RFM/Churn/LTV, & Action Titles
│   ├── app.py                                   # Aplikasi utama Dashboard Streamlit (6 halaman)
│   ├── hotel_distribution.html                  # Visualisasi Plotly HTML awal
│   └── reservation_status.html                  # Visualisasi Plotly HTML awal
├── docs/
│   ├── arsip/ui_versi_awal.jpeg                 # Arsip tangkapan layar UI awal sebelum upgrade
│   ├── images/                                  # 8 gambar PNG (Diagram ETL, Star Schema, & 6 halaman UI)
│   ├── lampiran/                                # Lampiran A–D dalam format CSV siap periksa
│   └── LAPORAN_WORD_BAB_1_2_SAMPAI_5_2.md       # Naskah laporan versi Markdown
├── Laporan Business Intelegence_Kelompok 1.docx # Laporan Proyek Akhir (Word)
├── Laporan Business Intelegence_Kelompok 1.pdf  # Laporan Proyek Akhir (PDF 20 halaman)
├── .gitignore
├── LICENSE
├── requirements.txt
└── README.md
```

---

## 👥 Tim Pengembang (Kelompok 1)

**Program Studi S1 Teknik Informatika — Departemen Teknik Elektro dan Informatika**  
**Fakultas Teknik — Universitas Negeri Malang**

- **Asyam Sakhi Maulana** (`240535600363`)
- **Afra Naila Dhiya** (`240535607896`)
- **Christian Lionel Daun Darma** (`240535604624`)

**Dosen Pembimbing:** Muhammad Iqbal Akbar, S.ST., M.MT.  
**Repositori GitHub:** [https://github.com/sakhiasyam18/Insight_Hotel_BI](https://github.com/sakhiasyam18/Insight_Hotel_BI)

### Referensi Dataset
- Antonio, N., de Almeida, A., & Nunes, L. (2019). *Hotel booking demand datasets*. Data in Brief, 22, 41–49.
