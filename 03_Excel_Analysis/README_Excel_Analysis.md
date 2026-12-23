# Module 5: Microsoft Excel Analysis & Interactive Dashboard

**Workbook:** [Retail_Ecommerce_Sales_Analysis.xlsx](Retail_Ecommerce_Sales_Analysis.xlsx)  
**Builder Script:** [build_excel_workbook.py](build_excel_workbook.py)  
**Verification Script:** [verify_excel_and_add_pivot.ps1](verify_excel_and_add_pivot.ps1)

---

## 1. Workbook Architecture (8 Worksheets)

1. **`Executive_Dashboard`** — Interactive executive KPI cards (`Total Revenue = £10,247,905.13`, `Total Orders = 19,773`, `AOV = £518.28`, `Total Units = 5,561,417`, `Registered Customers = 4,334`), Customer Type & Regional summary tables (`COUNTIF`, `SUMIF`, `AVERAGEIF`), and 3 embedded charts.
2. **`Monthly_Trend`** — Full 13-month breakdown (`2010-12` to `2011-12`) using `COUNTIFS`, `SUMIFS`, `AVERAGEIF`, MoM growth (`IF`), performance tiers (`IFS`), and Conditional Formatting (Data Bars & Color Scales).
3. **`Category_Country_Analysis`** — All 9 derived Product Categories and all 38 Countries ranked by Revenue with `SUMIF`, `COUNTIF`, `AVERAGEIF`, `% Share`, and `IFS` market tiers.
4. **`Product_Lookup_Tool`** — Interactive SKU search panel demonstrating `_xlfn.XLOOKUP`, `INDEX/MATCH`, `IFERROR`, plus top 15 products linked dynamically.
5. **`Native_Pivot_Analysis`** — Native Microsoft Excel PivotTable & PivotChart (`YearMonth × Region` revenue breakdown).
6. **`Customer_RFM_Summary`** — All `4,334` registered customers with Recency, Frequency, Monetary, AOV (`IF`), `BuyerType` (`Repeat Buyer` vs `One-Time Buyer`), and `ValueTier` (`IFS`).
7. **`Product_Master`** — All `3,912` unique SKUs with `UPPER`, `TRIM`, `LEFT`, `LEN` text functions and `IFS` revenue tiers.
8. **`Order_Level_Data`** — All `19,773` cleaned invoices with `TEXT`, `YEAR`, `MONTH`, `IFS`, and AutoFilter enabled.

---

## 2. Excel Verification Results (Executed in Microsoft Excel COM)
- **Recalculation:** `CalculateFullRebuild()` completed cleanly.
- **Total Formula Errors Found:** **`0`** (`#NAME?`, `#VALUE!`, `#REF!`, `#DIV/0!`, `#N/A`, `#NUM!`).
- **Reconciliation Check:**
  - Workbook Total Revenue = **`£10,247,905.13`** (exact match with Python/SQL)
  - Workbook Total Orders = **`19,773`** (exact match with Python/SQL)
  - Lookup Test (`StockCode = 22423`): `REGENCY CAKESTAND 3 TIER`, `Kitchen & Dining`, `£174,156.54`.

---

## 3. Concept Explanation (English & Telugu)
* **English:** Instead of manually typing summary totals, every KPI and summary table in this workbook is formula-linked (`SUMIFS`, `COUNTIFS`, `AVERAGEIF`, `XLOOKUP`, `INDEX/MATCH`) to the order, product, and customer tables—so any future data update refreshes the dashboard automatically.
* **Telugu (తెలుగులో):** మనం ఎక్సెల్‌లో నంబర్లను చేత్తో టైప్ చేయకుండా `SUMIFS`, `COUNTIFS`, `AVERAGEIF`, `XLOOKUP`, `INDEX/MATCH` ఫార్ములాలను ఉపయోగించాము. దీనివల్ల డేటా మారినప్పుడల్లా డ్యాష్‌బోర్డ్ ఆటోమేటిక్‌గా అప్‌డేట్ అవుతుంది మరియు ఎర్రర్స్ లేకుండా 100% ఖచ్చితమైన రిపోర్టులు వస్తాయి.
