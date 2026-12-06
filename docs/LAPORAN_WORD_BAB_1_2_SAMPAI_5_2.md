# Materi Lengkap Laporan Business Intelligence (BAB 1.2 s.d. BAB 5.2)
**Proyek:** *Hotel Insights: Business Intelligence Analytics Suite*  
**Referensi Dokumen:** `Laporan Business Intelegence_Kelompok 1.docx`  
**Catatan Penggunaan:** Dokumen ini disusun mengikuti struktur sub-bab persis pada template laporan Word Anda. Seluruh angka berasal langsung dari eksekusi dataset aktual (`01_Dataset/hotel_bookings.csv`, `02_DataCleaning/hotel_bookings_eda.csv`, dan `02_DataCleaning/star_schema/`). Gambar pendukung tersedia di folder `docs/images/`.

---

## BAB 1 — PENDAHULUAN *(Lanjutan)*

### 1.2 Gambaran Umum Dataset

Dataset yang digunakan dalam proyek ini adalah **Hotel Booking Demand** (Antonio, de Almeida, & Nunes, 2019) yang tersimpan pada berkas `01_Dataset/hotel_bookings.csv`. Dataset mentah memuat **119.390 catatan reservasi** dengan **32 atribut (kolom)** yang mencakup periode tanggal kedatangan (*arrival date*) dari **1 Juli 2015 hingga 31 Agustus 2017** serta tanggal pembaruan status reservasi (*reservation status date*) dari **17 Oktober 2014 hingga 14 September 2017**.

Data mencakup dua kategori properti hotel di Portugal, yaitu **City Hotel** (hotel perkotaan/bisnis) dan **Resort Hotel** (hotel rekreasi/pesisir). Setelah proses pembersihan duplikasi, tersisa **87.396 catatan reservasi unik** dengan distribusi:
- **City Hotel:** 53.428 reservasi (**61,13%**)
- **Resort Hotel:** 33.968 reservasi (**38,87%**)

Secara fungsional, 32 kolom sumber dikelompokkan ke dalam lima dimensi informasi utama:
1. **Identitas Properti & Status:** `hotel`, `is_canceled` (`0` = tidak batal, `1` = batal/no-show), `reservation_status` (`Check-Out`, `Canceled`, `No-Show`), dan `reservation_status_date`.
2. **Dimensi Waktu & Durasi:** `arrival_date_year`, `arrival_date_month`, `arrival_date_week_number`, `arrival_date_day_of_month`, `lead_time` (selisih hari pemesanan hingga kedatangan), `stays_in_weekend_nights`, dan `stays_in_week_nights`.
3. **Profil Tamu & Preferensi:** `adults`, `children`, `babies`, `country` (kode ISO negara asal), `meal`, `customer_type` (`Transient`, `Transient-Party`, `Contract`, `Group`), `is_repeated_guest`, `previous_cancellations`, `previous_bookings_not_canceled`, `required_car_parking_spaces`, dan `total_of_special_requests`.
4. **Kamar & Operasional:** `reserved_room_type`, `assigned_room_type`, `booking_changes`, dan `days_in_waiting_list`.
5. **Kanal Distribusi & Harga:** `market_segment`, `distribution_channel`, `deposit_type`, `agent`, `company`, serta `adr` (*Average Daily Rate* dalam mata uang EUR/USD setara nominal dataset).

> **Catatan Keterbatasan Dataset:** Untuk menjaga anonimitas tamu, dataset tidak menyertakan kolom `customer_id` unik maupun biaya operasional (*cost*). Oleh karena itu, analisis pendapatan dihitung sebagai **Estimasi Pendapatan Bruto/Terealisasi** (`ADR × Total Malam`), dan pemodelan RFM/LTV pada BAB 3 dilakukan pada tingkat **kohort profil tamu komposit** (`Country × Market Segment × Customer Type`).

---

## BAB 2 — DATA QUALITY, ETL & ARSITEKTUR STAR SCHEMA

### 2.1 Data Profiling dan Data Cleaning

Tahap *data profiling* dilakukan menggunakan skrip `03_Analysis/01_data_understanding.py` hingga `09_final_data_check.py` untuk mengidentifikasi permasalahan kualitas data sebelum pemodelan analitik. Hasil audit kualitas data menunjukkan temuan dan tindakan perbaikan berikut:

| Aspek Kualitas Data | Kondisi Awal (Raw) | Tindakan Cleaning | Kondisi Akhir (Clean) |
| :--- | :--- | :--- | :--- |
| **Jumlah Baris & Kolom** | 119.390 baris × 32 kolom | Deduplikasi + penambahan flag & fitur turunan | **87.396 baris × 33 kolom** (`hotel_bookings_eda.csv`) |
| **Duplikasi Identik** | **31.994 baris duplikat (26,80%)** | `drop_duplicates(keep="first")` | **0 duplikat tersisa** |
| **Missing: `company`** | 112.593 (94,31% raw) / 82.137 (dedup) | Imputasi nilai kategorikal `'Unknown'` | **0 missing** |
| **Missing: `agent`** | 16.340 (13,69% raw) / 12.193 (dedup) | Imputasi nilai kategorikal `'Unknown'` | **0 missing** |
| **Missing: `country`** | 488 (0,41% raw) / 452 (dedup) | Imputasi nilai kategorikal `'Unknown'` | **0 missing** |
| **Missing: `children`** | 4 (0,003% raw & dedup) | Imputasi nilai `0` dan konversi tipe `int64` | **0 missing** |
| **Nilai ADR Negatif** | 1 baris (`Resort Hotel`, 2017, `adr = -6.38`) | Konversi ke `NaN` agar tidak mendistorsi rata-rata | **0 nilai negatif** |
| **Outlier ADR Ekstrem (`> 500`)** | 3 baris (`$508.00`, `$5.400.00`, `$510.00`) | Ditandai kolom `adr_extreme_flag = True` + filter toggle UI | Dipertahankan dengan *flag* transparan |
| **Edge Case `0 Malam` / `0 Tamu`** | 651 baris `0` malam; 166 baris `0` tamu | Dipertahankan; dilabeli `'Unspecified (0 Guests)'` pada dimensi | Terdokumentasi dan ditangani aman di perhitungan |

---

### 2.2 Alur Proses ETL

Seluruh proses *Extract–Transform–Load* (ETL) yang awalnya terpecah pada skrip eksplorasi `01`–`10` dikonsolidasikan menjadi pipeline terpadu yang dapat dijalankan ulang secara otomatis melalui skrip **`03_Analysis/build_star_schema.py`**.

**[Sisipkan Gambar: `docs/images/00_etl_pipeline.png` — Alur Proses ETL & Data Quality Pipeline]**

Alur kerja ETL terdiri atas empat tahapan utama:
1. **Extract:** Membaca berkas sumber `01_Dataset/hotel_bookings.csv` (119.390 baris × 32 kolom) beserta pencatatan metrik profiling awal (jumlah duplikat, *missing values* per kolom, dan anomali nilai).
2. **Deduplicate & Impute:** Menghapus 31.994 baris duplikat identik (`keep="first"`), mengisi nilai kosong pada atribut teks (`company`, `agent`, `country`) dengan `'Unknown'`, mengisi `children` dengan `0`, dan menstandarkan tipe data integer/string.
3. **Validate & Enrich:**
   - Mengonversi nilai `adr < 0` menjadi `NaN` dan membentuk flag `adr_extreme_flag` (`adr > 500`).
   - Mengonversi tanggal `reservation_status_date` ke format `datetime` dan membentuk kolom `arrival_date` serta klasifikasi musim (`Peak Season: Jul–Aug`, `Shoulder Season: Apr–Jun & Sep–Oct`, `Off-Peak Season: Nov–Mar`).
   - Menghitung metrik turunan bisnis:
     - `total_nights = stays_in_weekend_nights + stays_in_week_nights`
     - `total_guests = adults + children + babies`
     - `gross_revenue = adr × total_nights`
     - `realized_revenue = gross_revenue` jika `reservation_status == 'Check-Out'`, selainnya `0`
     - `lost_revenue = gross_revenue` jika `is_canceled == 1`, selainnya `0`
4. **Load Star Schema & Audit:** Mematerialisasikan tabel fakta dan dimensi ke direktori `02_DataCleaning/star_schema/`, memverifikasi 100% integritas *Foreign Key* (`fk_integrity_ok = true`), serta menyimpan log audit ke `data_quality_audit.json`.

---

### 2.3 Desain Arsitektur Star Schema

Untuk mendukung analisis multidimensional berkinerja tinggi di Streamlit maupun alat BI eksternal, data ditransformasikan menjadi model **Kimball Star Schema** yang terdiri atas **1 Tabel Fakta (*Fact Table*)** di pusat dan **6 Tabel Dimensi (*Dimension Tables*)** berbasis *Surrogate Key*.

**[Sisipkan Gambar: `docs/images/02_star_schema_diagram.png` — Desain Arsitektur Star Schema]**

Rincian skema setiap tabel adalah sebagai berikut:

| Nama Tabel | Peran | Jumlah Baris | Primary / Foreign Key & Atribut Utama |
| :--- | :--- | ---: | :--- |
| **`fact_hotel_bookings`** | Fact Table | 87.396 | **PK:** `booking_key`. **FK:** `hotel_key`, `date_key`, `market_key`, `customer_profile_key`, `room_key`, `status_key`. **Measures:** `is_canceled`, `lead_time`, `total_nights`, `total_guests`, `adr`, `gross_revenue`, `realized_revenue`, `lost_revenue`, `booking_changes`, `total_of_special_requests`, `adr_extreme_flag`. |
| **`dim_hotel`** | Dimension | 2 | **PK:** `hotel_key`. Atribut: `hotel_name` (`City Hotel`, `Resort Hotel`), `hotel_category` (`Urban Business`, `Leisure Resort`). |
| **`dim_date`** | Dimension | 793 | **PK:** `date_key` (`YYYYMMDD`). Atribut: `full_date`, `year`, `quarter`, `month_num`, `month_name`, `week_number`, `day_of_month`, `day_of_week`, `season_tier`. |
| **`dim_market_channel`** | Dimension | 1.254 | **PK:** `market_key`. Atribut: `market_segment`, `distribution_channel`, `deposit_type`, `agent`, `company`. |
| **`dim_customer_profile`** | Dimension | 1.897 | **PK:** `customer_profile_key`. Atribut: `country`, `customer_type`, `is_repeated_guest`, `meal`, `guest_party_type` (`Solo`, `Couple`, `Family`, `Group`, `Unspecified`). |
| **`dim_room`** | Dimension | 75 | **PK:** `room_key`. Atribut: `reserved_room_type`, `assigned_room_type`, `is_room_changed`. |
| **`dim_reservation_status`** | Dimension | 3 | **PK:** `status_key`. Atribut: `reservation_status`, `is_canceled`, `outcome_group` (`Realized Stay` vs `Pre-Arrival Loss`). |

---

## BAB 3 — METODOLOGI ANALITIK & ATURAN KPI

### 3.1 Definisi KPI dan Ambang Batas (Threshold) Status RAG

Sistem pemantauan kinerja menggunakan enam **Key Performance Indicators (KPI)** utama dengan klasifikasi status **RAG (Red – Amber – Green)** untuk mempermudah manajemen mengidentifikasi area kritis secara instan (*implementasi kode pada `04_Dashboard/analytics.py`*):

| KPI | Rumus Perhitungan | 🟢 Green (Sehat) | 🟡 Amber (Waspada) | 🔴 Red (Kritis) | Nilai Global (All Hotels) | City Hotel | Resort Hotel |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Cancellation Rate** | `(SUM(is_canceled) / Total Bookings) × 100%` | `< 20,0%` | `20,0% – 30,0%` | `> 30,0%` | **27,49% (AMBER)** | **30,04% (RED)** | **23,48% (AMBER)** |
| **Booking Realization Rate** | `(COUNT(Check-Out) / Total Bookings) × 100%` | `≥ 80,0%` | `70,0% – 79,9%` | `< 70,0%` | **72,51% (AMBER)** | **69,96% (RED)** | **76,52% (AMBER)** |
| **Repeat Guest Rate** | `(SUM(is_repeated_guest) / Total Bookings) × 100%` | `≥ 8,0%` | `4,0% – 7,99%` | `< 4,0%` | **3,91% (RED)** | **3,20% (RED)** | **5,03% (AMBER)** |
| **Realized ADR** | `AVG(adr)` pada `Check-Out` (`adr >= 0`, `nights > 0`) | `≥ $110,00` | `$90,00 – $109,99` | `< $90,00` | **\$103,01 (AMBER)** | **\$109,08 (AMBER)** | **\$94,24 (AMBER)** |
| **Revenue Capture Ratio** | `(SUM(realized_revenue) / SUM(gross_revenue)) × 100%` | `≥ 80,0%` | `70,0% – 79,9%` | `< 70,0%` | **66,68% (RED)** | **64,77% (RED)** | **68,96% (RED)** |
| **No-Show Rate** | `(COUNT(No-Show) / Total Bookings) × 100%` | `< 1,0%` | `1,0% – 2,0%` | `> 2,0%` | **1,16% (AMBER)** | **1,40% (AMBER)** | **0,78% (GREEN)** |

**Interpretasi Manajerial RAG:** Secara agregat, **City Hotel** menyandang **4 status RED** (*Cancellation Rate* 30,04%, *Booking Realization* 69,96%, *Repeat Guest Rate* 3,20%, dan *Revenue Capture* 64,77%), menandakan bahwa meskipun City Hotel mendominasi volume (61,13%) dan memiliki ADR lebih tinggi (\$109,08), tingkat kebocoran pendapatannya jauh lebih rentan daripada Resort Hotel.

---

### 3.2 Logika Perhitungan RFM, Churn Rate, dan Customer Lifetime Value (LTV)

Karena dataset *Hotel Booking Demand* dianonimkan tanpa identitas pelanggan tunggal (`customer_id`), analisis **RFM, Churn Rate, dan LTV** dimodelkan pada tingkat **Kohort Profil Tamu Komposit** berdasarkan kombinasi `(country, market_segment, customer_type)`. Secara keseluruhan terdapat **976 profil unik**, dengan **312 profil signifikan** yang memiliki volume minimal `≥ 10` reservasi (dapat disesuaikan secara interaktif melalui *slider* pada dashboard).

#### A. Metodologi Scoring RFM (Skala 1–5 Berbasis Kuintil)
Untuk setiap profil $P$:
- **Recency ($R$):** Selisih hari dari kedatangan terakhir profil terhadap tanggal referensi maksimum dataset (`2017-08-31`):
  $$\text{Recency (days)} = \text{Date}_{\max} - \max(\text{arrival\_date}_P)$$
  Profil dengan selisih hari terkecil (kedatangan paling baru) memperoleh skor $R = 5$.
- **Frequency ($F$):** Jumlah kunjungan yang berhasil terealisasi hingga *Check-Out* (`completed_stays`). Nilai tertinggi memperoleh skor $F = 5$.
- **Monetary ($M$):** Total akumulasi pendapatan terealisasi (`SUM(realized_revenue)`). Nilai tertinggi memperoleh skor $M = 5$.
- **Skor Gabungan:** $\text{RFM\_Score} = R + F + M \in [3, 15]$.

Berbeda dari klasifikasi RFM konvensional yang hanya melihat volume/omzet, sistem mengintegrasikan **risiko pembatalan** ke dalam aturan segmentasi sehingga kohort besar namun rapuh tidak keliru dilabeli *Champions*:
- **`Champions`:** $R \ge 4,\ F \ge 4,\ M \ge 4$, dan *Pre-Arrival Churn* $< 25\%$.
- **`High-Value At-Risk`:** $F \ge 4,\ M \ge 4$, namun *Pre-Arrival Churn* $\ge 25\%$.
- **`At-Risk (High Cancel)`:** *Pre-Arrival Churn* $\ge 30\%$ dengan $F \ge 3$ atau $M \ge 3$.
- **`Loyal High-Value`:** $F \ge 4$ dan $M \ge 3$.
- **`Recent Promising`:** $R \ge 4$ dan $M \ge 3$.
- **`Core / Steady`:** $\text{RFM\_Score} \ge 8$ di luar kategori di atas.
- **`Hibernating / Low-Yield`:** Profil lainnya.

#### B. Definisi Churn Rate dalam Konteks Perhotelan
Sistem mendefinisikan dua metrik *churn* yang saling melengkapi:
1. **Pre-Arrival Booking Churn Rate (Kebocoran Sebelum Kedatangan):**
   $$\text{Pre-Arrival Churn Rate} = \frac{\text{Canceled} + \text{No-Show}}{\text{Total Bookings}} \times 100\%$$
   Nilai agregat dataset adalah **27,49%** (24.025 dari 87.396 reservasi).
2. **Post-Stay Non-Retention Churn Rate:**
   $$\text{Non-Retention Churn Rate} = 100\% - \text{Repeat Guest Rate}$$
   Nilai agregat adalah **96,09%** (karena hanya **3,91%** reservasi berasal dari tamu berulang).

#### C. Logika Perhitungan Customer Lifetime Value (LTV)
Dua ukuran nilai pelanggan dihitung untuk memisahkan performa kunjungan yang selesai dan ekspektasi nilai per reservasi masuk:
1. **Average Order Value (AOV):**
   $$\text{AOV}_P = \frac{\text{Realized Revenue}_P}{\text{Completed Stays}_P}$$
2. **Retention Multiplier ($K_{\text{ret}}$):** Menggunakan batas atas *repeat rate* $85\%$ agar pembagi tetap stabil secara matematis:
   $$K_{\text{ret}} = \frac{1}{1 - \min(\text{Repeat Rate}_P,\ 0.85)}$$
3. **Realized LTV per Completed Stay:**
   $$\text{Realized LTV}_P = \text{AOV}_P \times K_{\text{ret}}$$
4. **Expected Net LTV per Booking (Memperhitungkan Risiko Pembatalan):**
   $$\text{Expected Net LTV}_P = \left(\frac{\text{Realized Revenue}_P}{\text{Total Bookings}_P}\right) \times K_{\text{ret}}$$

Pada ambang batas $\ge 10$ reservasi (312 profil), hasil segmentasi menunjukkan:

| Segmen RFM | Jumlah Profil | Total Reservasi | Realized Revenue (\$) | Lost Revenue (\$) | Rata-Rata Cancel Churn | Rata-Rata Expected Net LTV (\$) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| **High-Value At-Risk** | 37 | 51.843 | \$12.237.027,18 | \$9.572.266,65 | 39,53% | \$241,07 |
| **Champions** | 50 | 23.737 | \$7.782.756,92 | \$981.354,28 | 7,33% | \$367,67 |
| **Loyal High-Value** | 34 | 3.923 | \$1.067.274,59 | \$78.147,33 | 4,94% | \$309,84 |
| **Hibernating / Low-Yield** | 128 | 2.286 | \$572.105,20 | \$231.717,84 | 17,50% | \$272,73 |
| **Core / Steady** | 34 | 1.782 | \$423.723,22 | \$57.501,83 | 8,43% | \$380,79 |
| **Recent Promising** | 16 | 557 | \$199.819,59 | \$20.454,51 | 7,23% | \$403,43 |
| **At-Risk (High Cancel)** | 13 | 1.428 | \$158.481,11 | \$448.229,76 | 48,70% | \$200,87 |

---

## BAB 4 — IMPLEMENTASI DASHBOARD STREAMLIT

### 4.1 Tampilan Antarmuka Dashboard

Dashboard **Hotel Insights: Business Intelligence Analytics Suite** dibangun menggunakan **Streamlit** dan **Plotly** dengan tata letak lebar (*wide layout*), palet warna korporat **Navy (`#192F49`)** dan **Crimson Red (`#C83E4D`)**, serta tipografi **Poppins**. Antarmuka terdiri atas 6 halaman utama pada *sidebar*:

1. **Executive Overview (RAG)** (`docs/images/01_executive_overview.png`): Menampilkan 9 kartu metrik (volume, pendapatan terealisasi, kerugian, serta 6 KPI berstatus RAG), *donut chart* pangsa hotel, *stacked bar* status reservasi, tabel ringkasan YoY (2015–2017), dan ringkasan *Action Titles*.
   **[Sisipkan Gambar: `docs/images/01_executive_overview.png`]**

2. **Booking & Seasonality** (`docs/images/03_booking_seasonality.png`): Menampilkan kurva musiman bulanan antar-tahun (2015–2017), perbandingan bulanan City vs Resort Hotel, distribusi jendela *lead time*, dan histogram durasi menginap (1–14 malam).
   **[Sisipkan Gambar: `docs/images/03_booking_seasonality.png`]**

3. **Revenue & Leakage** (`docs/images/04_revenue_leakage.png`): Memvisualisasikan perbandingan *Gross Booked Value* (\$34,46 juta), *Realized Revenue* (\$22,98 juta), dan *Lost Revenue* (\$11,48 juta), rincian per *market segment*, ADR musiman per tipe hotel, dan tren bulanan pendapatan bersih vs kerugian.
   **[Sisipkan Gambar: `docs/images/04_revenue_leakage.png`]**

4. **Cancellation & Churn Risk** (`docs/images/05_cancellation_churn.png`): Mendiagnosis eskalasi risiko pembatalan berdasarkan *lead time bucket*, peringkat risiko kanal distribusi, efek pengaman dari *special requests*, serta profil kebijakan deposit.
   **[Sisipkan Gambar: `docs/images/05_cancellation_churn.png`]**

5. **Customer Behavior & RFM** (`docs/images/06_customer_rfm_ltv.png`): Menyajikan *slider* ambang volume profil, distribusi segmen RFM, *bubble scatter* antara *Pre-Arrival Churn Rate* dan *Realized Revenue* (ukuran gelembung = *Expected Net LTV*), Top 10 negara asal, komposisi tamu, serta tabel RFM/LTV interaktif.
   **[Sisipkan Gambar: `docs/images/06_customer_rfm_ltv.png`]**

6. **Data Quality & Star Schema** (`docs/images/07_data_quality_star_schema.png`): Menampilkan metrik audit ETL, diagram alur 4 tahap, visualisasi interaktif Star Schema, *table inspector* langsung ke 7 berkas CSV Star Schema, tabel aturan threshold RAG aktif, dan matriks prioritas rekomendasi.
   **[Sisipkan Gambar: `docs/images/07_data_quality_star_schema.png`]**

---

### 4.2 Panduan Fitur Interaktif (KPI Card, Filter, dan Grafik Visualisasi)

| Elemen Antarmuka | Fungsi & Mekanisme Interaksi |
| :--- | :--- |
| **Sidebar Navigation & Metadata** | Berisi 6 tombol navigasi *workspace* beserta ringkasan sumber dataset aktif (`hotel_bookings_eda.csv`), total baris (87.396), periode (Jul 2015 – Aug 2017), dan arsitektur Star Schema. |
| **Panel Filter Global (4 Filter + 1 Toggle)** | Terletak di bagian atas seluruh halaman: **Hotel Type** (`All Hotels`, `City Hotel`, `Resort Hotel`), **Arrival Year** (`All Years`, `2015`, `2016`, `2017`), **Market Segment**, **Reservation Outcome** (`Check-Out`, `Canceled`, `No-Show`), serta checkbox **Exclude extreme ADR outliers (> \$500 / night)**. Perubahan filter langsung memperbarui seluruh KPI, badge RAG, grafik, dan *Action Title*. |
| **KPI Card dengan Badge Status RAG** | Setiap kartu menampilkan nilai metrik terkini, target ambang hijau, serta *pill badge* otomatis berwarna Hijau (`GREEN`), Oranye (`AMBER`), atau Merah (`RED`) sesuai definisi BAB 3.1. |
| **Action Banner Dinamis** | Kotak sorotan di bawah judul halaman yang merangkum temuan angka paling menonjol secara dinamis sesuai kombinasi filter yang sedang aktif. |
| **Grafik Interaktif Plotly** | Mendukung *hover tooltip* detail angka (volume, persentase, nominal dolar), *legend toggle*, dan *zoom/pan*. |
| **Slider RFM & Export CSV** | Pada halaman *Customer Behavior & RFM*, pengguna dapat mengatur batas minimum reservasi per profil (1–50) dan mengunduh tabel RFM/LTV maupun ringkasan YoY dalam format `.csv` melalui tombol `Download`. |
| **Star Schema Table Inspector** | Pada halaman *Data Quality & Star Schema*, pengguna dapat memilih salah satu dari 7 tabel Star Schema (`fact_hotel_bookings` dan 6 `dim_*`) untuk melihat pratinjau struktur kolom dan jumlah baris aktualnya. |

---

## BAB 5 — KEY INSIGHTS & REKOMENDASI BISNIS

### 5.1 Temuan Utama Berbasis Action Title

1. **Sepertiga Potensi Pendapatan Hotel (\$11,48 Juta atau 33,32%) Bocor Sebelum Tamu Tiba Akibat Tingkat Pembatalan 27,49%**  
   Dari total *Gross Booked Value* sebesar **\$34.461.003,11**, hanya **\$22.976.960,13 (66,68%)** yang terealisasi saat *Check-Out*, sementara **23.011 pembatalan (26,33%)** dan **1.014 *no-show* (1,16%)** menghapus \$11.484.042,98 pendapatan potensial (*Status RAG Revenue Capture: RED*). Tren tahunan juga menunjukkan eskalasi serius: pembatalan naik dari **20,31% (2015)** menjadi **26,44% (2016)** dan mencapai **31,91% (2017)** seiring kenaikan rata-rata ADR dari \$92,16 ke \$118,71.

2. **Kanal *Online TA* Menguasai 59,06% Volume Namun Memicu 80,92% Total Kerugian (\$9,29 Juta) dengan Retensi Hanya 1,12%**  
   Meskipun *Online TA* mendatangkan 51.618 reservasi, tingkat pembatalannya mencapai **35,35%**, lebih dari dua kali lipat kanal **Direct (14,72%)** dan hampir tiga kali lipat **Corporate (12,11%)**. Hal ini menyebabkan 37 kohort pada segmen RFM **`High-Value At-Risk`** (mayoritas *Online TA*) mencatat kerugian \$9,57 juta meskipun beromzet tertinggi (\$12,24 juta).

3. **Pemesanan Berjarak >180 Hari Memiliki Risiko Pembatalan 4,7× Lebih Tinggi (39,74%) Dibanding Pemesanan Jangka Pendek 0–7 Hari (8,43%)**  
   Risiko pembatalan meningkat konsisten seiring panjangnya *lead time*: `0–7 hari` (**8,43%**), `8–30 hari` (**25,37%**), `31–90 hari` (**32,01%**), `91–180 hari` (**34,98%**), dan `>180 hari` (**39,74%**). Selain itu, **City Hotel** berada dalam status **RED** pada 4 indikator sekaligus (30,04% pembatalan; 3,20% *repeat guest*), sementara pasar domestik **Portugal (PRT)** yang menyumbang 31,41% total reservasi mencatat pembatalan **35,66%** (jauh di atas `GBR` 19,03%, `FRA` 19,61%, dan `DEU` 19,55%).

4. **Tingkat Tamu Berulang Sangat Rendah (3,91% — Status RED), Namun Interaksi Pra-Kedatangan (*Special Requests*) Terbukti Menekan Pembatalan**  
   Secara keseluruhan, *Non-Retention Churn* mencapai **96,09%**. Namun pada sisi perilaku tamu, reservasi tanpa permintaan khusus (`0 special requests`) dibatalkan sebesar **33,20%**, turun signifikan menjadi **22,41%** (1 permintaan), **20,35%** (≥2 permintaan), dan **5,56%** (5 permintaan). Pada segmen bisnis, **Corporate** unggul dalam loyalitas (**34,31%** *repeat guest*) dan **Direct** mencatat retensi **6,59%**.

---

### 5.2 Rekomendasi Strategi Retensi dan Pertumbuhan Penjualan

| Prioritas | Program Strategis | Target Segmen & Masalah | Mekanisme Implementasi & Dampak Bisnis yang Diharapkan |
| :---: | :--- | :--- | :--- |
| **1** | **Skema Deposit Bertahap & Konfirmasi Otomatis Berbasis *Lead Time*** | Pemesanan *Online TA* dan pasar `PRT` dengan `lead_time > 90 hari` (risiko batal 34,98%–39,74%). | Terapkan kebijakan konfirmasi ulang otomatis H-30 dan H-14 sebelum kedatangan serta uang muka parsial (*partial refundable deposit*) untuk reservasi `>90 hari`, guna mempercepat pelepasan inventori kamar yang berpotensi dibatalkan. |
| **2** | **Program Konversi Tamu *Online TA* ke Kanal *Direct Loyalty*** | 37 profil **`High-Value At-Risk`** (*Online TA* dari `PRT`, `FRA`, `GBR`, `ESP`, `DEU`) dengan *repeat rate* 1,12%. | Berikan insentif khusus saat *Check-Out* (voucher diskon 10–15% kunjungan berikutnya, *free breakfast*, atau *late check-out* eksklusif pemesanan web resmi) untuk memindahkan tamu berulang dari OTA berbiaya komisi tinggi ke kanal **Direct** (tingkat batal hanya 14,72%). |
| **3** | **Otomasi *Pre-Stay Engagement* untuk Memicu *Special Requests*** | Tamu individu (`Transient`) dengan `0 special requests` (tingkat batal 33,20%). | Kirimkan survei personalisasi pra-kedatangan H-14 (pilihan lantai, bantal, parkir, antar-jemput, atau paket makan) sehingga tamu membangun keterikatan psikologis terhadap rencana menginap—meniru pola tamu dengan ≥2 permintaan khusus (tingkat batal 20,35%). |
| **4** | **Ekspansi Kontrak Korporat & Penetapan Harga Dinamis Musiman** | **City Hotel** pada *Off-Peak* (Nov–Mar, ADR rata-rata \$76,64) & *Peak* (Jul–Aug, ADR \$143,64, batal 32,00%). | Perluas kemitraan korporat (`Corporate`: batal hanya 12,11%, retensi 34,31%) untuk menstabilkan okupansi *Off-Peak/Shoulder* di City Hotel, serta gunakan probabilitas pembatalan historis per kanal untuk melakukan *controlled overbooking* saat *Peak Season*. |
