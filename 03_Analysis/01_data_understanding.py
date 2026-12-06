
import pandas as pd
import os

# Lokasi dataset
file_path = os.path.join(
    "01_Dataset",
    "hotel_bookings.csv"
)

# Membaca dataset
df = pd.read_csv(file_path)

print("=" * 50)
print("HOTEL BOOKING DATASET - DATA UNDERSTANDING")
print("=" * 50)

# 1. Dimensi dataset
print("\n1. DIMENSI DATASET")
print("Jumlah baris dan kolom:", df.shape)

# 2. Informasi kolom
print("\n2. INFORMASI DATASET")
df.info()

# 3. Missing values
print("\n3. MISSING VALUES")
missing = df.isnull().sum()
missing = missing[missing > 0].sort_values(ascending=False)
print(missing)

# 4. Jumlah duplikat
print("\n4. DUPLIKASI DATA")
print("Jumlah baris duplikat:", df.duplicated().sum())

# 5. Statistik deskriptif
print("\n5. STATISTIK DESKRIPTIF")
print(df.describe(include="all").T)

# 6. Distribusi jenis hotel
print("\n6. DISTRIBUSI JENIS HOTEL")
print(df["hotel"].value_counts())

# 7. Distribusi status reservasi
print("\n7. DISTRIBUSI STATUS RESERVASI")
print(df["reservation_status"].value_counts())

print("\nPemeriksaan dataset selesai.")
