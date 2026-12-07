import pandas as pd
from pathlib import Path

DATA = Path("data/processed/sales_data.csv")
OUTPUT = Path("reports")
OUTPUT.mkdir(exist_ok=True)

print("Loading sales data...")

df = pd.read_csv(DATA, low_memory=False)
df = df.dropna(subset=["CustomerID", "InvoiceDate"]).copy()

df["CustomerID"] = df["CustomerID"].astype(str)
df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])

# Reference date: one day after the latest transaction
reference_date = df["InvoiceDate"].max() + pd.Timedelta(days=1)

print("Calculating customer RFM metrics...")

rfm = df.groupby("CustomerID").agg(
    Recency=("InvoiceDate", lambda x: (reference_date - x.max()).days),
    Frequency=("InvoiceNo", "nunique"),
    Monetary=("Revenue", "sum")
).reset_index()

# Create 1-4 scores using quartiles
rfm["R_Score"] = pd.qcut(
    rfm["Recency"].rank(method="first"),
    4, labels=[4, 3, 2, 1]
).astype(int)

rfm["F_Score"] = pd.qcut(
    rfm["Frequency"].rank(method="first"),
    4, labels=[1, 2, 3, 4]
).astype(int)

rfm["M_Score"] = pd.qcut(
    rfm["Monetary"].rank(method="first"),
    4, labels=[1, 2, 3, 4]
).astype(int)

rfm["RFM_Score"] = (
    rfm["R_Score"].astype(str)
    + rfm["F_Score"].astype(str)
    + rfm["M_Score"].astype(str)
)

def segment_customer(row):
    r = row["R_Score"]
    f = row["F_Score"]
    m = row["M_Score"]

    if r >= 3 and f >= 3 and m >= 3:
        return "Champions"
    elif r >= 2 and f >= 3:
        return "Loyal Customers"
    elif r >= 3 and f <= 2:
        return "Potential Loyalists"
    elif r == 4 and f == 1:
        return "New Customers"
    elif r <= 2 and f >= 3:
        return "At Risk"
    else:
        return "Others"

rfm["Segment"] = rfm.apply(segment_customer, axis=1)

rfm.to_csv(OUTPUT / "customer_rfm.csv", index=False)

# Segment summary
summary = rfm.groupby("Segment").agg(
    Customers=("CustomerID", "count"),
    Average_Recency=("Recency", "mean"),
    Average_Frequency=("Frequency", "mean"),
    Total_Revenue=("Monetary", "sum")
).reset_index()

summary["Total_Revenue"] = summary["Total_Revenue"].round(2)
summary.to_csv(OUTPUT / "rfm_segments.csv", index=False)

print("\n========== RFM CUSTOMER SEGMENTS ==========")
print(summary.to_string(index=False))

print("\nTop 10 customers by revenue:")
print(
    rfm.sort_values("Monetary", ascending=False)
    [["CustomerID", "Recency", "Frequency", "Monetary", "Segment"]]
    .head(10).to_string(index=False)
)

print("\nRFM analysis completed!")
print("Files saved:")
print("reports/customer_rfm.csv")
print("reports/rfm_segments.csv")
