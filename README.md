# EmanInsights: EDA Dashboard
Author: Eman Fatima. Course: Exploratory Data Analysis. Instructor: Ali Hassan Sherazi.

## Objectives
Load, clean and explore order data, and present it with linked filters and charts.

## Run
    python -m venv .venv
    .venv\Scripts\activate          # Mac/Linux: source .venv/bin/activate
    pip install -r requirements.txt
    streamlit run app.py
Use Python 3.12 or newer.

## Features
KPI cards, 8 sections, linked filters (date, city and product multi-select, status dropdown, numeric sliders, keyword search, reset), ten charts with PNG export, CSV downloads, statistics and calculated findings.

## Stack
Python, Pandas, NumPy, Matplotlib, Seaborn, Streamlit, CSS.

## Structure
    app.py  charts.py  filters.py  data_processing.py  insights.py  styles.py
    data/test_data_100k.csv  assets/logo.png  notebooks/analysis.ipynb  .streamlit/config.toml

## Dataset
`test_data_100k.csv`: 100,000 orders, 10 columns (id, name, email, city, product, quantity, unit_price_pkr, total_pkr, order_date, status), dated 1 Jan 2025 to 31 Dec 2026.
**Source and license: TO BE SUPPLIED.** The example.com email addresses and future-dated range suggest generated test data.

## Cleaning
Text spacing/capitals are standardised, order_date is converted to datetime, missing values and duplicates are checked, total_pkr is verified, outliers (IQR) are reported and kept. The file had 0 missing values, 0 duplicate rows and 0 total mismatches. The CSV is never modified.

## Charts
Pie, histogram, line, bar, scatter (sample of 3,000 points), box, heatmap, area, count, violin.

## Main findings (all records)
- Laptop has the highest total value (about 5.98 billion PKR, 14.4%).
- Mean order 414,592 PKR, median 316,095 PKR.
- Unit price and total: r = 0.69 (total is derived from price).
- 923 orders (0.9%) are IQR outliers.
- Totals include cancelled orders unless a card or filter says otherwise.

## Screenshots
Add your screenshots here.
