"""
Global Chocolate Revenue Performance Dashboard
===============================================
Revised Version — Simplified structure, page-specific filters, metric tables.

Pages:
  1. Executive Overview
  2. Sales Channel Performance
  3. Product Type Performance
  4. Product-Channel Alignment
  5. Brand & Country Performance
  6. Payment Method Analysis

Framework : Streamlit + Pandas + Plotly
Dataset   : chocolate_sales_2025_dataset.csv (500 rows, 10 columns)
"""

import os
from pathlib import Path
from datetime import datetime, date
from plotly.subplots import make_subplots

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ─────────────────────────────────────────────────────────────────────────────
# PAGE CONFIG  (must be first Streamlit call)
# ─────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Chocolate Revenue Dashboard",
    page_icon="🍫",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────────────────────────────────
# DESIGN TOKENS
# ─────────────────────────────────────────────────────────────────────────────
C_DARK        = "#2C1A0E"   # deep espresso
C_MID         = "#6B3A2A"   # medium brown
C_ACCENT      = "#A0522D"   # sienna
C_CARAMEL     = "#C68642"   # caramel gold
C_GOLD_LIGHT  = "#E8C07D"   # pale gold
C_BG          = "#FAF6F1"   # warm off-white
C_PANEL       = "#F3EBE0"   # pale mocha
C_BORDER      = "#DDD0C0"   # warm tan
C_WHITE       = "#FFFFFF"
C_UNIT_LINE   = "#7A7168"   # warm gray / taupe for unit-sold lines

CHANNEL_COLORS = {
    "Convenience Store": "#2C1A0E",
    "Specialty Store":   "#6B3A2A",
    "Supermarket":       "#C68642",
    "Online":            "#A0522D",
}
PRODUCT_COLORS = {
    "Chocolate Box":   "#2C1A0E",
    "Milk Chocolate":  "#5C3317",
    "Truffles":        "#8B4513",
    "Chocolate Bar":   "#A0522D",
    "Dark Chocolate":  "#C68642",
    "White Chocolate": "#D2A679",
}

# Sidebar contrast helpers — decide readable text color over `C_PANEL`
def _hex_to_rgb(h: str):
    h = h.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

def _luminance(rgb):
    # relative luminance per WCAG
    def _lin(c):
        c = c / 255.0
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = rgb
    return 0.2126 * _lin(r) + 0.7152 * _lin(g) + 0.0722 * _lin(b)

# Choose sidebar text color to contrast with panel background
_panel_lum = _luminance(_hex_to_rgb(C_PANEL))
SIDEBAR_TEXT_COLOR = C_DARK if _panel_lum > 0.5 else C_WHITE
SIDEBAR_TITLE_COLOR = SIDEBAR_TEXT_COLOR

# ─────────────────────────────────────────────────────────────────────────────
# GLOBAL CSS
# ─────────────────────────────────────────────────────────────────────────────
st.markdown(f"""
<style>
html, body, [data-testid="stAppViewContainer"],
[data-testid="stMain"], .main {{
    background-color: {C_BG} !important;
    color: {C_DARK} !important;
}}
[data-testid="stSidebar"] {{
    background-color: {C_PANEL} !important;
    border-right: 1px solid {C_BORDER};
}}
[data-testid="stSidebar"] label {{ color: {C_MID} !important; font-size: 13px; }}

/* Tabs */
[data-testid="stTabs"] [data-baseweb="tab-list"] {{
    display: flex;
    width: 100%;
    background: {C_PANEL};
    border-radius: 10px;
    padding: 8px;
    gap: 8px;
    box-sizing: border-box;
}}
[data-baseweb="tab"] {{
    flex: 1 1 auto;
    display: flex;
    align-items: center;
    justify-content: center;
    background: transparent !important;
    color: {C_MID} !important;
    font-weight: 700;
    font-size: 13px;
    border-radius: 20px !important;
    padding: 8px 12px !important;
    border: 1px solid {C_BORDER} !important;
    transition: background .12s ease, color .12s ease, transform .08s ease;
    margin: 0 !important;
    min-width: 80px;
}}
[data-baseweb="tab"]:hover {{
    background: {C_ACCENT}22 !important;
    color: {C_DARK} !important;
    transform: translateY(-1px);
}}
[aria-selected="true"][data-baseweb="tab"] {{
    background: {C_DARK} !important;
    color: {C_WHITE} !important;
    border: 1px solid {C_DARK} !important;
    box-shadow: 0 2px 6px rgba(0,0,0,0.08);
}}

/* Sidebar widget selection accent (use theme accent instead of red) */
[data-testid="stSidebar"] [role="option"][aria-selected="true"] {{
    background: {C_DARK} !important;
    color: {C_WHITE} !important;
}}
[data-testid="stSidebar"] [role="option"]:hover {{
    background: {C_ACCENT}22 !important;
    color: {C_WHITE} !important;
}}
[data-testid="stSidebar"] .stMultiSelect div[role="listitem"] > div {{
    background: {C_ACCENT}11 !important;
}}
/* Sidebar option text colors */
[data-testid="stSidebar"] [role="option"] {{
    color: {C_DARK} !important;
}}
[data-testid="stSidebar"] .stMultiSelect [data-baseweb="tag"] {{
    background: {C_ACCENT} !important;
    color: {C_WHITE} !important;
    border: none !important;
}}

/* KPI cards */
.kpi-wrap {{
    background: {C_WHITE};
    border: 1px solid {C_BORDER};
    border-left: 4px solid {C_ACCENT};
    border-radius: 8px;
    padding: 14px 16px 12px 16px;
    min-height: 80px;
    box-shadow: 0 1px 4px rgba(44,26,14,.07);
    margin-top: 12px;☺
    margin-bottom: 0px;
}}
.kpi-label {{
    font-size: 10px;
    font-weight: 700;
    color: {C_MID};
    text-transform: uppercase;
    letter-spacing: .07em;
    margin-bottom: 5px;
}}
.kpi-value {{
    font-size: 22px;
    font-weight: 800;
    color: {C_DARK};
    line-height: 1.1;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}}
.kpi-sub {{
    font-size: 11px;
    color: {C_CARAMEL};
    margin-top: 4px;
}}

/* Section titles */
.sec-title {{
    font-size: 20px;
    font-weight: 1000;
    color: {C_DARK};
    margin: 4px 0 2px 0;
    letter-spacing: -.01em;
}}
.sec-sub {{
    font-size: 13px;
    color: {C_MID};
    margin-bottom: 14px;
    line-height: 1.5;
}}

/* Divider */
.divider {{
    border: none;
    border-top: 0px solid {C_BORDER};
    margin: 16px 0;
}}

/* Filter bar */
.filter-bar {{
    background: {C_PANEL};
    border: 1px solid {C_BORDER};
    border-radius: 8px;
    padding: 12px 16px 4px 16px;
    margin-bottom: 16px;
}}

/* Table label */
.tbl-label {{
    font-size: 11.2px;
    font-weight: 700;
    color: {C_MID};
    text-transform: uppercase;
    letter-spacing: .05em;
    margin: 6px 0 2px 0;
    line-height: 1.1;
}}

/* Dataset info */
.ds-panel {{
    background: {C_WHITE};
    border: 1px solid {C_BORDER};
    border-radius: 8px;
    padding: 12px 14px;
    margin-bottom: 10px;
    font-size: 12px;
    color: {C_MID};
    line-height: 1.7;
}}
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# SMALL UI HELPERS
# ─────────────────────────────────────────────────────────────────────────────
def kpi(label: str, value: str, sub: str = ""):
    sub_html = f'<div class="kpi-sub">{sub}</div>' if sub else ""
    st.markdown(
        f'<div class="kpi-wrap">'
        f'<div class="kpi-label">{label}</div>'
        f'<div class="kpi-value">{value}</div>'
        f'{sub_html}</div>',
        unsafe_allow_html=True,
    )

def section(title: str, subtitle: str = ""):
    st.markdown(f'<div class="sec-title">{title}</div>', unsafe_allow_html=True)
    if subtitle:
        st.markdown(f'<div class="sec-sub">{subtitle}</div>', unsafe_allow_html=True)

def divider(top: int = 4, bottom: int = 8):
    st.markdown(
        f"""
        <div style="
            height: 1px;
            margin: {top}px 0 {bottom}px 0;
            padding: 0;
        "></div>
        """,
        unsafe_allow_html=True,
    )   

def tbl_label(text: str):
    st.markdown(f'<div class="tbl-label">{text}</div>', unsafe_allow_html=True)

def fmt_usd(v) -> str:
    if pd.isna(v): return "—"
    v = float(v)
    if v >= 1_000_000: return f"${v/1_000_000:.2f}M"
    if v >= 1_000:     return f"${v/1_000:.1f}K"
    return f"${v:,.0f}"

def fmt_pct(v) -> str:
    if pd.isna(v): return "—"
    return f"{float(v):.1f}%"


# ─────────────────────────────────────────────────────────────────────────────
# PLOTLY SHARED LAYOUT HELPER
# ─────────────────────────────────────────────────────────────────────────────
_PLY_BASE = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor=C_BG,
    font=dict(family="Georgia, 'Times New Roman', serif", color=C_DARK, size=12),
    margin=dict(l=8, r=8, t=44, b=8),
    hoverlabel=dict(bgcolor=C_WHITE, font_size=12, font_color=C_DARK),
)

def apply_layout(fig, title="", h=380):
    fig.update_layout(
        title=dict(text=f"<b>{title}</b>", font=dict(size=14, color=C_DARK), x=0.01),
        height=h,
        **_PLY_BASE,
    )
    fig.update_xaxes(gridcolor=C_BORDER, linecolor=C_BORDER, tickfont_color=C_MID)
    fig.update_yaxes(gridcolor=C_BORDER, linecolor=C_BORDER, tickfont_color=C_MID)
    return fig


# ─────────────────────────────────────────────────────────────────────────────
# DATA — load / validate / clean
# ─────────────────────────────────────────────────────────────────────────────
REQUIRED_COLS = [
    "Sale_ID", "Date", "Brand", "Product_Type", "Country",
    "Sales_Channel", "Payment_Method", "Price_USD", "Units_Sold", "Revenue_USD",
]
DEFAULT_CSV = Path("data/chocolate_sales_2025_dataset.csv")


@st.cache_data(show_spinner=False)
def load_csv(src) -> pd.DataFrame:
    return pd.read_csv(src) if isinstance(src, str) else pd.read_csv(src)


def validate_cols(df: pd.DataFrame) -> list:
    return [c for c in REQUIRED_COLS if c not in df.columns]


def clean_df(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    bad = df["Date"].isna().sum()
    if bad > 0:
        st.warning(f"⚠️  {bad} rows had unparseable dates and were removed.")
    df = df.dropna(subset=["Date"])
    for c in ["Brand", "Product_Type", "Country", "Sales_Channel", "Payment_Method"]:
        df[c] = df[c].str.strip()
    for c in ["Price_USD", "Units_Sold", "Revenue_USD"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df = df.dropna(subset=["Price_USD", "Units_Sold", "Revenue_USD"])
    df = df.drop_duplicates()
    df["Month"] = df["Date"].dt.to_period("M").dt.to_timestamp()
    return df


# ─────────────────────────────────────────────────────────────────────────────
# PAGE-SPECIFIC FILTER BAR
# Renders only the widgets relevant to each page.
# Returns filtered DataFrame.
# ─────────────────────────────────────────────────────────────────────────────
def filter_bar(df: pd.DataFrame, page_key: str, fields: list) -> pd.DataFrame:
    """
    `fields` is an ordered list of filter names to show.
    Allowed values: "date", "country", "brand", "product_type",
                    "sales_channel", "payment_method"
    """
    # Render a compact, read-only filter summary using the global sidebar selections.
    with st.container():
        st.markdown('<div class="filter-bar">', unsafe_allow_html=True)
        n = len(fields)
        cols = st.columns(min(n, 6))

        # Read global selections from session state (set by sidebar_filters)
        date_range = st.session_state.get("g_date", (df["Date"].min().date(), df["Date"].max().date()))
        sel_country = st.session_state.get("g_country", [])
        sel_brand = st.session_state.get("g_brand", [])
        sel_product = st.session_state.get("g_product", [])
        sel_channel = st.session_state.get("g_channel", [])
        sel_payment = st.session_state.get("g_payment", [])

        for i, field in enumerate(fields):
            c = cols[i % 6]
            with c:
                if field == "date":
                    st.markdown('<div class="tbl-label">Date Range</div>', unsafe_allow_html=True)
                    st.markdown(f"<div style='color:{C_MID};font-size:13px;'>{date_range[0]} — {date_range[1]}</div>", unsafe_allow_html=True)
                elif field == "country":
                    st.markdown('<div class="tbl-label">Country</div>', unsafe_allow_html=True)
                    st.markdown(f"<div style='color:{C_MID};font-size:13px;'>{', '.join(sel_country) if sel_country else 'All'}</div>", unsafe_allow_html=True)
                elif field == "brand":
                    st.markdown('<div class="tbl-label">Brand</div>', unsafe_allow_html=True)
                    st.markdown(f"<div style='color:{C_MID};font-size:13px;'>{', '.join(sel_brand) if sel_brand else 'All'}</div>", unsafe_allow_html=True)
                elif field == "product_type":
                    st.markdown('<div class="tbl-label">Product Type</div>', unsafe_allow_html=True)
                    st.markdown(f"<div style='color:{C_MID};font-size:13px;'>{', '.join(sel_product) if sel_product else 'All'}</div>", unsafe_allow_html=True)
                elif field == "sales_channel":
                    st.markdown('<div class="tbl-label">Sales Channel</div>', unsafe_allow_html=True)
                    st.markdown(f"<div style='color:{C_MID};font-size:13px;'>{', '.join(sel_channel) if sel_channel else 'All'}</div>", unsafe_allow_html=True)
                elif field == "payment_method":
                    st.markdown('<div class="tbl-label">Payment Method</div>', unsafe_allow_html=True)
                    st.markdown(f"<div style='color:{C_MID};font-size:13px;'>{', '.join(sel_payment) if sel_payment else 'All'}</div>", unsafe_allow_html=True)

        st.markdown("</div>", unsafe_allow_html=True)

    # Build mask
    mask = (
        (df["Date"] >= pd.Timestamp(date_range[0])) &
        (df["Date"] <= pd.Timestamp(date_range[1]))
    )
    if sel_country:  mask &= df["Country"].isin(sel_country)
    if sel_brand:    mask &= df["Brand"].isin(sel_brand)
    if sel_product:  mask &= df["Product_Type"].isin(sel_product)
    if sel_channel:  mask &= df["Sales_Channel"].isin(sel_channel)
    if sel_payment:  mask &= df["Payment_Method"].isin(sel_payment)

    return df[mask].copy()


def apply_global_filters(df: pd.DataFrame) -> pd.DataFrame:
    """Apply sidebar global filters stored in session_state to `df` and return filtered DataFrame."""
    # Read global selections from session state (set by sidebar_filters)
    date_range = st.session_state.get("g_date", (df["Date"].min().date(), df["Date"].max().date()))
    sel_country = st.session_state.get("g_country", [])
    sel_brand = st.session_state.get("g_brand", [])
    sel_product = st.session_state.get("g_product", [])
    sel_channel = st.session_state.get("g_channel", [])
    sel_payment = st.session_state.get("g_payment", [])

    mask = (
        (df["Date"] >= pd.Timestamp(date_range[0])) &
        (df["Date"] <= pd.Timestamp(date_range[1]))
    )
    if sel_country:  mask &= df["Country"].isin(sel_country)
    if sel_brand:    mask &= df["Brand"].isin(sel_brand)
    if sel_product:  mask &= df["Product_Type"].isin(sel_product)
    if sel_channel:  mask &= df["Sales_Channel"].isin(sel_channel)
    if sel_payment:  mask &= df["Payment_Method"].isin(sel_payment)

    return df[mask].copy()

def apply_global_filters_except_date(df: pd.DataFrame) -> pd.DataFrame:
    """
    Apply all global sidebar filters except the Date Range filter.
    Use this for charts that should always show the full monthly trend.
    """
    sel_country = st.session_state.get("g_country", [])
    sel_brand = st.session_state.get("g_brand", [])
    sel_product = st.session_state.get("g_product", [])
    sel_channel = st.session_state.get("g_channel", [])
    sel_payment = st.session_state.get("g_payment", [])

    mask = pd.Series(True, index=df.index)

    if sel_country:
        mask &= df["Country"].isin(sel_country)

    if sel_brand:
        mask &= df["Brand"].isin(sel_brand)

    if sel_product:
        mask &= df["Product_Type"].isin(sel_product)

    if sel_channel:
        mask &= df["Sales_Channel"].isin(sel_channel)

    if sel_payment:
        mask &= df["Payment_Method"].isin(sel_payment)

    return df[mask].copy()


# ─────────────────────────────────────────────────────────────────────────────
# EMPTY STATE HELPER
# ─────────────────────────────────────────────────────────────────────────────
def empty_state():
    st.warning("No data matches the selected filters. Try broadening your selection.")


# ─────────────────────────────────────────────────────────────────────────────
# ── PAGE 1 : EXECUTIVE OVERVIEW ──────────────────────────────────────────────
# ─────────────────────────────────────────────────────────────────────────────
def build_overview_revenue_units_combo(
    df: pd.DataFrame,
    category_col: str,
    title: str,
    color_map: dict | None = None,
    h: int = 380,
):
    summary = (
        df.groupby(category_col)
        .agg(
            Revenue=("Revenue_USD", "sum"),
            Units_Sold=("Units_Sold", "sum"),
            Transactions=("Sale_ID", "nunique"),
        )
        .reset_index()
        .sort_values("Revenue", ascending=False)
    )

    palette = [C_DARK, C_MID, C_ACCENT, C_CARAMEL, C_GOLD_LIGHT, "#8B4513", "#D2A679"]

    if color_map:
        bar_colors = [
            color_map.get(v, C_ACCENT)
            for v in summary[category_col]
        ]
    else:
        bar_colors = [
            palette[i % len(palette)]
            for i in range(len(summary))
        ]

    fig = make_subplots(specs=[[{"secondary_y": True}]])

    fig.add_trace(
        go.Bar(
            x=summary[category_col],
            y=summary["Revenue"],
            name="Revenue",
            marker_color=bar_colors,
            text=summary["Revenue"].apply(fmt_usd),
            textposition="outside",
            customdata=np.stack([
                summary["Units_Sold"],
                summary["Transactions"],
            ], axis=-1),
            hovertemplate=(
                f"{category_col.replace('_', ' ')}: <b>%{{x}}</b><br>"
                "Revenue: $%{y:,.0f}<br>"
                "Units Sold: %{customdata[0]:,.0f}<br>"
                "Transactions: %{customdata[1]:,.0f}<extra></extra>"
            ),
        ),
        secondary_y=False,
    )

    fig.add_trace(
        go.Scatter(
            x=summary[category_col],
            y=summary["Units_Sold"],
            name="Units Sold",
            mode="lines+markers",
            line=dict(color=C_UNIT_LINE, width=2.8),
            marker=dict(
                size=9,
                color=C_UNIT_LINE,
                line=dict(color=C_WHITE, width=1.5),
            ),
            hovertemplate=(
                f"{category_col.replace('_', ' ')}: <b>%{{x}}</b><br>"
                "Units Sold: %{y:,.0f}<extra></extra>"
            ),
        ),
        secondary_y=True,
    )

    apply_layout(fig, title, h=h)

    fig.update_layout(
        showlegend=False,
        margin=dict(l=8, r=8, t=50, b=8),
    )

    fig.update_xaxes(tickangle=-20)

    fig.update_yaxes(
        title_text="Revenue",
        tickprefix="$",
        tickformat=",.0f",
        secondary_y=False,
    )

    fig.update_yaxes(
        title_text="Units Sold",
        tickformat=",",
        secondary_y=True,
    )

    return fig

def page_overview(df_raw: pd.DataFrame):
    section(
        "Executive Overview"
    )

    df = apply_global_filters(df_raw)
    if df.empty:
        empty_state(); return

    total_rev    = df["Revenue_USD"].sum()
    total_units  = df["Units_Sold"].sum()
    n_tx         = df["Sale_ID"].nunique()
    avg_rev_tx   = total_rev / n_tx if n_tx else 0

    top_ch = df.groupby("Sales_Channel")["Revenue_USD"].sum().idxmax()
    top_pt = df.groupby("Product_Type")["Revenue_USD"].sum().idxmax()
    top_br = df.groupby("Brand")["Revenue_USD"].sum().idxmax()
    top_co = df.groupby("Country")["Revenue_USD"].sum().idxmax()
    top_pm = df.groupby("Payment_Method")["Revenue_USD"].sum().idxmax()

    # ── KPI row 1 ─────────────────────────────────────────
    c1, c2, c3, c4 = st.columns(4)
    with c1: kpi("Total Revenue",        fmt_usd(total_rev))
    with c2: kpi("Units Sold",           f"{total_units:,}")
    with c3: kpi("Transactions",         f"{n_tx:,}")
    with c4: kpi("Avg Rev / Tx",         fmt_usd(avg_rev_tx))

    st.markdown("<br>", unsafe_allow_html=True)

    # ── KPI row 2 ─────────────────────────────────────────
    c6, c7, c8, c9 = st.columns(4)
    with c6:  kpi("Top Sales Channel",       top_ch)
    with c7:  kpi("Top Product Type",       top_pt)
    with c8:  kpi("Top Brand",         top_br)
    with c9:  kpi("Best Country by Revenue",      top_co)
    

    divider()


    # ── Monthly Revenue Trend + 3-Month MA + MoM Growth ───
    df_monthly = apply_global_filters_except_date(df_raw)

    monthly = (
        df_monthly.groupby("Month")["Revenue_USD"]
        .sum()
        .reset_index()
        .sort_values("Month")
    )

    monthly["Month_Str"] = monthly["Month"].dt.strftime("%b %Y")
    monthly["MA3"] = monthly["Revenue_USD"].rolling(3, min_periods=1).mean()
    monthly["MoM"] = monthly["Revenue_USD"].pct_change() * 100

    fig_month = make_subplots(
        rows=2,
        cols=1,
        shared_xaxes=True,
        row_heights=[0.68, 0.32],
        vertical_spacing=0.07,
    )

    fig_month.add_trace(
        go.Scatter(
            x=monthly["Month_Str"],
            y=monthly["Revenue_USD"],
            mode="lines+markers+text",
            name="",
            line=dict(color=C_DARK, width=2.8),
            marker=dict(size=7, color=C_DARK),
            text=monthly["Revenue_USD"].apply(fmt_usd),
            textposition="top center",
            textfont=dict(size=10, color=C_MID),
            hovertemplate="<b>%{x}</b><br>Revenue: $%{y:,.0f}<extra></extra>",
        ),
        row=1,
        col=1,
    )

    fig_month.add_trace(
        go.Scatter(
            x=monthly["Month_Str"],
            y=monthly["MA3"],
            mode="lines",
            name="",
            line=dict(color=C_CARAMEL, width=2.8, dash="dash"),
            hovertemplate="<b>%{x}</b><br>3-Month MA: $%{y:,.0f}<extra></extra>",
        ),
        row=1,
        col=1,
    )

    mom_colors = [
        C_ACCENT if (pd.isna(v) or v >= 0) else "#C0392B"
        for v in monthly["MoM"]
    ]

    fig_month.add_trace(
        go.Bar(
            x=monthly["Month_Str"],
            y=monthly["MoM"],
            name="",
            marker_color=mom_colors,
            text=monthly["MoM"].apply(
                lambda v: f"{v:+.1f}%" if not pd.isna(v) else ""
            ),
            textposition="outside",
            textfont=dict(size=10, color=C_MID),
            hovertemplate="<b>%{x}</b><br>MoM Growth: %{y:.1f}%<extra></extra>",
        ),
        row=2,
        col=1,
    )

    fig_month.update_layout(
        title=dict(
            text="<b>Monthly Revenue Trend</b>",
            font=dict(size=14, color=C_DARK),
            x=0.01,
        ),
        showlegend=False,
        height=540,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor=C_BG,
        font=dict(
            family="Montserrat, Segoe UI, Arial, sans-serif",
            color=C_DARK,
            size=12,
        ),
        margin=dict(l=8, r=8, t=60, b=8),
        hovermode="x unified",
        hoverlabel=dict(
            bgcolor=C_WHITE,
            font_size=12,
            font_color=C_DARK,
        ),
    )

    fig_month.update_yaxes(
        tickprefix="$",
        tickformat=",.0f",
        gridcolor=C_BORDER,
        linecolor=C_BORDER,
        tickfont_color=C_MID,
        row=1,
        col=1,
    )

    fig_month.update_yaxes(
        ticksuffix="%",
        gridcolor=C_BORDER,
        linecolor=C_BORDER,
        tickfont_color=C_MID,
        row=2,
        col=1,
    )

    fig_month.update_xaxes(
        gridcolor=C_BORDER,
        linecolor=C_BORDER,
        tickfont_color=C_MID,
    )

    st.plotly_chart(
        fig_month,
        use_container_width=True,
        key="ov_monthly_revenue_ma_mom_chart",
    )

    divider()

    # ── Row 1 below monthly trend ─────────────────────────
    ca, cb = st.columns(2)

    with ca:
        fig_channel = build_overview_revenue_units_combo(
            df=df,
            category_col="Sales_Channel",
            title="Revenue and Units by Sales Channel",
            color_map=CHANNEL_COLORS,
            h=390,
        )

        st.plotly_chart(
            fig_channel,
            use_container_width=True,
            key="ov_channel_revenue_units_combo",
        )

    with cb:
        fig_product_matrix = build_overview_revenue_units_combo(
            df=df,
            category_col="Product_Type",
            title="Revenue and Units by Product",
            color_map=PRODUCT_COLORS,
            h=390,
        )

        st.plotly_chart(
            fig_product_matrix,
            use_container_width=True,
            key="ov_product_performance_matrix",
        )

    divider()

    # ── Row 2 below monthly trend ─────────────────────────
    ca, cb = st.columns(2)

    with ca:
        fig_country = build_overview_revenue_units_combo(
            df=df,
            category_col="Country",
            title="Revenue and Units by Country",
            color_map=None,
            h=390,
        )

        st.plotly_chart(
            fig_country,
            use_container_width=True,
            key="ov_country_revenue_units_combo",
        )

    with cb:
        fig_brand_matrix = build_overview_revenue_units_combo(
            df=df,
            category_col="Brand",
            title="Revenue and Units by Brand",
            color_map=None,
            h=390,
        )

        st.plotly_chart(
            fig_brand_matrix,
            use_container_width=True,
            key="ov_brand_performance_matrix",
        )

    divider(top=6, bottom=8)


# ─────────────────────────────────────────────────────────────────────────────
# ── PAGE 2 : SALES CHANNEL PERFORMANCE ───────────────────────────────────────
# ─────────────────────────────────────────────────────────────────────────────

def apply_sales_channel_global_filters(df: pd.DataFrame) -> pd.DataFrame:
    """
    Apply global sidebar filters to the Sales Channel page.

    This intentionally ignores the global Sales Channel filter because this page
    compares sales channels against each other.
    """
    date_range = st.session_state.get(
        "g_date_range",
        st.session_state.get(
            "g_date",
            (df["Date"].min().date(), df["Date"].max().date())
        )
    )

    if not isinstance(date_range, (list, tuple)) or len(date_range) != 2:
        st.warning("Please complete the Date range filter first by selecting both a start date and an end date.")
        st.stop()

    sel_country = st.session_state.get("g_country", [])
    sel_brand = st.session_state.get("g_brand", [])
    sel_product = st.session_state.get("g_product", [])
    sel_payment = st.session_state.get("g_payment", [])

    mask = (
        (df["Date"] >= pd.Timestamp(date_range[0])) &
        (df["Date"] <= pd.Timestamp(date_range[1]))
    )

    if sel_country:
        mask &= df["Country"].isin(sel_country)

    if sel_brand:
        mask &= df["Brand"].isin(sel_brand)

    if sel_product:
        mask &= df["Product_Type"].isin(sel_product)

    if sel_payment:
        mask &= df["Payment_Method"].isin(sel_payment)

    return df[mask].copy()


def format_int(v) -> str:
    if pd.isna(v):
        return "—"
    return f"{int(v):,}"

def add_heatmap_value_labels(fig, pivot, threshold_ratio: float = 0.65):
    """
    Adds readable numerical labels to heatmaps.
    Dark cells get white text, light cells get dark text.
    """
    values = pivot.values
    max_val = values.max() if values.size else 0

    for y_label in pivot.index:
        for x_label in pivot.columns:
            value = pivot.loc[y_label, x_label]

            if value <= 0:
                continue

            text_color = C_WHITE if max_val and value >= max_val * threshold_ratio else "#1F130B"

            fig.add_annotation(
                x=x_label,
                y=y_label,
                text=fmt_usd(value),
                showarrow=False,
                font=dict(
                    color=text_color,
                    size=10,
                ),
            )

    return fig

def top_value_by_channel(df: pd.DataFrame, category_col: str, output_col: str) -> pd.DataFrame:
    """
    Finds the highest-revenue category value within each Sales_Channel.
    Example: top product type, top country, or top payment method per channel.
    """
    grouped = (
        df.groupby(["Sales_Channel", category_col], as_index=False)["Revenue_USD"]
        .sum()
        .sort_values(["Sales_Channel", "Revenue_USD"], ascending=[True, False])
    )

    top = (
        grouped.groupby("Sales_Channel", as_index=False)
        .head(1)[["Sales_Channel", category_col]]
        .rename(columns={category_col: output_col})
    )

    return top

def build_sales_channel_summary(df: pd.DataFrame) -> pd.DataFrame:
    total_revenue = df["Revenue_USD"].sum()

    summary = (
        df.groupby("Sales_Channel")
        .agg(
            Revenue=("Revenue_USD", "sum"),
            Units_Sold=("Units_Sold", "sum"),
            Transactions=("Sale_ID", "nunique"),
            Avg_Price=("Price_USD", "mean"),
        )
        .reset_index()
    )

    summary["Revenue_Share"] = (
        summary["Revenue"] / total_revenue * 100 if total_revenue else 0
    )

    summary["Avg_Revenue_Transaction"] = summary.apply(
        lambda r: r["Revenue"] / r["Transactions"] if r["Transactions"] else 0,
        axis=1,
    )

    summary["Wtd_Avg_Price"] = summary.apply(
        lambda r: r["Revenue"] / r["Units_Sold"] if r["Units_Sold"] else 0,
        axis=1,
    )

    top_product = top_value_by_channel(df, "Product_Type", "Top_Product_Type")
    top_country = top_value_by_channel(df, "Country", "Top_Country")
    top_payment = top_value_by_channel(df, "Payment_Method", "Top_Payment_Method")

    summary = (
        summary
        .merge(top_product, on="Sales_Channel", how="left")
        .merge(top_country, on="Sales_Channel", how="left")
        .merge(top_payment, on="Sales_Channel", how="left")
        .sort_values("Revenue", ascending=False)
    )

    return summary

def build_sales_product_channel_heatmap(df: pd.DataFrame):
    product_order = (
        df.groupby("Product_Type")["Revenue_USD"]
        .sum()
        .sort_values(ascending=False)
        .index
        .tolist()
    )

    channel_order = (
        df.groupby("Sales_Channel")["Revenue_USD"]
        .sum()
        .sort_values(ascending=False)
        .index
        .tolist()
    )

    pivot = (
        df.pivot_table(
            index="Product_Type",
            columns="Sales_Channel",
            values="Revenue_USD",
            aggfunc="sum",
            fill_value=0,
        )
        .reindex(index=product_order, columns=channel_order)
    )

    fig = go.Figure(go.Heatmap(
        z=pivot.values,
        x=pivot.columns.tolist(),
        y=pivot.index.tolist(),
        colorscale=[
            [0.0, "#FAF6F1"],
            [0.35, C_GOLD_LIGHT],
            [0.65, C_CARAMEL],
            [1.0, C_DARK],
        ],
        hovertemplate=(
            "Product Type: <b>%{y}</b><br>"
            "Sales Channel: <b>%{x}</b><br>"
            "Revenue: $%{z:,.0f}<extra></extra>"
        ),
        colorbar=dict(
            tickprefix="$",
            tickformat=",",
            thickness=12,
            tickfont=dict(color=C_MID, size=10),
        ),
    ))

    fig = add_heatmap_value_labels(fig, pivot)

    apply_layout(fig, "Product × Channel Revenue", h=410)

    return fig


def build_channel_efficiency_chart(summary: pd.DataFrame):
    fig = px.scatter(
        summary,
        x="Transactions",
        y="Avg_Revenue_Transaction",
        size="Revenue",
        color="Sales_Channel",
        text="Sales_Channel",
        color_discrete_map=CHANNEL_COLORS,
        hover_data={
            "Sales_Channel": True,
            "Revenue": ":,.0f",
            "Revenue_Share": ":.1f",
            "Units_Sold": ":,",
            "Transactions": ":,",
            "Wtd_Avg_Price": ":.2f",
            "Avg_Revenue_Transaction": ":.2f",
        },
        labels={
            "Transactions": "Transactions",
            "Avg_Revenue_Transaction": "Avg Revenue / Transaction",
            "Revenue": "Revenue",
            "Revenue_Share": "Revenue Share %",
            "Units_Sold": "Units Sold",
            "Wtd_Avg_Price": "Wtd Avg Price",
            "Sales_Channel": "Sales Channel",
        },
    )

    apply_layout(fig, "Channel Efficiency Matrix", h=410)

    fig.update_xaxes(tickformat=",")
    fig.update_yaxes(tickprefix="$", tickformat=",.0f")

    fig.update_traces(
        textposition="top center",
        textfont=dict(
            size=11,
            color=C_DARK,
        ),
        marker=dict(
            line=dict(color=C_WHITE, width=1.4),
        ),
    )

    fig.update_layout(
        showlegend=False,
        margin=dict(l=8, r=8, t=50, b=8),
    )

    return fig

# def build_revenue_share_chart(summary: pd.DataFrame):
#     data = summary.sort_values("Revenue_Share", ascending=True).copy()
#     max_share = data["Revenue_Share"].max() if not data.empty else 100

#     fig = go.Figure(go.Bar(
#         x=data["Revenue_Share"],
#         y=data["Sales_Channel"],
#         orientation="h",
#         marker_color=[
#             CHANNEL_COLORS.get(ch, C_ACCENT)
#             for ch in data["Sales_Channel"]
#         ],
#         text=data["Revenue_Share"].apply(lambda v: f"{v:.1f}%"),
#         textposition="outside",
#         hovertemplate=(
#             "<b>%{y}</b><br>"
#             "Revenue Share: %{x:.1f}%<extra></extra>"
#         ),
#     ))

#     apply_layout(fig, "Revenue Share by Channel", h=410)
#     fig.update_xaxes(
#         ticksuffix="%",
#         range=[0, max(max_share * 1.25, 10)]
#     )

#     return fig


# def build_product_mix_chart(df: pd.DataFrame):
#     mix = (
#         df.groupby(["Sales_Channel", "Product_Type"], as_index=False)["Revenue_USD"]
#         .sum()
#     )

#     mix["Channel_Total"] = mix.groupby("Sales_Channel")["Revenue_USD"].transform("sum")
#     mix["Revenue_Share"] = mix["Revenue_USD"] / mix["Channel_Total"] * 100

#     fig = px.bar(
#         mix,
#         x="Sales_Channel",
#         y="Revenue_Share",
#         color="Product_Type",
#         color_discrete_map=PRODUCT_COLORS,
#         custom_data=["Product_Type", "Revenue_USD", "Revenue_Share"],
#         labels={
#             "Sales_Channel": "Sales Channel",
#             "Revenue_Share": "Revenue Share",
#             "Product_Type": "Product Type",
#         },
#     )

#     apply_layout(fig, "Revenue Composition by Channel", h=440)
#     fig.update_layout(
#         barmode="stack",
#         legend=dict(
#             orientation="h",
#             y=-0.25,
#             x=0.01,
#             font_color=C_MID,
#         ),
#     )
#     fig.update_yaxes(ticksuffix="%", range=[0, 100])
#     fig.update_traces(
#         hovertemplate=(
#             "Sales Channel: <b>%{x}</b><br>"
#             "Product Type: <b>%{customdata[0]}</b><br>"
#             "Revenue: $%{customdata[1]:,.0f}<br>"
#             "Revenue Share: %{customdata[2]:.1f}%<extra></extra>"
#         )
#     )

#     return fig


def build_country_channel_heatmap(df: pd.DataFrame):
    channel_order = (
        df.groupby("Sales_Channel")["Revenue_USD"]
        .sum()
        .sort_values(ascending=False)
        .index
        .tolist()
    )

    pivot = (
        df.pivot_table(
            index="Country",
            columns="Sales_Channel",
            values="Revenue_USD",
            aggfunc="sum",
            fill_value=0,
        )
        .reindex(columns=channel_order)
    )

    fig = go.Figure(go.Heatmap(
        z=pivot.values,
        x=pivot.columns.tolist(),
        y=pivot.index.tolist(),
        colorscale=[
            [0.0, "#FAF6F1"],
            [0.35, C_GOLD_LIGHT],
            [0.65, C_CARAMEL],
            [1.0, C_DARK],
        ],
        hovertemplate=(
            "Country: <b>%{y}</b><br>"
            "Sales Channel: <b>%{x}</b><br>"
            "Revenue: $%{z:,.0f}<extra></extra>"
        ),
        colorbar=dict(
            tickprefix="$",
            tickformat=",",
            thickness=12,
            tickfont=dict(color=C_MID, size=10),
        ),
    ))

    fig = add_heatmap_value_labels(fig, pivot)

    apply_layout(fig, "Country × Channel Revenue", h=410)

    return fig

def build_brand_units_channel_grouped_bar(df: pd.DataFrame):
    brand_units = (
        df.groupby(["Brand", "Sales_Channel"], as_index=False)["Units_Sold"]
        .sum()
        .sort_values("Units_Sold", ascending=False)
    )

    top_brands = (
        brand_units.groupby("Brand")["Units_Sold"]
        .sum()
        .sort_values(ascending=False)
        .head(8)
        .index
        .tolist()
    )

    brand_units = brand_units[brand_units["Brand"].isin(top_brands)]

    palette = [C_DARK, C_MID, C_ACCENT, C_CARAMEL, C_GOLD_LIGHT, "#8B4513", "#D2A679"]
    channel_map = {
        ch: CHANNEL_COLORS.get(ch, palette[i % len(palette)])
        for i, ch in enumerate(sorted(brand_units["Sales_Channel"].unique()))
    }

    fig = px.bar(
        brand_units,
        x="Brand",
        y="Units_Sold",
        color="Sales_Channel",
        color_discrete_map=channel_map,
        barmode="group",
        labels={
            "Brand": "Brand",
            "Units_Sold": "Units Sold",
            "Sales_Channel": "Sales Channel",
        },
        hover_data={
            "Brand": True,
            "Sales_Channel": True,
            "Units_Sold": ":,",
        },
    )

    apply_layout(fig, "Brand Units by Sales Channel", h=410)
    fig.update_yaxes(tickformat=",")
    fig.update_xaxes(tickangle=-20)
    fig.update_layout(
        legend=dict(
            orientation="h",
            y=-0.25,
            x=0.01,
            font_color=C_MID,
        )
    )

    return fig


def render_sales_channel_page(df_raw: pd.DataFrame):
    section(
        "Sales Channel Performance"
    )

    df = apply_sales_channel_global_filters(df_raw)

    if df.empty:
        empty_state()
        return

    summary = build_sales_channel_summary(df)

    if summary.empty:
        st.warning("No sales channel summary can be generated from the selected filters.")
        return

    # ───────────────────────────────────────────────
    # ROW 1: Sales Channel Summary Table
    # ───────────────────────────────────────────────
    tbl_label("Sales Channel Summary Table")

    st.dataframe(pd.DataFrame({
        "Sales Channel": summary["Sales_Channel"].values,
        "Revenue Share %": summary["Revenue_Share"].apply(fmt_pct).values,
        "Units Sold": summary["Units_Sold"].apply(format_int).values,
        "Transactions": summary["Transactions"].apply(format_int).values,
        "Wtd Avg Price": summary["Wtd_Avg_Price"].apply(lambda v: f"${v:.2f}").values,
        "Top Product Type": summary["Top_Product_Type"].values,
        "Top Country": summary["Top_Country"].values,
        "Top Payment Method": summary["Top_Payment_Method"].values,
    }), use_container_width=True, hide_index=True)

    divider()

    # ───────────────────────────────────────────────
    # ROW 2: Efficiency Matrix + Country Heatmap
    # ───────────────────────────────────────────────
    left, right = st.columns([1.15, 1])

    with left:
        fig_efficiency = build_channel_efficiency_chart(summary)
        st.plotly_chart(
            fig_efficiency,
            use_container_width=True,
            key="sales_channel_efficiency_matrix",
        )

    with right:
        fig_country_channel = build_country_channel_heatmap(df)
        st.plotly_chart(
            fig_country_channel,
            use_container_width=True,
            key="sales_channel_country_heatmap",
        )

    divider()

    # ───────────────────────────────────────────────
    # ROW 3: Product Heatmap + Brand Units Grouped Bar
    # ───────────────────────────────────────────────
    left, right = st.columns([1, 1.15])

    with left:
        fig_product_channel = build_sales_product_channel_heatmap(df)
        st.plotly_chart(
            fig_product_channel,
            use_container_width=True,
            key="sales_channel_product_heatmap",
        )

    with right:
        fig_brand_units = build_brand_units_channel_grouped_bar(df)
        st.plotly_chart(
            fig_brand_units,
            use_container_width=True,
            key="sales_channel_brand_units_grouped_bar",
        )

def page_sales_channel(df_raw: pd.DataFrame):
    render_sales_channel_page(df_raw)


# ─────────────────────────────────────────────────────────────────────────────
# ── PAGE 3 : BRAND PERFORMANCE ───────────────────────────────────────────────
# ─────────────────────────────────────────────────────────────────────────────

def apply_brand_global_filters(df: pd.DataFrame) -> pd.DataFrame:
    """
    Apply global sidebar filters to the Brand page.

    This intentionally ignores the global Brand filter because this page
    compares brands against each other.
    """
    date_range = st.session_state.get(
        "g_date_range",
        st.session_state.get(
            "g_date",
            (df["Date"].min().date(), df["Date"].max().date())
        )
    )

    if not isinstance(date_range, (list, tuple)) or len(date_range) != 2:
        st.warning("Please complete the Date range filter first by selecting both a start date and an end date.")
        st.stop()

    sel_country = st.session_state.get("g_country", [])
    sel_product = st.session_state.get("g_product", [])
    sel_channel = st.session_state.get("g_channel", [])
    sel_payment = st.session_state.get("g_payment", [])

    mask = (
        (df["Date"] >= pd.Timestamp(date_range[0])) &
        (df["Date"] <= pd.Timestamp(date_range[1]))
    )

    if sel_country:
        mask &= df["Country"].isin(sel_country)

    if sel_product:
        mask &= df["Product_Type"].isin(sel_product)

    if sel_channel:
        mask &= df["Sales_Channel"].isin(sel_channel)

    if sel_payment:
        mask &= df["Payment_Method"].isin(sel_payment)

    return df[mask].copy()


def build_brand_summary_table(df: pd.DataFrame) -> pd.DataFrame:
    total_revenue = df["Revenue_USD"].sum()

    brand_summary = (
        df.groupby("Brand")
        .agg(
            Revenue=("Revenue_USD", "sum"),
            Units_Sold=("Units_Sold", "sum"),
            Transactions=("Sale_ID", "nunique"),
            Avg_Price=("Price_USD", "mean"),
        )
        .reset_index()
    )

    brand_summary["Revenue_Share"] = (
        brand_summary["Revenue"] / total_revenue * 100 if total_revenue else 0
    )

    brand_summary["Wtd_Avg_Price"] = brand_summary.apply(
        lambda r: r["Revenue"] / r["Units_Sold"] if r["Units_Sold"] else 0,
        axis=1,
    )

    top_country = (
        df.groupby(["Brand", "Country"], as_index=False)["Revenue_USD"]
        .sum()
        .sort_values(["Brand", "Revenue_USD"], ascending=[True, False])
        .groupby("Brand", as_index=False)
        .head(1)[["Brand", "Country"]]
        .rename(columns={"Country": "Top_Country"})
    )

    top_product = (
        df.groupby(["Brand", "Product_Type"], as_index=False)["Revenue_USD"]
        .sum()
        .sort_values(["Brand", "Revenue_USD"], ascending=[True, False])
        .groupby("Brand", as_index=False)
        .head(1)[["Brand", "Product_Type"]]
        .rename(columns={"Product_Type": "Top_Product_Type"})
    )

    top_channel = (
        df.groupby(["Brand", "Sales_Channel"], as_index=False)["Revenue_USD"]
        .sum()
        .sort_values(["Brand", "Revenue_USD"], ascending=[True, False])
        .groupby("Brand", as_index=False)
        .head(1)[["Brand", "Sales_Channel"]]
        .rename(columns={"Sales_Channel": "Top_Sales_Channel"})
    )

    brand_summary = (
        brand_summary
        .merge(top_country, on="Brand", how="left")
        .merge(top_product, on="Brand", how="left")
        .merge(top_channel, on="Brand", how="left")
        .sort_values("Revenue", ascending=False)
    )

    return brand_summary


def build_top3_brands_per_country_chart(df: pd.DataFrame):
    # Revenue by country and brand
    country_brand = (
        df.groupby(["Country", "Brand"], as_index=False)["Revenue_USD"]
        .sum()
    )

    # Keep top 3 brands per country
    top3 = (
        country_brand
        .sort_values(["Country", "Revenue_USD"], ascending=[True, False])
        .groupby("Country", group_keys=False)
        .head(3)
        .copy()
    )

    # Rank inside each country
    top3["Rank"] = (
        top3.groupby("Country")["Revenue_USD"]
        .rank(method="first", ascending=False)
        .astype(int)
    )

    # Country order by total country revenue
    country_order = (
        df.groupby("Country")["Revenue_USD"]
        .sum()
        .sort_values(ascending=True)
        .index
        .tolist()
    )

    top3["Country"] = pd.Categorical(
        top3["Country"],
        categories=country_order,
        ordered=True
    )
    top3 = top3.sort_values(["Country", "Rank"], ascending=[True, True])

    # simple colors by rank
    rank_colors = {
        1: C_DARK,
        2: C_CARAMEL,
        3: C_GOLD_LIGHT,
    }

    fig = go.Figure()

    for rank in [1, 2, 3]:
        d = top3[top3["Rank"] == rank]

        fig.add_trace(go.Bar(
            x=d["Revenue_USD"],
            y=[d["Country"], d["Brand"]],
            orientation="h",
            name=f"Top {rank}",
            marker_color=rank_colors[rank],
            hovertemplate=(
                "Country: <b>%{y[0]}</b><br>"
                "Brand: <b>%{y[1]}</b><br>"
                "Revenue: $%{x:,.0f}<extra></extra>"
            ),
            showlegend=False,
        ))

    apply_layout(fig, "Top 3 Brands by Country", h=700)

    fig.update_xaxes(
        tickprefix="$",
        tickformat=",.0f",
        title_text="Revenue",
    )

    fig.update_yaxes(
        title_text="",
        automargin=True,
    )

    fig.update_layout(
        barmode="group",
        showlegend=False,
        margin=dict(l=20, r=20, t=50, b=20),
    )

    return fig

def build_brand_product_stacked_chart(df: pd.DataFrame):
    brand_order = (
        df.groupby("Brand")["Revenue_USD"]
        .sum()
        .sort_values(ascending=False)
        .index
        .tolist()
    )

    brand_product = (
        df.groupby(["Brand", "Product_Type"], as_index=False)["Revenue_USD"]
        .sum()
    )

    brand_product["Revenue_Label"] = brand_product["Revenue_USD"].apply(fmt_usd)

    # Light-to-mid chocolate palette so dark text stays readable
    stack_palette = [
        "#F3DCC2",  # light mocha
        "#E6C27A",  # muted gold
        "#D9A35F",  # caramel
        "#C98E52",  # warm brown
        "#EBCB9B",  # soft beige
        "#B9814A",  # medium chocolate
        "#F6E4CF",  # cream
    ]

    product_list = sorted(brand_product["Product_Type"].unique())
    product_stack_colors = {
        p: stack_palette[i % len(stack_palette)]
        for i, p in enumerate(product_list)
    }

    fig = px.bar(
        brand_product,
        x="Brand",
        y="Revenue_USD",
        color="Product_Type",
        text="Revenue_Label",
        color_discrete_map=product_stack_colors,
        category_orders={"Brand": brand_order},
        labels={
            "Brand": "Brand",
            "Revenue_USD": "Revenue",
            "Product_Type": "Product Type",
        },
        hover_data={
            "Brand": True,
            "Product_Type": True,
            "Revenue_USD": ":,.0f",
        },
    )

    apply_layout(fig, "Revenue by Brand and Product Type", h=430)

    fig.update_yaxes(tickprefix="$", tickformat=",.0f")
    fig.update_xaxes(tickangle=-20)

    fig.update_layout(
        barmode="stack",
        uniformtext_minsize=9,
        uniformtext_mode="hide",
        legend=dict(
            orientation="h",
            y=-0.25,
            x=0.01,
            font_color=C_MID,
        ),
    )

    fig.update_traces(
        textposition="inside",
        textfont=dict(
            color="#1F130B",  # dark cocoa text, not used as chart fill color
            size=10,
        ),
        marker_line_color=C_WHITE,
        marker_line_width=0.8,
        hovertemplate=(
            "Brand: <b>%{x}</b><br>"
            "Revenue: $%{y:,.0f}<extra></extra>"
        ),
    )

    return fig


def build_brand_monthly_revenue_boxplot(df: pd.DataFrame):
    monthly_brand = (
        df.groupby(["Brand", "Month"], as_index=False)["Revenue_USD"]
        .sum()
        .rename(columns={"Revenue_USD": "Monthly_Revenue"})
    )

    brand_order = (
        monthly_brand.groupby("Brand")["Monthly_Revenue"]
        .median()
        .sort_values(ascending=False)
        .index
        .tolist()
    )

    theme_palette = [
        C_DARK,
        C_MID,
        C_ACCENT,
        C_CARAMEL,
        C_GOLD_LIGHT,
        "#8B4513",
        "#D2A679",
        "#E6C27A",
    ]

    fig = px.box(
        monthly_brand,
        x="Brand",
        y="Monthly_Revenue",
        color="Brand",
        category_orders={"Brand": brand_order},
        color_discrete_sequence=theme_palette,
        points="outliers",
        labels={
            "Brand": "Brand",
            "Monthly_Revenue": "Monthly Revenue",
        },
        hover_data={
            "Brand": True,
            "Month": True,
            "Monthly_Revenue": ":,.0f",
        },
    )

    apply_layout(fig, "Brand vs Monthly Revenue", h=430)

    fig.update_yaxes(tickprefix="$", tickformat=",.0f")
    fig.update_xaxes(tickangle=-20)

    fig.update_traces(
        marker=dict(
            opacity=0.75,
            line=dict(color=C_WHITE, width=0.6),
        ),
        line=dict(width=1.4),
    )

    fig.update_layout(
        showlegend=False,
        margin=dict(l=8, r=8, t=50, b=8),
    )

    return fig

def build_brand_price_demand_matrix(brand_summary: pd.DataFrame):
    fig = px.scatter(
        brand_summary,
        x="Units_Sold",
        y="Wtd_Avg_Price",
        size="Transactions",
        color="Brand",
        text="Brand",
        hover_data={
            "Brand": True,
            "Revenue": ":,.0f",
            "Revenue_Share": ":.1f",
            "Units_Sold": ":,",
            "Transactions": ":,",
            "Wtd_Avg_Price": ":.2f",
        },
        labels={
            "Brand": "Brand",
            "Units_Sold": "Units Sold",
            "Wtd_Avg_Price": "Weighted Avg Price",
            "Transactions": "Transactions",
            "Revenue": "Revenue",
            "Revenue_Share": "Revenue Share %",
        },
        color_discrete_sequence=[
            C_DARK,
            C_MID,
            C_ACCENT,
            C_CARAMEL,
            C_GOLD_LIGHT,
            "#8B4513",
            "#D2A679",
        ],
    )

    apply_layout(fig, "Brand Price-Demand Matrix", h=430)
    fig.update_xaxes(tickformat=",")
    fig.update_yaxes(tickprefix="$", tickformat=",.2f")
    fig.update_traces(
        textposition="top center",
        marker=dict(line=dict(color=C_WHITE, width=1.3)),
    )
    fig.update_layout(
        showlegend=False,
        margin=dict(l=8, r=8, t=50, b=8),
    )

    return fig


def render_brand_performance_page(df_raw: pd.DataFrame):
    section(
        "Brand Performance"
        )

    df = apply_brand_global_filters(df_raw)

    if df.empty:
        empty_state()
        return

    brand_summary = build_brand_summary_table(df)

    if brand_summary.empty:
        st.warning("No brand summary can be generated from the selected filters.")
        return

    # ───────────────────────────────────────────────
    # ROW 1: Brand Summary Table
    # ───────────────────────────────────────────────
    tbl_label("Brand Summary Table")

    st.dataframe(pd.DataFrame({
        "Brand": brand_summary["Brand"].values,
        "Revenue": brand_summary["Revenue"].apply(fmt_usd).values,
        "Revenue Share %": brand_summary["Revenue_Share"].apply(fmt_pct).values,
        "Units Sold": brand_summary["Units_Sold"].apply(lambda v: f"{int(v):,}").values,
        "Wtd Avg Price": brand_summary["Wtd_Avg_Price"].apply(lambda v: f"${v:.2f}").values,
        "Top Country": brand_summary["Top_Country"].values,
        "Top Product Type": brand_summary["Top_Product_Type"].values,
        "Top Sales Channel": brand_summary["Top_Sales_Channel"].values,
    }), use_container_width=True, hide_index=True)

    divider()

    # ───────────────────────────────────────────────
    # ROW 2: Brand Product Mix + Top 3 Brands per Country
    # ───────────────────────────────────────────────
    left, right = st.columns([1.1, 1])

    with left:
        fig_brand_product = build_brand_product_stacked_chart(df)
        st.plotly_chart(
            fig_brand_product,
            use_container_width=True,
            key="brand_product_stacked_chart",
        )

    with right:
        fig_top3 = build_top3_brands_per_country_chart(df)
        st.plotly_chart(
            fig_top3,
            use_container_width=True,
            key="brand_top3_per_country",
        )

    divider()

    # ───────────────────────────────────────────────
    # ROW 3: Monthly Revenue Distribution + Price-Demand Matrix
    # ───────────────────────────────────────────────
    left, right = st.columns([1, 1.1])

    with left:
        fig_box = build_brand_monthly_revenue_boxplot(df)
        st.plotly_chart(
            fig_box,
            use_container_width=True,
            key="brand_monthly_revenue_boxplot",
        )

    with right:
        fig_matrix = build_brand_price_demand_matrix(brand_summary)
        st.plotly_chart(
            fig_matrix,
            use_container_width=True,
            key="brand_price_demand_matrix",
        )


def page_brand_country(df_raw: pd.DataFrame):
    render_brand_performance_page(df_raw)


# ─────────────────────────────────────────────────────────────────────────────
# ── PAGE 4 : PAYMENT METHOD PERFORMANCE ──────────────────────────────────────
# ─────────────────────────────────────────────────────────────────────────────

def apply_payment_global_filters(df: pd.DataFrame) -> pd.DataFrame:
    """
    Apply global sidebar filters to the Payment Method page.

    This intentionally ignores the global Payment Method filter because this page
    compares payment methods against each other.
    """
    date_range = st.session_state.get(
        "g_date_range",
        st.session_state.get(
            "g_date",
            (df["Date"].min().date(), df["Date"].max().date())
        )
    )

    if not isinstance(date_range, (list, tuple)) or len(date_range) != 2:
        st.warning("Please complete the Date range filter first by selecting both a start date and an end date.")
        st.stop()

    sel_country = st.session_state.get("g_country", [])
    sel_brand = st.session_state.get("g_brand", [])
    sel_product = st.session_state.get("g_product", [])
    sel_channel = st.session_state.get("g_channel", [])

    mask = (
        (df["Date"] >= pd.Timestamp(date_range[0])) &
        (df["Date"] <= pd.Timestamp(date_range[1]))
    )

    if sel_country:
        mask &= df["Country"].isin(sel_country)

    if sel_brand:
        mask &= df["Brand"].isin(sel_brand)

    if sel_product:
        mask &= df["Product_Type"].isin(sel_product)

    if sel_channel:
        mask &= df["Sales_Channel"].isin(sel_channel)

    return df[mask].copy()


def top_value_by_payment(df: pd.DataFrame, category_col: str, output_col: str) -> pd.DataFrame:
    grouped = (
        df.groupby(["Payment_Method", category_col], as_index=False)["Revenue_USD"]
        .sum()
        .sort_values(["Payment_Method", "Revenue_USD"], ascending=[True, False])
    )

    top = (
        grouped.groupby("Payment_Method", as_index=False)
        .head(1)[["Payment_Method", category_col]]
        .rename(columns={category_col: output_col})
    )

    return top


def build_payment_summary_table(df: pd.DataFrame) -> pd.DataFrame:
    total_revenue = df["Revenue_USD"].sum()

    summary = (
        df.groupby("Payment_Method")
        .agg(
            Revenue=("Revenue_USD", "sum"),
            Units_Sold=("Units_Sold", "sum"),
            Transactions=("Sale_ID", "nunique"),
        )
        .reset_index()
    )

    summary["Revenue_Share"] = (
        summary["Revenue"] / total_revenue * 100 if total_revenue else 0
    )

    summary["Avg_Revenue_Transaction"] = summary.apply(
        lambda r: r["Revenue"] / r["Transactions"] if r["Transactions"] else 0,
        axis=1,
    )

    summary["Wtd_Avg_Price"] = summary.apply(
        lambda r: r["Revenue"] / r["Units_Sold"] if r["Units_Sold"] else 0,
        axis=1,
    )

    top_country = top_value_by_payment(df, "Country", "Top_Country")
    top_channel = top_value_by_payment(df, "Sales_Channel", "Top_Sales_Channel")
    top_brand = top_value_by_payment(df, "Brand", "Top_Brand")

    summary = (
        summary
        .merge(top_country, on="Payment_Method", how="left")
        .merge(top_channel, on="Payment_Method", how="left")
        .merge(top_brand, on="Payment_Method", how="left")
        .sort_values("Revenue", ascending=False)
    )

    return summary

def build_payment_revenue_bar(summary: pd.DataFrame):
    data = summary.sort_values("Revenue", ascending=False).copy()

    fig = make_subplots(specs=[[{"secondary_y": True}]])

    # Revenue bars
    fig.add_trace(
        go.Bar(
            x=data["Payment_Method"],
            y=data["Revenue"],
            name="Revenue",
            marker_color=C_ACCENT,
            text=data["Revenue"].apply(fmt_usd),
            textposition="outside",
            customdata=np.stack([
                data["Units_Sold"],
                data["Transactions"],
            ], axis=-1),
            hovertemplate=(
                "Payment Method: <b>%{x}</b><br>"
                "Revenue: $%{y:,.0f}<br>"
                "Units Sold: %{customdata[0]:,.0f}<br>"
                "Transactions: %{customdata[1]:,.0f}<extra></extra>"
            ),
        ),
        secondary_y=False,
    )

    # Units sold line
    fig.add_trace(
        go.Scatter(
            x=data["Payment_Method"],
            y=data["Units_Sold"],
            name="Units Sold",
            mode="lines+markers",
            line=dict(
                color=C_UNIT_LINE if "C_UNIT_LINE" in globals() else "#7A7168",
                width=2.8,
            ),
            marker=dict(
                size=9,
                color=C_UNIT_LINE if "C_UNIT_LINE" in globals() else "#7A7168",
                line=dict(color=C_WHITE, width=1.5),
            ),
            hovertemplate=(
                "Payment Method: <b>%{x}</b><br>"
                "Units Sold: %{y:,.0f}<extra></extra>"
            ),
        ),
        secondary_y=True,
    )

    apply_layout(fig, "Revenue and Units by Payment Method", h=410)

    fig.update_layout(
        showlegend=False,
        margin=dict(l=8, r=8, t=50, b=8),
    )

    fig.update_yaxes(
        title_text="Revenue",
        tickprefix="$",
        tickformat=",.0f",
        secondary_y=False,
    )

    fig.update_yaxes(
        title_text="Units Sold",
        tickformat=",",
        secondary_y=True,
    )

    return fig

def hex_to_rgb(hex_color: str):
    hex_color = hex_color.lstrip("#")
    return tuple(int(hex_color[i:i + 2], 16) for i in (0, 2, 4))


def readable_text_color(bg_color: str) -> str:
    """
    Returns white text for dark fills and dark cocoa text for light fills.
    """
    try:
        r, g, b = hex_to_rgb(bg_color)
        luminance = (0.299 * r + 0.587 * g + 0.114 * b)
        return C_WHITE if luminance < 145 else "#1F130B"
    except Exception:
        return "#1F130B"


def add_stacked_percent_labels(
    fig,
    data: pd.DataFrame,
    x_col: str,
    segment_col: str,
    value_col: str,
    color_map: dict,
):
    """
    Adds readable labels to 100% stacked bar charts.
    Dark segments get white text; light segments get dark text.
    """
    running_total = {}

    for _, row in data.iterrows():
        x_value = row[x_col]
        segment = row[segment_col]
        value = row[value_col]

        if value <= 0:
            continue

        previous = running_total.get(x_value, 0)
        y_position = previous + (value / 2)
        running_total[x_value] = previous + value

        fill_color = color_map.get(segment, C_ACCENT)
        text_color = readable_text_color(fill_color)

        fig.add_annotation(
            x=x_value,
            y=y_position,
            text=f"{value:.1f}%",
            showarrow=False,
            font=dict(
                color=text_color,
                size=10,
            ),
        )

    return fig

def build_payment_product_100pct_chart(df: pd.DataFrame):
    mix = (
        df.groupby(["Payment_Method", "Product_Type"], as_index=False)["Revenue_USD"]
        .sum()
    )

    mix["Payment_Total"] = mix.groupby("Payment_Method")["Revenue_USD"].transform("sum")
    mix["Revenue_Share"] = mix["Revenue_USD"] / mix["Payment_Total"] * 100

    payment_order = (
        df.groupby("Payment_Method")["Revenue_USD"]
        .sum()
        .sort_values(ascending=False)
        .index
        .tolist()
    )

    product_order = (
        df.groupby("Product_Type")["Revenue_USD"]
        .sum()
        .sort_values(ascending=False)
        .index
        .tolist()
    )

    mix["Payment_Method"] = pd.Categorical(
        mix["Payment_Method"],
        categories=payment_order,
        ordered=True,
    )

    mix["Product_Type"] = pd.Categorical(
        mix["Product_Type"],
        categories=product_order,
        ordered=True,
    )

    mix = mix.sort_values(["Payment_Method", "Product_Type"])

    fig = px.bar(
        mix,
        x="Payment_Method",
        y="Revenue_Share",
        color="Product_Type",
        color_discrete_map=PRODUCT_COLORS,
        category_orders={
            "Payment_Method": payment_order,
            "Product_Type": product_order,
        },
        labels={
            "Payment_Method": "Payment Method",
            "Revenue_Share": "Revenue Share",
            "Product_Type": "Product Type",
        },
        custom_data=["Product_Type", "Revenue_USD", "Revenue_Share"],
    )

    apply_layout(fig, "Product Mix by Payment Method", h=410)

    fig.update_layout(
        barmode="stack",
        legend=dict(
            orientation="h",
            y=-0.25,
            x=0.01,
            font_color=C_MID,
        ),
    )

    fig.update_yaxes(ticksuffix="%", range=[0, 100])

    fig.update_traces(
        marker_line_color=C_WHITE,
        marker_line_width=0.7,
        hovertemplate=(
            "Payment Method: <b>%{x}</b><br>"
            "Product Type: <b>%{customdata[0]}</b><br>"
            "Revenue: $%{customdata[1]:,.0f}<br>"
            "Revenue Share: %{customdata[2]:.1f}%<extra></extra>"
        ),
    )

    fig = add_stacked_percent_labels(
        fig=fig,
        data=mix,
        x_col="Payment_Method",
        segment_col="Product_Type",
        value_col="Revenue_Share",
        color_map=PRODUCT_COLORS,
    )

    return fig


def build_payment_country_heatmap(df: pd.DataFrame):
    payment_order = (
        df.groupby("Payment_Method")["Revenue_USD"]
        .sum()
        .sort_values(ascending=False)
        .index
        .tolist()
    )

    country_order = (
        df.groupby("Country")["Revenue_USD"]
        .sum()
        .sort_values(ascending=False)
        .index
        .tolist()
    )

    pivot = (
        df.pivot_table(
            index="Country",
            columns="Payment_Method",
            values="Revenue_USD",
            aggfunc="sum",
            fill_value=0,
        )
        .reindex(index=country_order, columns=payment_order)
    )

    fig = go.Figure(go.Heatmap(
        z=pivot.values,
        x=pivot.columns.tolist(),
        y=pivot.index.tolist(),
        colorscale=[
            [0.0, "#FAF6F1"],
            [0.35, C_GOLD_LIGHT],
            [0.65, C_CARAMEL],
            [1.0, C_DARK],
        ],
        hovertemplate=(
            "Country: <b>%{y}</b><br>"
            "Payment Method: <b>%{x}</b><br>"
            "Revenue: $%{z:,.0f}<extra></extra>"
        ),
        colorbar=dict(
            tickprefix="$",
            tickformat=",",
            thickness=12,
            tickfont=dict(color=C_MID, size=10),
        ),
    ))

    fig = add_heatmap_value_labels(fig, pivot)

    apply_layout(fig, "Country × Payment Method Revenue", h=430)

    return fig


def build_top5_brand_payment_grouped_bar(df: pd.DataFrame):
    top5_brands = (
        df.groupby("Brand")["Revenue_USD"]
        .sum()
        .sort_values(ascending=False)
        .head(5)
        .index
        .tolist()
    )

    brand_payment = (
        df[df["Brand"].isin(top5_brands)]
        .groupby(["Brand", "Payment_Method"], as_index=False)["Revenue_USD"]
        .sum()
    )

    payment_palette = [
        C_DARK,
        C_MID,
        C_ACCENT,
        C_CARAMEL,
        C_GOLD_LIGHT,
        "#8B4513",
        "#D2A679",
    ]

    payment_methods = sorted(brand_payment["Payment_Method"].unique())
    payment_colors = {
        p: payment_palette[i % len(payment_palette)]
        for i, p in enumerate(payment_methods)
    }

    fig = px.bar(
        brand_payment,
        x="Revenue_USD",
        y="Brand",
        color="Payment_Method",
        orientation="h",
        barmode="group",
        color_discrete_map=payment_colors,
        labels={
            "Revenue_USD": "Revenue",
            "Brand": "Brand",
            "Payment_Method": "Payment Method",
        },
        hover_data={
            "Brand": True,
            "Payment_Method": True,
            "Revenue_USD": ":,.0f",
        },
    )

    apply_layout(fig, "Top 5 Brand Revenue by Payment Method", h=430)

    fig.update_xaxes(tickprefix="$", tickformat=",.0f")
    fig.update_yaxes(
        categoryorder="array",
        categoryarray=top5_brands[::-1],
    )

    fig.update_layout(
        legend=dict(
            orientation="h",
            y=-0.25,
            x=0.01,
            font_color=C_MID,
        ),
    )

    fig.update_traces(
        hovertemplate=(
            "Brand: <b>%{y}</b><br>"
            "Revenue: $%{x:,.0f}<extra></extra>"
        )
    )

    return fig

def render_payment_method_page(df_raw: pd.DataFrame):
    section(
        "Payment Method Performance"
    )

    df = apply_payment_global_filters(df_raw)

    if df.empty:
        empty_state()
        return

    summary = build_payment_summary_table(df)

    if summary.empty:
        st.warning("No payment method summary can be generated from the selected filters.")
        return

    # ───────────────────────────────────────────────
    # ROW 1: Payment Method Summary Table
    # ───────────────────────────────────────────────
    tbl_label("Payment Method Summary Table")

    st.dataframe(pd.DataFrame({
        "Payment Method": summary["Payment_Method"].values,
        "Revenue": summary["Revenue"].apply(fmt_usd).values,
        "Revenue Share %": summary["Revenue_Share"].apply(fmt_pct).values,
        "Units Sold": summary["Units_Sold"].apply(format_int).values,
        "Transactions": summary["Transactions"].apply(format_int).values,
        "Wtd Avg Price": summary["Wtd_Avg_Price"].apply(lambda v: f"${v:.2f}").values,
        "Avg Revenue / Transaction": summary["Avg_Revenue_Transaction"].apply(fmt_usd).values,
        "Top Country": summary["Top_Country"].values,
        "Top Sales Channel": summary["Top_Sales_Channel"].values,
        "Top Brand": summary["Top_Brand"].values,
    }), use_container_width=True, hide_index=True)

    divider()

    # ───────────────────────────────────────────────
    # ROW 2: Payment Revenue + Product Mix
    # ───────────────────────────────────────────────
    left, right = st.columns([1, 1.15])

    with left:
        fig_revenue = build_payment_revenue_bar(summary)
        st.plotly_chart(
            fig_revenue,
            use_container_width=True,
            key="payment_revenue_horizontal_bar",
        )

    with right:
        fig_product_mix = build_payment_product_100pct_chart(df)
        st.plotly_chart(
            fig_product_mix,
            use_container_width=True,
            key="payment_product_type_100pct",
        )

    divider()

    # ───────────────────────────────────────────────
    # ROW 3: Country Heatmap + Top 5 Brand by Payment
    # ───────────────────────────────────────────────
    left, right = st.columns([1.1, 1])

    with left:
        fig_country_payment = build_payment_country_heatmap(df)
        st.plotly_chart(
            fig_country_payment,
            use_container_width=True,
            key="payment_country_heatmap",
        )

    with right:
        fig_brand_payment = build_top5_brand_payment_grouped_bar(df)
        st.plotly_chart(
            fig_brand_payment,
            use_container_width=True,
            key="payment_top5_brand_grouped_bar",
        )

def page_payment_method(df_raw: pd.DataFrame):
    render_payment_method_page(df_raw)


# ─────────────────────────────────────────────────────────────────────────────
# SIDEBAR — dataset management only
# ─────────────────────────────────────────────────────────────────────────────
def sidebar_dataset() -> pd.DataFrame:
    # Load default dataset only (uploader/refresh removed — filters are global)
    if os.path.exists(DEFAULT_CSV):
        raw = load_csv(DEFAULT_CSV)
    else:
        st.error(
            f"Default dataset `{DEFAULT_CSV}` not found. Check data directory."
        )
        st.stop()

    missing_default = validate_cols(raw)
    if missing_default:
        st.error(f"Dataset is missing required columns: {missing_default}")
        st.stop()

    df = clean_df(raw)
    return df


def sidebar_info(df: pd.DataFrame):
    """Render dataset info and footer below the filters in the sidebar."""
    st.sidebar.markdown(
        f"<div class='ds-panel' style='color:{SIDEBAR_TEXT_COLOR};'>"
        f"<b>Dataset info</b><br>"
        f"Rows: {len(df):,}<br>"
        f"Period: {df['Date'].min().strftime('%d %b %Y')} – {df['Date'].max().strftime('%d %b %Y')}<br>"
        f"Brands: {df['Brand'].nunique()} &nbsp;·&nbsp; Countries: {df['Country'].nunique()}"
        f"</div>",
        unsafe_allow_html=True,
    )

    st.sidebar.markdown(
        f"<p style='font-size:11px;color:{SIDEBAR_TEXT_COLOR};line-height:1.6;'>"
        f"University of Southeastern Philippines<br>"
        f"CSDS 327 · Data Visualization<br>May 2026</p>",
        unsafe_allow_html=True,
    )


def sidebar_filters(df: pd.DataFrame):
    """Render global filters in the sidebar and store selections in session_state.
    Keys set: g_date, g_country, g_brand, g_product, g_channel, g_payment
    """
    st.sidebar.markdown(
        f"<h3 style='margin-top:10px;margin-bottom:6px;color:{SIDEBAR_TITLE_COLOR};font-size:20px;'>🔎 Filters </h3>",
        unsafe_allow_html=True,
    )

    # Date range
    min_d = df["Date"].min().date()
    max_d = df["Date"].max().date()
    picked = st.sidebar.date_input(
        "Date range",
        value=(min_d, max_d),
        min_value=min_d,
        max_value=max_d,
        key="g_date",
    )

    # Multiselects
    g_country = st.sidebar.multiselect(
        "Country",
        sorted(df["Country"].unique()),
        default=[],
        placeholder="All",
        key="g_country",
    )

    g_brand = st.sidebar.multiselect(
        "Brand",
        sorted(df["Brand"].unique()),
        default=[],
        placeholder="All",
        key="g_brand",
    )

    g_product = st.sidebar.multiselect(
        "Product Type",
        sorted(df["Product_Type"].unique()),
        default=[],
        placeholder="All",
        key="g_product",
    )

    g_channel = st.sidebar.multiselect(
        "Sales Channel",
        sorted(df["Sales_Channel"].unique()),
        default=[],
        placeholder="All",
        key="g_channel",
    )

    g_payment = st.sidebar.multiselect(
        "Payment Method",
        sorted(df["Payment_Method"].unique()),
        default=[],
        placeholder="All",
        key="g_payment",
    )
    # Ensure session_state keys exist (Streamlit sets them when widgets render)
    st.session_state.setdefault("g_date", picked if (isinstance(picked, (list, tuple)) and len(picked) == 2) else (picked, picked))
    st.session_state.setdefault("g_country", g_country)
    st.session_state.setdefault("g_brand", g_brand)
    st.session_state.setdefault("g_product", g_product)
    st.session_state.setdefault("g_channel", g_channel)
    st.session_state.setdefault("g_payment", g_payment)

    return {
        "date": st.session_state.get("g_date"),
        "country": st.session_state.get("g_country"),
        "brand": st.session_state.get("g_brand"),
        "product_type": st.session_state.get("g_product"),
        "sales_channel": st.session_state.get("g_channel"),
        "payment_method": st.session_state.get("g_payment"),
    }


# ─────────────────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────────────────
def main():
    df_raw = sidebar_dataset()
    # Render global sidebar filters (stored in session_state)
    sidebar_filters(df_raw)
    # Render dataset info/footer below the filters
    sidebar_info(df_raw)

    # Header
    st.markdown(
        f"""
        <div style="
            margin-bottom: 10px;
            padding-bottom: 5px;
        ">
            <h1 style="
                color: {C_ACCENT};
                font-family: Montserrat, 'Segoe UI', Arial, sans-serif;
                font-size: 45px;
                font-weight: 900;
                line-height: 1.05;
                letter-spacing: -0.02em;
                margin: 0;
            ">
                Chocolate Revenue Performance Dashboard
            </h1>
        </div>
        """,
        unsafe_allow_html=True,
)

    
    # Tab navigation
    tabs = st.tabs([
        "Overview",
        "Sales Channel",
        "Brand",
        "Payment Method",
    ])

    with tabs[0]:
        page_overview(df_raw)

    with tabs[1]:
        page_sales_channel(df_raw)

    with tabs[2]:
        page_brand_country(df_raw)

    with tabs[3]:
        page_payment_method(df_raw)


if __name__ == "__main__":
    main()