# Executive BI Dashboard

A small dashboard I built with Streamlit and Plotly to explore the Sample Superstore sales data. You can filter the orders, check the main numbers at the top, and see where the company makes or loses money.

Live app: https://bi-dashboard-cauxwpdsyceyiebadym7zh.streamlit.app/

## Screenshots

![Dashboard](Screenshots/dashboard.png)
![Trend](Screenshots/trend.png)
![Charts](Screenshots/charts.png)
![Insights](Screenshots/insights.png)

## What it does

The sidebar has four filters: order date, region, category and segment. If the filters leave no data, the app shows a short message instead of an error.

At the top there are four cards for sales, profit, orders and profit margin. Each one is compared with the period right before the selected dates, so with the 2017 default it compares against 2016.

Below that are three charts:

- monthly sales and profit
- profit by sub-category (losses are red)
- discount against profit, with a trend line

At the bottom the app writes a few insights from the filtered data and lets you download that data as a CSV file.

## What I found

These numbers are from the 2017 data.

1. Discounts above 20% are a problem: There were 455 order lines with a discount over 20%, and 98% of them lost money. A cap at 20%, or a manager approval above it, is an easy place to start.
2. Some products lose money:Tables lost about $8,141 in 2017. Machines, Supplies and Bookcases also ended below zero. Their prices and discounts need a look.
3. Profit is growing slower than sales: Sales grew 20.4%, but the profit margin slipped 0.7 points to 12.7%. I would put the effort into the products that earn the most, like Copiers (about $25,032 profit), and into the West region, which has the highest sales.

## Run it locally

python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py

## Built with

Python, Streamlit, Plotly, Pandas, NumPy and Statsmodels (for the trend line).

## Data

Sample Superstore dataset from Kaggle, saved in `data/superstore.csv`. The file is not UTF-8, so it is read with latin1 encoding.

These numbers are from the default view (all of 2017, all regions).