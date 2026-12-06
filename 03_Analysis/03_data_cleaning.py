import pandas as pd

# 1. Membaca dataset awal
df = pd.read_csv("01_Dataset/hotel_bookings.csv")

print("DATA SEBELUM CLEANING")
print("Jumlah baris:", len(df))

# 2. Menghapus duplikasi identik
df_clean = df.drop_duplicates(keep="first")

print("\nDATA SETELAH MENGHAPUS DUPLIKAT")
print("Jumlah baris:", len(df_clean))
print("Jumlah duplikat tersisa:", df_clean.duplicated().sum())

# 3. Menyimpan hasil
df_clean.to_csv(
    "02_DataCleaning/hotel_bookings_deduplicated.csv",
    index=False
)

print("\nDataset berhasil disimpan!")