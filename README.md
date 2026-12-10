# Superstore Executive BI Dashboard

An interactive business intelligence dashboard built with **Streamlit** and **Plotly** on the Global Superstore dataset (51,290 orders, 2011–2014).

**Live demo:** YOUR-APP-URL

![Dashboard screenshot](screenshots/dashboard.png)

## Features

- 3 sidebar filters (order date range, market, category) with empty-state handling
- 5 KPI cards with period-over-period deltas: Sales, Profit, Profit Margin, Orders, Avg Order Value
- 3 interactive Plotly charts: monthly sales trend, sales vs profit by market, discount vs profit scatter with trendline
- Automated insights that update with the filters
- Download of the filtered data as CSV
- Custom Streamlit theme

## Data

Global Superstore orders (`data/superstore.csv`). The app cleans it on load: sales values with thousands separators are converted to numbers, and the two mixed date formats (`dd/mm/yyyy` and `dd-mm-yyyy`) are parsed into proper dates.

## Run locally

```bash
python -m venv .venv
source .venv/Scripts/activate   # Git Bash on Windows
# .venv\Scripts\Activate.ps1    # PowerShell
pip install -r requirements.txt
streamlit run app.py
```

## Business recommendations

1. **Cap discounts below 30%.** Order lines with a discount of 30% or more average about -$76 in profit, versus about +$56 for lower discounts. Across the dataset these deep discounts add up to a loss of roughly $813K.
2. **Fix Furniture profitability.** Furniture has the lowest profit margin (7.0%), against 13.7% for Office Supplies and 14.0% for Technology. Review its pricing, discounts and supplier costs.
3. **Prioritize Technology and the APAC market.** Technology has the best margin, and APAC is the largest market with 28.4% of total sales. Focus marketing and inventory there, while keeping discounts under control.

## Tech stack

Python, Streamlit, Plotly, pandas, NumPy, statsmodels
