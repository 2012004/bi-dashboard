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

st.title("📊 Executive BI Dashboard")
st.caption(
    f"{len(df):,} orders | "
    f"{df['Order Date'].min():%b %Y} to {df['Order Date'].max():%b %Y}"
)
st.dataframe(df.head(10), use_container_width=True)