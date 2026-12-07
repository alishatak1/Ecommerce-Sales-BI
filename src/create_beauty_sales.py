from pathlib import Path
import pandas as pd
import numpy as np

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "data" / "beauty" / "processed"
rng = np.random.default_rng(42)

products = pd.read_csv(DATA / "beauty_product_catalogue.csv")
products["Brand"] = products["Brand"].astype(str).str.strip()

patterns = {
    "Maybelline": "maybelline",
    "Lakmé": "lakm",
    "MAC": r"^mac(?:\s+cosmetics)?$",
    "SUGAR": "sugar",
    "Plum": r"^plum$",
    "Mamaearth": "mamaearth",
    "Colorbar": "colorbar",
    "Renee": "renee",
    "Swiss Beauty": "swiss beauty",
    "MyGlamm": "myglamm",
    "MARS": r"^mars$"
}

brand_products = {}

for brand, pattern in patterns.items():
    matched = products[
        products["Brand"].str.contains(
            pattern, case=False, regex=True, na=False
        )
    ].copy()

    if not matched.empty:
        matched["Brand"] = brand
        brand_products[brand] = matched

print("\nSELECTED BRAND PRODUCTS")
for brand, data in brand_products.items():
    print(f"{brand}: {len(data)}")

if len(brand_products) < 8:
    raise ValueError("Too few brands matched. Check the catalogue.")

# Sample brands evenly for comparison, then select a product
n = 10000
brand_choices = rng.choice(list(brand_products), size=n)

selected_rows = [
    brand_products[b].iloc[rng.integers(len(brand_products[b]))]
    for b in brand_choices
]

selected = pd.DataFrame(selected_rows).reset_index(drop=True)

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

cities = list(locations)

dates = pd.to_datetime(
    rng.integers(
        pd.Timestamp("2024-01-01").value // 10**9,
        pd.Timestamp("2026-12-01").value // 10**9,
        size=n
    ),
    unit="s"
)

quantity = rng.integers(1, 4, size=n)
discount = rng.choice(
    [0, 5, 10, 15, 20, 25, 30],
    size=n,
    p=[.20, .10, .20, .20, .15, .10, .05]
)

unit_price = selected["Listed_Price_INR"].to_numpy()
gross = unit_price * quantity
discount_amount = gross * discount / 100
net = gross - discount_amount

status = rng.choice(
    ["Delivered", "Returned", "Cancelled"],
    size=n,
    p=[.94, .04, .02]
)

city_values = rng.choice(cities, size=n)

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
    "State": [locations[c] for c in city_values],
    "Sales_Channel": rng.choice(
        ["Brand Website", "Marketplace", "Retail Store"],
        n, p=[.30, .50, .20]
    ),
    "Payment_Method": rng.choice(
        ["UPI", "Credit Card", "Debit Card",
         "Cash on Delivery", "Net Banking"], n
    ),
    "Quantity": quantity,
    "Unit_Price_INR": unit_price,
    "Discount_Percent": discount,
    "Gross_Sales_INR": gross,
    "Discount_Amount_INR": discount_amount,
    "Net_Sales_INR": np.where(status == "Delivered", net, 0),
    "Return_Amount_INR": np.where(status == "Returned", net, 0),
    "Order_Status": status,
    "Data_Type": "SIMULATED"
})

sales = sales.sort_values("Order_Date").reset_index(drop=True)

sales.to_csv(DATA / "beauty_sales_transactions.csv", index=False)

sales[sales.Order_Status == "Returned"].to_csv(
    DATA / "beauty_returns.csv", index=False
)

sales[sales.Order_Status == "Cancelled"].to_csv(
    DATA / "beauty_cancellations.csv", index=False
)

delivered = sales[sales.Order_Status == "Delivered"].copy()

brand_summary = delivered.groupby("Brand", as_index=False).agg(
    Orders=("Order_ID", "nunique"),
    Units_Sold=("Quantity", "sum"),
    Revenue_INR=("Net_Sales_INR", "sum")
).sort_values("Revenue_INR", ascending=False)

monthly = delivered.assign(
    Month=delivered.Order_Date.dt.to_period("M").astype(str)
).groupby("Month", as_index=False).agg(
    Orders=("Order_ID", "nunique"),
    Revenue_INR=("Net_Sales_INR", "sum")
)

category = delivered.groupby("Category", as_index=False).agg(
    Orders=("Order_ID", "nunique"),
    Units_Sold=("Quantity", "sum"),
    Revenue_INR=("Net_Sales_INR", "sum")
).sort_values("Revenue_INR", ascending=False)

city = delivered.groupby(["State", "City"], as_index=False).agg(
    Orders=("Order_ID", "nunique"),
    Revenue_INR=("Net_Sales_INR", "sum")
).sort_values("Revenue_INR", ascending=False)

notes = pd.DataFrame({"Information": [
    "India Beauty & Cosmetics Sales Analytics",
    "Product catalogue: public Indian e-commerce catalogue",
    "Catalogue source: https://github.com/Adieltheanalyst/Ecommerce-cosmetic-dataset",
    "Sales transactions are SIMULATED, not actual company sales",
    "Eleven selected brands are sampled evenly for comparison",
    "Brand-balanced sampling does not represent market share",
    "Catalogue prices are source-listed prices in INR",
    "Customer IDs are synthetic",
    "Random seed: 42"
]})

with pd.ExcelWriter(
    DATA / "India_Beauty_Sales_Analytics.xlsx",
    engine="openpyxl"
) as writer:
    products.to_excel(writer, sheet_name="Product_Catalogue", index=False)
    sales.to_excel(writer, sheet_name="Sales_Transactions", index=False)
    brand_summary.to_excel(writer, sheet_name="Brand_Summary", index=False)
    monthly.to_excel(writer, sheet_name="Monthly_Sales", index=False)
    category.to_excel(writer, sheet_name="Category_Summary", index=False)
    city.to_excel(writer, sheet_name="City_Summary", index=False)
    notes.to_excel(writer, sheet_name="Data_Notes", index=False)

print("\n========== FOCUSED BEAUTY DATASET ==========")
print("Brands:", len(brand_products))
print("Products available:", sum(len(x) for x in brand_products.values()))
print("Transactions:", len(sales))
print("Customers:", sales.Customer_ID.nunique())
print("Delivered revenue: ₹", round(delivered.Net_Sales_INR.sum(), 2))
print("\nBRAND PERFORMANCE")
print(brand_summary.to_string(index=False))
print("\nFILES UPDATED")
print("beauty_sales_transactions.csv")
print("India_Beauty_Sales_Analytics.xlsx")
print("\nSUCCESS!")
