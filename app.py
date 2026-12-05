from datetime import timedelta
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Executive BI Dashboard", page_icon="📊", layout="wide")

DATA_PATH = Path(__file__).parent / "data" / "superstore.csv"


@st.cache_data
def load_data():
    df = pd.read_csv(DATA_PATH, encoding="latin1")
    df = df.drop_duplicates()
    df["Order Date"] = pd.to_datetime(df["Order Date"], format="%m/%d/%Y")
    df["Ship Date"] = pd.to_datetime(df["Ship Date"], format="%m/%d/%Y")
    df["Postal Code"] = df["Postal Code"].astype(str).str.zfill(5)
    df["Month"] = df["Order Date"].dt.to_period("M").dt.to_timestamp()
    return df


df = load_data()

# sidebar filters
st.sidebar.header("Filters")

first_day = df["Order Date"].min().date()
last_day = df["Order Date"].max().date()
start_default = max(first_day, last_day.replace(month=1, day=1))

dates = st.sidebar.date_input(
    "Order date range",
    value=(start_default, last_day),
    min_value=first_day,
    max_value=last_day,)

regions = st.sidebar.multiselect(
    "Region", sorted(df["Region"].unique()), default=sorted(df["Region"].unique()))
categories = st.sidebar.multiselect(
    "Category", sorted(df["Category"].unique()), default=sorted(df["Category"].unique()))
segments = st.sidebar.multiselect(
    "Segment", sorted(df["Segment"].unique()), default=sorted(df["Segment"].unique()))

# the user may have picked only the first date so far
if len(dates) != 2:
    st.info("Please pick a start and an end date.")
    st.stop()
start, end = dates

# everything except the date filter
base = df[
    df["Region"].isin(regions)
    & df["Category"].isin(categories)
    & df["Segment"].isin(segments)
]
day = base["Order Date"].dt.date

data = base[(day >= start) & (day <= end)]

# the period right before, with the same length
prev_end = start - timedelta(days=1)
prev_start = prev_end - (end - start)
old_data = base[(day >= prev_start) & (day <= prev_end)]

if data.empty:
    st.warning("No data for these filters, try selecting more options.")
    st.stop()


def get_kpis(d):
    sales = d["Sales"].sum()
    profit = d["Profit"].sum()
    orders = d["Order ID"].nunique()
    margin = profit / sales * 100
    return sales, profit, orders, margin


def get_delta(now, before):
    if before == 0:
        return None
    return f"{(now - before) / abs(before) * 100:+.1f}%"


sales, profit, orders, margin = get_kpis(data)

st.title("📊 Executive BI Dashboard")
st.caption(f"{start:%d %b %Y} to {end:%d %b %Y} | {len(data):,} order lines")

# KPI cards
d_sales = d_profit = d_orders = d_margin = None
if not old_data.empty:
    o_sales, o_profit, o_orders, o_margin = get_kpis(old_data)
    d_sales = get_delta(sales, o_sales)
    d_profit = get_delta(profit, o_profit)
    d_orders = get_delta(orders, o_orders)
    d_margin = f"{margin - o_margin:+.1f} pts"

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Sales", f"${sales:,.0f}", d_sales)
c2.metric("Total Profit", f"${profit:,.0f}", d_profit)
c3.metric("Orders", f"{orders:,}", d_orders)
c4.metric("Profit Margin", f"{margin:.1f}%", d_margin)

if old_data.empty:
    st.caption("No earlier period to compare with, so there are no deltas.")
else:
    st.caption(f"Deltas compare with {prev_start:%d %b %Y} to {prev_end:%d %b %Y}.")

# chart 1: trend
monthly = data.groupby("Month", as_index=False)[["Sales", "Profit"]].sum()
fig1 = px.line(monthly,x="Month",y=["Sales", "Profit"],markers=True,title="Monthly Sales and Profit",)
fig1.update_layout(yaxis_title="USD", legend_title_text="")
st.plotly_chart(fig1, width="stretch")

left, right = st.columns(2)

# chart 2: comparison
by_sub = data.groupby("Sub-Category", as_index=False)["Profit"].sum()
by_sub = by_sub.sort_values("Profit")
by_sub["Result"] = by_sub["Profit"].apply(lambda x: "Profit" if x >= 0 else "Loss")
fig2 = px.bar(
    by_sub,x="Profit",y="Sub-Category",orientation="h",color="Result",
    color_discrete_map={"Profit": "#2E8B57", "Loss": "#D64545"},
    title="Profit by Sub-Category",)

fig2.update_layout(showlegend=False)
left.plotly_chart(fig2, width="stretch")

# chart 3: relationship
fig3 = px.scatter(data,x="Discount",y="Profit",color="Category",opacity=0.5,trendline="ols",
    trendline_scope="overall",title="Discount vs Profit",)
fig3.update_xaxes(tickformat=".0%")
right.plotly_chart(fig3, width="stretch")


# automatic insights
st.subheader("Key insights")

by_region = data.groupby("Region")["Sales"].sum().sort_values(ascending=False)
top_region = by_region.index[0]
share = by_region.iloc[0] / by_region.sum() * 100
st.info(f"**{top_region}** is the top region with ${by_region.iloc[0]:,.0f} in sales "f"({share:.0f}% of the total).")

best = by_sub.iloc[-1]
worst = by_sub.iloc[0]
text = f"**{best['Sub-Category']}** makes the most profit (${best['Profit']:,.0f})."
if worst["Profit"] < 0:
    text += f" **{worst['Sub-Category']}** loses ${abs(worst['Profit']):,.0f}."
st.success(text)

high = data[data["Discount"] > 0.2]
if not high.empty:
    loss_share = (high["Profit"] < 0).mean() * 100
    st.warning(f"{len(high):,} order lines have a discount above 20%, "f"and {loss_share:.0f}% of them lose money.")

# download the filtered data
csv = data.drop(columns=["Month"]).to_csv(index=False).encode("utf-8")
st.download_button("Download filtered data (CSV)",csv,file_name="filtered_superstore.csv",mime="text/csv",)

fig1 = px.line(monthly,x="Month",y=["Sales", "Profit"],markers=True,title="Monthly Sales and Profit",
    color_discrete_sequence=["#4F8BF9", "#2E8B57"],)