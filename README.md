# E-commerce Sales & Business Intelligence Analytics

An end-to-end Data Analytics project that transforms online retail transaction data into actionable business insights using Python, SQL, and Streamlit.

## Project Overview

The project analyzes online retail transactions to understand revenue trends, product performance, customer purchasing behavior, and market performance.

## Key Business Findings

| Metric | Result |
|---|---:|
| Total Revenue | £10,642,110.80 |
| Leading Country | United Kingdom |
| Top Merchandise | REGENCY CAKESTAND 3 TIER |
| Champions | 1,312 |
| At-Risk Customers | 181 |

Note: Revenue is not profit because product cost data is unavailable.

## Features

- Data cleaning and preprocessing
- Exploratory Data Analysis
- SQL analysis using SQLite
- Monthly and daily revenue trends
- Product and country performance
- RFM customer segmentation
- Three-month revenue forecasting
- Interactive Streamlit dashboard
- Returns and cancellation analysis
- Automated business insights report

## Technology Stack

Python, Pandas, NumPy, SQL, SQLite, Matplotlib, Seaborn, Plotly, Streamlit, Scikit-learn, Statsmodels.

## Project Structure

```text
Ecommerce-Sales-BI/
├── data/
│   ├── raw/
│   └── processed/
├── notebooks/
├── reports/
├── visuals/
├── sql/
├── src/
│   ├── clean_data.py
│   ├── create_database.py
│   ├── run_analysis.py
│   ├── rfm_analysis.py
│   ├── forecast.py
│   ├── generate_report.py
│   └── dashboard.py
├── requirements.txt
├── README.md
└── .gitignore
## Dataset

UCI Machine Learning Repository — Online Retail Dataset

https://archive.ics.uci.edu/dataset/352/online+retail

Download Online Retail.xlsx and place it inside data/raw/.

## Installation

git clone YOUR_GITHUB_REPOSITORY_URL
cd Ecommerce-Sales-BI
python -m venv .venv

Activate on Windows:

.\.venv\Scripts\Activate.ps1

Install dependencies:

pip install -r requirements.txt

## Run the Project

python src/clean_data.py
python src/create_database.py
python src/run_analysis.py
python src/rfm_analysis.py
python src/forecast.py
python src/generate_report.py

Launch the dashboard:

streamlit run src/dashboard.py

## RFM Customer Segmentation

- Recency: How recently customers purchased.
- Frequency: How often customers purchased.
- Monetary: How much customers spent.

Segments include Champions, Loyal Customers, Potential Loyalists, At Risk, and Others.

## Limitations

- Dataset covers approximately one year.
- Product costs are unavailable, so profit cannot be calculated.
- Some customer records have missing Customer IDs.
- Returns and cancellations are combined in certain analyses.
- Forecasts are estimates based on limited historical data.

## Author

Computer Engineering Graduate | Data Analytics & Business Intelligence
