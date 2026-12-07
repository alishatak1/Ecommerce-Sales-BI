import pandas as pd
from pathlib import Path

RAW = Path("data/raw/Online Retail.xlsx")
OUTPUT = Path("data/processed")
OUTPUT.mkdir(parents=True, exist_ok=True)

print("Loading e-commerce dataset...")
df = pd.read_excel(RAW)

# Standardize column names
df.columns = (
    df.columns.str.strip()
    .str.replace(" ", "_")
)

print("Original rows:", len(df))

# Remove duplicate records
df = df.drop_duplicates().copy()

# Clean data types
df["InvoiceNo"] = df["InvoiceNo"].astype(str).str.strip()
df["StockCode"] = df["StockCode"].astype(str).str.strip()
df["InvoiceDate"] = pd.to_datetime(
    df["InvoiceDate"], dayfirst=True, errors="coerce"
)

df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce")
df["UnitPrice"] = pd.to_numeric(df["UnitPrice"], errors="coerce")

# Identify cancelled orders and returns
df["Is_Cancelled"] = df["InvoiceNo"].str.startswith("C")
df["Revenue"] = df["Quantity"] * df["UnitPrice"]

# Save cleaned complete dataset
df.to_csv(OUTPUT / "retail_clean.csv", index=False)

# Keep valid positive sales separately
sales = df[
    (~df["Is_Cancelled"])
    & (df["Quantity"] > 0)
    & (df["UnitPrice"] > 0)
    & (df["InvoiceDate"].notna())
].copy()

sales.to_csv(OUTPUT / "sales_data.csv", index=False)

# Keep returns and cancelled orders for separate analysis
returns = df[
    (df["Is_Cancelled"]) | (df["Quantity"] < 0)
].copy()

returns.to_csv(OUTPUT / "returns_data.csv", index=False)

# Print cleaning report
print("\n========== DATA CLEANING REPORT ==========")
print("Original records:", len(pd.read_excel(RAW)))
print("Records after duplicate removal:", len(df))
print("Valid sales records:", len(sales))
print("Returns/cancelled records:", len(returns))
print("Missing customer IDs:", df["CustomerID"].isna().sum())
print("Missing descriptions:", df["Description"].isna().sum())
print("Total sales revenue: £", round(sales["Revenue"].sum(), 2))
print("Unique customers:", sales["CustomerID"].nunique())
print("Unique products:", sales["StockCode"].nunique())

print("\nFiles saved successfully:")
print("1. data/processed/retail_clean.csv")
print("2. data/processed/sales_data.csv")
print("3. data/processed/returns_data.csv")
print("\nDATA CLEANING COMPLETED!")
