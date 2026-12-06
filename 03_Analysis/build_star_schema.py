"""
Unified ETL & Star Schema Builder for Hotel Insights BI.

Transforms the raw Hotel Booking Demand dataset (`01_Dataset/hotel_bookings.csv`)
through documented data-cleaning stages and materializes a Kimball-style Star
Schema (`02_DataCleaning/star_schema/`) alongside a machine-readable data
quality audit (`data_quality_audit.json`).
"""

from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_PATH = BASE_DIR / "01_Dataset" / "hotel_bookings.csv"
EDA_PATH = BASE_DIR / "02_DataCleaning" / "hotel_bookings_eda.csv"
STAR_DIR = BASE_DIR / "02_DataCleaning" / "star_schema"

MONTH_MAP = {
    "January": 1,
    "February": 2,
    "March": 3,
    "April": 4,
    "May": 5,
    "June": 6,
    "July": 7,
    "August": 8,
    "September": 9,
    "October": 10,
    "November": 11,
    "December": 12,
}


def classify_season(month_num: int) -> str:
    """Group arrival months into hospitality demand seasons."""
    if month_num in (7, 8):
        return "Peak Season (Jul-Aug)"
    if month_num in (4, 5, 6, 9, 10):
        return "Shoulder Season (Apr-Jun, Sep-Oct)"
    return "Off-Peak Season (Nov-Mar)"


def classify_guest_party(row: pd.Series) -> str:
    """Derive guest party composition label from adult/children/baby counts."""
    total_guests = int(row["total_guests"])
    adults = int(row["adults"])
    kids = int(row["children"]) + int(row["babies"])
    if total_guests == 0:
        return "Unspecified (0 Guests)"
    if kids > 0:
        return "Family"
    if adults == 1:
        return "Solo"
    if adults == 2:
        return "Couple"
    return "Group (3+ Adults)"


def build_dimension(
    df: pd.DataFrame, cols: list[str], key_name: str
) -> tuple[pd.DataFrame, np.ndarray]:
    """Create a surrogate-key dimension table and return its aligned key array."""
    dim = df[cols].drop_duplicates().sort_values(cols).reset_index(drop=True)
    dim.insert(0, key_name, np.arange(1, len(dim) + 1, dtype=np.int64))
    merged = df[cols].merge(dim, on=cols, how="left")
    return dim, merged[key_name].to_numpy(dtype=np.int64)


def run_etl_and_star_schema(refresh_eda: bool = False) -> dict:
    """Execute full ETL pipeline and export Star Schema tables + audit report."""
    if not RAW_PATH.exists():
        raise FileNotFoundError(f"Raw dataset not found at: {RAW_PATH}")

    STAR_DIR.mkdir(parents=True, exist_ok=True)

    # 1. EXTRACT
    raw_df = pd.read_csv(RAW_PATH)
    raw_rows, raw_cols = raw_df.shape
    raw_duplicates = int(raw_df.duplicated().sum())
    raw_missing_by_col = {
        k: int(v) for k, v in raw_df.isnull().sum().items() if int(v) > 0
    }
    raw_negative_adr = int((raw_df["adr"] < 0).sum())

    # 2. TRANSFORM - DEDUPLICATION
    df = raw_df.drop_duplicates(keep="first").reset_index(drop=True)
    dedup_rows = len(df)
    dedup_missing_by_col = {
        k: int(v) for k, v in df.isnull().sum().items() if int(v) > 0
    }

    # 3. TRANSFORM - MISSING VALUE IMPUTATION & INVALID/OUTLIER HANDLING
    df["company"] = df["company"].fillna("Unknown").astype(str)
    df["agent"] = df["agent"].fillna("Unknown").astype(str)
    df["country"] = df["country"].fillna("Unknown").astype(str)
    df["children"] = df["children"].fillna(0).astype("int64")

    df.loc[df["adr"] < 0, "adr"] = np.nan
    df["adr_extreme_flag"] = df["adr"] > 500
    df["reservation_status_date"] = pd.to_datetime(
        df["reservation_status_date"], errors="coerce"
    )

    if refresh_eda or not EDA_PATH.exists():
        eda_export = df.copy()
        eda_export["reservation_status_date"] = eda_export[
            "reservation_status_date"
        ].dt.strftime("%Y-%m-%d")
        eda_export.to_csv(EDA_PATH, index=False)

    # 4. ENRICHMENT FOR STAR SCHEMA
    df["arrival_month_num"] = df["arrival_date_month"].map(MONTH_MAP).astype("int64")
    df["arrival_date"] = pd.to_datetime(
        dict(
            year=df["arrival_date_year"],
            month=df["arrival_month_num"],
            day=df["arrival_date_day_of_month"],
        )
    )
    df["total_nights"] = (
        df["stays_in_weekend_nights"] + df["stays_in_week_nights"]
    ).astype("int64")
    df["total_guests"] = (
        df["adults"] + df["children"] + df["babies"]
    ).astype("int64")
    df["gross_revenue"] = (df["adr"].fillna(0.0) * df["total_nights"]).round(2)
    df["realized_revenue"] = np.where(
        df["reservation_status"] == "Check-Out", df["gross_revenue"], 0.0
    ).round(2)
    df["lost_revenue"] = np.where(
        df["is_canceled"] == 1, df["gross_revenue"], 0.0
    ).round(2)

    # Dimension helper columns
    df["hotel_category"] = np.where(
        df["hotel"] == "City Hotel", "Urban Business", "Leisure Resort"
    )
    df["date_key"] = df["arrival_date"].dt.strftime("%Y%m%d").astype("int64")
    df["full_date"] = df["arrival_date"].dt.strftime("%Y-%m-%d")
    df["year"] = df["arrival_date"].dt.year.astype("int64")
    df["quarter"] = ("Q" + df["arrival_date"].dt.quarter.astype(str))
    df["month_num"] = df["arrival_month_num"]
    df["month_name"] = df["arrival_date_month"]
    df["week_number"] = df["arrival_date_week_number"].astype("int64")
    df["day_of_month"] = df["arrival_date_day_of_month"].astype("int64")
    df["day_of_week"] = df["arrival_date"].dt.day_name()
    df["season_tier"] = df["month_num"].map(classify_season)

    df["guest_party_type"] = df.apply(classify_guest_party, axis=1)
    df["is_room_changed"] = (
        df["reserved_room_type"] != df["assigned_room_type"]
    ).astype(bool)
    df["outcome_group"] = np.where(
        df["reservation_status"] == "Check-Out",
        "Realized Stay",
        "Pre-Arrival Loss",
    )

    # 5. BUILD STAR SCHEMA DIMENSIONS
    dim_hotel, df["hotel_key"] = build_dimension(
        df, ["hotel", "hotel_category"], "hotel_key"
    )
    dim_hotel = dim_hotel.rename(columns={"hotel": "hotel_name"})

    date_cols = [
        "date_key",
        "full_date",
        "year",
        "quarter",
        "month_num",
        "month_name",
        "week_number",
        "day_of_month",
        "day_of_week",
        "season_tier",
    ]
    dim_date = (
        df[date_cols]
        .drop_duplicates(subset=["date_key"])
        .sort_values("date_key")
        .reset_index(drop=True)
    )

    dim_market, df["market_key"] = build_dimension(
        df,
        ["market_segment", "distribution_channel", "deposit_type", "agent", "company"],
        "market_key",
    )

    dim_customer, df["customer_profile_key"] = build_dimension(
        df,
        ["country", "customer_type", "is_repeated_guest", "meal", "guest_party_type"],
        "customer_profile_key",
    )

    dim_room, df["room_key"] = build_dimension(
        df,
        ["reserved_room_type", "assigned_room_type", "is_room_changed"],
        "room_key",
    )

    dim_status, df["status_key"] = build_dimension(
        df,
        ["reservation_status", "is_canceled", "outcome_group"],
        "status_key",
    )

    # 6. BUILD FACT TABLE
    fact_df = pd.DataFrame(
        {
            "booking_key": np.arange(1, len(df) + 1, dtype=np.int64),
            "hotel_key": df["hotel_key"],
            "date_key": df["date_key"],
            "market_key": df["market_key"],
            "customer_profile_key": df["customer_profile_key"],
            "room_key": df["room_key"],
            "status_key": df["status_key"],
            "reservation_status_date": df["reservation_status_date"].dt.strftime(
                "%Y-%m-%d"
            ),
            "is_canceled": df["is_canceled"].astype("int64"),
            "lead_time": df["lead_time"].astype("int64"),
            "stays_in_weekend_nights": df["stays_in_weekend_nights"].astype("int64"),
            "stays_in_week_nights": df["stays_in_week_nights"].astype("int64"),
            "total_nights": df["total_nights"],
            "adults": df["adults"].astype("int64"),
            "children": df["children"].astype("int64"),
            "babies": df["babies"].astype("int64"),
            "total_guests": df["total_guests"],
            "adr": df["adr"],
            "gross_revenue": df["gross_revenue"],
            "realized_revenue": df["realized_revenue"],
            "lost_revenue": df["lost_revenue"],
            "booking_changes": df["booking_changes"].astype("int64"),
            "days_in_waiting_list": df["days_in_waiting_list"].astype("int64"),
            "required_car_parking_spaces": df["required_car_parking_spaces"].astype(
                "int64"
            ),
            "total_of_special_requests": df["total_of_special_requests"].astype(
                "int64"
            ),
            "previous_cancellations": df["previous_cancellations"].astype("int64"),
            "previous_bookings_not_canceled": df[
                "previous_bookings_not_canceled"
            ].astype("int64"),
            "adr_extreme_flag": df["adr_extreme_flag"].astype(bool),
        }
    )

    # 7. LOAD / EXPORT STAR SCHEMA CSVs
    tables = {
        "fact_hotel_bookings": fact_df,
        "dim_hotel": dim_hotel,
        "dim_date": dim_date,
        "dim_market_channel": dim_market,
        "dim_customer_profile": dim_customer,
        "dim_room": dim_room,
        "dim_reservation_status": dim_status,
    }
    for name, table in tables.items():
        table.to_csv(STAR_DIR / f"{name}.csv", index=False)

    # Check foreign-key referential integrity across every dimension
    fk_checks = {
        "hotel_key": set(dim_hotel["hotel_key"]),
        "date_key": set(dim_date["date_key"]),
        "market_key": set(dim_market["market_key"]),
        "customer_profile_key": set(dim_customer["customer_profile_key"]),
        "room_key": set(dim_room["room_key"]),
        "status_key": set(dim_status["status_key"]),
    }
    fk_integrity_ok = bool(
        all(
            fact_df[col].notnull().all() and set(fact_df[col].unique()).issubset(valid_keys)
            for col, valid_keys in fk_checks.items()
        )
    )

    # 8. WRITE AUDIT METADATA
    audit = {
        "raw_rows": raw_rows,
        "raw_cols": raw_cols,
        "duplicates_removed": raw_duplicates,
        "deduplicated_rows": dedup_rows,
        "duplicate_rate_pct": round(raw_duplicates / raw_rows * 100, 2),
        "raw_missing_by_col": raw_missing_by_col,
        "dedup_missing_by_col": dedup_missing_by_col,
        "negative_adr_converted_to_nan": raw_negative_adr,
        "extreme_adr_over_500_flagged": int(df["adr_extreme_flag"].sum()),
        "zero_night_bookings": int((df["total_nights"] == 0).sum()),
        "zero_guest_bookings": int((df["total_guests"] == 0).sum()),
        "final_clean_rows": int(len(fact_df)),
        "eda_clean_cols": 33,
        "fact_table_cols": int(len(fact_df.columns)),
        "arrival_date_min": str(df["arrival_date"].min().date()),
        "arrival_date_max": str(df["arrival_date"].max().date()),
        "status_date_min": str(df["reservation_status_date"].min().date()),
        "status_date_max": str(df["reservation_status_date"].max().date()),
        "star_schema_tables": {name: int(len(tbl)) for name, tbl in tables.items()},
        "fk_integrity_ok": fk_integrity_ok,
    }

    with open(STAR_DIR / "data_quality_audit.json", "w", encoding="utf-8") as f:
        json.dump(audit, f, indent=2)

    return audit


if __name__ == "__main__":
    result = run_etl_and_star_schema(refresh_eda=False)
    print("ETL & Star Schema generation complete:")
    print(json.dumps(result, indent=2))
