from pathlib import Path

import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Executive BI Dashboard",
    page_icon="📊",
    layout="wide",
)

DATA_PATH = Path(__file__).parent / "data" / "superstore.csv"


@st.cache_data
def load_data() -> pd.DataFrame:
    """Load and clean the Superstore dataset."""
    df = pd.read_csv(DATA_PATH, encoding="latin1")
    df = df.drop_duplicates()

    df["Order Date"] = pd.to_datetime(df["Order Date"], format="%m/%d/%Y")
    df["Ship Date"] = pd.to_datetime(df["Ship Date"], format="%m/%d/%Y")
    df["Postal Code"] = df["Postal Code"].astype(str).str.zfill(5)

    df["Year"] = df["Order Date"].dt.year
    df["Month"] = df["Order Date"].dt.to_period("M").dt.to_timestamp()
    return df


df = load_data()

# ---------------- Sidebar filters ----------------
st.sidebar.header("🔎 Filters")

min_date = df["Order Date"].min().date()
max_date = df["Order Date"].max().date()

date_range = st.sidebar.date_input(
    "Order date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)

regions = st.sidebar.multiselect(
    "Region",
    options=sorted(df["Region"].unique()),
    default=sorted(df["Region"].unique()),
)

categories = st.sidebar.multiselect(
    "Category",
    options=sorted(df["Category"].unique()),
    default=sorted(df["Category"].unique()),
)

segments = st.sidebar.multiselect(
    "Segment",
    options=sorted(df["Segment"].unique()),
    default=sorted(df["Segment"].unique()),
)

# date_input returns 1 date while the user is still picking the range
if not isinstance(date_range, tuple) or len(date_range) != 2:
    st.info("Please select both a start and an end date.")
    st.stop()

start_date, end_date = date_range

filtered = df[
    (df["Order Date"].dt.date >= start_date)
    & (df["Order Date"].dt.date <= end_date)
    & (df["Region"].isin(regions))
    & (df["Category"].isin(categories))
    & (df["Segment"].isin(segments))
]

# ---------------- Empty state ----------------
if filtered.empty:
    st.warning("No data matches the selected filters. Please widen your selection.")
    st.stop()

# ---------------- Main page ----------------
st.title("📊 Executive BI Dashboard")
st.caption(
    f"{len(filtered):,} of {len(df):,} order lines | "
    f"{start_date:%b %Y} to {end_date:%b %Y}"
)
st.dataframe(filtered.head(10), width="stretch")