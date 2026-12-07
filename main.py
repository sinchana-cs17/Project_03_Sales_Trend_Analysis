from pathlib import Path
import argparse, math
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data' / 'orders.csv'
OUT = ROOT / 'outputs'


def generate_sample_data(seed=42, n_orders=2000):
    """Generate reproducible synthetic orders; no real customer data is used."""
    rng = np.random.default_rng(seed)
    dates = pd.to_datetime('2025-01-01') + pd.to_timedelta(rng.integers(0, 365, n_orders), unit='D')
    return pd.DataFrame({
        'order_id': np.arange(10001, 10001 + n_orders),
        'order_date': dates,
        'customer_id': rng.integers(1, 301, n_orders),
        'category': rng.choice(['Electronics', 'Fashion', 'Home', 'Books'], n_orders,
                               p=[0.30, 0.35, 0.20, 0.15]),
        'amount': rng.gamma(2.0, 600, n_orders).round(2)
    }).sort_values('order_date').reset_index(drop=True)


def load_data(input_path=None, regenerate=False):
    DATA.parent.mkdir(parents=True, exist_ok=True)
    if input_path:
        path = Path(input_path).expanduser()
        if not path.is_file():
            raise FileNotFoundError(f'CSV file not found: {path}')
        df = pd.read_csv(path)
    elif DATA.exists() and not regenerate:
        df = pd.read_csv(DATA)
    else:
        df = generate_sample_data()
        df.to_csv(DATA, index=False)
    required = {'order_date', 'customer_id', 'category', 'amount'}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f'Missing required columns: {sorted(missing)}')
    before = len(df)
    df['order_date'] = pd.to_datetime(df['order_date'], errors='coerce')
    df['amount'] = pd.to_numeric(df['amount'], errors='coerce')
    df = df.dropna(subset=['order_date', 'customer_id', 'category', 'amount'])
    df = df[df['amount'] >= 0].drop_duplicates().copy()
    if df.empty:
        raise ValueError('No valid rows remain after cleaning the dataset.')
    if len(df) < before:
        print(f'Data cleaning removed {before - len(df)} invalid/duplicate rows.')
    return df.reset_index(drop=True)


def prepare_data(df):
    df = df.copy()
    df['month'] = df['order_date'].dt.to_period('M')
    df['weekday'] = df['order_date'].dt.day_name()
    df['quarter'] = 'Q' + df['order_date'].dt.quarter.astype(str)
    return df


def analyse(df):
    monthly = df.groupby('month')['amount'].sum().sort_index().to_frame('revenue')
    monthly['month_over_month_growth_pct'] = monthly['revenue'].pct_change() * 100
    monthly['month_label'] = monthly.index.astype(str)

    category = df.groupby('category')['amount'].agg(
        total_revenue='sum', average_order_value='mean', order_count='count'
    ).sort_values('total_revenue', ascending=False)
    category['revenue_share_pct'] = category['total_revenue'] / df['amount'].sum() * 100

    pivot = pd.pivot_table(df, index='month', columns='category', values='amount',
                           aggfunc='sum', fill_value=0).sort_index()

    spend = df.groupby('customer_id')['amount'].sum().sort_values(ascending=False).to_frame('total_spend')
    top_n = max(1, math.ceil(len(spend) * 0.10))
    spend['customer_rank'] = np.arange(1, len(spend) + 1)
    spend['cumulative_revenue_share_pct'] = spend['total_spend'].cumsum() / spend['total_spend'].sum() * 100
    spend['segment'] = np.where(spend['customer_rank'] <= top_n, 'Top 10%', 'Other 90%')

    best_month, worst_month = monthly['revenue'].idxmax(), monthly['revenue'].idxmin()
    best_category = category.index[0]
    metrics = {
        'order_count': int(len(df)),
        'customer_count': int(df['customer_id'].nunique()),
        'total_revenue': float(df['amount'].sum()),
        'average_order_value': float(df['amount'].mean()),
        'best_month': str(best_month),
        'best_month_revenue': float(monthly.loc[best_month, 'revenue']),
        'worst_month': str(worst_month),
        'worst_month_revenue': float(monthly.loc[worst_month, 'revenue']),
        'best_category': str(best_category),
        'best_category_revenue': float(category.loc[best_category, 'total_revenue']),
        'best_category_share_pct': float(category.loc[best_category, 'revenue_share_pct']),
        'top10_customer_count': int(top_n),
        'top10_customer_revenue_share_pct': float(spend.head(top_n)['total_spend'].sum() / spend['total_spend'].sum() * 100)
    }
    return monthly, category, pivot, spend, metrics


def make_charts(monthly, category, pivot, spend):
    OUT.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style='whitegrid', palette='colorblind')
    plt.rcParams.update({'axes.titleweight': 'bold', 'figure.dpi': 120})

    fig, ax = plt.subplots(figsize=(10, 5))
    x = np.arange(len(monthly)); y = monthly['revenue'].to_numpy()
    ax.plot(x, y, marker='o', linewidth=2)
    ax.annotate('Highest month', (int(np.argmax(y)), float(np.max(y))), xytext=(0, 12), textcoords='offset points', ha='center')
    ax.annotate('Lowest month', (int(np.argmin(y)), float(np.min(y))), xytext=(0, -18), textcoords='offset points', ha='center')
    ax.set_xticks(x, monthly['month_label'], rotation=35, ha='right')
    ax.set(title='Monthly revenue changes over the year', xlabel='Month', ylabel='Revenue (currency units)')
    fig.tight_layout(); fig.savefig(OUT/'01_monthly_revenue_trend.png', dpi=150, bbox_inches='tight'); plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 5))
    plot_cat = category.sort_values('total_revenue').reset_index()
    sns.barplot(data=plot_cat, x='total_revenue', y='category', hue='category', legend=False, palette='colorblind', ax=ax)
    ax.set(title='Revenue contribution by product category', xlabel='Total revenue (currency units)', ylabel='Category')
    fig.tight_layout(); fig.savefig(OUT/'02_category_revenue.png', dpi=150, bbox_inches='tight'); plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(spend['customer_rank'], spend['cumulative_revenue_share_pct'], linewidth=2)
    top_n = max(1, math.ceil(len(spend) * .10))
    ax.axvline(top_n, linestyle='--', label='Top 10% of customers')
    ax.axhline(float(spend.iloc[top_n-1]['cumulative_revenue_share_pct']), linestyle=':', label='Top 10% revenue share')
    ax.set(title='Customer revenue concentration (Pareto analysis)', xlabel='Customers ranked by total spend', ylabel='Cumulative revenue share (%)', ylim=(0, 105))
    ax.legend(); fig.tight_layout(); fig.savefig(OUT/'03_customer_pareto.png', dpi=150, bbox_inches='tight'); plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 6))
    sns.heatmap(pivot, cmap='Blues', annot=True, fmt='.0f', linewidths=.4, cbar_kws={'label':'Revenue'}, ax=ax)
    ax.set(title='Monthly revenue by product category', xlabel='Category', ylabel='Month')
    fig.tight_layout(); fig.savefig(OUT/'04_month_category_heatmap.png', dpi=150, bbox_inches='tight'); plt.close(fig)

    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    axes[0,0].plot(x, y, marker='o', linewidth=2)
    axes[0,0].set_xticks(x, monthly['month_label'], rotation=35, ha='right')
    axes[0,0].set(title='Monthly revenue', xlabel='Month', ylabel='Revenue')
    sns.barplot(data=category.reset_index(), x='total_revenue', y='category', hue='category', legend=False, palette='colorblind', ax=axes[0,1])
    axes[0,1].set(title='Revenue by category', xlabel='Revenue', ylabel='Category')
    axes[1,0].plot(spend['customer_rank'], spend['cumulative_revenue_share_pct'], linewidth=2)
    axes[1,0].axvline(max(1, math.ceil(len(spend)*.10)), linestyle='--')
    axes[1,0].set(title='Customer revenue concentration', xlabel='Customers ranked by spend', ylabel='Cumulative revenue share (%)')
    sns.heatmap(pivot, cmap='Blues', annot=True, fmt='.0f', ax=axes[1,1], cbar_kws={'label':'Revenue'})
    axes[1,1].set(title='Monthly revenue by category', xlabel='Category', ylabel='Month')
    fig.suptitle('E-commerce Sales Trend Analysis Dashboard', fontsize=16, fontweight='bold')
    fig.tight_layout(); fig.savefig(OUT/'sales_analysis_dashboard.png', dpi=150, bbox_inches='tight'); plt.close(fig)


def write_outputs(monthly, category, pivot, spend, metrics):
    monthly.to_csv(OUT/'monthly_revenue_and_growth.csv', index_label='month')
    category.to_csv(OUT/'category_performance.csv')
    pivot.to_csv(OUT/'monthly_category_pivot.csv', index_label='month')
    spend.to_csv(OUT/'customer_spending_and_pareto.csv', index_label='customer_id')
    pd.Series(metrics, name='value').to_csv(OUT/'key_metrics.csv', header=True)
    cat = metrics['best_category']; cat_avg = float(category.loc[cat, 'average_order_value'])
    share = metrics['top10_customer_revenue_share_pct']
    brief = f'''# E-commerce Sales Trend Analysis — Business Brief\n\n## Context\nThis analysis uses **{metrics['order_count']:,} synthetic e-commerce orders** from 2025 and {metrics['customer_count']:,} generated customer IDs. No real customer data is used. Currency units are illustrative because the dataset does not specify a currency.\n\n## Key findings\n- **Total revenue:** {metrics['total_revenue']:,.2f}; average order value: {metrics['average_order_value']:,.2f}.\n- **Monthly trend:** {metrics['best_month']} was the highest-revenue month ({metrics['best_month_revenue']:,.2f}); {metrics['worst_month']} was the lowest ({metrics['worst_month_revenue']:,.2f}).\n- **Category performance:** {cat} generated the most revenue ({metrics['best_category_revenue']:,.2f}, {metrics['best_category_share_pct']:.1f}% of revenue); its average order value was {cat_avg:,.2f}.\n- **Customer concentration:** the top 10% ({metrics['top10_customer_count']} customers) contributed {share:.1f}% of revenue.\n\n## Recommendations\n1. **Test a loyalty offer for high-value customers.** The top 10% contribute {share:.1f}% of revenue. Pilot rewards or early access and compare repeat purchase and revenue against a control group.\n2. **Review the leading category before increasing promotion.** {cat} contributes {metrics['best_category_share_pct']:.1f}% of revenue. Check margins, stock availability and conversion before allocating more budget.\n3. **Plan and test campaigns around observed monthly demand.** Use {metrics['best_month']} as a reference for the strongest month and investigate why {metrics['worst_month']} was lower. Track future results rather than assuming the pattern will repeat.\n\n## Next steps\n- Add product costs, discounts, refunds and marketing spend to calculate profit and campaign return.\n- Use a longer period of real, permissioned data to test whether these trends persist.\n- Add purchase recency and inactivity rules before attempting a true churn analysis.\n\n**Limitation:** the guide's sample dataset supports sales trends and customer-spend concentration, not churn prediction. It contains no churn label or customer inactivity history. Correlation and descriptive patterns do not prove cause and effect.\n'''
    (OUT/'business_brief.md').write_text(brief, encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description='Analyse e-commerce sales trends and top customers.')
    parser.add_argument('--input', help='Optional CSV with order_date, customer_id, category, amount columns.')
    parser.add_argument('--regenerate', action='store_true', help='Regenerate the bundled synthetic dataset.')
    args = parser.parse_args()
    df = prepare_data(load_data(args.input, args.regenerate))
    print('DATA QUALITY')
    print(f'Rows after cleaning: {len(df):,}')
    print(f'Missing values: {int(df.isna().sum().sum())}; duplicate rows: {int(df.duplicated().sum())}')
    monthly, category, pivot, spend, metrics = analyse(df)
    make_charts(monthly, category, pivot, spend)
    write_outputs(monthly, category, pivot, spend, metrics)
    print('\nKEY FINDINGS')
    print(f"Total revenue: {metrics['total_revenue']:,.2f}")
    print(f"Best month: {metrics['best_month']}; top category: {metrics['best_category']}")
    print(f"Top 10% customer revenue share: {metrics['top10_customer_revenue_share_pct']:.1f}%")
    print(f'\nComplete. See: {OUT}')

if __name__ == '__main__':
    main()
