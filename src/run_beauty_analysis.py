from pathlib import Path
import sqlite3
import pandas as pd

BASE = Path(__file__).resolve().parents[1]
DB = BASE / "data" / "beauty" / "processed" / "beauty_analytics.db"
OUT = BASE / "reports" / "beauty"
OUT.mkdir(parents=True, exist_ok=True)

queries = {
    "brand_performance": """
        SELECT Brand, COUNT(*) AS Orders,
        SUM(Quantity) AS Units_Sold,
        ROUND(SUM(Net_Sales_INR),2) AS Revenue_INR,
        ROUND(AVG(Net_Sales_INR),2) AS Average_Order_Value_INR
        FROM sales WHERE Order_Status='Delivered'
        GROUP BY Brand ORDER BY Revenue_INR DESC
    """,

    "monthly_sales": """
        SELECT strftime('%Y-%m', Order_Date) AS Month,
        COUNT(*) AS Orders,
        ROUND(SUM(Net_Sales_INR),2) AS Revenue_INR
        FROM sales WHERE Order_Status='Delivered'
        GROUP BY Month ORDER BY Month
    """,

    "city_performance": """
        SELECT State, City, COUNT(*) AS Orders,
        ROUND(SUM(Net_Sales_INR),2) AS Revenue_INR
        FROM sales WHERE Order_Status='Delivered'
        GROUP BY State, City ORDER BY Revenue_INR DESC
    """,

    "category_performance": """
        SELECT Category, COUNT(*) AS Orders,
        SUM(Quantity) AS Units_Sold,
        ROUND(SUM(Net_Sales_INR),2) AS Revenue_INR
        FROM sales WHERE Order_Status='Delivered'
        GROUP BY Category ORDER BY Revenue_INR DESC
    """,

    "channel_performance": """
        SELECT Sales_Channel, COUNT(*) AS Orders,
        ROUND(SUM(Net_Sales_INR),2) AS Revenue_INR,
        ROUND(AVG(Net_Sales_INR),2) AS Average_Order_Value_INR
        FROM sales WHERE Order_Status='Delivered'
        GROUP BY Sales_Channel ORDER BY Revenue_INR DESC
    """,

    "payment_analysis": """
        SELECT Payment_Method, COUNT(*) AS Orders,
        ROUND(SUM(Net_Sales_INR),2) AS Revenue_INR
        FROM sales WHERE Order_Status='Delivered'
        GROUP BY Payment_Method ORDER BY Revenue_INR DESC
    """,

    "discount_analysis": """
        SELECT Discount_Percent, COUNT(*) AS Orders,
        ROUND(SUM(Gross_Sales_INR),2) AS Gross_Sales_INR,
        ROUND(SUM(Discount_Amount_INR),2) AS Discount_Amount_INR,
        ROUND(SUM(Net_Sales_INR),2) AS Net_Revenue_INR
        FROM sales WHERE Order_Status='Delivered'
        GROUP BY Discount_Percent ORDER BY Discount_Percent
    """,

    "returns_cancellations": """
        SELECT Order_Status, COUNT(*) AS Orders,
        ROUND(SUM(Gross_Sales_INR),2) AS Gross_Value_INR
        FROM sales WHERE Order_Status IN ('Returned','Cancelled')
        GROUP BY Order_Status
    """,

    "top_products": """
        SELECT Product_Name, Brand, Category,
        SUM(Quantity) AS Units_Sold,
        ROUND(SUM(Net_Sales_INR),2) AS Revenue_INR
        FROM sales WHERE Order_Status='Delivered'
        GROUP BY Product_ID, Product_Name, Brand, Category
        ORDER BY Revenue_INR DESC LIMIT 20
    """
}

with sqlite3.connect(DB) as conn:
    print("GENERATING SQL REPORTS\n")

    for name, query in queries.items():
        df = pd.read_sql_query(query, conn)
        df.to_csv(OUT / f"{name}.csv", index=False)
        print(f"{name}.csv: {len(df)} rows")

    # Customer RFM analysis using delivered transactions only
    sales = pd.read_sql_query("""
        SELECT Customer_ID, Order_ID, Order_Date, Net_Sales_INR
        FROM sales
        WHERE Order_Status='Delivered'
    """, conn)

sales["Order_Date"] = pd.to_datetime(sales["Order_Date"])

reference_date = sales["Order_Date"].max() + pd.Timedelta(days=1)

rfm = sales.groupby("Customer_ID").agg(
    Recency=("Order_Date", lambda x: (reference_date - x.max()).days),
    Frequency=("Order_ID", "nunique"),
    Monetary=("Net_Sales_INR", "sum")
).reset_index()

# Rank first to handle repeated values safely before scoring
rfm["R"] = pd.qcut(
    rfm["Recency"].rank(method="first"),
    5, labels=[5, 4, 3, 2, 1]
).astype(int)

rfm["F"] = pd.qcut(
    rfm["Frequency"].rank(method="first"),
    5, labels=[1, 2, 3, 4, 5]
).astype(int)

rfm["M"] = pd.qcut(
    rfm["Monetary"].rank(method="first"),
    5, labels=[1, 2, 3, 4, 5]
).astype(int)

rfm["RFM_Score"] = (
    rfm["R"].astype(str) +
    rfm["F"].astype(str) +
    rfm["M"].astype(str)
)

def segment(row):
    if row["R"] >= 4 and row["F"] >= 4 and row["M"] >= 4:
        return "Champions"
    elif row["R"] >= 3 and row["F"] >= 3:
        return "Loyal Customers"
    elif row["R"] >= 4 and row["F"] <= 2:
        return "Potential Loyalists"
    elif row["R"] <= 2 and row["F"] >= 3:
        return "At Risk"
    elif row["R"] == 1 and row["F"] == 1:
        return "Lost Customers"
    else:
        return "Needs Attention"

rfm["Customer_Segment"] = rfm.apply(segment, axis=1)
rfm["Monetary"] = rfm["Monetary"].round(2)

rfm.to_csv(OUT / "customer_rfm_segmentation.csv", index=False)

segment_summary = rfm.groupby("Customer_Segment").agg(
    Customers=("Customer_ID", "count"),
    Revenue_INR=("Monetary", "sum"),
    Average_Recency_Days=("Recency", "mean"),
    Average_Frequency=("Frequency", "mean")
).reset_index()

segment_summary["Revenue_INR"] = segment_summary["Revenue_INR"].round(2)
segment_summary.to_csv(OUT / "customer_segment_summary.csv", index=False)

# Create a readable business insights report
brand = pd.read_csv(OUT / "brand_performance.csv")
city = pd.read_csv(OUT / "city_performance.csv")
category = pd.read_csv(OUT / "category_performance.csv")
monthly = pd.read_csv(OUT / "monthly_sales.csv")
returns = pd.read_csv(OUT / "returns_cancellations.csv")

total_revenue = sales["Net_Sales_INR"].sum()
total_orders = sales["Order_ID"].nunique()
total_customers = sales["Customer_ID"].nunique()

report = [
    "# India Beauty & Cosmetics — Business Insights",
    "",
    "> **Important:** Transactions and customer behaviour in this project are simulated. "
    "These results are for portfolio demonstration, not actual brand performance.",
    "",
    "## Overall performance",
    f"- Delivered orders: {total_orders:,}",
    f"- Delivered customers: {total_customers:,}",
    f"- Simulated delivered revenue: ₹{total_revenue:,.2f}",
    f"- Brands analysed: {brand['Brand'].nunique()}",
    "",
    "## Leading brand",
    f"- {brand.iloc[0]['Brand']} leads simulated revenue at ₹{brand.iloc[0]['Revenue_INR']:,.2f}.",
    "",
    "## Leading city",
    f"- {city.iloc[0]['City']} ({city.iloc[0]['State']}) leads simulated city revenue "
    f"at ₹{city.iloc[0]['Revenue_INR']:,.2f}.",
    "",
    "## Leading category",
    f"- {category.iloc[0]['Category']} leads simulated category revenue "
    f"at ₹{category.iloc[0]['Revenue_INR']:,.2f}.",
    "",
    "## Customer segmentation",
    segment_summary.to_string(index=False),
    "",
    "## Returns and cancellations",
    returns.to_string(index=False),
    "",
    "## Monthly sales",
    f"- Months covered: {len(monthly)}",
    f"- Highest revenue month: {monthly.loc[monthly['Revenue_INR'].idxmax(), 'Month']}",
    "",
    "## Interpretation note",
    "Brand selection was intentionally limited to 11 brands and sampled evenly. "
    "The results cannot be used to infer real market share, consumer demand, "
    "or actual company performance."
]

(OUT / "business_insights_report.md").write_text(
    "\n".join(report), encoding="utf-8"
)

print("\nRFM CUSTOMER SEGMENTS")
print(segment_summary.to_string(index=False))

print("\nBUSINESS INSIGHTS REPORT")
print(OUT / "business_insights_report.md")

print("\nTOTAL REPORT FILES:", len(list(OUT.glob("*"))))
print("\nSUCCESS! SQL analysis and customer segmentation completed.")
