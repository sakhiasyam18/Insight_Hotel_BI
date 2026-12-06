
import pandas as pd

# 1. Membaca dataset hasil cleaning
df = pd.read_csv(
    "02_DataCleaning/hotel_bookings_cleaned.csv"
)

print("=" * 60)
print("DATA VALIDATION")
print("=" * 60)

# 2. Memeriksa nilai minimum dan maksimum
columns_to_check = [
    "lead_time",
    "stays_in_weekend_nights",
    "stays_in_week_nights",
    "adults",
    "children",
    "babies",
    "adr",
    "previous_cancellations",
    "booking_changes",
    "days_in_waiting_list",
    "total_of_special_requests"
]

print("\nMINIMUM DAN MAKSIMUM SETIAP KOLOM:")
print(df[columns_to_check].agg(["min", "max"]).T)

# 3. Menghitung nilai negatif
print("\nJUMLAH NILAI NEGATIF:")
for col in columns_to_check:
    jumlah = (df[col] < 0).sum()
    if jumlah > 0:
        print(f"{col}: {jumlah}")

# 4. Memeriksa nilai adr ekstrem
print("\nSTATISTIK ADR:")
print(df["adr"].describe())

# 5. Memeriksa jumlah tamu
print("\nDATA JUMLAH TAMU:")
print(
    df[["adults", "children", "babies"]]
    .describe()
)

print("\nVALIDASI SELESAI")
