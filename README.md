# E-commerce Sales & Business Intelligence Analytics

A portfolio repository featuring two end-to-end data analytics projects built with Python, SQL, SQLite, Pandas, and Streamlit.

## Project 1: India Beauty & Cosmetics Sales Analytics

An interactive business intelligence dashboard exploring an Indian beauty product catalogue and simulated e-commerce transactions.

### Features
- Analysis of 11 selected beauty brands
- Product, category, city, and sales-channel analysis
- Monthly revenue trends and KPIs
- Customer segmentation using RFM analysis
- Returns and cancellations analysis
- Exploratory six-month revenue projection
- Interactive Streamlit dashboard
- Excel workbook containing analysis datasets

### Important Data Note
The product catalogue comes from a public e-commerce cosmetics dataset. The 10,000 sales transactions and customer behaviour are simulated for portfolio demonstration. They do not represent actual company sales, market share, or consumer demand. Brand-balanced sampling is used and should not be interpreted as market share.

### Brands Analysed
Maybelline, Lakm?, MAC, SUGAR, Plum, Mamaearth, Colorbar, Renee, Swiss Beauty, MyGlamm, and MARS.

### Run the Dashboard
Install dependencies using `pip install -r requirements.txt`, then run:

`streamlit run src/beauty_dashboard.py`

## Project 2: UK E-commerce Sales & Business Intelligence

An analysis of online retail transactions focused on revenue trends, product performance, customer purchasing behaviour, and market performance.

### Key Findings
- Revenue: ?10,642,110.80
- Leading country: United Kingdom
- Top merchandise: REGENCY CAKESTAND 3 TIER
- Champions: 1,312
- At Risk customers: 181

### Run the Dashboard
`streamlit run src/dashboard.py`

## Technology Stack
- Python, Pandas, NumPy
- SQL and SQLite
- Streamlit
- Plotly, Matplotlib, Seaborn
- Scikit-learn and Statsmodels
- Excel

## Repository Structure

- `src/` ? Data processing, analysis, and dashboard scripts
- `data/` ? Project datasets and SQLite databases
- `reports/` ? Business insights and analysis outputs
- `visuals/` ? Generated visualizations
- `requirements.txt` ? Python dependencies

## Author
Alisha Tak

GitHub: https://github.com/alishatak1
