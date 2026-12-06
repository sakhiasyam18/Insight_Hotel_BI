
import pandas as pd

# Membaca dataset final
df = pd.read_csv(
    "02_DataCleaning/hotel_bookings_final.csv"
)

print("=" * 60)
print("FINAL DATA QUALITY CHECK")
print("=" * 60)

# 1. Ukuran dataset
print("\n1. UKURAN DATASET")
print("Baris:", df.shape[0])
print("Kolom:", df.shape[1])

# 2. Missing values
print("\n2. MISSING VALUES")
print("Total:", df.isnull().sum().sum())

# 3. Duplikasi
print("\n3. DUPLICATE ROWS")
print("Total:", df.duplicated().sum())

# 4. ADR negatif
print("\n4. ADR NEGATIF")
print("Total:", (df["adr"] < 0).sum())

# 5. Penanda ADR ekstrem
print("\n5. ADR EXTREME FLAG")
print(df["adr_extreme_flag"].value_counts())

# 6. Tipe data
print("\n6. DATA TYPES")
print(df.dtypes)

# 7. Memeriksa lokasi missing values
print("\n7. LOKASI MISSING VALUES")
print(df.isnull().sum()[df.isnull().sum() > 0])

# 8. Memeriksa tipe data children
print("\n8. TIPE DATA CHILDREN")
print(df["children"].dtype)

print("\nFINAL CHECK SELESAI")
