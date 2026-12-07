import sqlite3
import pandas as pd
from pathlib import Path

DATA = Path("data/processed")
DB = DATA / "retail_analytics.db"

print("Loading cleaned datasets...")

sales = pd.read_csv(DATA / "sales_data.csv")
returns = pd.read_csv(DATA / "returns_data.csv")

connection = sqlite3.connect(DB)

print("Creating SQL tables...")

sales.to_sql(
    "sales",
    connection,
    if_exists="replace",
    index=False,
    chunksize=5000
)

returns.to_sql(
    "returns",
    connection,
    if_exists="replace",
    index=False,
    chunksize=5000
)

print("Creating indexes...")

connection.execute(
    "CREATE INDEX IF NOT EXISTS idx_sales_customer ON sales(CustomerID)"
)
connection.execute(
    "CREATE INDEX IF NOT EXISTS idx_sales_date ON sales(InvoiceDate)"
)
connection.execute(
    "CREATE INDEX IF NOT EXISTS idx_sales_product ON sales(StockCode)"
)

connection.commit()

sales_count = connection.execute(
    "SELECT COUNT(*) FROM sales"
).fetchone()[0]

customer_count = connection.execute(
    "SELECT COUNT(DISTINCT CustomerID) FROM sales"
).fetchone()[0]

revenue = connection.execute(
    "SELECT ROUND(SUM(Revenue), 2) FROM sales"
).fetchone()[0]

print("\n========== SQL DATABASE REPORT ==========")
print("Sales records:", sales_count)
print("Unique customers:", customer_count)
print("Total revenue: £", revenue)
print("Database:", DB)

print("\nTables created:")
print(pd.read_sql_query(
    "SELECT name FROM sqlite_master WHERE type='table'",
    connection
))

connection.close()

print("\nSQL DATABASE CREATED SUCCESSFULLY!")
