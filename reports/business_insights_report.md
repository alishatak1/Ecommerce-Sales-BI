
# E-Commerce Sales & Business Intelligence
## Business Insights Report

**Dataset:** UCI Online Retail  
**Analysis period:** 2010-12-01 to 2011-12-09  
**Technology:** Python, Pandas, SQL, SQLite, Streamlit, Plotly, Statsmodels

---

## 1. Executive Summary

This project analyses online retail transactions to understand sales
performance, product demand, geographical markets, customer behaviour,
returns and future revenue trends.

## 2. Key Performance Indicators

| KPI | Result |
|---|---:|
| Total Sales Revenue | £10,642,110.80 |
| Total Orders | 19,960 |
| Customers with IDs | 4,338 |
| Units Sold | 5,572,420 |
| Average Order Value | £533.17 |
| Return/Cancellation Absolute Value | £893,979.73 |

**Note:** Revenue is calculated using Quantity × UnitPrice.
The dataset does not contain product costs, so profit is not calculated.

## 3. Sales Performance

- Highest revenue month: 2011-11
- Revenue during the highest month: £1,503,866.78
- Leading country by revenue: United Kingdom

## 4. Product Performance

- Highest-revenue merchandise product: REGENCY CAKESTAND 3 TIER
- Postage and selected service entries are excluded from this merchandise ranking.

## 5. Customer Segmentation

RFM analysis evaluates recency, frequency and monetary value.

- Champions: 1,312
- At Risk: 181

### Segment Breakdown

- Others: 1,514 customers | Revenue: £770,985.61
- Champions: 1,312 customers | Revenue: £6,476,424.83
- Loyal Customers: 676 customers | Revenue: £875,482.11
- Potential Loyalists: 655 customers | Revenue: £493,878.82
- At Risk: 181 customers | Revenue: £270,437.52

## 6. Returns and Cancellations

The dataset contains 10,587 return/cancellation records
with an absolute recorded value of £893,979.73.

This amount is not necessarily the net refund value because cancellation
and return records are grouped together.

## 7. Revenue Forecast

The following estimates are generated using a trend-based
Exponential Smoothing model:

- 2012-01: £1,077,409.76
- 2012-02: £1,114,017.87
- 2012-03: £1,150,625.99

These are model estimates, not guaranteed future revenue.
The limited historical period means the forecast should be treated
as exploratory rather than a reliable seasonal prediction.

## 8. Business Recommendations

1. **Customer retention:** Develop loyalty campaigns for Champions.
2. **Customer reactivation:** Target At Risk customers with personalised
   offers and re-engagement campaigns.
3. **Market strategy:** Investigate the leading country to understand
   its product mix and customer purchasing behaviour.
4. **Product planning:** Use merchandise demand trends to support
   inventory and purchasing decisions.
5. **Returns management:** Investigate frequently returned products
   and cancellation patterns separately.
6. **Forecast monitoring:** Compare future actual revenue against
   model estimates and retrain the forecasting model as new data arrives.

## 9. Limitations

- Missing Customer IDs prevent customer-level analysis for every transaction.
- Product costs are unavailable, so profit cannot be measured.
- The data covers a limited historical period.
- Forecasts are trend-based and require further validation.
- Returns and cancellations are reported separately from positive sales.

---

**Conclusion:** This project demonstrates an end-to-end retail analytics
workflow, from data cleaning and SQL analysis to customer segmentation,
forecasting and interactive business intelligence.
