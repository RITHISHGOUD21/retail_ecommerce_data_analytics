"""
Module 6 & 10: Builds and structures 04_Python_Analysis/01_Python_Data_Analysis_and_Visualization.ipynb
Includes Python fundamentals, Pandas EDA, English & Telugu explanations, and high-res Matplotlib/Seaborn charts.
"""
from pathlib import Path
import nbformat as nbf

BASE_DIR = Path(__file__).resolve().parent.parent
NB_PATH = BASE_DIR / "04_Python_Analysis" / "01_Python_Data_Analysis_and_Visualization.ipynb"

nb = nbf.v4.new_notebook()
cells = []

def md(text):
    cells.append(nbf.v4.new_markdown_cell(text.strip()))

def code(src):
    cells.append(nbf.v4.new_code_cell(src.strip()))

md("""
# Module 6 & 10: Python Data Analysis, Manipulation & Data Visualization

**Project:** Retail & E-Commerce Business Intelligence and Sales Analytics  
**Dataset:** `01_Dataset/processed/online_retail_cleaned.csv` (`522,568` cleaned merchandise rows)

---

### Teaching Note (English & Telugu / తెలుగులో)
* **English:** In this notebook, we bridge Python programming fundamentals (variables, data types, lists, dictionaries, functions) directly to real-world **Pandas DataFrame** analysis and **Matplotlib/Seaborn** visualizations on our cleaned dataset.
* **Telugu (తెలుగులో):** ఈ నోట్‌బుక్‌లో మనం Python బేసిక్స్ (Variables, Lists, Dictionaries, Functions) నుండి మొదలుపెట్టి, Pandas DataFrames ద్వారా డేటాను ఎలా గ్రూప్ చేయాలి, ఎలా ఫిల్టర్ చేయాలి, మరియు Matplotlib/Seaborn ద్వారా ప్రొఫెషనల్ చార్ట్‌లు ఎలా తయారు చేయాలో నేర్చుకుంటాము.
""")

md("""
## 1. Python Fundamentals Required for This Project

Before working with 522k rows in Pandas, let's understand the core building blocks:
- **Variables & Data Types (`str`, `int`, `float`, `bool`):** Store single values (e.g., currency, threshold, project title).
- **Lists (`list`):** Ordered collections (e.g., top target countries or column names).
- **Dictionaries (`dict`):** Key-value pairs (e.g., mapping country codes or summarizing KPIs).
- **Functions (`def`):** Reusable blocks of logic (e.g., computing Average Order Value safely).
""")

code("""
# 1. Variables & Data Types
project_title = "Retail & E-Commerce Sales Analytics"  # str
currency = "GBP"                                     # str
raw_row_count = 541909                               # int
iqr_upper_fence = 38.40                              # float
include_partial_dec2011_in_forecast = False          # bool

print(f"Project: {project_title} | Currency: {currency} | Raw Rows: {raw_row_count:,}")

# 2. Lists & Dictionaries
key_markets = ["United Kingdom", "Netherlands", "EIRE", "Germany", "France"]
dataset_meta = {
    "source": "UCI Machine Learning Repository (ID 352)",
    "license": "CC BY 4.0",
    "top_markets": key_markets,
}
print("Top 3 Markets:", dataset_meta["top_markets"][:3])

# 3. Reusable Custom Function
def calculate_aov(total_revenue: float, total_orders: int) -> float:
    \"\"\"Calculate Average Order Value safely (handles zero-order edge case).\"\"\"
    if total_orders == 0:
        return 0.0
    return round(total_revenue / total_orders, 2)

print("Example AOV (£10,000 / 20 orders):", calculate_aov(10000.0, 20))
""")

md("""
## 2. Loading Cleaned CSV & Inspecting Raw Excel Reference

* **Why Pandas?** Excel slows down with 500k+ line items; Pandas handles half a million rows in under 2 seconds.
* **Telugu:** లక్షలాది వరుసలను (522,568 rows) వేగంగా ప్రాసెస్ చేయడానికి కంపెనీలు Pandas ఉపయోగిస్తాయి.
""")

code("""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import seaborn as sns

sns.set_theme(style="whitegrid", context="notebook")
plt.rcParams["figure.dpi"] = 120

BASE_DIR = Path.cwd().parent if Path.cwd().name == "04_Python_Analysis" else Path.cwd()
PROC_DIR = BASE_DIR / "01_Dataset" / "processed"
RAW_XLSX = BASE_DIR / "01_Dataset" / "raw" / "Online Retail.xlsx"
CHART_DIR = BASE_DIR / "04_Python_Analysis" / "charts"
CHART_DIR.mkdir(parents=True, exist_ok=True)

# Verify Excel sheet metadata without altering raw file
xl_ref = pd.ExcelFile(RAW_XLSX)
print("Raw Excel Sheets:", xl_ref.sheet_names)

# Load cleaned master dataset (CSV)
df = pd.read_csv(
    PROC_DIR / "online_retail_cleaned.csv",
    dtype={"InvoiceNo": str, "StockCode": str, "CustomerID": str},
    parse_dates=["InvoiceDate"]
)
print(f"Cleaned DataFrame Shape: {df.shape[0]:,} rows x {df.shape[1]} columns")
df.head(5)
""")

md("""
## 3. Data Integrity, Missing Values, Duplicates & Outlier Checks

Even after cleaning in Module 4, a disciplined analyst **validates** the processed dataset before running business aggregations:
- Confirm `0` missing values across critical columns.
- Confirm `0` exact duplicates and `0` negative/zero `Quantity` or `UnitPrice`.
- Check outlier proportions (`IsRevenueOutlier_IQR`).
""")

code("""
print("Null Counts:\\n", df.isna().sum())
print("\\nExact Duplicate Rows:", df.duplicated().sum())
print("Min Quantity:", df["Quantity"].min(), "| Min UnitPrice:", df["UnitPrice"].min())
print("Outlier Rows (TotalRevenue > £38.40):", int(df["IsRevenueOutlier_IQR"].sum()),
      f"({df['IsRevenueOutlier_IQR'].mean()*100:.2f}%)")
""")

md("""
## 4. Core Business KPIs & Manipulation (Filtering, Grouping, Aggregation)

Let's compute the exact overall KPIs and compare **All Valid Sales** vs **Registered Customers Only** vs **Guest Checkouts**.
""")

code("""
total_revenue = df["TotalRevenue"].sum()
total_orders = df["InvoiceNo"].nunique()
total_units = df["Quantity"].sum()
unique_skus = df["StockCode"].nunique()
unique_countries = df["Country"].nunique()
overall_aov = calculate_aov(total_revenue, total_orders)

df_reg = df[df["IsRegisteredCustomer"] == 1]
reg_revenue = df_reg["TotalRevenue"].sum()
reg_orders = df_reg["InvoiceNo"].nunique()
reg_customers = df_reg["CustomerID"].nunique()
reg_aov = calculate_aov(reg_revenue, reg_orders)

kpi_summary = pd.DataFrame({
    "Segment": ["All Valid Merchandise Sales", "Registered Customers Only", "Guest / Unidentified Checkouts"],
    "LineItems": [len(df), len(df_reg), len(df) - len(df_reg)],
    "Orders": [total_orders, reg_orders, df[df["IsRegisteredCustomer"]==0]["InvoiceNo"].nunique()],
    "TotalRevenue_GBP": [round(total_revenue, 2), round(reg_revenue, 2), round(total_revenue - reg_revenue, 2)],
    "AOV_GBP": [
        overall_aov,
        reg_aov,
        calculate_aov(total_revenue - reg_revenue, df[df["IsRegisteredCustomer"]==0]["InvoiceNo"].nunique())
    ]
})
kpi_summary
""")

md("""
## 5. Monthly Sales Trend & Partial-Month Handling

* **Important:** Notice `2011-12` ends on `2011-12-09` (`IsPartialMonth == 1`). We keep it visible with a clear annotation so nobody misinterprets the 9-day December figure as a collapse in demand.
""")

code("""
monthly = (
    df.groupby(["YearMonth", "IsPartialMonth"], as_index=False)
    .agg(
        Orders=("InvoiceNo", "nunique"),
        UnitsSold=("Quantity", "sum"),
        TotalRevenue=("TotalRevenue", "sum"),
        ActiveCustomers=("CustomerID", lambda s: s[s != "GUEST"].nunique())
    )
    .sort_values("YearMonth")
)
monthly["AOV"] = (monthly["TotalRevenue"] / monthly["Orders"]).round(2)
monthly["MoM_Growth_Pct"] = (monthly["TotalRevenue"].pct_change() * 100).round(2)
monthly.loc[monthly["IsPartialMonth"] == 1, "MoM_Growth_Pct"] = np.nan
monthly
""")

code("""
# Chart 1: Monthly Revenue Trend
fig, ax = plt.subplots(figsize=(11, 5))
full_m = monthly[monthly["IsPartialMonth"] == 0]
part_m = monthly[monthly["IsPartialMonth"] == 1]

ax.plot(monthly["YearMonth"], monthly["TotalRevenue"] / 1e6, marker="o", linewidth=2.5, color="#1B365D", label="Monthly Revenue")
ax.scatter(part_m["YearMonth"], part_m["TotalRevenue"] / 1e6, color="#E53E3E", s=110, zorder=5, label="Partial Month (Dec 1-9 only)")

for _, row in monthly.iterrows():
    ax.annotate(f"£{row['TotalRevenue']/1e3:,.0f}k",
                (row["YearMonth"], row["TotalRevenue"] / 1e6),
                textcoords="offset points", xytext=(0, 8), ha="center", fontsize=8.5)

ax.set_title("Monthly Merchandise Revenue Trend (Dec 2010 – Dec 2011)", fontsize=13, fontweight="bold", pad=12)
ax.set_xlabel("Year-Month")
ax.set_ylabel("Revenue (£ Millions)")
ax.yaxis.set_major_formatter(mtick.FormatStrFormatter("£%.2fM"))
plt.xticks(rotation=45)
ax.legend()
plt.tight_layout()
plt.savefig(CHART_DIR / "01_monthly_revenue_trend.png", dpi=150)
plt.show()
""")

md("""
## 6. Derived Product Category & Top Product Performance (Pareto Check)
""")

code("""
cat_df = (
    df.groupby("ProductCategory", as_index=False)
    .agg(
        SKUs=("StockCode", "nunique"),
        LineItems=("InvoiceNo", "count"),
        UnitsSold=("Quantity", "sum"),
        TotalRevenue=("TotalRevenue", "sum")
    )
    .sort_values("TotalRevenue", ascending=False)
)
cat_df["RevenueShare_Pct"] = (cat_df["TotalRevenue"] / cat_df["TotalRevenue"].sum() * 100).round(2)
print(cat_df.to_string(index=False))

# Chart 2: Category Comparison
fig, ax = plt.subplots(figsize=(10, 5.2))
sns.barplot(data=cat_df, y="ProductCategory", x="TotalRevenue", hue="ProductCategory", palette="Blues_r", legend=False, ax=ax)
for i, row in enumerate(cat_df.itertuples()):
    ax.text(row.TotalRevenue + 25000, i, f"£{row.TotalRevenue:,.0f} ({row.RevenueShare_Pct:.1f}%)", va="center", fontsize=9)
ax.set_title("Total Revenue by Derived Product Category", fontsize=13, fontweight="bold")
ax.set_xlabel("Total Revenue (£)")
ax.set_ylabel("Derived Product Category")
ax.xaxis.set_major_formatter(mtick.StrMethodFormatter("£{x:,.0f}"))
ax.set_xlim(0, cat_df["TotalRevenue"].max() * 1.25)
plt.tight_layout()
plt.savefig(CHART_DIR / "02_category_revenue_comparison.png", dpi=150)
plt.show()
""")

code("""
# Top 15 Products & Pareto 80/20 Calculation
prod_df = (
    df.groupby(["StockCode", "Description", "ProductCategory"], as_index=False)
    .agg(UnitsSold=("Quantity", "sum"), Orders=("InvoiceNo", "nunique"), TotalRevenue=("TotalRevenue", "sum"))
    .sort_values("TotalRevenue", ascending=False)
    .reset_index(drop=True)
)
prod_df["CumRevPct"] = prod_df["TotalRevenue"].cumsum() / prod_df["TotalRevenue"].sum() * 100
skus_for_80pct = int((prod_df["CumRevPct"] <= 80.0).sum()) + 1
print(f"Pareto Insight: {skus_for_80pct} out of {len(prod_df)} SKUs ({skus_for_80pct/len(prod_df)*100:.1f}%) generate 80% of total revenue.")

top15 = prod_df.head(15).copy()
top15["Label"] = top15["StockCode"] + " | " + top15["Description"].str.slice(0, 28)

fig, ax = plt.subplots(figsize=(11, 6))
sns.barplot(data=top15, y="Label", x="TotalRevenue", hue="Label", palette="viridis", legend=False, ax=ax)
for i, row in enumerate(top15.itertuples()):
    ax.text(row.TotalRevenue + 1500, i, f"£{row.TotalRevenue:,.0f}", va="center", fontsize=8.5)
ax.set_title("Top 15 Products (SKUs) by Total Revenue (£)", fontsize=13, fontweight="bold")
ax.set_xlabel("Total Revenue (£)")
ax.set_ylabel("StockCode | Product")
ax.xaxis.set_major_formatter(mtick.StrMethodFormatter("£{x:,.0f}"))
ax.set_xlim(0, top15["TotalRevenue"].max() * 1.18)
plt.tight_layout()
plt.savefig(CHART_DIR / "03_top15_products_revenue.png", dpi=150)
plt.show()
""")

md("""
## 7. Geographical Performance & Customer Repeat Behavior
""")

code("""
country_df = (
    df.groupby("Country", as_index=False)
    .agg(Orders=("InvoiceNo", "nunique"), Customers=("CustomerID", lambda s: s[s != "GUEST"].nunique()),
         UnitsSold=("Quantity", "sum"), TotalRevenue=("TotalRevenue", "sum"))
    .sort_values("TotalRevenue", ascending=False)
)
country_df["RevShare_Pct"] = (country_df["TotalRevenue"] / country_df["TotalRevenue"].sum() * 100).round(2)
country_df["AOV"] = (country_df["TotalRevenue"] / country_df["Orders"]).round(2)
print("Top 10 Countries:\\n", country_df.head(10).to_string(index=False))

# Chart 4: Top 10 International Markets (Excluding UK so differences are clearly visible)
intl_top10 = country_df[country_df["Country"] != "United Kingdom"].head(10)
fig, ax = plt.subplots(figsize=(10, 5))
sns.barplot(data=intl_top10, y="Country", x="TotalRevenue", hue="Country", palette="mako", legend=False, ax=ax)
for i, row in enumerate(intl_top10.itertuples()):
    ax.text(row.TotalRevenue + 3000, i, f"£{row.TotalRevenue:,.0f} (AOV: £{row.AOV:,.0f})", va="center", fontsize=8.5)
ax.set_title("Top 10 International Markets by Revenue (Excluding UK = 84.3% Share)", fontsize=12.5, fontweight="bold")
ax.set_xlabel("Total Revenue (£)")
ax.set_ylabel("Country")
ax.xaxis.set_major_formatter(mtick.StrMethodFormatter("£{x:,.0f}"))
ax.set_xlim(0, intl_top10["TotalRevenue"].max() * 1.32)
plt.tight_layout()
plt.savefig(CHART_DIR / "04_top10_international_countries.png", dpi=150)
plt.show()
""")

code("""
# Repeat vs One-Time Buyers (Registered Customers)
cust_orders = (
    df_reg.groupby("CustomerID", as_index=False)
    .agg(Orders=("InvoiceNo", "nunique"), Revenue=("TotalRevenue", "sum"))
)
cust_orders["BuyerType"] = np.where(cust_orders["Orders"] > 1, "Repeat Buyer (2+ Orders)", "One-Time Buyer (1 Order)")
repeat_summary = (
    cust_orders.groupby("BuyerType", as_index=False)
    .agg(Customers=("CustomerID", "count"), TotalRevenue=("Revenue", "sum"), AvgRevenue=("Revenue", "mean"))
)
repeat_summary["CustomerPct"] = (repeat_summary["Customers"] / repeat_summary["Customers"].sum() * 100).round(2)
repeat_summary["RevenuePct"] = (repeat_summary["TotalRevenue"] / repeat_summary["TotalRevenue"].sum() * 100).round(2)
print(repeat_summary.to_string(index=False))

fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
sns.barplot(data=repeat_summary, x="BuyerType", y="CustomerPct", hue="BuyerType", palette=["#CBD5E0", "#2B6CB0"], legend=False, ax=axes[0])
axes[0].set_title("Share of Registered Customers (%)")
axes[0].set_ylabel("Percentage of Customers (%)")
for i, v in enumerate(repeat_summary["CustomerPct"]):
    axes[0].text(i, v + 1.5, f"{v:.1f}%", ha="center", fontweight="bold")
axes[0].set_ylim(0, 100)

sns.barplot(data=repeat_summary, x="BuyerType", y="RevenuePct", hue="BuyerType", palette=["#CBD5E0", "#2F855A"], legend=False, ax=axes[1])
axes[1].set_title("Share of Registered Customer Revenue (%)")
axes[1].set_ylabel("Percentage of Revenue (%)")
for i, v in enumerate(repeat_summary["RevenuePct"]):
    axes[1].text(i, v + 1.5, f"{v:.1f}%", ha="center", fontweight="bold")
axes[1].set_ylim(0, 105)

plt.suptitle("One-Time vs. Repeat Customer Value Contribution", fontsize=13, fontweight="bold")
plt.tight_layout()
plt.savefig(CHART_DIR / "05_customer_repeat_vs_onetime.png", dpi=150)
plt.show()
""")

md("""
## 8. Operational Demand Pattern: Day-of-Week & Hour-of-Day Heatmap
""")

code("""
day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
heat_df = (
    df.groupby(["DayName", "HourOfDay"])["InvoiceNo"]
    .nunique()
    .unstack(fill_value=0)
    .reindex(day_order)
    .dropna(how="all")
    .astype(int)
)

fig, ax = plt.subplots(figsize=(12, 4.8))
sns.heatmap(heat_df, cmap="YlGnBu", annot=True, fmt="d", linewidths=0.4, ax=ax)
ax.set_title("Order Volume Heatmap by Day of Week & Hour of Day", fontsize=13, fontweight="bold")
ax.set_xlabel("Hour of Day (24h)")
ax.set_ylabel("Day of Week")
plt.tight_layout()
plt.savefig(CHART_DIR / "06_orders_day_hour_heatmap.png", dpi=150)
plt.show()

# Save key tables as CSV summary artifacts for downstream verification
monthly.to_csv(BASE_DIR / "04_Python_Analysis" / "summary_monthly_sales.csv", index=False)
cat_df.to_csv(BASE_DIR / "04_Python_Analysis" / "summary_category_sales.csv", index=False)
country_df.to_csv(BASE_DIR / "04_Python_Analysis" / "summary_country_sales.csv", index=False)
print("Python EDA & Visualization completed successfully.")
""")

nb["cells"] = cells
NB_PATH.parent.mkdir(parents=True, exist_ok=True)
with open(NB_PATH, "w", encoding="utf-8") as f:
    nbf.write(nb, f)
print(f"Created notebook: {NB_PATH}")
