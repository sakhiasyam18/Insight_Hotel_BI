
import pandas as pd

# 1. Membaca dataset
df = pd.read_csv(
    "02_DataCleaning/hotel_bookings_cleaned.csv"
)

print("=" * 60)
print("HANDLING INVALID VALUES")
print("=" * 60)

# 2. Menghitung ADR negatif sebelum penanganan
negative_adr = (df["adr"] < 0).sum()

print("\nADR NEGATIF SEBELUM PENANGANAN:",
      negative_adr)

# 3. Mengubah ADR negatif menjadi NaN
df.loc[df["adr"] < 0, "adr"] = float("nan")

# 4. Menandai ADR ekstrem
df["adr_extreme_flag"] = df["adr"] > 500

print("\nADR EKSTREM DI ATAS 500:",
      df["adr_extreme_flag"].sum())

# 5. Memeriksa hasil
print("\nADR NEGATIF SETELAH PENANGANAN:",
      (df["adr"] < 0).sum())

print("\nJUMLAH DATA:",
      len(df))

print("\nJUMLAH KOLOM:",
      len(df.columns))

# 6. Menyimpan dataset
df.to_csv(
    "02_DataCleaning/hotel_bookings_final.csv",
    index=False
)

print("\nDataset berhasil disimpan!")
