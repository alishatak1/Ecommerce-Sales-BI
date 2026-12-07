from pathlib import Path
import pandas as pd
import numpy as np

BASE = Path(__file__).resolve().parents[1]
RAW = BASE / "data" / "beauty" / "raw" / "indian_cosmetics_catalogue.xlsx"
OUT = BASE / "data" / "beauty" / "processed"
OUT.mkdir(parents=True, exist_ok=True)

rng = np.random.default_rng(42)

print("Loading Indian cosmetics catalogue...")
df = pd.read_excel(RAW)

df.columns = df.columns.str.strip()

df["price"] = pd.to_numeric(df["price"], errors="coerce")
df["rating"] = pd.to_numeric(df["rating"], errors="coerce")
df["noofratings"] = pd.to_numeric(df["noofratings"], errors="coerce")

df = df.dropna(subset=["product_name", "brand", "price"])
df = df[df["price"] > 0].copy()

# Fix known brand encoding issue
df["brand"] = df["brand"].astype(str).str.strip()
df["brand"] = df["brand"].replace({
    "LAKMï¿½": "Lakmé",
    "LAKMÃ‰": "Lakmé",
    "LAKME": "Lakmé"
})

df = df.drop_duplicates(
    subset=["product_name", "brand", "price"]
).reset_index(drop=True)

df.insert(0, "Product_ID", ["P" + str(i).zfill(5) for i in range(1, len(df)+1)])
df = df.rename(columns={
    "product_name": "Product_Name",
    "brand": "Brand",
    "category": "Category",
    "subcategory": "Subcategory",
    "price": "Listed_Price_INR",
    "rating": "Product_Rating",
    "noofratings": "Number_of_Ratings",
    "website": "Marketplace",
    "country": "Country"
})

df.to_csv(OUT / "beauty_product_catalogue.csv", index=False)

print("Clean products:", len(df))
print("Unique brands:", df["Brand"].nunique())

# Indian cities and states
locations = {
    "Mumbai": "Maharashtra",
    "Pune": "Maharashtra",
    "Thane": "Maharashtra",
    "Nashik": "Maharashtra",
    "Delhi": "Delhi",
    "Bengaluru": "Karnataka",
    "Hyderabad": "Telangana",
    "Chennai": "Tamil Nadu",
    "Kolkata": "West Bengal",
    "Ahmedabad": "Gujarat",
    "Jaipur": "Rajasthan",
    "Lucknow": "Uttar Pradesh",
    "Kochi": "Kerala",
    "Indore": "Madhya Pradesh",
    "Bhopal": "Madhya Pradesh"
}

cities = list(locations.keys())

# Generate clearly labelled simulated transactions
n = 10000
product_indices = rng.integers(0, len(df), size=n)
selected = df.iloc[product_indices].reset_index(drop=True)

dates = pd.to_datetime(
    rng.integers(
        pd.Timestamp("2024-01-01").value // 10**9,
        pd.Timestamp("2026-12-01").value // 10**9,
        size=n
    ),
    unit="s"
)

city_values = rng.choice(cities, size=n)
quantity = rng.integers(1, 4, size=n)
discount = rng.choice(
    [0, 5, 10, 15, 20, 25, 30],
    size=n,
    p=[0.20, 0.10, 0.20, 0.20, 0.15, 0.10, 0.05]
)

unit_price = selected["Listed_Price_INR"].to_numpy()
gross = unit_price * quantity
discount_amount = gross * discount / 100
net = gross - discount_amount

status = rng.choice(
    ["Delivered", "Returned", "Cancelled"],
    size=n,
    p=[0.94, 0.04, 0.02]
)

net_sales = np.where(status == "Delivered", net, 0)
return_amount = np.where(status == "Returned", net, 0)

sales = pd.DataFrame({
    "Order_ID": ["IND" + str(i).zfill(6) for i in range(1, n+1)],
    "Order_Date": dates,
    "Customer_ID": [
        "C" + str(x).zfill(5)
        for x in rng.integers(1, 2501, size=n)
    ],
    "Product_ID": selected["Product_ID"],
    "Product_Name": selected["Product_Name"],
    "Brand": selected["Brand"],
    "Category": selected["Category"],
    "Subcategory": selected["Subcategory"],
    "City": city_values,
    "State": [locations[x] for x in city_values],
    "Sales_Channel": rng.choice(
        ["Brand Website", "Marketplace", "Retail Store"],
        size=n,
        p=[0.30, 0.50, 0.20]
    ),
    "Payment_Method": rng.choice(
        ["UPI", "Credit Card", "Debit Card", "Cash on Delivery", "Net Banking"],
        size=n
    ),
    "Quantity": quantity,
    "Unit_Price_INR": unit_price,
    "Discount_Percent": discount,
    "Gross_Sales_INR": gross,
    "Discount_Amount_INR": discount_amount,
    "Net_Sales_INR": net_sales,
    "Return_Amount_INR": return_amount,
    "Order_Status": status,
    "Data_Type": "SIMULATED"
})

sales["Order_Date"] = pd.to_datetime(sales["Order_Date"])
sales = sales.sort_values("Order_Date").reset_index(drop=True)

sales.to_csv(OUT / "beauty_sales_transactions.csv", index=False)

# Separate returns and cancellations
sales[sales["Order_Status"] == "Returned"].to_csv(
    OUT / "beauty_returns.csv", index=False
)

sales[sales["Order_Status"] == "Cancelled"].to_csv(
    OUT / "beauty_cancellations.csv", index=False
)

# Summary sheets
brand_summary = (
    sales[sales["Order_Status"] == "Delivered"]
    .groupby("Brand", as_index=False)
    .agg(
        Orders=("Order_ID", "nunique"),
        Units_Sold=("Quantity", "sum"),
        Revenue_INR=("Net_Sales_INR", "sum")
    )
    .sort_values("Revenue_INR", ascending=False)
)

monthly_summary = (
    sales[sales["Order_Status"] == "Delivered"]
    .assign(Month=lambda x: x["Order_Date"].dt.to_period("M").astype(str))
    .groupby("Month", as_index=False)
    .agg(
        Orders=("Order_ID", "nunique"),
        Revenue_INR=("Net_Sales_INR", "sum")
    )
)

category_summary = (
    sales[sales["Order_Status"] == "Delivered"]
    .groupby("Category", as_index=False)
    .agg(
        Orders=("Order_ID", "nunique"),
        Units_Sold=("Quantity", "sum"),
        Revenue_INR=("Net_Sales_INR", "sum")
    )
    .sort_values("Revenue_INR", ascending=False)
)

# Excel workbook
notes = pd.DataFrame({
    "Information": [
        "Project: India Beauty & Cosmetics Sales Analytics",
        "Product catalogue: public Indian e-commerce cosmetics catalogue",
        "Catalogue source: https://github.com/Adieltheanalyst/Ecommerce-cosmetic-dataset",
        "Catalogue prices: source-listed prices in INR",
        "Sales transactions: SIMULATED, generated for portfolio analysis",
        "Simulated transactions do not represent actual brand sales",
        "Synthetic customer IDs do not identify real people",
        "Random seed: 42",
        "Sales period: January 2024 to November 2026"
    ]
})

excel_path = OUT / "India_Beauty_Sales_Analytics.xlsx"

with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:
    df.to_excel(writer, sheet_name="Product_Catalogue", index=False)
    sales.to_excel(writer, sheet_name="Sales_Transactions", index=False)
    brand_summary.to_excel(writer, sheet_name="Brand_Summary", index=False)
    monthly_summary.to_excel(writer, sheet_name="Monthly_Sales", index=False)
    category_summary.to_excel(writer, sheet_name="Category_Summary", index=False)
    notes.to_excel(writer, sheet_name="Data_Notes", index=False)

print("\n========== DATASET CREATED ==========")
print("Products:", len(df))
print("Brands:", df["Brand"].nunique())
print("Simulated transactions:", len(sales))
print("Unique customers:", sales["Customer_ID"].nunique())
print("Delivered revenue: ₹", round(sales["Net_Sales_INR"].sum(), 2))
print("Returns:", (sales["Order_Status"] == "Returned").sum())
print("Cancellations:", (sales["Order_Status"] == "Cancelled").sum())

print("\nTop 10 brands by simulated revenue:")
print(brand_summary.head(10).to_string(index=False))

print("\nFiles created:")
print("beauty_product_catalogue.csv")
print("beauty_sales_transactions.csv")
print("beauty_returns.csv")
print("beauty_cancellations.csv")
print("India_Beauty_Sales_Analytics.xlsx")
print("\nSUCCESS!")
