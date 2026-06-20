# Financial-Markets-Analytics-with-Python-Power-BI
Financial Markets Analytics with Python & Power BI
End‑to‑end workflow to analyse asset returns and portfolio risk in Python, with an interactive Power BI dashboard to visualise performance and key risk metrics.

Project overview
This project combines quantitative analysis in Python with business‑ready visualisation in Power BI for financial markets data.
It is designed to showcase skills in return and risk modelling, portfolio analytics, and building dashboards that communicate insights to non‑technical stakeholders.

Key features
Python scripts to fetch historical price data, compute asset and portfolio returns, and quantify risk (volatility and related metrics).
Support for basic portfolio analytics such as cumulative performance, drawdowns, and risk/return summaries.
Power BI report highlighting portfolio performance, contribution by asset, and key risk indicators (e.g. volatility, max drawdown, Sharpe‑style ratios or similar).
Clean separation between data preparation (Python scripts) and interactive, management‑friendly visualisation (Power BI).

Repository structure
portfolio_analytics.py – Computes asset and portfolio returns, volatility, drawdowns, and summary tables.
Processed datasets (CSV files) exported from Python and used as the data source for Power BI.
Power BI dashboard file with performance and risk visuals.


Methodology
Return & risk calculation: Use Python to compute periodic returns, cumulative returns, volatility and other portfolio statistics from historical price data.
Portfolio analytics: Build summary tables of asset‑level and portfolio‑level metrics (e.g. average return, standard deviation, correlations, simple risk/return ratios).
Data export: Save the aggregated metrics and time series to CSV files in data/ for use in Power BI.
Dashboard design: In Power BI, create visuals that show performance over time, distribution of returns, and key risk indicators in a format suitable for an investment or FP&A audience.

How to use
Clone the repository and install the required Python dependencies (e.g. pandas, numpy, yfinance, etc.).
Run python to pull historical price data and store it in data/.
Run python to generate the processed datasets and summary tables used by the Power BI dashboard.
Open dashboard/Portfolio_Analytics.pbix in Power BI Desktop and refresh the data source connection to point to your local data/ folder if needed.
Interact with the dashboard to explore asset and portfolio performance, compare assets, and review risk metrics.

Skills demonstrated
Financial markets analysis in Python (asset returns, portfolio risk, basic optimisation/analytics).
Building data pipelines from Python scripts into Power BI for reporting.
Dashboard design focused on communicating performance and risk to decision‑makers.
