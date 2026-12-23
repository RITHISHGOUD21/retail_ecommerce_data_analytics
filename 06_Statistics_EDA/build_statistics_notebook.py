"""
Module 7: Builds 06_Statistics_EDA/01_Statistics_and_Exploratory_Data_Analysis.ipynb
Covers Mean, Median, Mode, Min/Max, Range, Variance, Std Dev, Percentiles, Quartiles,
Distribution & Skewness, Correlation & Covariance, Univariate/Bivariate/Multivariate/Trend analysis.
"""
from pathlib import Path
import nbformat as nbf

BASE_DIR = Path(__file__).resolve().parent.parent
NB_PATH = BASE_DIR / "06_Statistics_EDA" / "01_Statistics_and_Exploratory_Data_Analysis.ipynb"

nb = nbf.v4.new_notebook()
cells = []

def md(text):
    cells.append(nbf.v4.new_markdown_cell(text.strip()))

def code(src):
    cells.append(nbf.v4.new_code_cell(src.strip()))

md("""
# Module 7: Statistics & Exploratory Data Analysis (EDA)

**Project:** Retail & E-Commerce Business Intelligence and Sales Analytics  
**Dataset:** `01_Dataset/processed/online_retail_cleaned.csv` (`522,568` line items | `19,773` orders)

---

### Teaching Guide (English & Telugu / తెలుగులో)
* **English:** Statistics turns raw business metrics into disciplined evidence. Instead of relying only on averages (which get distorted by large wholesale orders), we measure spread, quartiles, skewness, correlation, covariance, and multi-variable patterns.
* **Telugu (తెలుగులో):** కేవలం సగటు (Mean) మాత్రమే చూస్తే పెద్ద హోల్‌సేల్ ఆర్డర్ల వల్ల తప్పు అంచనా రావచ్చు. అందుకే మనం Median, Mode, Variance, Standard Deviation, Quartiles, Correlation మరియు Covariance ఉపయోగించి డేటా స్వభావాన్ని ఖచ్చితంగా అర్థం చేసుకుంటాము.
""")

code("""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import seaborn as sns
from scipy import stats

sns.set_theme(style="whitegrid", context="notebook")
plt.rcParams["figure.dpi"] = 120

BASE_DIR = Path.cwd().parent if Path.cwd().name == "06_Statistics_EDA" else Path.cwd()
PROC_DIR = BASE_DIR / "01_Dataset" / "processed"
CHART_DIR = BASE_DIR / "06_Statistics_EDA" / "charts"
CHART_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(
    PROC_DIR / "online_retail_cleaned.csv",
    dtype={"InvoiceNo": str, "StockCode": str, "CustomerID": str},
    parse_dates=["InvoiceDate"]
)

# Order-level aggregation
orders = (
    df.groupby("InvoiceNo", as_index=False)
    .agg(
        InvoiceDate=("InvoiceDate", "min"),
        YearMonth=("YearMonth", "first"),
        IsPartialMonth=("IsPartialMonth", "first"),
        CustomerID=("CustomerID", "first"),
        CustomerType=("CustomerType", "first"),
        Region=("Region", "first"),
        ItemLines=("StockCode", "count"),
        TotalUnits=("Quantity", "sum"),
        OrderRevenue=("TotalRevenue", "sum")
    )
)
orders["AvgItemPrice"] = (orders["OrderRevenue"] / orders["TotalUnits"]).round(2)
print(f"Loaded {len(df):,} line items -> {len(orders):,} orders.")
""")

md("""
## 1. Central Tendency, Dispersion, Percentiles & Quartiles (Univariate Analysis)

- **Mean vs Median:** When Mean >> Median, the distribution is **right-skewed** (a small number of huge wholesale orders pull the mean upward).
- **Variance & Standard Deviation:** Measure how widely order values fluctuate around the average.
- **IQR (Q3 - Q1):** Robust spread measure unaffected by extreme outliers.
""")

code("""
def full_stat_summary(series: pd.Series, name: str) -> dict:
    q1, q2, q3 = series.quantile([0.25, 0.50, 0.75])
    return {
        "Metric": name,
        "Count": int(series.count()),
        "Mean": round(float(series.mean()), 2),
        "Median": round(float(q2), 2),
        "Mode": round(float(series.mode().iloc[0]), 2),
        "Min": round(float(series.min()), 2),
        "Max": round(float(series.max()), 2),
        "Range": round(float(series.max() - series.min()), 2),
        "Variance": round(float(series.var(ddof=1)), 2),
        "StdDev": round(float(series.std(ddof=1)), 2),
        "Q1_25th": round(float(q1), 2),
        "Q3_75th": round(float(q3), 2),
        "IQR": round(float(q3 - q1), 2),
        "P90": round(float(series.quantile(0.90)), 2),
        "P95": round(float(series.quantile(0.95)), 2),
        "P99": round(float(series.quantile(0.99)), 2),
        "Skewness": round(float(series.skew()), 2),
        "Kurtosis": round(float(series.kurtosis()), 2),
    }

stats_table = pd.DataFrame([
    full_stat_summary(df["Quantity"], "LineItem_Quantity"),
    full_stat_summary(df["UnitPrice"], "LineItem_UnitPrice_GBP"),
    full_stat_summary(df["TotalRevenue"], "LineItem_Revenue_GBP"),
    full_stat_summary(orders["OrderRevenue"], "Order_Revenue_GBP"),
    full_stat_summary(orders["TotalUnits"], "Order_TotalUnits"),
    full_stat_summary(orders["ItemLines"], "Order_DistinctLineItems"),
])
stats_table.to_csv(BASE_DIR / "06_Statistics_EDA" / "descriptive_statistics_summary.csv", index=False)
stats_table
""")

md("""
## 2. Distribution Analysis (Raw vs Log-Transformed Order Revenue)
""")

code("""
fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))

# Left: Capped at 95th percentile so main retail bulk is visible
p95 = orders["OrderRevenue"].quantile(0.95)
sns.histplot(orders.loc[orders["OrderRevenue"] <= p95, "OrderRevenue"], bins=40, kde=True, color="#2B6CB0", ax=axes[0])
axes[0].axvline(orders["OrderRevenue"].mean(), color="#E53E3E", linestyle="--", linewidth=1.8, label=f"Mean: £{orders['OrderRevenue'].mean():,.2f}")
axes[0].axvline(orders["OrderRevenue"].median(), color="#2F855A", linestyle="-", linewidth=1.8, label=f"Median: £{orders['OrderRevenue'].median():,.2f}")
axes[0].set_title("Order Revenue Distribution (<= 95th Pct)", fontweight="bold")
axes[0].set_xlabel("Order Revenue (£)")
axes[0].legend()

# Right: Log10 transformation reveals underlying bell shape
log_rev = np.log10(orders["OrderRevenue"])
sns.histplot(log_rev, bins=40, kde=True, color="#4C51BF", ax=axes[1])
axes[1].set_title("Log10(Order Revenue) Distribution (Skewness Check)", fontweight="bold")
axes[1].set_xlabel("Log10(Order Revenue in £)")

plt.suptitle("Univariate Distribution Analysis: Strong Right Skew Driven by Wholesale Orders", fontsize=13, fontweight="bold")
plt.tight_layout()
plt.savefig(CHART_DIR / "01_distribution_order_revenue_and_log.png", dpi=150)
plt.show()
""")

md("""
## 3. Correlation & Covariance Analysis (Bivariate Relationships)

* **Covariance** shows the direction of joint movement (+ or -), in original squared/mixed units.
* **Correlation ($r \\in [-1, +1]$)** normalizes covariance so we can compare relationship strength across different scales.
""")

code("""
num_cols = ["OrderRevenue", "TotalUnits", "ItemLines", "AvgItemPrice"]
corr_pearson = orders[num_cols].corr(method="pearson").round(4)
corr_spearman = orders[num_cols].corr(method="spearman").round(4)
cov_matrix = orders[num_cols].cov().round(2)

print("Pearson Correlation Matrix:\\n", corr_pearson)
print("\\nSpearman Rank Correlation Matrix:\\n", corr_spearman)
print("\\nCovariance Matrix:\\n", cov_matrix)

corr_pearson.to_csv(BASE_DIR / "06_Statistics_EDA" / "correlation_matrix_orders.csv")
cov_matrix.to_csv(BASE_DIR / "06_Statistics_EDA" / "covariance_matrix_orders.csv")

fig, axes = plt.subplots(1, 2, figsize=(12, 4.6))
sns.heatmap(corr_pearson, annot=True, fmt=".2f", cmap="RdBu_r", center=0, vmin=-1, vmax=1, ax=axes[0])
axes[0].set_title("Pearson Correlation (Linear)", fontweight="bold")
sns.heatmap(corr_spearman, annot=True, fmt=".2f", cmap="RdBu_r", center=0, vmin=-1, vmax=1, ax=axes[1])
axes[1].set_title("Spearman Correlation (Monotonic/Outlier-Robust)", fontweight="bold")
plt.suptitle("Order-Level Feature Correlation Analysis", fontsize=13, fontweight="bold")
plt.tight_layout()
plt.savefig(CHART_DIR / "02_correlation_heatmaps.png", dpi=150)
plt.show()
""")

md("""
## 4. Bivariate & Multivariate Analysis (Units vs Revenue, Region × CustomerType)
""")

code("""
# Customer-level bivariate analysis (Frequency vs Monetary, Recency vs Monetary)
df_reg = df[df["IsRegisteredCustomer"] == 1].copy()
snap_date = df_reg["InvoiceDate"].max() + pd.Timedelta(days=1)
cust = (
    df_reg.groupby("CustomerID", as_index=False)
    .agg(
        Region=("Region", "first"),
        RecencyDays=("InvoiceDate", lambda s: (snap_date - s.max()).days),
        Frequency=("InvoiceNo", "nunique"),
        Monetary=("TotalRevenue", "sum")
    )
)
r_freq_mon, p_freq_mon = stats.pearsonr(cust["Frequency"], cust["Monetary"])
r_rec_mon, p_rec_mon = stats.pearsonr(cust["RecencyDays"], cust["Monetary"])
print(f"Customer Frequency vs Monetary: Pearson r = {r_freq_mon:.4f} (p = {p_freq_mon:.2e})")
print(f"Customer Recency vs Monetary:   Pearson r = {r_rec_mon:.4f} (p = {p_rec_mon:.2e})")

fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
# Plot 1: Order Units vs Order Revenue (log-log scale to show all orders clearly)
sns.scatterplot(data=orders, x="TotalUnits", y="OrderRevenue", hue="Region", alpha=0.5, s=25, ax=axes[0])
axes[0].set_xscale("log")
axes[0].set_yscale("log")
axes[0].set_title("Bivariate: Order Units vs. Order Revenue (Log-Log)", fontweight="bold")
axes[0].set_xlabel("Total Units in Order (log)")
axes[0].set_ylabel("Order Revenue £ (log)")

# Plot 2: Customer Frequency vs Monetary
sns.scatterplot(data=cust, x="Frequency", y="Monetary", hue="Region", alpha=0.6, s=30, ax=axes[1])
axes[1].set_yscale("log")
axes[1].set_title(f"Customer Frequency vs. Total Spend (r = {r_freq_mon:.2f})", fontweight="bold")
axes[1].set_xlabel("Purchase Frequency (Orders)")
axes[1].set_ylabel("Total Spend £ (log)")

plt.tight_layout()
plt.savefig(CHART_DIR / "03_bivariate_scatter_analysis.png", dpi=150)
plt.show()
""")

code("""
# Multivariate: Region x CustomerType Summary & Boxplot (log scale)
multi_summary = (
    orders.groupby(["Region", "CustomerType"], as_index=False)
    .agg(
        Orders=("InvoiceNo", "count"),
        MeanOrderValue=("OrderRevenue", "mean"),
        MedianOrderValue=("OrderRevenue", "median"),
        MeanUnits=("TotalUnits", "mean"),
        TotalRevenue=("OrderRevenue", "sum")
    )
)
print(multi_summary.to_string(index=False))

fig, ax = plt.subplots(figsize=(10, 5))
sns.boxplot(data=orders, x="Region", y="OrderRevenue", hue="CustomerType", showfliers=False, palette="Set2", ax=ax)
ax.set_title("Multivariate Order Value Comparison: Region x Customer Type (Excl. Extreme Fliers)", fontsize=12.5, fontweight="bold")
ax.set_ylabel("Order Revenue (£)")
ax.yaxis.set_major_formatter(mtick.StrMethodFormatter("£{x:,.0f}"))
plt.tight_layout()
plt.savefig(CHART_DIR / "04_multivariate_region_customertype_boxplot.png", dpi=150)
plt.show()
""")

md("""
## 5. Trend Analysis (Full Months + 3-Month Rolling Average)
""")

code("""
monthly_full = (
    orders[orders["IsPartialMonth"] == 0]
    .groupby("YearMonth", as_index=False)
    .agg(Orders=("InvoiceNo", "count"), Revenue=("OrderRevenue", "sum"))
    .sort_values("YearMonth")
)
monthly_full["Rolling_3M_Rev"] = monthly_full["Revenue"].rolling(3).mean().round(2)
print(monthly_full.to_string(index=False))

fig, ax = plt.subplots(figsize=(10.5, 4.8))
ax.plot(monthly_full["YearMonth"], monthly_full["Revenue"] / 1e3, marker="o", linewidth=2.2, label="Actual Monthly Revenue", color="#1B365D")
ax.plot(monthly_full["YearMonth"], monthly_full["Rolling_3M_Rev"] / 1e3, linestyle="--", marker="s", linewidth=2.0, label="3-Month Moving Average", color="#DD6B20")
ax.set_title("Monthly Revenue Trend vs. 3-Month Moving Average (Full Months Only)", fontsize=12.5, fontweight="bold")
ax.set_xlabel("Year-Month")
ax.set_ylabel("Revenue (£ Thousands)")
ax.yaxis.set_major_formatter(mtick.StrMethodFormatter("£{x:,.0f}k"))
plt.xticks(rotation=45)
ax.legend()
plt.tight_layout()
plt.savefig(CHART_DIR / "05_trend_and_moving_average.png", dpi=150)
plt.show()
print("Statistics & EDA notebook completed successfully.")
""")

nb["cells"] = cells
NB_PATH.parent.mkdir(parents=True, exist_ok=True)
with open(NB_PATH, "w", encoding="utf-8") as f:
    nbf.write(nb, f)
print(f"Created notebook: {NB_PATH}")
