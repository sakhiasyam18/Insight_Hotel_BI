
import pandas as pd

# 1. Membaca dataset
df = pd.read_csv(
    "02_DataCleaning/hotel_bookings_eda.csv"
)

print("=" * 60)
print("BUSINESS OVERVIEW ANALYSIS")
print("=" * 60)

# 2. Total reservasi
print("\n1. TOTAL RESERVASI")
print(f"{len(df):,}")

# 3. Distribusi jenis hotel
print("\n2. DISTRIBUSI JENIS HOTEL")
hotel_distribution = df["hotel"].value_counts()

hotel_percentage = (
    df["hotel"].value_counts(normalize=True) * 100
).round(2)

hotel_summary = pd.DataFrame({
    "Jumlah Reservasi": hotel_distribution,
    "Persentase (%)": hotel_percentage
})

print(hotel_summary)

# 4. Distribusi status reservasi
print("\n3. DISTRIBUSI STATUS RESERVASI")
status_distribution = df["reservation_status"].value_counts()

status_percentage = (
    df["reservation_status"].value_counts(normalize=True) * 100
).round(2)

status_summary = pd.DataFrame({
    "Jumlah Reservasi": status_distribution,
    "Persentase (%)": status_percentage
})

print(status_summary)

# 5. Distribusi status berdasarkan jenis hotel
print("\n4. STATUS RESERVASI BERDASARKAN HOTEL")
print(
    pd.crosstab(
        df["hotel"],
        df["reservation_status"]
    )
)

print("\nBUSINESS OVERVIEW SELESAI")
