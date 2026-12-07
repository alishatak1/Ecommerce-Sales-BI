from pathlib import Path
import sqlite3
import numpy as np
import pandas as pd
import streamlit as st
import plotly.express as px

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "data" / "beauty" / "processed"
DB = DATA / "beauty_analytics.db"
REPORTS = BASE / "reports" / "beauty"

st.set_page_config(
    page_title="India Beauty & Cosmetics Analytics",
    page_icon="💄",
    layout="wide"
)

@st.cache_data
def load_data():
    with sqlite3.connect(DB) as conn:
        sales = pd.read_sql_query("SELECT * FROM sales", conn)
        products = pd.read_sql_query("SELECT * FROM products", conn)

    sales["Order_Date"] = pd.to_datetime(sales["Order_Date"])
    rfm = pd.read_csv(REPORTS / "customer_segment_summary.csv")
    return sales, products, rfm

sales, products, rfm = load_data()

st.title("💄 India Beauty & Cosmetics")
st.subheader("Sales Analytics & Business Intelligence")

st.warning(
    "Portfolio demonstration: sales transactions and customer behaviour "
    "are simulated. Results do not represent actual brand sales or market share."
)

# SIDEBAR FILTERS
st.sidebar.title("Dashboard Filters")

min_date = sales["Order_Date"].min().date()
max_date = sales["Order_Date"].max().date()

date_range = st.sidebar.date_input(
    "Order date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date, max_date

brands = ["All"] + sorted(sales["Brand"].dropna().unique().tolist())
cities = ["All"] + sorted(sales["City"].dropna().unique().tolist())
categories = ["All"] + sorted(sales["Category"].dropna().unique().tolist())
channels = ["All"] + sorted(sales["Sales_Channel"].dropna().unique().tolist())
statuses = ["All", "Delivered", "Returned", "Cancelled"]

selected_brand = st.sidebar.selectbox("Brand", brands)
selected_city = st.sidebar.selectbox("City", cities)
selected_category = st.sidebar.selectbox("Category", categories)
selected_channel = st.sidebar.selectbox("Sales channel", channels)
selected_status = st.sidebar.selectbox("Order status", statuses)

filtered = sales[
    (sales["Order_Date"].dt.date >= start_date) &
    (sales["Order_Date"].dt.date <= end_date)
].copy()

if selected_brand != "All":
    filtered = filtered[filtered["Brand"] == selected_brand]

if selected_city != "All":
    filtered = filtered[filtered["City"] == selected_city]

if selected_category != "All":
    filtered = filtered[filtered["Category"] == selected_category]

if selected_channel != "All":
    filtered = filtered[filtered["Sales_Channel"] == selected_channel]

if selected_status != "All":
    filtered = filtered[filtered["Order_Status"] == selected_status]

delivered = filtered[filtered["Order_Status"] == "Delivered"].copy()

revenue = delivered["Net_Sales_INR"].sum()
orders = len(delivered)
customers = delivered["Customer_ID"].nunique()
units = delivered["Quantity"].sum()
aov = revenue / orders if orders else 0
return_count = (filtered["Order_Status"] == "Returned").sum()
cancel_count = (filtered["Order_Status"] == "Cancelled").sum()

# KPI CARDS
st.markdown("### Key Performance Indicators")

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Delivered Revenue", f"₹{revenue:,.0f}")
k2.metric("Delivered Orders", f"{orders:,}")
k3.metric("Customers", f"{customers:,}")
k4.metric("Units Sold", f"{units:,}")
k5.metric("Average Order Value", f"₹{aov:,.0f}")

k6, k7 = st.columns(2)
k6.metric("Returned Orders", f"{return_count:,}")
k7.metric("Cancelled Orders", f"{cancel_count:,}")

st.caption(f"Showing {len(filtered):,} transactions matching the selected filters.")

if delivered.empty:
    st.info("No delivered sales match these filters. Change the filters to see results.")
    st.stop()

# MONTHLY SALES
st.markdown("---")
st.markdown("### Monthly Revenue Trend")

monthly = delivered.assign(
    Month=delivered["Order_Date"].dt.to_period("M").astype(str)
).groupby("Month", as_index=False).agg(
    Revenue=("Net_Sales_INR", "sum"),
    Orders=("Order_ID", "nunique")
)

fig_monthly = px.line(
    monthly,
    x="Month",
    y="Revenue",
    markers=True,
    title="Monthly Delivered Revenue",
    labels={"Revenue": "Revenue (INR)", "Month": "Month"}
)
fig_monthly.update_layout(xaxis_tickangle=-45)
st.plotly_chart(fig_monthly, use_container_width=True)

# BRAND AND CATEGORY
left, right = st.columns(2)

with left:
    brand_data = delivered.groupby("Brand", as_index=False).agg(
        Revenue=("Net_Sales_INR", "sum")
    ).sort_values("Revenue", ascending=True)

    fig_brand = px.bar(
        brand_data,
        x="Revenue",
        y="Brand",
        orientation="h",
        title="Revenue by Brand",
        labels={"Revenue": "Revenue (INR)"}
    )
    st.plotly_chart(fig_brand, use_container_width=True)

with right:
    category_data = delivered.groupby("Category", as_index=False).agg(
        Revenue=("Net_Sales_INR", "sum")
    ).sort_values("Revenue", ascending=False)

    fig_category = px.pie(
        category_data,
        names="Category",
        values="Revenue",
        hole=0.45,
        title="Revenue by Product Category"
    )
    st.plotly_chart(fig_category, use_container_width=True)

# CITY AND CHANNEL
left, right = st.columns(2)

with left:
    city_data = delivered.groupby("City", as_index=False).agg(
        Revenue=("Net_Sales_INR", "sum")
    ).sort_values("Revenue", ascending=False)

    fig_city = px.bar(
        city_data,
        x="City",
        y="Revenue",
        title="City-wise Revenue",
        labels={"Revenue": "Revenue (INR)"}
    )
    fig_city.update_layout(xaxis_tickangle=-35)
    st.plotly_chart(fig_city, use_container_width=True)

with right:
    channel_data = delivered.groupby("Sales_Channel", as_index=False).agg(
        Revenue=("Net_Sales_INR", "sum"),
        Orders=("Order_ID", "count")
    )

    fig_channel = px.bar(
        channel_data,
        x="Sales_Channel",
        y="Revenue",
        color="Sales_Channel",
        title="Sales Channel Performance",
        labels={"Revenue": "Revenue (INR)", "Sales_Channel": "Channel"}
    )
    st.plotly_chart(fig_channel, use_container_width=True)

# CUSTOMER SEGMENTATION
st.markdown("---")
st.markdown("### Customer Segmentation — RFM Analysis")

if not rfm.empty:
    segment_fig = px.bar(
        rfm,
        x="Customer_Segment",
        y="Customers",
        color="Customer_Segment",
        title="Customers by RFM Segment",
        text="Customers"
    )
    segment_fig.update_layout(xaxis_tickangle=-25)
    st.plotly_chart(segment_fig, use_container_width=True)

    st.dataframe(rfm, use_container_width=True, hide_index=True)

# FORECAST
st.markdown("---")
st.markdown("### Six-Month Revenue Forecast")
st.caption(
    "Exploratory linear-trend projection based on simulated monthly revenue. "
    "This is a demonstration, not a reliable real-world business forecast."
)

if len(monthly) >= 3:
    monthly["Month_Number"] = np.arange(len(monthly))
    x = monthly["Month_Number"].to_numpy()
    y = monthly["Revenue"].to_numpy()

    slope, intercept = np.polyfit(x, y, 1)

    future_x = np.arange(len(monthly), len(monthly) + 6)
    future_y = np.maximum(0, slope * future_x + intercept)

    last_month = pd.Period(monthly["Month"].iloc[-1], freq="M")
    future_months = [
        str(last_month + i) for i in range(1, 7)
    ]

    forecast = pd.DataFrame({
        "Month": future_months,
        "Revenue": future_y,
        "Type": "Forecast"
    })

    historical = monthly[["Month", "Revenue"]].copy()
    historical["Type"] = "Historical"

    combined = pd.concat([historical, forecast], ignore_index=True)

    fig_forecast = px.line(
        combined,
        x="Month",
        y="Revenue",
        color="Type",
        markers=True,
        title="Historical and Forecast Revenue",
        labels={"Revenue": "Revenue (INR)", "Month": "Month"}
    )
    fig_forecast.update_layout(xaxis_tickangle=-45)
    st.plotly_chart(fig_forecast, use_container_width=True)
else:
    st.info("At least three months of data are required for this forecast.")

# DETAIL TABLES
st.markdown("---")
st.markdown("### Detailed Sales Transactions")

display_columns = [
    "Order_ID", "Order_Date", "Customer_ID", "Product_Name",
    "Brand", "Category", "City", "Quantity",
    "Net_Sales_INR", "Order_Status"
]

table_data = filtered[display_columns].copy()
table_data["Status_Order"] = table_data["Order_Status"].map({
    "Delivered": 1,
    "Returned": 2,
    "Cancelled": 3
})

table_data = table_data.sort_values(
    ["Status_Order", "Order_Date"],
    ascending=[True, False]
).drop(columns=["Status_Order"])

st.dataframe(
    table_data,
    use_container_width=True,
    hide_index=True
)

csv = filtered.to_csv(index=False).encode("utf-8-sig")

st.download_button(
    "Download filtered sales data (CSV)",
    data=csv,
    file_name="beauty_filtered_sales.csv",
    mime="text/csv"
)

st.markdown("---")
st.caption(
    "India Beauty & Cosmetics Sales Analytics | "
    "Python • SQL • Pandas • Streamlit • Plotly"
)
