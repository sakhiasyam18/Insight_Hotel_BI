
import pandas as pd

# 1. Membaca dataset hasil cleaning
df = pd.read_csv(
    "02_DataCleaning/hotel_bookings_final.csv"
)

print("=" * 60)
print("DATA PREPARATION FOR EDA")
print("=" * 60)

# 2. Mengubah tipe data children menjadi integer
df["children"] = df["children"].astype("int64")

# 3. Mengubah tanggal menjadi datetime
df["reservation_status_date"] = pd.to_datetime(
    df["reservation_status_date"],
    errors="coerce"
)

# 4. Memeriksa tipe data setelah perubahan
print("\nTIPE DATA SETELAH PERUBAHAN:")
print(df[[
    "children",
    "reservation_status_date"
]].dtypes)

# 5. Memeriksa missing values
print("\nTOTAL MISSING VALUES:",
      df.isnull().sum().sum())

print("\nJUMLAH BARIS:", len(df))
print("JUMLAH KOLOM:", len(df.columns))

# 6. Menyimpan dataset untuk EDA
df.to_csv(
    "02_DataCleaning/hotel_bookings_eda.csv",
    index=False
)

print("\nDataset EDA berhasil disimpan!")