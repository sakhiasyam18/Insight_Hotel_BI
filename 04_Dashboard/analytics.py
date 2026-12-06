"""
Analytical Engine for Hotel Insights BI Dashboard.

Centralizes:
- Design palette and RAG semantic colors
- Data preparation and derived business columns
- KPI definitions & Red-Amber-Green (RAG) threshold evaluation
- Profile-level RFM segmentation, Churn Rate, and Customer Lifetime Value (LTV)
- Dynamic Action Title & insight generators calibrated to the active filter slice
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

# =========================================================
# 1. DESIGN SYSTEM & PALETTE
# =========================================================

NAVY = "#192F49"
NAVY_LIGHT = "#263F5B"
RED = "#C83E4D"
RED_DARK = "#A92F3D"
RED_LIGHT = "#E47780"
PINK_LIGHT = "#F5D5D8"
GRAY = "#8A98A9"
LIGHT_BG = "#F4F6F9"
WHITE = "#FFFFFF"
TEXT = "#26364A"

RAG_GREEN = "#1F8A5B"
RAG_GREEN_BG = "#E8F6EF"
RAG_AMBER = "#D9822B"
RAG_AMBER_BG = "#FEF3E2"
RAG_RED = "#C83E4D"
RAG_RED_BG = "#FCEBEC"

CHART_COLORS = [
    RED,
    NAVY,
    RED_LIGHT,
    GRAY,
    PINK_LIGHT,
    NAVY_LIGHT,
]

MONTH_ORDER = [
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
]
MONTH_MAP = {m: idx + 1 for idx, m in enumerate(MONTH_ORDER)}
LEAD_BUCKET_ORDER = ["0-7 Days", "8-30 Days", "31-90 Days", "91-180 Days", "180+ Days"]

# =========================================================
# 2. KPI & RAG THRESHOLD CATALOG (ALIGNED WITH BAB 3.1)
# =========================================================

KPI_CATALOG = [
    {
        "key": "cancellation_rate",
        "name": "Cancellation Rate",
        "formula": "(SUM(is_canceled) / COUNT(booking_key)) × 100%",
        "green_rule": "< 20.0%",
        "amber_rule": "20.0% – 30.0%",
        "red_rule": "> 30.0%",
        "direction": "lower",
        "green_max": 20.0,
        "amber_max": 30.0,
        "unit": "%",
        "description": "Pre-arrival attrition measuring share of bookings canceled or no-show.",
    },
    {
        "key": "realization_rate",
        "name": "Booking Realization Rate",
        "formula": "(COUNT(reservation_status = 'Check-Out') / COUNT(booking_key)) × 100%",
        "green_rule": ">= 80.0%",
        "amber_rule": "70.0% – 79.9%",
        "red_rule": "< 70.0%",
        "direction": "higher",
        "green_min": 80.0,
        "amber_min": 70.0,
        "unit": "%",
        "description": "Share of gross reservations that convert into completed guest stays.",
    },
    {
        "key": "repeat_guest_rate",
        "name": "Repeat Guest Rate",
        "formula": "(SUM(is_repeated_guest) / COUNT(booking_key)) × 100%",
        "green_rule": ">= 8.0%",
        "amber_rule": "4.0% – 7.99%",
        "red_rule": "< 4.0%",
        "direction": "higher",
        "green_min": 8.0,
        "amber_min": 4.0,
        "unit": "%",
        "description": "Customer retention indicator tracking returning guest bookings.",
    },
    {
        "key": "avg_adr",
        "name": "Realized ADR",
        "formula": "AVG(adr) WHERE reservation_status = 'Check-Out' AND adr >= 0",
        "green_rule": ">= $110.00",
        "amber_rule": "$90.00 – $109.99",
        "red_rule": "< $90.00",
        "direction": "higher",
        "green_min": 110.0,
        "amber_min": 90.0,
        "unit": "$",
        "description": "Average Daily Rate earned on completed stays.",
    },
    {
        "key": "revenue_capture_ratio",
        "name": "Revenue Capture Ratio",
        "formula": "(SUM(realized_revenue) / SUM(gross_revenue)) × 100%",
        "green_rule": ">= 80.0%",
        "amber_rule": "70.0% – 79.9%",
        "red_rule": "< 70.0%",
        "direction": "higher",
        "green_min": 80.0,
        "amber_min": 70.0,
        "unit": "%",
        "description": "Proportion of gross booked room revenue actually realized after cancellations.",
    },
    {
        "key": "noshow_rate",
        "name": "No-Show Rate",
        "formula": "(COUNT(reservation_status = 'No-Show') / COUNT(booking_key)) × 100%",
        "green_rule": "< 1.0%",
        "amber_rule": "1.0% – 2.0%",
        "red_rule": "> 2.0%",
        "direction": "lower",
        "green_max": 1.0,
        "amber_max": 2.0,
        "unit": "%",
        "description": "Unannounced non-arrivals that prevent timely room inventory resale.",
    },
]


# =========================================================
# 3. DATA LOADING & FEATURE PREPARATION
# =========================================================

def classify_season(month_num: int) -> str:
    if month_num in (7, 8):
        return "Peak Season (Jul-Aug)"
    if month_num in (4, 5, 6, 9, 10):
        return "Shoulder Season (Apr-Jun, Sep-Oct)"
    return "Off-Peak Season (Nov-Mar)"


def prepare_analytical_df(raw_df: pd.DataFrame) -> pd.DataFrame:
    """Enrich cleaned hotel booking records with analytical BI features."""
    df = raw_df.copy()

    if "reservation_status_date" in df.columns:
        df["reservation_status_date"] = pd.to_datetime(
            df["reservation_status_date"], errors="coerce"
        )

    if "children" in df.columns:
        df["children"] = pd.to_numeric(df["children"], errors="coerce").fillna(0).astype("int64")

    if "adr" in df.columns:
        df["adr"] = pd.to_numeric(df["adr"], errors="coerce")

    if "adr_extreme_flag" not in df.columns:
        df["adr_extreme_flag"] = df["adr"] > 500

    df["arrival_month_num"] = df["arrival_date_month"].map(MONTH_MAP).astype("int64")
    df["arrival_date"] = pd.to_datetime(
        dict(
            year=df["arrival_date_year"],
            month=df["arrival_month_num"],
            day=df["arrival_date_day_of_month"],
        ),
        errors="coerce",
    )
    df["arrival_year_month"] = df["arrival_date"].dt.to_period("M").astype(str)
    df["arrival_quarter"] = "Q" + df["arrival_date"].dt.quarter.astype(str)
    df["season_tier"] = df["arrival_month_num"].map(classify_season)

    df["total_nights"] = (
        df["stays_in_weekend_nights"] + df["stays_in_week_nights"]
    ).astype("int64")
    df["total_guests"] = (
        df["adults"] + df["children"] + df["babies"]
    ).astype("int64")

    df["gross_revenue"] = df["adr"].fillna(0.0) * df["total_nights"]
    df["realized_revenue"] = np.where(
        df["reservation_status"] == "Check-Out", df["gross_revenue"], 0.0
    )
    df["lost_revenue"] = np.where(
        df["is_canceled"] == 1, df["gross_revenue"], 0.0
    )
    df["estimated_revenue"] = df["gross_revenue"]

    df["lead_bucket"] = pd.cut(
        df["lead_time"],
        bins=[-1, 7, 30, 90, 180, 10000],
        labels=LEAD_BUCKET_ORDER,
    )
    df["is_room_changed"] = df["reserved_room_type"] != df["assigned_room_type"]

    kids = df["children"] + df["babies"]
    conditions = [
        df["total_guests"] == 0,
        kids > 0,
        df["adults"] == 1,
        df["adults"] == 2,
    ]
    choices = ["Unspecified (0 Guests)", "Family", "Solo", "Couple"]
    df["guest_party_type"] = np.select(conditions, choices, default="Group (3+ Adults)")

    return df


def load_star_schema_metadata(base_dir: Path) -> tuple[dict | None, dict[str, pd.DataFrame]]:
    """Load data_quality_audit.json and dimension sample schemas if available."""
    star_dir = base_dir / "02_DataCleaning" / "star_schema"
    audit_path = star_dir / "data_quality_audit.json"
    audit = None
    if audit_path.exists():
        with open(audit_path, "r", encoding="utf-8") as f:
            audit = json.load(f)

    previews: dict[str, pd.DataFrame] = {}
    if star_dir.exists():
        for csv_path in sorted(star_dir.glob("*.csv")):
            previews[csv_path.stem] = pd.read_csv(csv_path, nrows=8)
    return audit, previews


# =========================================================
# 4. KPI RAG EVALUATION
# =========================================================

def _rag_status(value: float, rule: dict[str, Any]) -> tuple[str, str, str]:
    if pd.isna(value):
        return "NO DATA", GRAY, LIGHT_BG

    if rule["direction"] == "lower":
        if value < rule["green_max"]:
            return "GREEN", RAG_GREEN, RAG_GREEN_BG
        if value <= rule["amber_max"]:
            return "AMBER", RAG_AMBER, RAG_AMBER_BG
        return "RED", RAG_RED, RAG_RED_BG

    if value >= rule["green_min"]:
        return "GREEN", RAG_GREEN, RAG_GREEN_BG
    if value >= rule["amber_min"]:
        return "AMBER", RAG_AMBER, RAG_AMBER_BG
    return "RED", RAG_RED, RAG_RED_BG


def evaluate_kpis(df: pd.DataFrame) -> list[dict[str, Any]]:
    """Evaluate all RAG KPIs against the current filtered DataFrame."""
    total = len(df)
    if total == 0:
        return []

    canceled = int(df["is_canceled"].sum())
    checked_out_mask = df["reservation_status"] == "Check-Out"
    noshow_mask = df["reservation_status"] == "No-Show"

    valid_completed = df[
        checked_out_mask & df["adr"].notna() & (df["adr"] >= 0) & (df["total_nights"] > 0)
    ]

    gross_sum = float(df["gross_revenue"].sum())
    realized_sum = float(df["realized_revenue"].sum())

    metrics_map = {
        "cancellation_rate": canceled / total * 100.0,
        "realization_rate": checked_out_mask.mean() * 100.0,
        "repeat_guest_rate": df["is_repeated_guest"].mean() * 100.0,
        "avg_adr": float(valid_completed["adr"].mean()) if len(valid_completed) else 0.0,
        "revenue_capture_ratio": (realized_sum / gross_sum * 100.0) if gross_sum > 0 else 0.0,
        "noshow_rate": noshow_mask.mean() * 100.0,
    }

    evaluated = []
    for rule in KPI_CATALOG:
        val = metrics_map[rule["key"]]
        status, color, bg = _rag_status(val, rule)
        formatted = f"${val:,.2f}" if rule["unit"] == "$" else f"{val:.2f}%"
        evaluated.append(
            {
                **rule,
                "value": val,
                "formatted_value": formatted,
                "rag_status": status,
                "rag_color": color,
                "rag_bg": bg,
            }
        )
    return evaluated


# =========================================================
# 5. RFM, CHURN RATE & CUSTOMER LIFETIME VALUE (LTV)
# =========================================================

def _safe_quintile_rank(series: pd.Series, ascending: bool = True) -> pd.Series:
    """Assign 1..5 score safely even on small or tied slices."""
    n = len(series)
    if n == 0:
        return pd.Series(dtype="int64")
    if n == 1:
        return pd.Series([3], index=series.index, dtype="int64")
    ranks = series.rank(method="first", ascending=ascending)
    bins = min(5, n)
    scored = pd.qcut(ranks, q=bins, labels=False) + 1
    if bins < 5:
        scored = np.ceil(scored * (5.0 / bins)).astype("int64")
    return scored.astype("int64")


def _classify_rfm_segment(row: pd.Series) -> str:
    r, f, m = int(row["R_score"]), int(row["F_score"]), int(row["M_score"])
    churn = float(row["pre_arrival_churn_rate"])
    if r >= 4 and f >= 4 and m >= 4 and churn < 25.0:
        return "Champions"
    if f >= 4 and m >= 4 and churn >= 25.0:
        return "High-Value At-Risk"
    if churn >= 30.0 and (f >= 3 or m >= 3):
        return "At-Risk (High Cancel)"
    if f >= 4 and m >= 3:
        return "Loyal High-Value"
    if r >= 4 and m >= 3:
        return "Recent Promising"
    if int(row["RFM_score"]) >= 8:
        return "Core / Steady"
    return "Hibernating / Low-Yield"


def compute_rfm_churn_ltv(
    df: pd.DataFrame, min_bookings: int = 10
) -> tuple[pd.DataFrame, dict[str, float]]:
    """
    Compute segment/profile-level RFM, Pre-Arrival & Non-Retention Churn, and LTV.

    Because the Hotel Booking Demand dataset has no unique customer_id, profiles are
    modeled on the composite guest cohort `(country, market_segment, customer_type)`.
    """
    if len(df) == 0:
        return pd.DataFrame(), {
            "total_profiles": 0,
            "qualified_profiles": 0,
            "avg_pre_arrival_churn": 0.0,
            "avg_non_retention_churn": 0.0,
            "avg_realized_ltv": 0.0,
            "avg_expected_net_ltv": 0.0,
        }

    ref_date = df["arrival_date"].max()

    grouped = (
        df.assign(is_checkout=(df["reservation_status"] == "Check-Out").astype("int64"))
        .groupby(["country", "market_segment", "customer_type"], as_index=False)
        .agg(
            total_bookings=("hotel", "count"),
            completed_stays=("is_checkout", "sum"),
            canceled_bookings=("is_canceled", "sum"),
            repeat_bookings=("is_repeated_guest", "sum"),
            prior_completed_stays=("previous_bookings_not_canceled", "sum"),
            last_arrival_date=("arrival_date", "max"),
            gross_booked_value=("gross_revenue", "sum"),
            realized_revenue=("realized_revenue", "sum"),
            lost_revenue=("lost_revenue", "sum"),
            avg_adr=("adr", "mean"),
            avg_lead_time=("lead_time", "mean"),
            avg_nights=("total_nights", "mean"),
        )
    )

    grouped["profile_id"] = (
        grouped["country"]
        + " | "
        + grouped["market_segment"]
        + " | "
        + grouped["customer_type"]
    )
    grouped["recency_days"] = (ref_date - grouped["last_arrival_date"]).dt.days.astype(
        "int64"
    )
    grouped["pre_arrival_churn_rate"] = (
        grouped["canceled_bookings"] / grouped["total_bookings"] * 100.0
    )
    grouped["repeat_rate"] = (
        grouped["repeat_bookings"] / grouped["total_bookings"] * 100.0
    )
    grouped["non_retention_churn_rate"] = 100.0 - grouped["repeat_rate"]

    grouped["aov"] = np.where(
        grouped["completed_stays"] > 0,
        grouped["realized_revenue"] / grouped["completed_stays"],
        0.0,
    )
    grouped["avg_gross_booking_value"] = (
        grouped["gross_booked_value"] / grouped["total_bookings"]
    )

    # Bounded retention multiplier = 1 / effective post-stay churn (repeat cap 85%)
    effective_repeat = np.minimum(grouped["repeat_rate"] / 100.0, 0.85)
    grouped["retention_multiplier"] = 1.0 / (1.0 - effective_repeat)

    grouped["realized_ltv_per_stay"] = grouped["aov"] * grouped["retention_multiplier"]
    grouped["expected_net_ltv_per_booking"] = (
        (grouped["realized_revenue"] / grouped["total_bookings"])
        * grouped["retention_multiplier"]
    )

    total_profiles = len(grouped)
    qualified = grouped[grouped["total_bookings"] >= min_bookings].copy()
    if len(qualified) == 0 and total_profiles > 0:
        qualified = grouped.copy()

    # R: smaller recency_days gets higher score (ascending=False on recency_days)
    qualified["R_score"] = _safe_quintile_rank(qualified["recency_days"], ascending=False)
    qualified["F_score"] = _safe_quintile_rank(qualified["completed_stays"], ascending=True)
    qualified["M_score"] = _safe_quintile_rank(qualified["realized_revenue"], ascending=True)
    qualified["RFM_score"] = (
        qualified["R_score"] + qualified["F_score"] + qualified["M_score"]
    )
    qualified["RFM_Segment"] = qualified.apply(_classify_rfm_segment, axis=1)

    summary = {
        "total_profiles": int(total_profiles),
        "qualified_profiles": int(len(qualified)),
        "avg_pre_arrival_churn": float(df["is_canceled"].mean() * 100.0),
        "avg_non_retention_churn": float((1.0 - df["is_repeated_guest"].mean()) * 100.0),
        "avg_realized_ltv": float(qualified["realized_ltv_per_stay"].mean())
        if len(qualified)
        else 0.0,
        "avg_expected_net_ltv": float(qualified["expected_net_ltv_per_booking"].mean())
        if len(qualified)
        else 0.0,
    }
    return qualified.sort_values("realized_revenue", ascending=False), summary


# =========================================================
# 6. DYNAMIC ACTION TITLES & INSIGHTS
# =========================================================

def generate_dynamic_insights(df: pd.DataFrame) -> dict[str, Any]:
    """Generate data-backed Action Titles for the currently filtered dataset."""
    total = len(df)
    if total == 0:
        return {
            "overview_action": "No booking records match the selected filters.",
            "seasonality_action": "Adjust filters to observe monthly demand seasonality.",
            "revenue_action": "No revenue records available for the current slice.",
            "cancellation_action": "No cancellation records available for the current slice.",
            "customer_action": "No customer records available for the current slice.",
            "bullets": [],
        }

    cancel_rate = df["is_canceled"].mean() * 100.0
    repeat_rate = df["is_repeated_guest"].mean() * 100.0
    gross_rev = float(df["gross_revenue"].sum())
    realized_rev = float(df["realized_revenue"].sum())
    lost_rev = float(df["lost_revenue"].sum())
    capture_pct = (realized_rev / gross_rev * 100.0) if gross_rev > 0 else 0.0

    # Peak month
    monthly_counts = df["arrival_date_month"].value_counts()
    peak_month = monthly_counts.index[0]
    peak_month_n = int(monthly_counts.iloc[0])
    low_month = monthly_counts.index[-1]
    low_month_n = int(monthly_counts.iloc[-1])

    # Top revenue-leaking market segment
    seg_stats = (
        df.groupby("market_segment", as_index=False)
        .agg(
            bookings=("hotel", "count"),
            cancel_rate=("is_canceled", "mean"),
            lost_rev=("lost_revenue", "sum"),
            realized_rev=("realized_revenue", "sum"),
            repeat_rate=("is_repeated_guest", "mean"),
        )
        .sort_values("lost_rev", ascending=False)
    )
    top_leak_seg = seg_stats.iloc[0]["market_segment"]
    top_leak_val = float(seg_stats.iloc[0]["lost_rev"])
    top_leak_share = (top_leak_val / lost_rev * 100.0) if lost_rev > 0 else 0.0
    top_leak_cancel = float(seg_stats.iloc[0]["cancel_rate"] * 100.0)

    # Lead time comparison (short <=7d vs long >180d)
    short_lead = df[df["lead_time"] <= 7]
    long_lead = df[df["lead_time"] > 180]
    short_cancel = float(short_lead["is_canceled"].mean() * 100.0) if len(short_lead) else 0.0
    long_cancel = float(long_lead["is_canceled"].mean() * 100.0) if len(long_lead) else 0.0

    # Special requests comparison
    zero_req = df[df["total_of_special_requests"] == 0]
    multi_req = df[df["total_of_special_requests"] >= 2]
    zero_req_cancel = float(zero_req["is_canceled"].mean() * 100.0) if len(zero_req) else 0.0
    multi_req_cancel = float(multi_req["is_canceled"].mean() * 100.0) if len(multi_req) else 0.0

    # Hotel split
    hotel_counts = df["hotel"].value_counts()
    top_hotel = hotel_counts.index[0]
    top_hotel_share = hotel_counts.iloc[0] / total * 100.0

    return {
        "overview_action": (
            f"{top_hotel} drives {top_hotel_share:.1f}% of volume while overall "
            f"cancellation stands at {cancel_rate:.2f}% across {total:,} reservations"
        ),
        "seasonality_action": (
            f"Demand peaks in {peak_month} ({peak_month_n:,} bookings) and troughs in "
            f"{low_month} ({low_month_n:,}), creating clear seasonal pricing windows"
        ),
        "revenue_action": (
            f"Only {capture_pct:.1f}% of gross booked value (${realized_rev:,.0f} of "
            f"${gross_rev:,.0f}) converts to realized revenue due to ${lost_rev:,.0f} in losses"
        ),
        "cancellation_action": (
            f"{top_leak_seg} accounts for {top_leak_share:.1f}% of lost revenue "
            f"(${top_leak_val:,.0f}, {top_leak_cancel:.1f}% cancel rate)"
        ),
        "customer_action": (
            f"Repeat guest rate is only {repeat_rate:.2f}%, while bookings with 2+ special "
            f"requests cancel less ({multi_req_cancel:.1f}% vs {zero_req_cancel:.1f}% with none)"
        ),
        "bullets": [
            {
                "title": f"1. Revenue Leakage Alert: ${lost_rev:,.0f} Lost to Pre-Arrival Attrition",
                "detail": (
                    f"Of ${gross_rev:,.0f} gross booked revenue, ${realized_rev:,.0f} ({capture_pct:.1f}%) "
                    f"is realized at Check-Out while {cancel_rate:.2f}% of reservations fail to arrive."
                ),
            },
            {
                "title": f"2. Channel Concentration Risk: {top_leak_seg} Drives {top_leak_share:.1f}% of Losses",
                "detail": (
                    f"{top_leak_seg} exhibits a {top_leak_cancel:.1f}% cancellation rate "
                    f"(${top_leak_val:,.0f} lost), far higher than Direct & Corporate channels."
                ),
            },
            {
                "title": f"3. Lead-Time Hazard: Long-Horizon Bookings Cancel {long_cancel:.1f}% vs {short_cancel:.1f}%",
                "detail": (
                    f"Reservations booked >180 days ahead cancel at {long_cancel:.1f}% compared to "
                    f"{short_cancel:.1f}% for 0–7 day bookings—requiring staged deposit & reminder triggers."
                ),
            },
            {
                "title": f"4. Retention Gap: Repeat Rate at {repeat_rate:.2f}% Signals Loyalty Opportunity",
                "detail": (
                    f"High engagement (2+ special requests) lowers cancellation from {zero_req_cancel:.1f}% "
                    f"to {multi_req_cancel:.1f}%, proving proactive pre-stay personalization reduces churn."
                ),
            },
        ],
    }
