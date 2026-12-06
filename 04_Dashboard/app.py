import sys
import textwrap
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

DASHBOARD_DIR = Path(__file__).resolve().parent
BASE_DIR = DASHBOARD_DIR.parent
if str(DASHBOARD_DIR) not in sys.path:
    sys.path.insert(0, str(DASHBOARD_DIR))

from analytics import (  # noqa: E402
    CHART_COLORS,
    GRAY,
    KPI_CATALOG,
    LEAD_BUCKET_ORDER,
    MONTH_ORDER,
    NAVY,
    NAVY_LIGHT,
    PINK_LIGHT,
    RAG_AMBER,
    RAG_GREEN,
    RAG_RED,
    RED,
    RED_DARK,
    RED_LIGHT,
    TEXT,
    compute_rfm_churn_ltv,
    evaluate_kpis,
    generate_dynamic_insights,
    load_star_schema_metadata,
    prepare_analytical_df,
)

# =========================================================
# 1. PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Hotel Insights | Business Intelligence",
    page_icon="🏨",
    layout="wide",
    initial_sidebar_state="expanded",
)

# =========================================================
# 2. CUSTOM CSS
# =========================================================

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800&display=swap');
@import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Rounded');

html, body, [class*="css"] {
    font-family: 'Poppins', 'Inter', sans-serif !important;
}

.stApp {
    background-color: #F4F6F9;
}

.block-container {
    padding-top: 2rem !important;
    padding-bottom: 3rem !important;
    padding-left: 2.5rem !important;
    padding-right: 2.5rem !important;
    max-width: 1600px !important;
}

[data-testid="stHeader"] {
    background: transparent !important;
    height: 3.2rem !important;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #192F49 !important;
    min-width: 285px !important;
    max-width: 285px !important;
}

[data-testid="stSidebar"] > div:first-child {
    background-color: #192F49 !important;
    padding: 1.4rem 1rem 2rem 1rem !important;
}

[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] span {
    color: #F8FAFC !important;
    font-family: 'Poppins', sans-serif !important;
}

[data-testid="stSidebar"] .stRadio > div {
    gap: 8px;
}

[data-testid="stSidebar"] .stRadio label {
    background-color: #263F5B;
    border: 1px solid #344C65;
    border-radius: 12px;
    padding: 11px 14px;
    transition: all 0.2s ease;
}

[data-testid="stSidebar"] .stRadio label:hover {
    background-color: #344C65;
    border-color: #C83E4D;
}

[data-testid="stSidebar"] .stRadio div[role="radiogroup"] label > div:first-child {
    display: none;
}

h1, h2, h3 {
    color: #192F49 !important;
    font-family: 'Poppins', sans-serif !important;
    font-weight: 700 !important;
}

p {
    color: #5C6B7F;
}

.stSelectbox > div > div {
    background-color: #FFFFFF !important;
    border-radius: 10px !important;
}

/* Metric Cards + RAG Badge */
.metric-card {
    background-color: #FFFFFF;
    border: 1px solid #E5EAF0;
    border-radius: 16px;
    padding: 18px 20px;
    min-height: 128px;
    box-shadow: 0 4px 15px rgba(25,47,73,0.04);
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}

.metric-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
}

.metric-label {
    color: #78879A;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.7px;
    text-transform: uppercase;
}

.rag-pill {
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 0.6px;
    padding: 3px 9px;
    border-radius: 999px;
    white-space: nowrap;
}

.metric-value {
    color: #192F49;
    font-size: 27px;
    font-weight: 700;
    margin-top: 8px;
    line-height: 1.2;
}

.metric-note {
    color: #8A98A9;
    font-size: 11px;
    margin-top: 6px;
}

/* Section headings & Action Banners */
.section-title {
    color: #192F49;
    font-size: 18px;
    font-weight: 700;
    margin-bottom: 2px;
}

.section-subtitle {
    color: #7D8B9D;
    font-size: 12px;
    margin-bottom: 10px;
}

.action-banner {
    background: #FFFFFF;
    border-left: 4px solid #C83E4D;
    border-radius: 10px;
    padding: 12px 16px;
    color: #192F49;
    font-size: 13px;
    font-weight: 600;
    margin: 6px 0 14px 0;
    box-shadow: 0 2px 8px rgba(25,47,73,0.03);
}

.insight-card {
    background: #FFFFFF;
    border: 1px solid #E5EAF0;
    border-left: 4px solid #192F49;
    border-radius: 12px;
    padding: 14px 18px;
    margin-bottom: 10px;
    box-shadow: 0 2px 10px rgba(25,47,73,0.03);
}

.insight-card-title {
    color: #192F49;
    font-size: 14px;
    font-weight: 700;
    margin-bottom: 4px;
}

.insight-card-detail {
    color: #55657A;
    font-size: 12.5px;
    line-height: 1.5;
}

.page-eyebrow {
    color: #97A4B5;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 2px;
    margin-bottom: 6px;
    text-transform: uppercase;
}

.page-description {
    color: #7D8B9D;
    font-size: 13.5px;
    margin-top: -8px;
    margin-bottom: 20px;
}

.filter-label {
    color: #7E8B9C;
    font-size: 10.5px;
    font-weight: 700;
    letter-spacing: 1px;
    margin-bottom: 4px;
    text-transform: uppercase;
}

.etl-step-box {
    background: #FFFFFF;
    border: 1px solid #E5EAF0;
    border-top: 4px solid #192F49;
    border-radius: 12px;
    padding: 14px 16px;
    min-height: 125px;
}

.footer {
    text-align: center;
    color: #9AA6B5;
    font-size: 11px;
    padding: 28px 0 10px 0;
}

.stDownloadButton button, .stButton button {
    background-color: #192F49;
    color: white;
    border: none;
    border-radius: 9px;
    font-weight: 600;
}

.stDownloadButton button:hover, .stButton button:hover {
    background-color: #C83E4D;
    color: white;
}

[data-testid="stDataFrame"] {
    border: 1px solid #E5EAF0;
    border-radius: 12px;
}

[data-testid="stIconMaterial"],
[data-testid="stSidebarCollapseButton"] span,
[data-testid="stSidebarExpandButton"] span {
    font-family: 'Material Symbols Rounded' !important;
    font-weight: normal !important;
    font-style: normal !important;
    font-size: 24px !important;
    line-height: 1 !important;
    letter-spacing: normal !important;
    text-transform: none !important;
    white-space: nowrap !important;
    direction: ltr !important;
    font-feature-settings: 'liga' !important;
}
</style>
""",
    unsafe_allow_html=True,
)

# =========================================================
# 3. DATA LOADING
# =========================================================

DATA_CANDIDATES = [
    BASE_DIR / "02_DataCleaning" / "hotel_bookings_eda.csv",
    BASE_DIR / "02_DataCleaning" / "hotel_bookings_final.csv",
    BASE_DIR / "02_DataCleaning" / "hotel_bookings_cleaned.csv",
    BASE_DIR / "02_DataCleaning" / "hotel_bookings_deduplicated.csv",
    BASE_DIR / "01_Dataset" / "hotel_bookings.csv",
]


@st.cache_data(show_spinner="Loading hotel booking analytical dataset...")
def load_data() -> tuple[pd.DataFrame | None, str | None]:
    for file_path in DATA_CANDIDATES:
        if file_path.exists():
            raw = pd.read_csv(file_path)
            return prepare_analytical_df(raw), file_path.name
    return None, None


@st.cache_data(show_spinner=False)
def load_schema_assets():
    return load_star_schema_metadata(BASE_DIR)


df, source_file = load_data()
audit_info, star_previews = load_schema_assets()

if df is None:
    st.error(
        "Dataset not found. Ensure CSV files exist in `02_DataCleaning/` or `01_Dataset/`."
    )
    st.stop()


# =========================================================
# 4. UI HELPER COMPONENTS
# =========================================================

def page_header(section: str, title: str, description: str) -> None:
    st.markdown(
        textwrap.dedent(
            f"""\
<div class="page-eyebrow">HOTEL INSIGHTS BI / {section}</div>
<h1 style="color:#192F49;font-size:32px;font-weight:800;margin-top:0;margin-bottom:12px;">{title}</h1>
<div class="page-description">{description}</div>"""
        ),
        unsafe_allow_html=True,
    )


def metric_card(
    label: str,
    value: str,
    note: str = "",
    rag_status: str | None = None,
    rag_color: str | None = None,
    rag_bg: str | None = None,
) -> None:
    badge_html = (
        f'<span class="rag-pill" style="color:{rag_color};background:{rag_bg};">{rag_status}</span>'
        if rag_status
        else ""
    )
    html = (
        f'<div class="metric-card">'
        f'<div class="metric-top"><div class="metric-label">{label}</div>{badge_html}</div>'
        f'<div class="metric-value">{value}</div>'
        f'<div class="metric-note">{note}</div>'
        f"</div>"
    )
    st.markdown(html, unsafe_allow_html=True)


def section_header(title: str, subtitle: str = "") -> None:
    st.markdown(f'<div class="section-title">{title}</div>', unsafe_allow_html=True)
    if subtitle:
        st.markdown(
            f'<div class="section-subtitle">{subtitle}</div>', unsafe_allow_html=True
        )


def action_banner(text: str) -> None:
    st.markdown(f'<div class="action-banner">Key Takeaway: {text}</div>', unsafe_allow_html=True)


def insight_card(title: str, detail: str, accent: str = NAVY) -> None:
    html = (
        f'<div class="insight-card" style="border-left-color:{accent};">'
        f'<div class="insight-card-title">{title}</div>'
        f'<div class="insight-card-detail">{detail}</div>'
        f"</div>"
    )
    st.markdown(html, unsafe_allow_html=True)


def chart_layout(fig: go.Figure, height: int = 370) -> go.Figure:
    fig.update_layout(
        height=height,
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(family="Poppins, sans-serif", color=TEXT, size=11),
        margin=dict(l=20, r=20, t=42, b=24),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            title_text="",
        ),
        hoverlabel=dict(bgcolor=NAVY, font=dict(color="white", family="Poppins")),
    )
    fig.update_xaxes(showgrid=False, zeroline=False)
    fig.update_yaxes(gridcolor="#EDF0F4", zeroline=False)
    return fig


def render_star_schema_diagram(audit: dict | None = None) -> go.Figure:
    """Render an interactive Plotly Star Schema architecture diagram."""
    counts = audit.get("star_schema_tables", {}) if audit else {}
    n_fact = counts.get("fact_hotel_bookings", 87396)
    n_hotel = counts.get("dim_hotel", 2)
    n_date = counts.get("dim_date", 793)
    n_mkt = counts.get("dim_market_channel", 1254)
    n_cust = counts.get("dim_customer_profile", 1897)
    n_room = counts.get("dim_room", 75)
    n_stat = counts.get("dim_reservation_status", 3)

    nodes = [
        (f"<b>fact_hotel_bookings</b><br>{n_fact:,} rows | 28 cols", 0.0, 0.0, RED, 36, 0, -42),
        (f"<b>dim_hotel</b><br>{n_hotel:,} rows", -1.45, 0.85, NAVY, 24, 0, 34),
        (f"<b>dim_date</b><br>{n_date:,} rows", 0.0, 1.15, NAVY, 24, 0, 34),
        (f"<b>dim_market_channel</b><br>{n_mkt:,} rows", 1.45, 0.85, NAVY, 24, 0, 34),
        (f"<b>dim_customer_profile</b><br>{n_cust:,} rows", -1.45, -0.85, NAVY, 24, 0, -34),
        (f"<b>dim_room</b><br>{n_room:,} rows", 0.0, -1.15, NAVY, 24, 0, -34),
        (f"<b>dim_reservation_status</b><br>{n_stat:,} rows", 1.45, -0.85, NAVY, 24, 0, -34),
    ]
    edge_x, edge_y = [], []
    for _, x, y, _, _, _, _ in nodes[1:]:
        edge_x.extend([0.0, x, None])
        edge_y.extend([0.0, y, None])

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=edge_x,
            y=edge_y,
            mode="lines",
            line=dict(color="#9DB0C5", width=2.5, dash="dot"),
            hoverinfo="none",
            showlegend=False,
        )
    )
    for label, x, y, color, size, ax_off, ay_off in nodes:
        fig.add_trace(
            go.Scatter(
                x=[x],
                y=[y],
                mode="markers",
                marker=dict(
                    size=size,
                    color=color,
                    line=dict(color="white", width=3),
                    symbol="square" if color == RED else "circle",
                ),
                text=[label],
                hoverinfo="text",
                showlegend=False,
            )
        )
        fig.add_annotation(
            x=x,
            y=y,
            text=label,
            showarrow=False,
            xshift=ax_off,
            yshift=ay_off,
            font=dict(size=10.5, color=NAVY, family="Poppins, sans-serif"),
            bgcolor="rgba(255,255,255,0.94)",
            bordercolor=color,
            borderwidth=1.2,
            borderpad=4,
        )

    fig.update_layout(
        height=450,
        paper_bgcolor="white",
        plot_bgcolor="white",
        margin=dict(l=20, r=20, t=25, b=25),
        xaxis=dict(visible=False, range=[-2.35, 2.35]),
        yaxis=dict(visible=False, range=[-1.75, 1.75]),
    )
    return fig


# =========================================================
# 5. SIDEBAR NAVIGATION
# =========================================================

PAGES = [
    "Executive Overview (RAG)",
    "Booking & Seasonality",
    "Revenue & Leakage",
    "Cancellation & Churn Risk",
    "Customer Behavior & RFM",
    "Data Quality & Star Schema",
]

# Support optional shareable URL deep-linking (e.g. ?tab=2 or ?page=Revenue)
if "page_navigation" not in st.session_state:
    q_tab = st.query_params.get("tab")
    q_page = st.query_params.get("page")
    if q_tab and str(q_tab).isdigit() and 1 <= int(q_tab) <= len(PAGES):
        st.session_state["page_navigation"] = PAGES[int(q_tab) - 1]
    elif q_page:
        matched = [p for p in PAGES if str(q_page).lower() in p.lower()]
        if matched:
            st.session_state["page_navigation"] = matched[0]

with st.sidebar:
    st.markdown(
        textwrap.dedent(
            """
            <div style="padding:10px 4px 20px 4px;">
                <div style="font-size:38px;">🏨</div>
                <div style="font-size:24px;font-weight:800;color:#FFFFFF;margin-top:8px;">
                    HOTEL INSIGHTS
                </div>
                <div style="color:#C1CDDA;font-size:11px;font-weight:600;letter-spacing:1.2px;margin-top:4px;line-height:1.7;">
                    BUSINESS INTELLIGENCE<br>ANALYTICS SUITE
                </div>
            </div>
            <hr style="border:1px solid #3A5068;margin-top:0;">
            <div style="color:#C1CDDA;font-size:11px;font-weight:700;letter-spacing:1.5px;margin:18px 0 10px 0;">
                ANALYTICS WORKSPACE
            </div>
        """
        ),
        unsafe_allow_html=True,
    )

    page = st.radio(
        "Navigation",
        PAGES,
        label_visibility="collapsed",
        key="page_navigation",
    )

    st.markdown(
        textwrap.dedent(
            f"""
            <hr style="border:1px solid #3A5068;margin-top:22px;">
            <div style="color:#B4C2D2;font-size:11px;line-height:1.6;">
                <b>Dataset:</b> {source_file}<br>
                <b>Records:</b> {len(df):,} clean bookings<br>
                <b>Period:</b> Jul 2015 – Aug 2017<br>
                <b>Architecture:</b> Star Schema (1F + 6D)
            </div>
        """
        ),
        unsafe_allow_html=True,
    )

# =========================================================
# 6. GLOBAL INTERACTIVE FILTERS
# =========================================================

f1, f2, f3, f4 = st.columns([1.2, 1.0, 1.3, 1.2])

with f1:
    st.markdown('<div class="filter-label">Hotel Type</div>', unsafe_allow_html=True)
    hotel_type = st.selectbox(
        "Hotel Type",
        ["All Hotels", "City Hotel", "Resort Hotel"],
        label_visibility="collapsed",
        key="filter_hotel",
    )

with f2:
    st.markdown('<div class="filter-label">Arrival Year</div>', unsafe_allow_html=True)
    year_options = ["All Years"] + [str(y) for y in sorted(df["arrival_date_year"].unique())]
    selected_year = st.selectbox(
        "Arrival Year",
        year_options,
        label_visibility="collapsed",
        key="filter_year",
    )

with f3:
    st.markdown('<div class="filter-label">Market Segment</div>', unsafe_allow_html=True)
    segment_options = ["All Segments"] + sorted(df["market_segment"].unique().tolist())
    selected_segment = st.selectbox(
        "Market Segment",
        segment_options,
        label_visibility="collapsed",
        key="filter_segment",
    )

with f4:
    st.markdown('<div class="filter-label">Reservation Outcome</div>', unsafe_allow_html=True)
    status_options = ["All Outcomes", "Check-Out", "Canceled", "No-Show"]
    selected_status = st.selectbox(
        "Reservation Outcome",
        status_options,
        label_visibility="collapsed",
        key="filter_status",
    )

exclude_extreme = st.checkbox(
    "Exclude extreme ADR outliers (> $500 / night)",
    value=False,
    key="filter_extreme_adr",
)

filtered_df = df.copy()
if hotel_type != "All Hotels":
    filtered_df = filtered_df[filtered_df["hotel"] == hotel_type]
if selected_year != "All Years":
    filtered_df = filtered_df[filtered_df["arrival_date_year"] == int(selected_year)]
if selected_segment != "All Segments":
    filtered_df = filtered_df[filtered_df["market_segment"] == selected_segment]
if selected_status != "All Outcomes":
    filtered_df = filtered_df[filtered_df["reservation_status"] == selected_status]
if exclude_extreme:
    filtered_df = filtered_df[~filtered_df["adr_extreme_flag"]]

if len(filtered_df) == 0:
    st.warning("No reservations match the selected filter combination. Please broaden your filters.")
    st.stop()

insights = generate_dynamic_insights(filtered_df)
rag_kpis = evaluate_kpis(filtered_df)

# =========================================================
# PAGE 1: EXECUTIVE OVERVIEW (RAG)
# =========================================================

if page == "Executive Overview (RAG)":
    page_header(
        "EXECUTIVE OVERVIEW",
        "Executive Performance & KPI RAG Monitor",
        "Track reservation health, revenue capture, and Red-Amber-Green (RAG) operational thresholds.",
    )

    action_banner(insights["overview_action"])

    # Row 1: Volume & Core Status
    total_res = len(filtered_df)
    city_total = int((filtered_df["hotel"] == "City Hotel").sum())
    resort_total = int((filtered_df["hotel"] == "Resort Hotel").sum())
    realized_rev = float(filtered_df["realized_revenue"].sum())
    lost_rev = float(filtered_df["lost_revenue"].sum())

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        metric_card("Total Reservations", f"{total_res:,}", f"City: {city_total:,} | Resort: {resort_total:,}")
    with c2:
        metric_card("Realized Revenue", f"${realized_rev:,.0f}", "Completed Check-Out stays")
    with c3:
        metric_card("Lost Revenue (Leakage)", f"${lost_rev:,.0f}", "Canceled & No-Show bookings")
    with c4:
        k_cancel = rag_kpis[0]
        metric_card(
            k_cancel["name"],
            k_cancel["formatted_value"],
            f"Target Green {k_cancel['green_rule']}",
            k_cancel["rag_status"],
            k_cancel["rag_color"],
            k_cancel["rag_bg"],
        )

    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)

    # Row 2: Remaining 5 RAG KPIs
    r1, r2, r3, r4, r5 = st.columns(5)
    for col, kpi in zip([r1, r2, r3, r4, r5], rag_kpis[1:]):
        with col:
            metric_card(
                kpi["name"],
                kpi["formatted_value"],
                f"Target {kpi['green_rule']}",
                kpi["rag_status"],
                kpi["rag_color"],
                kpi["rag_bg"],
            )

    st.markdown("<br>", unsafe_allow_html=True)

    left, right = st.columns(2)

    with left:
        section_header("Hotel Portfolio Share", "Reservation share by property type")
        hotel_counts = filtered_df["hotel"].value_counts().reset_index()
        hotel_counts.columns = ["Hotel", "Reservations"]
        fig = px.pie(
            hotel_counts,
            names="Hotel",
            values="Reservations",
            hole=0.62,
            color="Hotel",
            color_discrete_map={"City Hotel": NAVY, "Resort Hotel": RED},
        )
        fig.update_traces(
            textposition="inside",
            textinfo="percent+label",
            marker=dict(line=dict(color="white", width=3)),
        )
        st.plotly_chart(chart_layout(fig, 370), width="stretch")

    with right:
        section_header("Reservation Outcomes by Hotel", "Check-Out vs Canceled vs No-Show volume")
        status_data = (
            filtered_df.groupby(["hotel", "reservation_status"])
            .size()
            .reset_index(name="Reservations")
        )
        fig = px.bar(
            status_data,
            x="hotel",
            y="Reservations",
            color="reservation_status",
            barmode="stack",
            color_discrete_map={"Canceled": RED, "Check-Out": NAVY, "No-Show": GRAY},
            labels={"hotel": "Hotel Type", "reservation_status": "Status"},
        )
        st.plotly_chart(chart_layout(fig, 370), width="stretch")

    # Action-Title Key Findings + Year Summary
    col_ins, col_tbl = st.columns([1.1, 1.15])

    with col_ins:
        section_header("Executive Key Findings (Action Titles)", "Auto-calibrated insights for management reporting")
        for idx, b in enumerate(insights["bullets"]):
            insight_card(b["title"], b["detail"], accent=RED if idx < 2 else NAVY)

    with col_tbl:
        section_header("Year-over-Year Performance Summary", "Volume, cancellation rate, ADR, and realized revenue")
        yoy = (
            filtered_df.groupby("arrival_date_year", as_index=False)
            .agg(
                Reservations=("hotel", "count"),
                Cancel_Rate=("is_canceled", lambda s: round(s.mean() * 100, 2)),
                Avg_ADR=("adr", lambda s: round(s.mean(), 2)),
                Realized_Revenue=("realized_revenue", lambda s: round(s.sum(), 0)),
                Lost_Revenue=("lost_revenue", lambda s: round(s.sum(), 0)),
            )
            .rename(
                columns={
                    "arrival_date_year": "Year",
                    "Reservations": "Bookings",
                    "Cancel_Rate": "Cancel %",
                    "Avg_ADR": "ADR ($)",
                    "Realized_Revenue": "Realized ($)",
                    "Lost_Revenue": "Lost ($)",
                }
            )
        )
        st.dataframe(yoy, width="stretch", hide_index=True)

        st.download_button(
            "Download Filtered Summary (CSV)",
            data=yoy.to_csv(index=False).encode("utf-8"),
            file_name="hotel_executive_yoy_summary.csv",
            mime="text/csv",
            width="stretch",
        )


# =========================================================
# PAGE 2: BOOKING & SEASONALITY
# =========================================================

elif page == "Booking & Seasonality":
    page_header(
        "BOOKING & SEASONALITY",
        "Booking Demand & Seasonality Performance",
        "Analyze arrival seasonality, lead-time horizons, and length-of-stay patterns.",
    )

    action_banner(insights["seasonality_action"])

    avg_lead = float(filtered_df["lead_time"].mean())
    avg_nights = float(filtered_df["total_nights"].mean())
    peak_share = float((filtered_df["season_tier"] == "Peak Season (Jul-Aug)").mean() * 100)
    weekend_share = float(
        (filtered_df["stays_in_weekend_nights"].sum() / max(filtered_df["total_nights"].sum(), 1)) * 100
    )

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        metric_card("Total Bookings", f"{len(filtered_df):,}", "Filtered reservation count")
    with c2:
        metric_card("Average Lead Time", f"{avg_lead:.1f} days", "Days between booking and arrival")
    with c3:
        metric_card("Average Length of Stay", f"{avg_nights:.2f} nights", f"Weekend nights share: {weekend_share:.1f}%")
    with c4:
        metric_card("Peak Season Share", f"{peak_share:.1f}%", "July–August arrival share")

    st.markdown("<br>", unsafe_allow_html=True)

    left, right = st.columns(2)

    with left:
        section_header("Monthly Arrival Trend by Year", "Year-on-year booking seasonality curve")
        monthly_year = (
            filtered_df.groupby(["arrival_date_month", "arrival_date_year"])
            .size()
            .reset_index(name="Reservations")
        )
        monthly_year["arrival_date_month"] = pd.Categorical(
            monthly_year["arrival_date_month"], categories=MONTH_ORDER, ordered=True
        )
        monthly_year = monthly_year.sort_values(["arrival_date_year", "arrival_date_month"])
        monthly_year["Year"] = monthly_year["arrival_date_year"].astype(str)

        fig = px.line(
            monthly_year,
            x="arrival_date_month",
            y="Reservations",
            color="Year",
            markers=True,
            color_discrete_sequence=[GRAY, NAVY, RED],
            labels={"arrival_date_month": "Month"},
        )
        fig.update_traces(line=dict(width=2.8), marker=dict(size=7))
        fig = chart_layout(fig, 380)
        fig.update_xaxes(categoryorder="array", categoryarray=MONTH_ORDER, tickangle=-30)
        st.plotly_chart(fig, width="stretch")

    with right:
        section_header("Monthly Bookings by Hotel Type", "City Hotel vs Resort Hotel seasonal demand")
        hotel_month = (
            filtered_df.groupby(["arrival_date_month", "hotel"])
            .size()
            .reset_index(name="Reservations")
        )
        hotel_month["arrival_date_month"] = pd.Categorical(
            hotel_month["arrival_date_month"], categories=MONTH_ORDER, ordered=True
        )
        hotel_month = hotel_month.sort_values("arrival_date_month")

        fig = px.bar(
            hotel_month,
            x="arrival_date_month",
            y="Reservations",
            color="hotel",
            barmode="group",
            color_discrete_map={"City Hotel": NAVY, "Resort Hotel": RED},
            labels={"arrival_date_month": "Month", "hotel": "Hotel Type"},
        )
        fig = chart_layout(fig, 380)
        fig.update_xaxes(tickangle=-30)
        st.plotly_chart(fig, width="stretch")

    left, right = st.columns(2)

    with left:
        section_header("Lead Time Horizon Distribution", "Booking volume across planning windows")
        lead_dist = (
            filtered_df["lead_bucket"]
            .value_counts()
            .reindex(LEAD_BUCKET_ORDER, fill_value=0)
            .reset_index()
        )
        lead_dist.columns = ["Lead Window", "Reservations"]
        fig = px.bar(
            lead_dist,
            x="Lead Window",
            y="Reservations",
            color_discrete_sequence=[NAVY],
            text="Reservations",
        )
        fig.update_traces(texttemplate="%{text:,}", textposition="outside")
        st.plotly_chart(chart_layout(fig, 360), width="stretch")

    with right:
        section_header("Length of Stay Distribution (1–14 Nights)", "Stay duration concentration")
        stay_df = filtered_df[(filtered_df["total_nights"] >= 1) & (filtered_df["total_nights"] <= 14)]
        stay_counts = stay_df["total_nights"].value_counts().sort_index().reset_index()
        stay_counts.columns = ["Nights", "Reservations"]
        fig = px.bar(
            stay_counts,
            x="Nights",
            y="Reservations",
            color_discrete_sequence=[RED],
        )
        st.plotly_chart(chart_layout(fig, 360), width="stretch")


# =========================================================
# PAGE 3: REVENUE & LEAKAGE
# =========================================================

elif page == "Revenue & Leakage":
    page_header(
        "REVENUE & LEAKAGE",
        "Revenue Capture, ADR & Leakage Analysis",
        "Compare gross booked value against realized Check-Out revenue and pre-arrival cancellation loss.",
    )

    action_banner(insights["revenue_action"])

    gross_rev = float(filtered_df["gross_revenue"].sum())
    realized_rev = float(filtered_df["realized_revenue"].sum())
    lost_rev = float(filtered_df["lost_revenue"].sum())
    valid_completed = filtered_df[
        (filtered_df["reservation_status"] == "Check-Out")
        & filtered_df["adr"].notna()
        & (filtered_df["adr"] >= 0)
        & (filtered_df["total_nights"] > 0)
    ]
    avg_adr = float(valid_completed["adr"].mean()) if len(valid_completed) else 0.0
    k_rev_capture = rag_kpis[4]

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        metric_card("Gross Booked Value", f"${gross_rev:,.0f}", "All bookings (ADR × nights)")
    with c2:
        metric_card("Realized Revenue", f"${realized_rev:,.0f}", "Completed Check-Out stays")
    with c3:
        metric_card("Revenue Lost (Attrition)", f"${lost_rev:,.0f}", "Canceled & No-Show value")
    with c4:
        metric_card(
            k_rev_capture["name"],
            k_rev_capture["formatted_value"],
            f"Realized ADR: ${avg_adr:,.2f}",
            k_rev_capture["rag_status"],
            k_rev_capture["rag_color"],
            k_rev_capture["rag_bg"],
        )

    st.markdown("<br>", unsafe_allow_html=True)

    left, right = st.columns(2)

    with left:
        section_header("Realized vs Lost Revenue by Channel", "Identifying where booked revenue leaks before arrival")
        seg_rev = (
            filtered_df.groupby("market_segment", as_index=False)
            .agg(Realized=("realized_revenue", "sum"), Lost=("lost_revenue", "sum"))
            .sort_values("Realized", ascending=False)
        )
        seg_melt = seg_rev.melt(
            id_vars="market_segment",
            value_vars=["Realized", "Lost"],
            var_name="Revenue Type",
            value_name="Amount ($)",
        )
        fig = px.bar(
            seg_melt,
            x="market_segment",
            y="Amount ($)",
            color="Revenue Type",
            barmode="group",
            color_discrete_map={"Realized": NAVY, "Lost": RED},
            labels={"market_segment": "Market Segment"},
        )
        fig = chart_layout(fig, 380)
        fig.update_xaxes(tickangle=-30)
        st.plotly_chart(fig, width="stretch")

    with right:
        section_header("Realized ADR by Hotel & Season", "Pricing power across Urban vs Leisure properties")
        if len(valid_completed) > 0:
            adr_season = (
                valid_completed.groupby(["season_tier", "hotel"], as_index=False)["adr"]
                .mean()
            )
            fig = px.bar(
                adr_season,
                x="season_tier",
                y="adr",
                color="hotel",
                barmode="group",
                color_discrete_map={"City Hotel": NAVY, "Resort Hotel": RED},
                labels={"season_tier": "Season", "adr": "Average Daily Rate ($)"},
            )
            fig = chart_layout(fig, 380)
            fig.update_xaxes(tickangle=-15)
            st.plotly_chart(fig, width="stretch")
        else:
            st.info("No completed Check-Out stays with valid ADR in the current filter.")

    section_header("Monthly Realized vs Lost Revenue Trajectory", "Seasonality of net revenue capture and attrition")
    monthly_rev = (
        filtered_df.groupby("arrival_date_month", as_index=False)
        .agg(Realized=("realized_revenue", "sum"), Lost=("lost_revenue", "sum"))
    )
    monthly_rev["arrival_date_month"] = pd.Categorical(
        monthly_rev["arrival_date_month"], categories=MONTH_ORDER, ordered=True
    )
    monthly_rev = monthly_rev.sort_values("arrival_date_month")

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=monthly_rev["arrival_date_month"],
            y=monthly_rev["Realized"],
            name="Realized Revenue",
            mode="lines+markers",
            line=dict(color=NAVY, width=3),
            marker=dict(size=8),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=monthly_rev["arrival_date_month"],
            y=monthly_rev["Lost"],
            name="Lost Revenue (Cancel/No-Show)",
            mode="lines+markers",
            line=dict(color=RED, width=3, dash="dash"),
            marker=dict(size=8),
        )
    )
    fig = chart_layout(fig, 380)
    fig.update_yaxes(title="Revenue ($)")
    fig.update_xaxes(tickangle=-25)
    st.plotly_chart(fig, width="stretch")


# =========================================================
# PAGE 4: CANCELLATION & CHURN RISK
# =========================================================

elif page == "Cancellation & Churn Risk":
    page_header(
        "CANCELLATION & CHURN RISK",
        "Pre-Arrival Churn & Cancellation Risk Drivers",
        "Diagnose attrition drivers across lead time, booking channels, deposit policies, and engagement.",
    )

    action_banner(insights["cancellation_action"])

    k_cancel = rag_kpis[0]
    k_noshow = rag_kpis[5]
    canceled_n = int(filtered_df["is_canceled"].sum())
    non_retention_churn = float((1.0 - filtered_df["is_repeated_guest"].mean()) * 100.0)

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        metric_card(
            "Pre-Arrival Churn (Cancel)",
            k_cancel["formatted_value"],
            f"{canceled_n:,} lost reservations",
            k_cancel["rag_status"],
            k_cancel["rag_color"],
            k_cancel["rag_bg"],
        )
    with c2:
        metric_card(
            k_noshow["name"],
            k_noshow["formatted_value"],
            f"Target {k_noshow['green_rule']}",
            k_noshow["rag_status"],
            k_noshow["rag_color"],
            k_noshow["rag_bg"],
        )
    with c3:
        metric_card(
            "Non-Retention Churn (1-Repeat)",
            f"{non_retention_churn:.2f}%",
            "Share of non-returning bookings",
        )
    with c4:
        avg_wait = float(filtered_df["lead_time"].mean())
        metric_card("Mean Booking Lead Time", f"{avg_wait:.1f} days", "Primary hazard driver")

    st.markdown("<br>", unsafe_allow_html=True)

    left, right = st.columns(2)

    with left:
        section_header("Cancellation Rate by Lead Time Window", "Attrition escalates sharply with longer booking horizons")
        lead_cancel = (
            filtered_df.groupby("lead_bucket", observed=False, as_index=False)
            .agg(Bookings=("hotel", "count"), Cancel_Rate=("is_canceled", lambda s: s.mean() * 100))
        )
        fig = px.bar(
            lead_cancel,
            x="lead_bucket",
            y="Cancel_Rate",
            color_discrete_sequence=[RED],
            text=lead_cancel["Cancel_Rate"].map(lambda v: f"{v:.1f}%"),
            labels={"lead_bucket": "Lead Time Bucket", "Cancel_Rate": "Cancellation Rate (%)"},
        )
        fig.update_traces(textposition="outside")
        fig = chart_layout(fig, 370)
        fig.update_yaxes(range=[0, max(float(lead_cancel["Cancel_Rate"].max()) * 1.16, 15)])
        st.plotly_chart(fig, width="stretch", key="chart_lead_cancel")

    with right:
        section_header("Cancellation Rate by Market Segment", "Channel risk comparison sorted highest to lowest")
        seg_cancel = (
            filtered_df.groupby("market_segment", as_index=False)
            .agg(
                Bookings=("hotel", "count"),
                Cancel_Rate=("is_canceled", lambda s: s.mean() * 100),
                Lost_Rev=("lost_revenue", "sum"),
            )
            .sort_values("Cancel_Rate", ascending=True)
        )
        fig = px.bar(
            seg_cancel,
            x="Cancel_Rate",
            y="market_segment",
            orientation="h",
            color_discrete_sequence=[NAVY],
            text=seg_cancel["Cancel_Rate"].map(lambda v: f"{v:.1f}%"),
            hover_data=["Bookings", "Lost_Rev"],
            labels={"Cancel_Rate": "Cancellation Rate (%)", "market_segment": "Market Segment"},
        )
        fig.update_traces(textposition="outside")
        fig = chart_layout(fig, 370)
        fig.update_xaxes(range=[0, max(float(seg_cancel["Cancel_Rate"].max()) * 1.18, 15)])
        fig.update_yaxes(type="category", categoryorder="total ascending", autorange=True)
        st.plotly_chart(fig, width="stretch", key="chart_seg_cancel")

    left, right = st.columns(2)

    with left:
        section_header("Engagement Shield: Special Requests vs Cancellation", "Guests with special requests cancel far less often")
        req_df = (
            filtered_df[filtered_df["total_of_special_requests"] <= 5]
            .groupby("total_of_special_requests", as_index=False)
            .agg(Bookings=("hotel", "count"), Cancel_Rate=("is_canceled", lambda s: s.mean() * 100))
        )
        fig = px.line(
            req_df,
            x="total_of_special_requests",
            y="Cancel_Rate",
            markers=True,
            labels={"total_of_special_requests": "Number of Special Requests", "Cancel_Rate": "Cancellation Rate (%)"},
        )
        fig.update_traces(line=dict(color=NAVY, width=3), marker=dict(color=RED, size=9))
        st.plotly_chart(chart_layout(fig, 360), width="stretch")

    with right:
        section_header("Deposit Policy & Customer Type Risk", "Note: Non-Refund entries reflect historical bulk/group blocks")
        dep_df = (
            filtered_df.groupby("deposit_type", as_index=False)
            .agg(Bookings=("hotel", "count"), Cancel_Rate=("is_canceled", lambda s: s.mean() * 100))
        )
        fig = px.bar(
            dep_df,
            x="deposit_type",
            y="Cancel_Rate",
            color="deposit_type",
            color_discrete_sequence=[NAVY, RED, GRAY],
            text=dep_df["Cancel_Rate"].map(lambda v: f"{v:.1f}%"),
            hover_data=["Bookings"],
            labels={"deposit_type": "Deposit Type", "Cancel_Rate": "Cancellation Rate (%)"},
        )
        fig.update_traces(textposition="outside")
        fig = chart_layout(fig, 360)
        fig.update_yaxes(range=[0, max(float(dep_df["Cancel_Rate"].max()) * 1.16, 15)])
        st.plotly_chart(fig, width="stretch")


# =========================================================
# PAGE 5: CUSTOMER BEHAVIOR & RFM / LTV
# =========================================================

elif page == "Customer Behavior & RFM":
    page_header(
        "CUSTOMER BEHAVIOR & RFM / LTV",
        "Customer Behavior, RFM Segmentation & Lifetime Value",
        "Cohort-level RFM scoring, churn exposure, and Expected Net LTV across geographic & channel profiles.",
    )

    action_banner(insights["customer_action"])

    min_vol = st.slider(
        "Minimum bookings per guest profile (Country × Market Segment × Customer Type) for RFM ranking",
        min_value=1,
        max_value=50,
        value=10,
        step=1,
    )

    rfm_df, rfm_summary = compute_rfm_churn_ltv(filtered_df, min_bookings=min_vol)
    k_repeat = rag_kpis[2]

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        metric_card(
            "Qualified Profiles",
            f"{rfm_summary['qualified_profiles']:,}",
            f"Of {rfm_summary['total_profiles']:,} total cohorts",
        )
    with c2:
        metric_card(
            k_repeat["name"],
            k_repeat["formatted_value"],
            f"Target {k_repeat['green_rule']}",
            k_repeat["rag_status"],
            k_repeat["rag_color"],
            k_repeat["rag_bg"],
        )
    with c3:
        metric_card(
            "Avg Realized LTV / Stay",
            f"${rfm_summary['avg_realized_ltv']:,.2f}",
            "AOV × Retention Multiplier",
        )
    with c4:
        metric_card(
            "Avg Expected Net LTV / Booking",
            f"${rfm_summary['avg_expected_net_ltv']:,.2f}",
            "Cancel-adjusted Net Value × Retention",
        )

    st.markdown("<br>", unsafe_allow_html=True)

    if len(rfm_df) > 0:
        left, right = st.columns(2)

        with left:
            section_header("RFM Segment Portfolio", "Distribution of guest cohorts across behavioral segments")
            seg_counts = rfm_df["RFM_Segment"].value_counts().reset_index()
            seg_counts.columns = ["RFM Segment", "Profiles"]
            fig = px.bar(
                seg_counts,
                x="Profiles",
                y="RFM Segment",
                orientation="h",
                color="RFM Segment",
                color_discrete_sequence=CHART_COLORS,
                text="Profiles",
            )
            fig.update_layout(yaxis=dict(categoryorder="total ascending"), showlegend=False)
            fig.update_traces(textposition="outside")
            fig = chart_layout(fig, 380)
            fig.update_xaxes(range=[0, max(int(seg_counts["Profiles"].max()) * 1.16, 10)])
            st.plotly_chart(fig, width="stretch")

        with right:
            section_header("Realized Revenue vs Pre-Arrival Churn Rate", "Bubble size indicates Expected Net LTV per Booking")
            top_scatter = rfm_df.head(60)
            fig = px.scatter(
                top_scatter,
                x="pre_arrival_churn_rate",
                y="realized_revenue",
                size="expected_net_ltv_per_booking",
                color="RFM_Segment",
                hover_name="profile_id",
                hover_data=["total_bookings", "repeat_rate", "RFM_score"],
                color_discrete_sequence=CHART_COLORS,
                labels={
                    "pre_arrival_churn_rate": "Pre-Arrival Churn Rate (%)",
                    "realized_revenue": "Total Realized Revenue ($)",
                },
            )
            st.plotly_chart(chart_layout(fig, 380), width="stretch")

    left, right = st.columns(2)

    with left:
        section_header("Top 10 Guest Origin Countries", "Booking volume and realized stays by country code")
        country_df = (
            filtered_df.groupby("country", as_index=False)
            .agg(Reservations=("hotel", "count"), Realized_Rev=("realized_revenue", "sum"))
            .sort_values("Reservations", ascending=False)
            .head(10)
        )
        fig = px.bar(
            country_df,
            x="country",
            y="Reservations",
            color_discrete_sequence=[NAVY],
            hover_data=["Realized_Rev"],
            labels={"country": "Country ISO Code"},
        )
        st.plotly_chart(chart_layout(fig, 360), width="stretch")

    with right:
        section_header("Guest Party Composition & Meal Mix", "Dominant booking party profiles")
        party_df = filtered_df["guest_party_type"].value_counts().reset_index()
        party_df.columns = ["Party Type", "Reservations"]
        fig = px.pie(
            party_df,
            names="Party Type",
            values="Reservations",
            hole=0.58,
            color_discrete_sequence=[NAVY, RED, RED_LIGHT, GRAY, PINK_LIGHT],
        )
        fig.update_traces(textinfo="percent", marker=dict(line=dict(color="white", width=3)))
        st.plotly_chart(chart_layout(fig, 360), width="stretch")

    section_header("RFM, Churn & Customer Lifetime Value Table", "Ranked by Total Realized Revenue")
    if len(rfm_df) > 0:
        display_rfm = rfm_df[
            [
                "profile_id",
                "RFM_Segment",
                "total_bookings",
                "completed_stays",
                "pre_arrival_churn_rate",
                "repeat_rate",
                "recency_days",
                "RFM_score",
                "realized_revenue",
                "expected_net_ltv_per_booking",
            ]
        ].rename(
            columns={
                "profile_id": "Guest Profile",
                "RFM_Segment": "Segment",
                "total_bookings": "Bookings",
                "completed_stays": "Done",
                "pre_arrival_churn_rate": "Cancel %",
                "repeat_rate": "Repeat %",
                "recency_days": "Recency (d)",
                "RFM_score": "RFM",
                "realized_revenue": "Realized ($)",
                "expected_net_ltv_per_booking": "Net LTV ($)",
            }
        )
        display_rfm["Cancel %"] = display_rfm["Cancel %"].round(2)
        display_rfm["Repeat %"] = display_rfm["Repeat %"].round(2)
        display_rfm["Realized ($)"] = display_rfm["Realized ($)"].round(2)
        display_rfm["Net LTV ($)"] = display_rfm["Net LTV ($)"].round(2)

        st.dataframe(display_rfm.head(100), width="stretch", hide_index=True)
        st.download_button(
            "Download Full RFM & LTV Cohort Table (CSV)",
            data=display_rfm.to_csv(index=False).encode("utf-8"),
            file_name="hotel_rfm_churn_ltv_profiles.csv",
            mime="text/csv",
        )


# =========================================================
# PAGE 6: DATA QUALITY & STAR SCHEMA
# =========================================================

elif page == "Data Quality & Star Schema":
    page_header(
        "DATA QUALITY, ETL & STAR SCHEMA",
        "Data Pipeline, Star Schema & BI Governance",
        "Complete lineage from raw ingestion (119,390 rows) to validated Star Schema, RAG rules, and action plan.",
    )

    if audit_info:
        e1, e2, e3, e4 = st.columns(4)
        with e1:
            metric_card("Raw Records", f"{audit_info['raw_rows']:,}", f"{audit_info['raw_cols']} source columns")
        with e2:
            metric_card(
                "Duplicates Removed",
                f"{audit_info['duplicates_removed']:,}",
                f"{audit_info['duplicate_rate_pct']}% exact duplicate rate",
            )
        with e3:
            metric_card(
                "Clean Records",
                f"{audit_info['final_clean_rows']:,}",
                f"{audit_info['arrival_date_min']} to {audit_info['arrival_date_max']}",
            )
        with e4:
            fk_text = "PASS (100%)" if audit_info["fk_integrity_ok"] else "CHECK"
            metric_card(
                "Star Schema Integrity",
                fk_text,
                "1 Fact Table + 6 Dimension Tables",
                "GREEN" if audit_info["fk_integrity_ok"] else "RED",
                RAG_GREEN if audit_info["fk_integrity_ok"] else RAG_RED,
                "#E8F6EF" if audit_info["fk_integrity_ok"] else "#FCEBEC",
            )

    st.markdown("<br>", unsafe_allow_html=True)

    # ETL Pipeline Stages
    section_header(
        "End-to-End ETL Pipeline Architecture",
        "Reproducible via <code>python 03_Analysis/build_star_schema.py</code>",
    )
    s1, s2, s3, s4 = st.columns(4)
    etl_steps = [
        (
            "1. Extract & Profile",
            "Ingest <code>hotel_bookings.csv</code> (119,390 × 32). Profile duplicates (31,994) and missing fields (<code>company</code>, <code>agent</code>, <code>country</code>, <code>children</code>).",
        ),
        (
            "2. Deduplicate & Impute",
            "Drop 31,994 exact duplicate rows leaving 87,396 unique records. Impute categoricals as <code>Unknown</code> and <code>children</code> as <code>0</code>.",
        ),
        (
            "3. Validate & Flag",
            "Convert 1 negative ADR (<code>-6.38</code>) to <code>NaN</code>; flag 3 extreme ADR > $500 records (<code>adr_extreme_flag</code>); cast <code>reservation_status_date</code>.",
        ),
        (
            "4. Star Schema Load",
            "Materialize <code>fact_hotel_bookings</code> (87,396 rows) linked to 6 surrogate-key dimensions with verified 100% referential integrity.",
        ),
    ]
    for col, (st_title, st_body) in zip([s1, s2, s3, s4], etl_steps):
        with col:
            html_step = (
                '<div class="etl-step-box">'
                f'<div style="color:#192F49;font-weight:700;font-size:13.5px;margin-bottom:6px;">{st_title}</div>'
                f'<div style="color:#5C6B7F;font-size:12px;line-height:1.5;">{st_body}</div>'
                "</div>"
            )
            st.markdown(html_step, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    left, right = st.columns([1.2, 1.0])

    with left:
        section_header("Star Schema Architecture Diagram", "Central Fact Table connected to 6 Conformed Dimensions")
        st.plotly_chart(render_star_schema_diagram(audit_info), width="stretch")

    with right:
        section_header("Interactive Star Schema Table Inspector", "Preview actual generated Star Schema tables")
        if star_previews:
            chosen_tbl = st.selectbox("Select Star Schema Table", list(star_previews.keys()))
            row_count = (
                audit_info["star_schema_tables"].get(chosen_tbl, "N/A") if audit_info else "N/A"
            )
            st.caption(f"Table `{chosen_tbl}.csv` — Total Rows: **{row_count:,}**")
            st.dataframe(star_previews[chosen_tbl], width="stretch", hide_index=True)
        else:
            st.info("Run `python 03_Analysis/build_star_schema.py` to generate Star Schema CSV tables.")

    # KPI RAG Rule Matrix & Strategic Action Plan
    st.markdown("<br>", unsafe_allow_html=True)
    section_header("KPI Definitions & RAG Threshold Governance", "Live evaluation across the currently selected dataset slice")
    rag_table = pd.DataFrame(
        [
            {
                "KPI Name": k["name"],
                "Formula": k["formula"],
                "Green": k["green_rule"],
                "Amber": k["amber_rule"],
                "Red": k["red_rule"],
                "Current Value": k["formatted_value"],
                "Status": k["rag_status"],
            }
            for k in rag_kpis
        ]
    )
    st.dataframe(rag_table, width="stretch", hide_index=True)

    st.markdown("<br>", unsafe_allow_html=True)
    section_header("Strategic Recommendations Matrix (Retention & Revenue Growth)", "Actionable priorities aligned to BI findings")
    rec1, rec2 = st.columns(2)
    with rec1:
        insight_card(
            "Priority 1 — Staged Deposit & Reminder Policy for Long Lead Bookings",
            "Lead times >180 days show 39.74% cancellation vs 8.43% for 0–7 days. Introduce automated 30-day pre-arrival reconfirmation and partial refundable commitment for >90-day OTA bookings.",
            accent=RED,
        )
        insight_card(
            "Priority 2 — Shift High-Value Online TA Cohorts to Direct Loyalty Channel",
            "Online TA drives 80.92% of lost revenue ($9.29M) and only 1.12% repeat stays. Offer direct-booking perks (free breakfast, late check-out, or room-upgrade priority) at check-out to convert repeat OTA guests.",
            accent=RED,
        )
    with rec2:
        insight_card(
            "Priority 3 — Pre-Stay Personalization Trigger (Special Requests Effect)",
            "Reservations with 2+ special requests show lower cancellation (20.35% vs 33.20% with 0 requests). Automate a pre-arrival preference email 14 days before check-in to boost commitment.",
            accent=NAVY,
        )
        insight_card(
            "Priority 4 — Dynamic Seasonal Overbooking & Corporate Contract Expansion",
            "Corporate (12.11% cancel, 34.31% repeat) and Direct (14.72% cancel) provide stable base demand. Use historical channel cancel probabilities to calibrate Peak (Jul–Aug) vs Off-Peak room pricing.",
            accent=NAVY,
        )

st.markdown(
    """
    <div class="footer">
        Hotel Insights BI Suite • Kelompok 1 Teknik Informatika Universitas Negeri Malang •
        Built with Python, Pandas, Plotly & Streamlit
    </div>
    """,
    unsafe_allow_html=True,
)
