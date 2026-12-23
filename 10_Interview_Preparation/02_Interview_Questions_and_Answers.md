# Project-Specific Interview Questions & Answers (45 Q&A — Module 14)

All answers below reflect the **actual verified numbers, schema, formulas, and logic** implemented in this project.

---

## Section A: Business Understanding & Project Scope (Q1–Q7)

**Q1. Tell me about your Retail & E-Commerce Analytics project.**  
**A:** I analyzed 541,909 raw transactions from the UCI Online Retail dataset (Dec 2010–Dec 2011). After cleaning and validation, I reconciled £10,247,905.13 across 19,773 orders in Excel, Python, SQL, and a Power BI Star Schema, delivering RFM segmentation, statistical EDA, baseline weekly forecasting, and 12 business recommendations.

**Q2. Why did you not calculate Profit or Net Margin in your dashboard?**  
**A:** The raw dataset contains `UnitPrice` and `Quantity` but no Cost of Goods Sold (COGS) or shipping/marketing expense columns. Inventing a fictional margin percentage would violate analytical integrity, so I documented it explicitly under project limitations.

**Q3. Why is the granularity of a dataset the first thing you check?**  
**A:** In this dataset, one row represents one *product line item* inside an invoice, not one whole order. Counting rows (`522,568`) gives line items, whereas counting `DISTINCT InvoiceNo` (`19,773`) gives order volume—vital for calculating accurate AOV (`£518.28`).

**Q4. Why did you flag December 2011 as a partial month?**  
**A:** Raw timestamps end on `2011-12-09 12:50:00` (only 9 days). Comparing Nov 2011 (`£1.45M`) directly against Dec 2011 (`£614.5k`) would falsely look like a 58% revenue crash, so I added `IsPartialMonth = 1` to exclude `2011-12` from MoM growth and forecasting.

**Q5. Who are the primary stakeholders for this project and what KPIs matter to each?**  
**A:** CEO/Leadership (Total Revenue, Orders, AOV, Regional Share), Category Managers (Top SKUs, Pareto concentration, Category mix), Marketing/CRM (Repeat Rate, RFM Segments, At-Risk accounts), Operations (Peak days/hours, Basket size), and Finance (Cancellation leakage `-£894k`, deduplication).

**Q6. Why did you separate `01_Dataset/raw/` and `01_Dataset/processed/`?**  
**A:** To preserve an immutable audit trail. If cleaning rules change later, we re-run the Python script on the untouched raw Excel file rather than corrupting original records.

**Q7. How did you ensure consistency across Excel, Python, SQL, and Power BI?**  
**A:** By establishing a single cleaned source of truth (`online_retail_cleaned.csv`) and verifying that every tool reproduces the exact same totals: `522,568` line items, `19,773` orders, `£10,247,905.13` revenue, `4,334` registered customers, and `38` countries.

---

## Section B: Data Cleaning & Data Quality (Q8–Q15)

**Q8. Walk me through your data cleaning waterfall.**  
**A:** Starting from `541,909` raw rows, I removed `5,268` exact duplicates, separated `9,251` cancellation invoices (`C...`, worth `-£893,979.73`), removed `3` debt adjustment rows (`A...`), dropped `1,336` remaining `Quantity <= 0` write-offs, dropped `1,174` `UnitPrice <= 0` errors, and excluded `2,309` non-product administrative codes (`POST`, `DOT`, `M`, `BANK CHARGES`, etc.), leaving `522,568` valid merchandise rows.

**Q9. How did you handle the 135,080 missing `CustomerID` values?**  
**A:** Instead of deleting ~14.7% of genuine company revenue (`£1,510,677.49`), I labeled missing IDs as `'GUEST'` (`CustomerType = 'Guest'`) in the master cleaned dataset for Revenue/Product/Country reporting, and filtered `IsRegisteredCustomer = 1` (`391,150` rows, `4,334` customers) specifically for RFM & retention analysis.

**Q10. Why did you exclude `StockCode`s like `POST`, `DOT`, `M`, and `BANK CHARGES`?**  
**A:** They represent postage fees, manual accounting entries, discounts, and bank fees (`£383,143.61`), not physical retail merchandise. Excluding them ensures product rankings and unit counts reflect genuine SKU demand.

**Q11. How did you handle `650` `StockCode`s having multiple `Description`s?**  
**A:** For each `StockCode`, I identified the most frequent non-null cleaned description and mapped it canonically so the same SKU doesn't split across multiple rows in group-bys or Power BI visuals.

**Q12. Why did you flag IQR outliers (`TotalRevenue > £38.40`) instead of deleting them?**  
**A:** The `41,124` outlier line items (`7.87%` of rows) include legitimate B2B wholesale bulk orders (up to `80,995` units) that generate **`50.54%` (`£5.18M`)** of total revenue. Deleting them would erase half the business!

**Q13. What did you do with cancelled transactions (`InvoiceNo` starting with `'C'`)?**  
**A:** I removed them from completed sales revenue so they don't distort positive demand, and saved all `9,251` rows (`-£893,979.73`) separately into `cancelled_transactions.csv` for finance and return-rate auditing.

**Q14. There was no native `Category` column in UCI Online Retail. How did you handle that?**  
**A:** I transparently engineered a rule-based `ProductCategory` column (9 groups like `Kitchen & Dining`, `Home & Decor`, `Bags & Accessories`) using keyword matching on `Description` and clearly documented it as a derived attribute.

**Q15. Why were `CustomerID`s originally read as floats (e.g., `17850.0`)?**  
**A:** Because of `NaN`s in `CustomerID`, pandas upcasted integer IDs to `float64`. During cleaning, I converted valid IDs cleanly to integer strings (`'17850'`) and filled missing ones with `'GUEST'`.

---

## Section C: Microsoft Excel Analysis (Q16–Q22)

**Q16. How did you fit 522k line items cleanly into an Excel workbook without slowing it down?**  
**A:** I structured the workbook around complete **Order-level (`19,773` invoices)**, **Product Master (`3,912` SKUs)**, and **Customer RFM (`4,334` accounts)** tables—reconciling 100% to `£10,247,905.13` while keeping the workbook fast and responsive.

**Q17. Explain the difference between `SUMIF` and `SUMIFS` in your workbook.**  
**A:** `SUMIF(range, criteria, sum_range)` filters by a single condition (e.g., total revenue per Country), while `SUMIFS(sum_range, criteria_range1, criteria1, ...)` sums `sum_range` first and supports multiple conditions (such as `YearMonth` and `Region`).

**Q18. Why did you use both `XLOOKUP` and `INDEX/MATCH` in `Product_Lookup_Tool`?**  
**A:** `XLOOKUP` is modern, readable, and has built-in `if_not_found` handling (written as `_xlfn.XLOOKUP` in OOXML), while `INDEX/MATCH` works across all legacy Excel versions and handles left-lookups without column-order constraints.

**Q19. What bug did you catch when verifying Excel formulas via COM automation?**  
**A:** In `Executive_Dashboard`, cell `A5:B5` was merged, so referencing `$B$5` returned `0` and caused `#DIV/0!` errors on revenue share formulas. Running automated Excel COM checks caught it immediately; changing `$B$5` to `$A$5` brought formula errors down to `0`.

**Q20. How did you use `IF` and `IFS` in Excel?**  
**A:** I used `IF` to classify `Repeat Buyer` vs `One-Time Buyer` (`=IF(E2>1,"Repeat Buyer","One-Time Buyer")`) and avoid division-by-zero (`=IF(E2>0,G2/E2,0)`), and `IFS` to bucket orders and SKUs into tiered revenue segments (`Star SKU`, `Core SKU`, `Enterprise/Bulk`).

**Q21. Which Text and Date functions did you demonstrate in Excel?**  
**A:** `UPPER(TRIM(...))`, `LEFT(..., 3)`, and `LEN(...)` in `Product_Master`, and `TEXT(date, "yyyy-mm")`, `YEAR()`, and `MONTH()` in `Order_Level_Data`.

**Q22. How are PivotTables different from `SUMIFS` summary tables?**  
**A:** `SUMIFS` tables have a fixed layout ideal for formatted KPI dashboards, whereas a native PivotTable (`Native_Pivot_Analysis`) lets business users dynamically drag, filter, and slice dimensions (`YearMonth × Region`) on the fly without writing formulas.

---

## Section D: SQL Analysis (Q23–Q31)

**Q23. Why did you normalize the flat CSV into 4 SQL tables instead of 1 table?**  
**A:** Separating `fact_orders`, `fact_order_items`, `dim_products`, and `dim_customers` avoids repeating customer/product metadata 522,568 times, enforces referential integrity, and mirrors real enterprise data warehouses.

**Q24. Explain the difference between `WHERE` and `HAVING` using an example from your project.**  
**A:** `WHERE` filters individual rows *before* aggregation (e.g., `WHERE country <> 'United Kingdom'`), whereas `HAVING` filters *after* `GROUP BY` aggregation (e.g., `HAVING COUNT(*) >= 100` in Query 8 to find international markets with ≥100 orders).

**Q25. How did you calculate Average Order Value (AOV) accurately in SQL?**  
**A:** By dividing `SUM(i.total_revenue)` by `COUNT(DISTINCT o.invoice_no)` (`* 1.0` to avoid integer division), rather than dividing by `COUNT(*)` which would compute average *line-item* revenue (`£19.61`) instead of order AOV (`£518.28`).

**Q26. Explain `RANK()`, `DENSE_RANK()`, and `ROW_NUMBER()` with your queries.**  
**A:** `ROW_NUMBER()` assigns unique sequential numbers (Query 30: top 1 category per country); `RANK()` leaves gaps after ties (Query 26: customer spend ranking); `DENSE_RANK()` has no gaps after ties (Query 25: top 3 SKUs per category).

**Q27. How did you compute running cumulative revenue and Month-over-Month growth in SQL?**  
**A:** In Query 23, I aggregated monthly revenue in a CTE excluding `is_partial_month = 1`, then used `SUM(monthly_rev) OVER (ORDER BY year_month ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)` for running total and `LAG(monthly_rev) OVER (ORDER BY year_month)` for MoM %.

**Q28. How did you calculate the 80/20 Pareto SKU rule in SQL?**  
**A:** In Query 27, I computed each SKU's revenue, used a cumulative window `SUM(sku_rev) OVER (ORDER BY sku_rev DESC ...)` against `SUM(sku_rev) OVER ()`, and counted SKUs until cumulative revenue reached 80%—finding `825` of `3,912` SKUs (`21.09%`).

**Q29. How did you implement RFM scoring in SQL?**  
**A:** In Query 28, I computed Recency (`julianday('2011-12-10') - julianday(MAX(invoice_date_only))`), Frequency (`COUNT(DISTINCT invoice_no)`), and Monetary (`SUM(total_revenue)`) per customer in a CTE, applied `NTILE(4)` window functions for R/F/M quartiles, and mapped segments via `CASE WHEN`.

**Q30. How did you calculate the average days between repeat purchases in SQL?**  
**A:** In Query 31, I deduplicated customer purchase dates, used `LAG(invoice_date_only) OVER (PARTITION BY customer_id ORDER BY invoice_date_only)` to pair consecutive visits, and averaged `julianday` differences (`45.9` days across `12,344` intervals).

**Q31. Why use a CTE (`WITH ...`) instead of deeply nested subqueries?**  
**A:** CTEs break complex logic (like monthly cohort retention or RFM scoring) into readable, sequential steps that are easier for teammates to audit and maintain.

---

## Section E: Python, Statistics & Forecasting (Q32–Q38)

**Q32. Why did `Order_Revenue_GBP` have a Mean of `£518.28` but a Median of `£302.20`?**  
**A:** Positive skewness (`52.88`)! Large B2B wholesale orders (up to `£168,469.60`) pull the arithmetic mean far above the median. In right-skewed retail data, both Mean and Median must be reported.

**Q33. What is the difference between Covariance and Correlation in your statistical EDA?**  
**A:** Covariance (`Orders` cov matrix) indicates direction (+ or -) in mixed squared units (hard to interpret magnitude), whereas Pearson Correlation standardizes it to `[-1, +1]`, clearly showing `TotalUnits` correlates strongly with `OrderRevenue` (`r = 0.8920`) while `AvgItemPrice` does not (`r = 0.0805`).

**Q34. When would you choose Spearman correlation over Pearson correlation?**  
**A:** Pearson measures *linear* sensitivity and is strongly influenced by extreme outliers (`80,995` units). Spearman uses rank order, making it robust to extreme wholesale outliers when measuring monotonic relationships.

**Q35. How did you handle ties when binning RFM quartiles in Python?**  
**A:** Because many customers share `Frequency = 1`, `pd.qcut` directly on raw values fails on duplicate bin edges. Using `.rank(method="first")` before `pd.qcut(..., 4)` guarantees clean, balanced quartile buckets.

**Q36. Why did you perform forecasting on weekly data instead of monthly data?**  
**A:** Only 12 full months exist, which is insufficient to train and test multi-year monthly seasonality. Aggregating to 52 full weeks (after dropping partial week `2011-12-05`) allowed an honest 42-week train / 10-week holdout test evaluation.

**Q37. Interpret your forecast error metrics (MAE, RMSE, MAPE).**  
**A:** On the 10-week holdout set, Holt's Linear Trend achieved `MAE = £35,690.08`, `RMSE = £45,954.30`, and `MAPE = 11.79%`, outperforming Naive (`22.05%` MAPE) and 4-Week MA (`21.91%` MAPE). RMSE exceeds MAE because high-volume November holiday weeks produce larger squared errors.

**Q38. What are the biggest limitations of your forecasting model?**  
**A:** Only one year of historical data (no multi-year seasonal cycle), no marketing/promo spend inputs, and high sensitivity to sudden B2B wholesale bulk orders.

---

## Section F: Power BI, DAX & Business Case Studies (Q39–Q45)

**Q39. Why did you build a Star Schema (`Fact_Sales` + 3 Dimensions) for Power BI?**  
**A:** Star Schemas minimize storage via columnar compression, eliminate ambiguous bi-directional filter paths, enable proper `Dim_Date` time intelligence (`PREVIOUSMONTH`), and make slicers responsive across 522k rows.

**Q40. What is the difference between a Calculated Column and a DAX Measure?**  
**A:** A Calculated Column is evaluated row-by-row at refresh time and stored in RAM (used for static slicers like `LineValueBucket`), whereas a Measure (like `[Average Order Value (AOV)] = DIVIDE([Total Revenue], [Total Orders], 0)`) is computed dynamically at query time based on active slicer filters.

**Q41. Why use `DIVIDE(num, denom, 0)` instead of `/` in DAX?**  
**A:** `DIVIDE()` safely handles zero-denominator cases when a user applies a slicer combination with 0 orders, preventing `Infinity` or error cards.

**Q42. How does `CALCULATE()` work in your `[UK Revenue Share %]` or `[Champions Revenue Share %]` measures?**  
**A:** `CALCULATE()` modifies the active filter context—for example, `CALCULATE([Total Revenue], Fact_Sales[Country] = "United Kingdom")` overrides/adds the UK country filter before dividing by `[Total Revenue]`.

**Q43. Case Study: Management wants to grow revenue by 10% next quarter without increasing customer acquisition spend. What do you recommend from your data?**  
**A:** Focus on three levers observed in our data: (1) trigger automated reorder campaigns around day 35–45 (matching our `45.9`-day repeat interval) to lift one-time buyers (`34.7%` of base), (2) introduce volume-tier discounts on Kitchen & Dining / Home & Decor since `TotalUnits` drives `OrderRevenue` (`r = 0.892`), and (3) run targeted win-back offers to the `197` At-Risk multi-order customers.

**Q44. Case Study: A manager notices Netherlands has £283k revenue on only 93 orders, while Germany has £205k on 443 orders. How do you explain this?**  
**A:** Netherlands is dominated by high-volume B2B wholesale accounts (led by Customer `14646` with `72` orders and `£279,138` spend, driving a `£3,052.57` AOV), whereas Germany consists of smaller, frequent orders (`£463.61` AOV). Strategy should differ: VIP account retention in Netherlands vs. basket-size bundling in Germany.

**Q45. If you could request 3 extra columns from the data engineering team for Phase 2, what would you ask for and why?**  
**A:** (1) `UnitCost / COGS` to analyze true gross profit margin rather than top-line revenue alone, (2) `DeliveryDate & Carrier` to track SLA delays and whether late deliveries cause cancellations, and (3) `MarketingChannel / UTM_Source` to compute Customer Acquisition Cost (CAC) and channel ROI.
