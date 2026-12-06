
import pandas as pd
import plotly.express as px

# Membaca dataset
df = pd.read_csv(
    "02_DataCleaning/hotel_bookings_eda.csv"
)

# Warna dashboard
colors = ["#477DAA", "#C5A46D"]

# =====================================
# 1. HOTEL DISTRIBUTION
# =====================================

hotel_counts = (
    df["hotel"]
    .value_counts()
    .reset_index()
)

hotel_counts.columns = ["Hotel", "Reservations"]

fig1 = px.pie(
    hotel_counts,
    names="Hotel",
    values="Reservations",
    hole=0.65,
    title="Hotel Distribution",
    color="Hotel",
    color_discrete_sequence=colors
)

fig1.update_traces(
    textposition="inside",
    textinfo="percent+label"
)

fig1.update_layout(
    template="plotly_white",
    title_x=0.5
)

fig1.write_html(
    "04_Dashboard/hotel_distribution.html"
)

# =====================================
# 2. RESERVATION STATUS
# =====================================

status_counts = (
    df.groupby(["hotel", "reservation_status"])
    .size()
    .reset_index(name="Reservations")
)

fig2 = px.bar(
    status_counts,
    x="hotel",
    y="Reservations",
    color="reservation_status",
    barmode="stack",
    title="Reservation Status by Hotel",
    labels={
        "hotel": "Hotel Type",
        "Reservations": "Number of Reservations",
        "reservation_status": "Reservation Status"
    },
    color_discrete_sequence=[
        "#477DAA",
        "#C5A46D",
        "#A7B2C1"
    ]
)

fig2.update_layout(
    template="plotly_white",
    title_x=0.5
)

fig2.write_html(
    "04_Dashboard/reservation_status.html"
)

print("Kedua visualisasi berhasil dibuat!")
print("1. 04_Dashboard/hotel_distribution.html")
print("2. 04_Dashboard/reservation_status.html")
