# Project Report — E-commerce Customer and Sales Trend Analysis

## 1. Introduction
This project analyses e-commerce order records to understand revenue trends, product-category performance and customer spending concentration.

## 2. Objectives
- Create date-based features.
- Calculate monthly revenue and month-over-month growth.
- Compare category revenue, average order value and order count.
- Build a month-by-category pivot table.
- Identify the top 10% of customers by total spend and calculate their revenue contribution.
- Present findings and business recommendations.

## 3. Dataset
A reproducible synthetic dataset of 2,000 orders is bundled in `data/orders.csv`. It contains order date, customer ID, category and order amount. It is generated for learning and contains no real customer data.

## 4. Tools
Python, NumPy, Pandas, Matplotlib and Seaborn. Jupyter Notebook is also included as an optional learning interface.

## 5. Methodology
1. Load the order data and validate required columns.
2. Remove invalid dates, missing required values, negative amounts and duplicate rows.
3. Extract month, weekday and quarter from the order date.
4. Group orders by month and calculate revenue and percentage growth.
5. Group by category to calculate revenue sum, average order value and order count.
6. Build a monthly category pivot table.
7. Rank customers by total spend and measure the top 10% revenue share.
8. Create charts and a concise business brief.

## 6. Results
Run `python main.py`. Numerical findings are calculated from the bundled data and written to `outputs/business_brief.md` and the CSV files in `outputs/`.

## 7. Conclusion
Monthly revenue analysis, category comparison and customer Pareto analysis provide a concise view of sales performance and support practical business recommendations.

## 8. Limitations
The dataset is simulated. Revenue does not account for cost, discounts, refunds or marketing spend, so it is not profit. The dataset contains no churn label or inactivity history; therefore, churn is not measured or predicted.
