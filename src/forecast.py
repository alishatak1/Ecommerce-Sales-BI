import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
from statsmodels.tsa.holtwinters import ExponentialSmoothing

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed" / "sales_data.csv"
REPORTS = ROOT / "reports"
VISUALS = ROOT / "visuals"

REPORTS.mkdir(exist_ok=True)
VISUALS.mkdir(exist_ok=True)

print("Loading sales data...")

df = pd.read_csv(DATA, low_memory=False)
df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
df["Revenue"] = pd.to_numeric(df["Revenue"], errors="coerce")

# Aggregate revenue by month
monthly = (
    df.set_index("InvoiceDate")
    .resample("MS")["Revenue"]
    .sum()
    .asfreq("MS")
    .fillna(0)
)

print("\nHistorical monthly revenue:")
print(monthly.round(2))

# Fit trend model
model = ExponentialSmoothing(
    monthly,
    trend="add",
    seasonal=None,
    initialization_method="estimated"
)

fitted_model = model.fit(optimized=True)

# Forecast next three months
forecast = fitted_model.forecast(3)

forecast_df = pd.DataFrame({
    "Month": forecast.index.strftime("%Y-%m"),
    "Forecast_Revenue": forecast.values.round(2)
})

forecast_df.to_csv(
    REPORTS / "revenue_forecast.csv",
    index=False
)

# Save actual and forecast chart
plt.figure(figsize=(12, 6))

plt.plot(
    monthly.index,
    monthly.values,
    marker="o",
    label="Actual Revenue"
)

plt.plot(
    forecast.index,
    forecast.values,
    marker="o",
    linestyle="--",
    label="Forecast Revenue"
)

plt.title("Monthly Revenue Forecast")
plt.xlabel("Month")
plt.ylabel("Revenue (£)")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    VISUALS / "revenue_forecast.png",
    dpi=300
)

plt.close()

print("\n========== REVENUE FORECAST ==========")
print(forecast_df.to_string(index=False))

print("\nFiles created:")
print("1. reports/revenue_forecast.csv")
print("2. visuals/revenue_forecast.png")
print("\nFORECASTING COMPLETED!")
print("Note: This is a trend-based forecast, not a guarantee of future sales.")
