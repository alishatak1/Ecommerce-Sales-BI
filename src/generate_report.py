import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
REPORTS = ROOT / "reports"

sales = pd.read_csv(DATA / "sales_data.csv", low_memory=False)
returns = pd.read_csv(DATA / "returns_data.csv", low_memory=False)
rfm = pd.read_csv(REPORTS / "customer_rfm.csv")
forecast = pd.read_csv(REPORTS / "revenue_forecast.csv")

sales["InvoiceDate"] = pd.to_datetime(sales["InvoiceDate"])
sales["Revenue"] = pd.to_numeric(sales["Revenue"], errors="coerce")

# Overall KPIs
total_revenue = sales["Revenue"].sum()
total_orders = sales["InvoiceNo"].nunique()
total_customers = sales["CustomerID"].nunique()
total_units = sales["Quantity"].sum()
average_order = total_revenue / total_orders

# Monthly performance
monthly = (
    sales.assign(Month=sales["InvoiceDate"].dt.to_period("M").astype(str))
    .groupby("Month")["Revenue"].sum()
)

best_month = monthly.idxmax()
best_month_revenue = monthly.max()

# Country performance
country = sales.groupby("Country")["Revenue"].sum().sort_values(ascending=False)
top_country = country.index[0]

# Merchandise performance
merchandise = sales[
    sales["Description"].notna()
    & ~sales["Description"].str.upper().str.contains(
        r"POSTAGE|BANK CHARGES|DOTCOM POSTAGE|^MANUAL$",
        regex=True,
        na=False
    )
]

products = merchandise.groupby("Description")["Revenue"].sum()
top_product = products.idxmax()

# Customer segments
segments = rfm.groupby("Segment").agg(
    Customers=("CustomerID", "count"),
    Revenue=("Monetary", "sum")
).sort_values("Customers", ascending=False)

champions = int(
    rfm["Segment"].eq("Champions").sum()
)

at_risk = int(
    rfm["Segment"].eq("At Risk").sum()
)

# Returns and cancellations
return_value = returns["Revenue"].abs().sum()

# Forecast
forecast_text = "\n".join(
    f"- {row.Month}: £{row.Forecast_Revenue:,.2f}"
    for row in forecast.itertuples()
)

segment_text = "\n".join(
    f"- {segment}: {int(row.Customers):,} customers | "
    f"Revenue: £{row.Revenue:,.2f}"
    for segment, row in segments.iterrows()
)

report = f"""
# E-Commerce Sales & Business Intelligence
## Business Insights Report

**Dataset:** UCI Online Retail  
**Analysis period:** {sales['InvoiceDate'].min().date()} to {sales['InvoiceDate'].max().date()}  
**Technology:** Python, Pandas, SQL, SQLite, Streamlit, Plotly, Statsmodels

---

## 1. Executive Summary

This project analyses online retail transactions to understand sales
performance, product demand, geographical markets, customer behaviour,
returns and future revenue trends.

## 2. Key Performance Indicators

| KPI | Result |
|---|---:|
| Total Sales Revenue | £{total_revenue:,.2f} |
| Total Orders | {total_orders:,} |
| Customers with IDs | {total_customers:,} |
| Units Sold | {total_units:,.0f} |
| Average Order Value | £{average_order:,.2f} |
| Return/Cancellation Absolute Value | £{return_value:,.2f} |

**Note:** Revenue is calculated using Quantity × UnitPrice.
The dataset does not contain product costs, so profit is not calculated.

## 3. Sales Performance

- Highest revenue month: {best_month}
- Revenue during the highest month: £{best_month_revenue:,.2f}
- Leading country by revenue: {top_country}

## 4. Product Performance

- Highest-revenue merchandise product: {top_product}
- Postage and selected service entries are excluded from this merchandise ranking.

## 5. Customer Segmentation

RFM analysis evaluates recency, frequency and monetary value.

- Champions: {champions:,}
- At Risk: {at_risk:,}

### Segment Breakdown

{segment_text}

## 6. Returns and Cancellations

The dataset contains {len(returns):,} return/cancellation records
with an absolute recorded value of £{return_value:,.2f}.

This amount is not necessarily the net refund value because cancellation
and return records are grouped together.

## 7. Revenue Forecast

The following estimates are generated using a trend-based
Exponential Smoothing model:

{forecast_text}

These are model estimates, not guaranteed future revenue.
The limited historical period means the forecast should be treated
as exploratory rather than a reliable seasonal prediction.

## 8. Business Recommendations

1. **Customer retention:** Develop loyalty campaigns for Champions.
2. **Customer reactivation:** Target At Risk customers with personalised
   offers and re-engagement campaigns.
3. **Market strategy:** Investigate the leading country to understand
   its product mix and customer purchasing behaviour.
4. **Product planning:** Use merchandise demand trends to support
   inventory and purchasing decisions.
5. **Returns management:** Investigate frequently returned products
   and cancellation patterns separately.
6. **Forecast monitoring:** Compare future actual revenue against
   model estimates and retrain the forecasting model as new data arrives.

## 9. Limitations

- Missing Customer IDs prevent customer-level analysis for every transaction.
- Product costs are unavailable, so profit cannot be measured.
- The data covers a limited historical period.
- Forecasts are trend-based and require further validation.
- Returns and cancellations are reported separately from positive sales.

---

**Conclusion:** This project demonstrates an end-to-end retail analytics
workflow, from data cleaning and SQL analysis to customer segmentation,
forecasting and interactive business intelligence.
"""

output = REPORTS / "business_insights_report.md"
output.write_text(report, encoding="utf-8")

print("\nBUSINESS REPORT GENERATED!")
print("Location:", output)
print("\nKey findings:")
print(f"Revenue: £{total_revenue:,.2f}")
print("Leading country:", top_country)
print("Leading merchandise:", top_product)
print("Champions:", champions)
print("At Risk:", at_risk)
print("\nOpen reports/business_insights_report.md in VS Code.")
