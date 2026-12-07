from pathlib import Path
import sqlite3
import pandas as pd

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "data" / "beauty" / "processed"
DB = DATA / "beauty_analytics.db"

files = {
    "products": "beauty_product_catalogue.csv",
    "sales": "beauty_sales_transactions.csv",
    "returns": "beauty_returns.csv",
    "cancellations": "beauty_cancellations.csv"
}

with sqlite3.connect(DB) as conn:
    for table, filename in files.items():
        df = pd.read_csv(DATA / filename)
        df.to_sql(table, conn, if_exists="replace", index=False)
        print(f"Created {table}: {len(df):,} rows")

    conn.executescript("""
        CREATE INDEX IF NOT EXISTS idx_sales_date
        ON sales(Order_Date);

        CREATE INDEX IF NOT EXISTS idx_sales_brand
        ON sales(Brand);

        CREATE INDEX IF NOT EXISTS idx_sales_customer
        ON sales(Customer_ID);

        CREATE INDEX IF NOT EXISTS idx_sales_city
        ON sales(City);

        CREATE INDEX IF NOT EXISTS idx_products_brand
        ON products(Brand);

        CREATE INDEX IF NOT EXISTS idx_products_category
        ON products(Category);
    """)

    print("\nDATABASE TABLES")
    tables = pd.read_sql_query(
        "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name",
        conn
    )
    print(tables.to_string(index=False))

    print("\nSQL BUSINESS CHECKS")

    checks = pd.read_sql_query("""
        SELECT
            COUNT(*) AS Total_Orders,
            COUNT(DISTINCT Customer_ID) AS Unique_Customers,
            COUNT(DISTINCT Brand) AS Brands,
            ROUND(SUM(Net_Sales_INR), 2) AS Delivered_Revenue_INR
        FROM sales
        WHERE Order_Status = 'Delivered'
    """, conn)

    print(checks.to_string(index=False))

    print("\nTOP 5 BRANDS BY REVENUE")
    top = pd.read_sql_query("""
        SELECT
            Brand,
            COUNT(*) AS Orders,
            ROUND(SUM(Net_Sales_INR), 2) AS Revenue_INR
        FROM sales
        WHERE Order_Status = 'Delivered'
        GROUP BY Brand
        ORDER BY Revenue_INR DESC
        LIMIT 5
    """, conn)

    print(top.to_string(index=False))

    integrity = conn.execute("PRAGMA integrity_check").fetchone()[0]
    print("\nDatabase integrity:", integrity)

print("\nSUCCESS! Beauty SQL database created:")
print(DB)
