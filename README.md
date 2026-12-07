# Project 03 — Customer Churn / Sales Trend Analysis

This project follows the uploaded InternCircle Project 03 guide. It implements the guide's worked example and core requirements: revenue trends, date features, category comparisons, pivot tables and top-customer/Pareto analysis.

> **Scope clarification:** although the guide title mentions customer churn, its sample data and steps do not include a churn label, customer inactivity history or churn definition. This project therefore performs the sales-trend and customer-spend analysis described in the guide. It does not claim to predict churn.

## Included
- Bundled synthetic dataset: `data/orders.csv` (2,000 orders; no real customer data).
- Data validation and cleaning.
- Month, weekday and quarter feature extraction.
- Monthly revenue and month-over-month growth (`pct_change`).
- Category revenue, average order value and order count using `groupby`.
- Month-by-category pivot table.
- Customer spend ranking and top 10% revenue contribution.
- Four charts plus a combined dashboard.
- Business brief with three data-backed recommendations.
- CSV exports of the key analysis tables and metrics.
- Jupyter notebook starter.

## Requirements
Python 3.10 or newer.

## Run in VS Code (Windows)
1. Extract the ZIP and open the extracted folder in VS Code.
2. Open Terminal and run:

```bash
python -m venv .venv
.venv\\Scripts\\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python main.py
```

If PowerShell blocks activation, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\\Scripts\\Activate.ps1
```

The dataset is already included, so no internet connection is needed to run the project. To recreate the deterministic sample dataset:

```bash
python main.py --regenerate
```

## Outputs
After running, open `outputs/`:
- `01_monthly_revenue_trend.png`
- `02_category_revenue.png`
- `03_customer_pareto.png`
- `04_month_category_heatmap.png`
- `sales_analysis_dashboard.png`
- `business_brief.md`
- `monthly_revenue_and_growth.csv`
- `category_performance.csv`
- `monthly_category_pivot.csv`
- `customer_spending_and_pareto.csv`
- `key_metrics.csv`

## Use your own CSV (optional)
Your CSV must contain `order_date`, `customer_id`, `category`, and `amount` columns. Example:

```bash
python main.py --input path/to/orders.csv
```

Only process customer data you are authorised to use. Remove direct personal identifiers such as names, emails and phone numbers before analysis.

## Business questions
1. Which month has the highest and lowest revenue?
2. What is monthly revenue growth?
3. Which category earns the most and what is its average order value?
4. What share of revenue comes from the top 10% of customers?
5. What practical actions are supported by the findings?

## Interpretation and limitations
The data is simulated, so findings are an educational example rather than claims about a real business. Revenue is not profit; costs, discounts, refunds and marketing spend are not included. The dataset has no churn label or inactivity history, so churn is not measured.
