# 🏨 Hotel Insights: Business Intelligence Analytics Suite

[![Python](https://img.shields.io/badge/Python-3.10%2B-192F49?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-C83E4D?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Plotly](https://img.shields.io/badge/Plotly-Interactive%20Charts-263F5B?style=for-the-badge&logo=plotly&logoColor=white)](https://plotly.com/)
[![Data Model](https://img.shields.io/badge/Data%20Model-Star%20Schema-1F8A5B?style=for-the-badge)](#arsitektur-etl--star-schema)

Dashboard **Business Intelligence (BI)** interaktif berbasis **Python, Pandas, Plotly, dan Streamlit** untuk menganalisis kinerja reservasi, estimasi pendapatan vs *revenue leakage*, risiko pembatalan (*cancellation & churn*), serta segmentasi perilaku pelanggan (**RFM & Customer Lifetime Value**) pada industri perhotelan menggunakan dataset *Hotel Booking Demand*.

Proyek ini dirancang secara menyeluruh mulai dari tahap *data profiling & cleaning*, pembangunan arsitektur **Star Schema (1 Fact + 6 Dimension Tables)**, penerapan **KPI RAG (Red-Amber-Green) Thresholds**, hingga penyajian insight berbasis **Action Title** dan rekomendasi strategis bisnis.

![Executive Overview Preview](docs/images/01_executive_overview.png)

---

## ✨ Fitur Utama Dashboard (6 Workspace Pages)

| Halaman Workspace | Fokus Analitik | Komponen Visual & Metrik Utama |
| :--- | :--- | :--- |
| **1. Executive Overview (RAG)** | Monitoring kesehatan bisnis keseluruhan | 6 Kartu KPI dengan badge **RAG (Green/Amber/Red)**, proporsi City vs Resort Hotel, status reservasi, ringkasan YoY, dan *Action Titles*. |
| **2. Booking & Seasonality** | Tren permintaan, musiman, dan *lead time* | Kurva musiman bulanan antar-tahun (2015–2017), perbandingan per tipe hotel, distribusi jendela *lead time*, dan *length of stay*. |
| **3. Revenue & Leakage** | Pendapatan terealisasi vs kerugian pembatalan | Perbandingan *Gross Booked Value* vs *Realized Revenue* vs *Lost Revenue*, analisis per kanal, ADR musiman, dan *toggle* outlier ADR > $500. |
| **4. Cancellation & Churn Risk** | Diagnostik pemicu pembatalan & *no-show* | Risiko pembatalan per *lead time*, peringkat risiko *market segment*, efek *special requests*, serta anomali kebijakan deposit. |
| **5. Customer Behavior & RFM** | Segmentasi kohort, Churn, & LTV | Scoring **RFM (Recency, Frequency, Monetary)** per profil `(Country × Market Segment × Customer Type)`, *Expected Net LTV*, dan ekspor CSV. |
| **6. Data Quality & Star Schema** | Tata kelola data, ETL, & aturan KPI | Audit kualitas data (119.390 → 87.396 baris), diagram **Star Schema**, inspektor tabel dimensi/fakta, tabel aturan RAG, & matriks rekomendasi. |

> **Filter Global Interaktif:** Seluruh halaman mendukung filter real-time berdasarkan **Hotel Type**, **Arrival Year**, **Market Segment**, **Reservation Outcome**, serta opsi pengecualian *extreme ADR outliers* (`> $500`).

---

## 📊 Ringkasan Temuan Utama (Data Period: Jul 2015 – Aug 2017)

- **Volume & Kualitas Data:** Dari **119.390** catatan mentah, ditemukan **31.994 (26,80%)** duplikat identik yang dibersihkan menjadi **87.396** reservasi unik (**City Hotel: 53.428 / 61,13%**, **Resort Hotel: 33.968 / 38,87%**).
- **Revenue Leakage Akibat Pembatalan:** Dari total *Gross Booked Value* sebesar **\$34.461.003**, hanya **\$22.976.960 (66,68%)** yang terealisasi saat *Check-Out*, sedangkan **\$11.484.043 (33,32%)** hilang akibat pembatalan (*Canceled*: 23.011; *No-Show*: 1.014).
- **Risiko Kanal Online TA:** Kanal *Online TA* menyumbang volume terbesar (51.618 reservasi), namun mencatat tingkat pembatalan tinggi (**35,35%**) dan menyumbang **80,92% (\$9,29 juta)** dari total kehilangan pendapatan dengan tingkat tamu berulang hanya **1,12%**.
- **Kurva Risiko Lead Time:** Pemesanan jarak pendek (`0–7 hari`) hanya mengalami pembatalan **8,43%**, sedangkan pemesanan jangka panjang (`>180 hari`) melonjak hingga **39,74%** (~4,7× lebih tinggi).
- **Peluang Retensi & Engagement:** Tingkat *repeat guest* masih rendah di **3,91%** (*Status RAG: RED*). Reservasi dengan **2+ permintaan khusus (*special requests*)** memiliki tingkat pembatalan jauh lebih rendah (**20,35%**) dibandingkan tanpa permintaan khusus (**33,20%**).

---

## 🏗️ Arsitektur ETL & Star Schema

Skrip [`03_Analysis/build_star_schema.py`](03_Analysis/build_star_schema.py) mengeksekusi pipeline **Extract–Transform–Load (ETL)** secara otomatis dan menghasilkan model **Star Schema** tervalidasi di [`02_DataCleaning/star_schema/`](02_DataCleaning/star_schema/):

![Star Schema Architecture](docs/images/02_star_schema_diagram.png)

| Tabel Star Schema | Tipe | Jumlah Baris | Deskripsi & Key |
| :--- | :--- | ---: | :--- |
| `fact_hotel_bookings.csv` | **Fact Table** | 87.396 | Fakta transaksi reservasi (`booking_key`, 6 Foreign Keys, metrik ADR, malam, tamu, & pendapatan) |
| `dim_hotel.csv` | Dimension | 2 | Master properti (`hotel_key`, `hotel_name`, `hotel_category`) |
| `dim_date.csv` | Dimension | 793 | Kalender kedatangan (`date_key`, `year`, `quarter`, `month_name`, `season_tier`) |
| `dim_market_channel.csv` | Dimension | 1.254 | Kanal & kebijakan deposit (`market_key`, `market_segment`, `distribution_channel`, `deposit_type`, `agent`, `company`) |
| `dim_customer_profile.csv` | Dimension | 1.897 | Profil tamu (`customer_profile_key`, `country`, `customer_type`, `is_repeated_guest`, `meal`, `guest_party_type`) |
| `dim_room.csv` | Dimension | 75 | Tipe kamar dipesan vs diberikan (`room_key`, `reserved_room_type`, `assigned_room_type`, `is_room_changed`) |
| `dim_reservation_status.csv` | Dimension | 3 | Status akhir reservasi (`status_key`, `reservation_status`, `is_canceled`, `outcome_group`) |

---

## 🎯 Aturan KPI RAG & Metodologi RFM / Churn / LTV

### 1. Ambang Batas Status RAG (Red – Amber – Green)

| KPI | Formula | 🟢 Green | 🟡 Amber | 🔴 Red | Nilai Keseluruhan |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **Cancellation Rate** | `SUM(is_canceled) / COUNT(*) × 100%` | `< 20.0%` | `20.0% – 30.0%` | `> 30.0%` | **27.49% (AMBER)** |
| **Booking Realization Rate** | `COUNT(Check-Out) / COUNT(*) × 100%` | `>= 80.0%` | `70.0% – 79.9%` | `< 70.0%` | **72.51% (AMBER)** |
| **Repeat Guest Rate** | `SUM(is_repeated_guest) / COUNT(*) × 100%` | `>= 8.0%` | `4.0% – 7.99%` | `< 4.0%` | **3.91% (RED)** |
| **Realized ADR** | `AVG(adr)` pada status `Check-Out` (`adr >= 0`) | `>= $110.00` | `$90.00 – $109.99` | `< $90.00` | **\$103.01 (AMBER)** |
| **Revenue Capture Ratio** | `SUM(realized_revenue) / SUM(gross_revenue) × 100%` | `>= 80.0%` | `70.0% – 79.9%` | `< 70.0%` | **66.68% (RED)** |
| **No-Show Rate** | `COUNT(No-Show) / COUNT(*) × 100%` | `< 1.0%` | `1.0% – 2.0%` | `> 2.0%` | **1.16% (AMBER)** |

### 2. Logika RFM, Churn Rate, & Customer Lifetime Value (LTV)
Karena dataset *Hotel Booking Demand* bersifat anonim tanpa kolom `customer_id`, pemodelan kohort dilakukan pada entitas komposit **`(Country × Market Segment × Customer Type)`** (976 profil unik; 312 profil dengan `>= 10` reservasi):
- **Recency (R):** Selisih hari dari kedatangan terakhir profil terhadap tanggal referensi maksimum (`2017-08-31`) — semakin kecil semakin baik (skor 1–5).
- **Frequency (F):** Jumlah kunjungan terealisasi (`Check-Out`) pada profil (skor 1–5).
- **Monetary (M):** Total `realized_revenue` dari kunjungan yang selesai (skor 1–5).
- **Pre-Arrival Churn Rate:** Persentase pemesanan yang berakhir *Canceled* atau *No-Show* (`27.49%`).
- **Non-Retention Churn Rate:** `100% - Repeat Guest Rate` (`96.09%`).
- **Expected Net LTV per Booking:**
  $$\text{Expected Net LTV} = \left(\frac{\text{Realized Revenue}}{\text{Total Bookings}}\right) \times \frac{1}{1 - \min(\text{Repeat Rate},\ 0.85)}$$

---

## 📁 Struktur Proyek

```text
Insight_Hotel_BI/
├── .streamlit/
│   └── config.toml                       # Konfigurasi tema Light/Navy/Crimson Streamlit
├── 01_Dataset/
│   └── hotel_bookings.csv                # Dataset sumber Hotel Booking Demand (119.390 baris)
├── 02_DataCleaning/
│   ├── hotel_bookings_eda.csv            # Dataset bersih siap analitik (87.396 baris)
│   └── star_schema/                      # Output Star Schema (1 Fact + 6 Dim + audit JSON)
├── 03_Analysis/
│   ├── 01_data_understanding.py ... 12_business_overview_visualization.py
│   └── build_star_schema.py              # Pipeline ETL terpadu & generator Star Schema
├── 04_Dashboard/
│   ├── analytics.py                      # Engine KPI RAG, RFM/Churn/LTV, & Action Titles
│   └── app.py                            # Aplikasi utama Dashboard Streamlit (6 halaman)
├── docs/
│   ├── LAPORAN_WORD_BAB_1_2_SAMPAI_5_2.md # Materi lengkap siap salin ke Laporan Word
│   └── images/                           # Screenshot UI & diagram arsitektur untuk laporan
├── .gitignore
├── LICENSE
├── requirements.txt
└── README.md
```

---

## 🚀 Cara Menjalankan Proyek Secara Lokal

### 1. Clone Repositori
```bash
git clone https://github.com/<username>/Insight_Hotel_BI.git
cd Insight_Hotel_BI
```

### 2. Buat Virtual Environment & Install Dependensi
**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. (Opsional) Jalankan Ulang Pipeline ETL & Star Schema
Dataset bersih dan tabel Star Schema sudah tersedia di repositori, namun Anda dapat membangun ulang kapan saja dari data mentah:
```bash
python 03_Analysis/build_star_schema.py
```

### 4. Jalankan Dashboard Streamlit
```bash
streamlit run 04_Dashboard/app.py
```
Dashboard akan terbuka secara otomatis di browser pada `http://localhost:8501`.

---

## 👥 Tim Pengembang (Kelompok 1)

**Program Studi S1 Teknik Informatika — Universitas Negeri Malang**
- **Afra Naila Dhiya** (`240535607896`)
- **Asyam Sakhi Maulana** (`2405356...`)
- **Christian Lionel Daun Darma** (`2405356...`)

**Dosen Pembimbing:** Muhammad Iqbal Akbar, S.ST., M.MT.

### Referensi Dataset
- Antonio, N., de Almeida, A., & Nunes, L. (2019). *Hotel booking demand datasets*. Data in Brief, 22, 41–49.
