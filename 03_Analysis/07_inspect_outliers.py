
import pandas as pd

# Membaca dataset hasil cleaning
df = pd.read_csv(
    "02_DataCleaning/hotel_bookings_cleaned.csv"
)

# Menampilkan baris dengan ADR negatif
print("=" * 60)
print("1. DATA DENGAN ADR NEGATIF")
print("=" * 60)

adr_negative = df[df["adr"] < 0]

print("Jumlah data:", len(adr_negative))
print(adr_negative.to_string())

# Menampilkan 10 ADR tertinggi
print("\n" + "=" * 60)
print("2. 10 DATA DENGAN ADR TERTINGGI")
print("=" * 60)

adr_high = df.nlargest(10, "adr")

print(
    adr_high[
        ["hotel", "adr", "adults", "children",
         "babies", "stays_in_weekend_nights",
         "stays_in_week_nights", "market_segment"]
    ].to_string()
)

# Menampilkan data dengan jumlah dewasa di atas 10
print("\n" + "=" * 60)
print("3. DATA DENGAN JUMLAH ADULTS DI ATAS 10")
print("=" * 60)

adults_high = df[df["adults"] > 10]

print("Jumlah data:", len(adults_high))
print(
    adults_high[
        ["hotel", "adults", "children", "babies",
         "adr", "market_segment", "customer_type"]
    ].to_string()
)

print("\nINSPEKSI SELESAI")