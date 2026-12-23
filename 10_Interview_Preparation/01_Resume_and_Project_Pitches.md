# Resume-Ready Project Description & Interview Pitches (Module 14)

---

## 1. ATS-Friendly Resume Project Title & Description

**Project Title:** Retail & E-Commerce Business Intelligence and Sales Analytics *(Excel, Python, SQL, Power BI)*

**Concise Project Description:**  
Designed and executed an end-to-end Business Intelligence and Sales Analytics pipeline on 541,909 real transaction records from the UCI Online Retail dataset (CC BY 4.0). Built reproducible data cleaning workflows, a formula-driven Microsoft Excel KPI workbook, Python EDA and statistical analyses, a 4-table relational SQLite schema with 32 validated analytical queries, RFM customer segmentation across 4,334 customers, a Power BI Star Schema data model with DAX measures, and weekly baseline forecasting—reconciling £10.25M in valid merchandise revenue across all tools.

---

## 2. Truthful Resume Bullet Points (Choose 3–5)

- **Audited and cleaned 541,909 raw e-commerce transactions** using Python (Pandas/NumPy), isolating 5,268 exact duplicates, 9,251 cancelled orders (-£893,979.73), invalid prices/quantities, and non-product fee codes into a validated 522,568-row master dataset (`£10,247,905.13` revenue across `19,773` orders).
- **Built a multi-sheet Microsoft Excel analysis workbook** featuring `SUMIFS`, `COUNTIFS`, `AVERAGEIF`, `XLOOKUP`, `INDEX/MATCH`, conditional formatting, native PivotTables/PivotCharts, and dynamic KPI cards verified with **0 formula errors**.
- **Designed a 4-table normalized SQL database (`dim_customers`, `dim_products`, `fact_orders`, `fact_order_items`)** and executed **32 business queries** (JOINs, CTEs, Window Functions: `RANK`, `DENSE_RANK`, `LAG`, `NTILE`, Running Totals), uncovering that 21.1% of SKUs generate 80% of revenue and Repeat Buyers drive 92.8% of registered revenue.
- **Performed RFM customer segmentation and statistical EDA** across 4,334 registered accounts, identifying 774 Champions (`17.9%` of customers driving `54.6%` of revenue) and 197 At-Risk accounts (`£81.2k` historical spend), and evaluated a weekly Holt Linear Trend baseline forecast (`11.79%` holdout MAPE).
- **Architected a Power BI Star Schema model** with Power Query (M) scripts, 19+ DAX measures (`DIVIDE`, `CALCULATE`, `PREVIOUSMONTH`), and a 5-page executive dashboard specification reconciling 100% with Python and SQL KPIs.

---

## 3. Technical Skills Demonstrated
- **Data Cleaning & Engineering:** Data quality waterfall auditing, duplicate/outlier handling (IQR), missing-value strategy, feature engineering (`YearMonth`, `ProductCategory`, `IsPartialMonth`).
- **Microsoft Excel:** `SUMIFS`, `COUNTIFS`, `AVERAGEIF`, `IF`/`IFS`, `XLOOKUP`, `INDEX/MATCH`, Text/Date functions, Conditional Formatting, Native PivotTables & PivotCharts.
- **Python & Visualization:** Pandas, NumPy, Matplotlib, Seaborn, SciPy, Statsmodels, Jupyter Notebooks.
- **SQL:** DDL (`CREATE TABLE`, `INDEX`), `JOIN`s, `GROUP BY`/`HAVING`, Subqueries, `CASE WHEN`, CTEs, Window Functions (`RANK`, `DENSE_RANK`, `ROW_NUMBER`, `LAG`, `NTILE`, Rolling Averages, Running Totals).
- **Statistics & BI:** Descriptive Statistics, Skewness/Kurtosis, Pearson & Spearman Correlation, Covariance, RFM Segmentation, Holt Exponential Smoothing (MAE/RMSE/MAPE), Power BI Star Schema & DAX.

---

## 4. Two-Minute Interview Explanation (Elevator Pitch)

> *"For my end-to-end Data Analytics portfolio project, I analyzed the public UCI Online Retail dataset containing 541,909 transaction line items from a UK-based online gift retailer.*
>
> *I started with a strict data quality audit rather than jumping into charts. I found 5,268 exact duplicates, 9,251 cancelled invoices worth nearly £894k, negative inventory write-offs, zero-priced items, administrative codes like postage, and 135k missing Customer IDs. Instead of blindly deleting guest orders—which represent £1.51M or 14.7% of real merchandise revenue—I tagged them as `'Guest'` in the master cleaned dataset (`522,568` rows, `£10.25M` revenue, `19,773` orders) and created a dedicated registered-customer subset (`4,334` customers) for RFM segmentation.*
>
> *I analyzed this single source of truth across four tools: an error-free Microsoft Excel workbook with `SUMIFS`, `XLOOKUP`, and native PivotTables; Python Jupyter Notebooks for statistical EDA, correlation, and Seaborn visualizations; a 4-table relational SQL database where I executed 32 queries using CTEs and Window Functions; and a Power BI Star Schema model with DAX measures.*
>
> *Key findings showed that 21.1% of SKUs generate 80% of revenue, repeat buyers drive 92.8% of registered revenue with a 45.9-day average reorder gap, and RFM Champions (17.9% of customers) contribute 54.6% of registered spend. I also documented 12 actionable recommendations—such as ABC inventory buffers, a 30–40 day reorder nudge, and At-Risk win-back campaigns—and honestly evaluated a weekly Holt Linear Trend baseline forecast achieving 11.79% holdout MAPE while disclosing single-year data limitations."*

---

## 5. Five-Minute Detailed Interview Walkthrough (Structured Talking Points)

1. **Business Context & Scope (45 sec):** Explain stakeholders (CEO, Category Managers, CRM/Marketing, Operations, Finance), core KPIs (Revenue, Orders, Customers, AOV), and why you refused to invent profit margins when cost data was missing.
2. **Data Cleaning & Governance (60 sec):** Walk through the cleaning waterfall (`541,909` -> `522,568`), why you preserved `Guest` orders (`£1.51M`), flagged `IsPartialMonth` for Dec 2011 (9 days only), and flagged IQR outliers (`>£38.40`) instead of deleting wholesale orders (`50.5%` of revenue!).
3. **Cross-Tool Execution & Reconciliation (90 sec):**
   - *Excel:* Order-level (`19,773` rows) + Product Master (`3,912` rows) + Customer RFM (`4,334` rows), verified in Excel COM with 0 errors.
   - *SQL:* Normalized schema (`fact_orders`, `fact_order_items`, `dim_products`, `dim_customers`), 32 queries progressing from `GROUP BY`/`HAVING` to `LAG`, `DENSE_RANK`, `NTILE` RFM, and Cohort retention.
   - *Python & Statistics:* Right-skewed distribution (Mean AOV `£518.28` vs Median `£302.20`), `TotalUnits` vs `OrderRevenue` Pearson `r = 0.8920`.
   - *Power BI:* Star Schema + Time Intelligence (`PREVIOUSMONTH`) + 5-page layout blueprint.
4. **Business Insights & Forecasting (60 sec):** Share 3 concrete findings with exact numbers (Pareto 825 SKUs = 80%; Champions = 54.6% revenue; Sep–Nov = 35% of sales; Cancellations = -£894k) and why you chose weekly Holt Linear Trend (`11.79%` MAPE) while refusing unreliable multi-year monthly predictions.
5. **Impact & Learnings (30 sec):** Highlight cross-tool reconciliation (`£10,247,905.13` everywhere) and stakeholder-focused recommendations.
