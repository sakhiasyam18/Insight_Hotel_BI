
import pandas as pd

df = pd.read_csv("01_Dataset/hotel_bookings.csv")

print("=" * 55)
print("DUPLICATE DATA ANALYSIS")
print("=" * 55)

# Menghitung jumlah duplikasi
duplicate_count = df.duplicated().sum()

print("\nTotal baris duplikat:", duplicate_count)
print("Persentase duplikasi:",
      round(duplicate_count / len(df) * 100, 2), "%")

# Mengambil seluruh baris duplikat
duplicates = df[df.duplicated(keep=False)]

print("\nJumlah baris dalam kelompok duplikat:",
      len(duplicates))

# Melihat 10 contoh kelompok duplikat
print("\nCONTOH DATA DUPLIKAT:")
print(duplicates.head(10).to_string(index=False))

# Menyimpan hasil pemeriksaan
duplicates.to_csv(
    "03_Analysis/duplicate_records.csv",
    index=False
)

print("\nHasil pemeriksaan disimpan.")

print("\nFREKUENSI DATA DUPLIKAT:")

duplicate_frequency = (
    df.groupby(list(df.columns), dropna=False)
    .size()
    .reset_index(name="jumlah_kemunculan")
)

duplicate_frequency = duplicate_frequency[
    duplicate_frequency["jumlah_kemunculan"] > 1
]

print(
    duplicate_frequency["jumlah_kemunculan"]
    .value_counts()
    .sort_index()
)

print("\n10 KELOMPOK DUPLIKAT TERBANYAK:")
print(
    duplicate_frequency
    .sort_values("jumlah_kemunculan", ascending=False)
    .head(10)
    .to_string(index=False)
)

print("\nTOTAL BARIS DALAM KELOMPOK DUPLIKAT:",
      duplicate_frequency["jumlah_kemunculan"].sum())

print("TOTAL BARIS DUPLIKAT SETELAH KEMUNCULAN PERTAMA:",
      (duplicate_frequency["jumlah_kemunculan"] - 1).sum())