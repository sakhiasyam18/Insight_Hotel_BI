
import pandas as pd

# 1. Membaca dataset hasil deduplikasi
df = pd.read_csv(
    "02_DataCleaning/hotel_bookings_deduplicated.csv"
)

print("=" * 55)
print("MISSING VALUES HANDLING")
print("=" * 55)

# 2. Menangani missing values
df["company"] = df["company"].fillna("Unknown")
df["agent"] = df["agent"].fillna("Unknown")
df["country"] = df["country"].fillna("Unknown")
df["children"] = df["children"].fillna(0)

# 3. Memeriksa kembali missing values
print("\nMISSING VALUES SETELAH PENANGANAN:")
print(df.isnull().sum()[df.isnull().sum() > 0])

print("\nTOTAL MISSING VALUES:",
      df.isnull().sum().sum())

# 4. Menyimpan dataset
df.to_csv(
    "02_DataCleaning/hotel_bookings_cleaned.csv",
    index=False
)

print("\nDataset berhasil disimpan!")
print("Jumlah baris:", len(df))
print("Jumlah kolom:", len(df.columns))
