
import pandas as pd

# Membaca dataset hasil deduplikasi
df = pd.read_csv(
    "02_DataCleaning/hotel_bookings_deduplicated.csv"
)

print("=" * 55)
print("MISSING VALUES ANALYSIS")
print("=" * 55)

# Menghitung missing values
missing = pd.DataFrame({
    "Jumlah Missing": df.isnull().sum(),
    "Persentase (%)": (
        df.isnull().sum() / len(df) * 100
    ).round(2)
})

# Menampilkan kolom yang memiliki missing values
missing = missing[missing["Jumlah Missing"] > 0]
missing = missing.sort_values(
    by="Jumlah Missing",
    ascending=False
)

print("\nMISSING VALUES SETELAH DEDUPLIKASI:")
print(missing)

print("\nTOTAL MISSING VALUES:",
      df.isnull().sum().sum())
