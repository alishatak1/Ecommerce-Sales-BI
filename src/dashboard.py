import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
REPORTS = ROOT / "reports"

st.set_page_config(
    page_title="E-Commerce Business Intelligence",
    page_icon="📊",
    layout="wide"
)

@st.cache_data
def load_data():
    sales = pd.read_csv(DATA / "sales_data.csv", low_memory=False)
    sales["InvoiceDate"] = pd.to_datetime(sales["InvoiceDate"])
    sales["CustomerID"] = sales["CustomerID"].astype("string")
    sales["Revenue"] = pd.to_numeric(sales["Revenue"], errors="coerce")

    returns = pd.read_csv(DATA / "returns_data.csv", low_memory=False)
    returns["InvoiceDate"] = pd.to_datetime(
        returns["InvoiceDate"], errors="coerce"
    )
    returns["Revenue"] = pd.to_numeric(returns["Revenue"], errors="coerce")

    rfm = pd.read_csv(REPORTS / "customer_rfm.csv")
    rfm["CustomerID"] = rfm["CustomerID"].astype(str)

    return sales, returns, rfm


sales, returns, rfm = load_data()

st.markdown("""
<style>
.main-title {
    font-size: 34px;
    font-weight: 750;
}
.sub-title {
    color: #9CA3AF;
    font-size: 14px;
}
div[data-testid="stMetric"] {
    background: rgba(128,128,128,0.08);
    border: 1px solid rgba(128,128,128,0.18);
    padding: 16px;
    border-radius: 12px;
}
</style>
""", unsafe_allow_html=True)

# SIDEBAR FILTERS
st.sidebar.title("📊 Analytics Controls")

min_date = sales["InvoiceDate"].min().date()
max_date = sales["InvoiceDate"].max().date()

date_range = st.sidebar.date_input(
    "Transaction date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

countries = sorted(sales["Country"].dropna().unique())

selected_countries = st.sidebar.multiselect(
    "Select countries",
    countries,
    default=["United Kingdom"] if "United Kingdom" in countries else countries[:1]
)

if len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date, max_date

# FILTER SALES
filtered = sales[
    sales["InvoiceDate"].dt.date.between(start_date, end_date)
    & sales["Country"].isin(selected_countries)
].copy()

st.markdown(
    '<p class="main-title">🛍️ E-Commerce Business Intelligence</p>',
    unsafe_allow_html=True
)
st.markdown(
    '<p class="sub-title">Sales Performance | Customer Analytics | Business Insights</p>',
    unsafe_allow_html=True
)

if filtered.empty:
    st.warning("No sales found. Change your filters.")
    st.stop()

# KPI CARDS
revenue = filtered["Revenue"].sum()
orders = filtered["InvoiceNo"].nunique()
customers = filtered["CustomerID"].nunique()
units = filtered["Quantity"].sum()
aov = revenue / orders if orders else 0

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total Revenue", f"£{revenue:,.0f}")
k2.metric("Total Orders", f"{orders:,}")
k3.metric("Unique Customers", f"{customers:,}")
k4.metric("Units Sold", f"{units:,.0f}")
k5.metric("Average Order Value", f"£{aov:,.2f}")

st.divider()

# MONTHLY REVENUE
st.subheader("📈 Revenue Performance")

monthly = (
    filtered.assign(
        Month=filtered["InvoiceDate"].dt.to_period("M").astype(str)
    )
    .groupby("Month", as_index=False)
    .agg(Revenue=("Revenue", "sum"))
    .sort_values("Month")
)

monthly["Growth_Percent"] = (
    monthly["Revenue"].pct_change() * 100
).round(2)

left, right = st.columns([2, 1])

with left:
    fig = px.area(
        monthly,
        x="Month",
        y="Revenue",
        markers=True,
        title="Monthly Revenue Trend",
        color_discrete_sequence=["#22B8CF"]
    )
    fig.update_layout(
        xaxis_title="Month",
        yaxis_title="Revenue (£)",
        hovermode="x unified"
    )
    st.plotly_chart(fig, use_container_width=True)

with right:
    st.markdown("**Monthly Growth Report**")
    st.dataframe(
        monthly.rename(columns={
            "Month": "Month",
            "Revenue": "Revenue (£)",
            "Growth_Percent": "Growth (%)"
        }),
        use_container_width=True,
        hide_index=True
    )

# PRODUCT AND COUNTRY ANALYSIS
st.divider()
st.subheader("🏆 Product & Market Performance")

left, right = st.columns(2)

with left:
    st.markdown("**Top 10 Merchandise Products**")

    merchandise = filtered[
        filtered["Description"].notna()
    ].copy()

    excluded = r"POSTAGE|BANK CHARGES|DOTCOM POSTAGE|^MANUAL$"

    merchandise = merchandise[
        ~merchandise["Description"].str.upper().str.contains(
            excluded, regex=True, na=False
        )
    ]

    products = (
        merchandise.groupby("Description", as_index=False)
        .agg(
            Revenue=("Revenue", "sum"),
            Units_Sold=("Quantity", "sum")
        )
        .sort_values("Revenue", ascending=False)
        .head(10)
        .sort_values("Revenue")
    )

    fig_products = px.bar(
        products,
        x="Revenue",
        y="Description",
        orientation="h",
        color="Revenue",
        color_continuous_scale="Teal",
        title="Highest Revenue Merchandise"
    )
    st.plotly_chart(fig_products, use_container_width=True)

with right:
    st.markdown("**Top 10 Countries by Revenue**")

    country_data = (
        filtered.groupby("Country", as_index=False)
        .agg(Revenue=("Revenue", "sum"))
        .sort_values("Revenue", ascending=False)
        .head(10)
    )

    fig_country = px.bar(
        country_data,
        x="Country",
        y="Revenue",
        color="Revenue",
        color_continuous_scale="Blues",
        title="Country Revenue Comparison"
    )
    st.plotly_chart(fig_country, use_container_width=True)

# RFM CUSTOMER ANALYSIS
st.divider()
st.subheader("👥 Customer Intelligence — RFM Segmentation")

customer_ids = filtered["CustomerID"].dropna().astype(str).unique()
filtered_rfm = rfm[rfm["CustomerID"].isin(customer_ids)].copy()

if not filtered_rfm.empty:
    segment_data = (
        filtered_rfm.groupby("Segment", as_index=False)
        .agg(Customers=("CustomerID", "count"))
        .sort_values("Customers", ascending=False)
    )

    left, right = st.columns(2)

    with left:
        fig_segment = px.pie(
            segment_data,
            names="Segment",
            values="Customers",
            hole=0.5,
            title="Customer Distribution",
            color_discrete_sequence=px.colors.qualitative.Set2
        )
        st.plotly_chart(fig_segment, use_container_width=True)

    with right:
        st.markdown("**Customer Segment Summary**")
        st.dataframe(
            segment_data,
            use_container_width=True,
            hide_index=True
        )

    st.caption(
        "RFM segments are calculated from complete dataset history. "
        "The chart shows customers who purchased within the selected filters."
    )
else:
    st.info("No identified customers found for this selection.")

# RETURNS AND CANCELLATIONS
st.divider()
st.subheader("↩️ Returns & Cancellations")

filtered_returns = returns[
    returns["InvoiceDate"].dt.date.between(start_date, end_date)
    & returns["Country"].isin(selected_countries)
].copy()

return_value = filtered_returns["Revenue"].abs().sum()

r1, r2 = st.columns(2)
r1.metric("Return / Cancellation Records", f"{len(filtered_returns):,}")
r2.metric("Absolute Recorded Value", f"£{return_value:,.2f}")

st.caption(
    "Recorded return/cancellation value is shown separately. "
    "It is not deducted from sales revenue."
)

# BUSINESS INSIGHTS
st.divider()
st.subheader("💡 Business Insights")

top_country = (
    country_data.iloc[0]["Country"] if not country_data.empty else "N/A"
)
top_product = (
    products.sort_values("Revenue", ascending=False).iloc[0]["Description"]
    if not products.empty else "N/A"
)
champions = (
    int((filtered_rfm["Segment"] == "Champions").sum())
    if not filtered_rfm.empty else 0
)

i1, i2, i3 = st.columns(3)

with i1:
    st.markdown("**Leading Market**")
    st.write(f"{top_country} is the highest-revenue country.")

with i2:
    st.markdown("**Leading Merchandise**")
    st.write(f"{top_product} is the highest-revenue merchandise product.")

with i3:
    st.markdown("**Champion Customers**")
    st.write(f"{champions:,} customers are classified as Champions.")

# TRANSACTION EXPLORER
st.divider()
st.subheader("📋 Transaction Explorer")

columns = [
    "InvoiceNo", "InvoiceDate", "Description",
    "Quantity", "UnitPrice", "Revenue", "Country"
]

st.dataframe(
    filtered[columns].head(1000),
    use_container_width=True,
    hide_index=True
)

st.download_button(
    "⬇️ Download Filtered Sales Data",
    data=filtered.to_csv(index=False).encode("utf-8"),
    file_name="filtered_ecommerce_sales.csv",
    mime="text/csv"
)

st.caption(
    "Built with Python | Pandas | SQLite | Streamlit | Plotly"
)

# REVENUE FORECAST
st.divider()
st.subheader("🔮 Revenue Forecast — Next 3 Months")

forecast_file = REPORTS / "revenue_forecast.csv"
forecast_image = ROOT / "visuals" / "revenue_forecast.png"

if forecast_file.exists():
    forecast_data = pd.read_csv(forecast_file)

    st.markdown("**Predicted Monthly Revenue**")
    st.dataframe(
        forecast_data.rename(columns={
            "Month": "Forecast Month",
            "Forecast_Revenue": "Predicted Revenue (£)"
        }),
        use_container_width=True,
        hide_index=True
    )

    if forecast_image.exists():
        st.image(
            str(forecast_image),
            caption="Historical revenue and three-month trend-based forecast",
            use_container_width=True
        )

    st.caption(
        "Forecasts are estimates based on historical revenue trends. "
        "They are not guaranteed future results."
    )
else:
    st.warning("Forecast file not found. Run: python .\\src\\forecast.py")

