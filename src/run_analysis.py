import sqlite3
import pandas as pd
from pathlib import Path

DB = Path("data/processed/retail_analytics.db")
OUTPUT = Path("reports")
OUTPUT.mkdir(exist_ok=True)

conn = sqlite3.connect(DB)

queries = {
    "monthly_revenue": """
        SELECT
            strftime('%Y-%m', InvoiceDate) AS Month,
            ROUND(SUM(Revenue), 2) AS Revenue,
            COUNT(DISTINCT InvoiceNo) AS Orders
        FROM sales
        GROUP BY Month
        ORDER BY Month
    """,

    "top_products": """
        SELECT
            Description AS Product,
            SUM(Quantity) AS Units_Sold,
            ROUND(SUM(Revenue), 2) AS Revenue
        FROM sales
        GROUP BY Description
        ORDER BY Revenue DESC
        LIMIT 20
    """,

    "country_performance": """
        SELECT
            Country,
            COUNT(DISTINCT InvoiceNo) AS Orders,
            COUNT(DISTINCT CustomerID) AS Customers,
            ROUND(SUM(Revenue), 2) AS Revenue
        FROM sales
        GROUP BY Country
        ORDER BY Revenue DESC
    """,

    "top_customers": """
        SELECT
            CustomerID,
            COUNT(DISTINCT InvoiceNo) AS Total_Orders,
            ROUND(SUM(Revenue), 2) AS Total_Revenue
        FROM sales
        WHERE CustomerID IS NOT NULL
        GROUP BY CustomerID
        ORDER BY Total_Revenue DESC
        LIMIT 20
    """,

    "daily_performance": """
        SELECT
            strftime('%w', InvoiceDate) AS Weekday_Number,
            CASE strftime('%w', InvoiceDate)
                WHEN '0' THEN 'Sunday'
                WHEN '1' THEN 'Monday'
                WHEN '2' THEN 'Tuesday'
                WHEN '3' THEN 'Wednesday'
                WHEN '4' THEN 'Thursday'
                WHEN '5' THEN 'Friday'
                WHEN '6' THEN 'Saturday'
            END AS Weekday,
            ROUND(SUM(Revenue), 2) AS Revenue,
            COUNT(DISTINCT InvoiceNo) AS Orders
        FROM sales
        GROUP BY Weekday_Number
        ORDER BY Weekday_Number
    """,

    "hourly_performance": """
        SELECT
            strftime('%H', InvoiceDate) AS Hour,
            ROUND(SUM(Revenue), 2) AS Revenue,
            COUNT(DISTINCT InvoiceNo) AS Orders
        FROM sales
        GROUP BY Hour
        ORDER BY Hour
    """,

    "return_summary": """
        SELECT
            COUNT(*) AS Return_Records,
            ROUND(SUM(ABS(Revenue)), 2) AS Return_Value
        FROM returns
    """
}

print("\n========== BUSINESS ANALYSIS ==========")

for name, query in queries.items():
    result = pd.read_sql_query(query, conn)
    result.to_csv(OUTPUT / f"{name}.csv", index=False)

    print(f"\n{name.upper().replace('_', ' ')}")
    print(result.head(10).to_string(index=False))

conn.close()

print("\n========================================")
print("ALL SQL ANALYSES COMPLETED!")
print("Results saved inside the reports folder.")
