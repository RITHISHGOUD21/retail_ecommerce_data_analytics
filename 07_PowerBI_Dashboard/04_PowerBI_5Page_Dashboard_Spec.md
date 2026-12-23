# Power BI 5-Page Interactive Dashboard Blueprint & Build Guide

> **Transparency Note:** Power BI Desktop (`PBIDesktop.exe`) is installed locally, and Microsoft does not support generating `.pbix` binary files programmatically outside Power BI Desktop UI. Therefore, no synthetic/fake `.pbix` is included. Instead, all 4 Star Schema CSV tables (`07_PowerBI_Dashboard/powerbi_star_schema/`), Power Query (M) scripts (`01_Power_Query_M_Transformations.pq`), Relationship rules (`02_Star_Schema_and_Data_Model.md`), DAX library (`03_DAX_Measures_Library.dax`), and page-by-page layout specifications below allow instant 10-minute assembly inside Power BI Desktop.

---

## 1. Global Theme & Canvas Setup
- **Canvas Size:** `16:9` (`1280 × 720 px`)
- **Color Palette:** Navy (`#1B365D`), Slate Blue (`#2B6CB0`), Teal Accent (`#2C7A7B`), Alert Coral (`#E53E3E`), Soft Background (`#F7FAFC`)
- **Persistent Left/Top Slicer Panel (Synced Across Pages 1–5):**
  - `Dim_Date[YearMonth]` (Dropdown)
  - `Dim_Date[IsPartialMonth]` (Toggle: Exclude `2011-12` partial month when comparing MoM)
  - `Dim_Customer[Region]` (Tile / Slicer)
  - `Dim_Customer[CustomerType]` (`Registered` vs `Guest`)
  - `Dim_Product[ProductCategory]` (Dropdown)

---

## 2. Page-by-Page Specification

### Page 1: Executive Overview
- **KPI Cards (Top Row):**
  1. `[Total Revenue]` (`£10.25M`)
  2. `[Total Orders]` (`19,773`)
  3. `[Active Registered Customers]` (`4,334`)
  4. `[Average Order Value (AOV)]` (`£518.28`)
  5. `[Total Units Sold]` (`5.56M`)
- **Visuals:**
  - *Line & Clustered Column Chart:* `Dim_Date[YearMonth]` vs `[Total Revenue]` (bars) and `[Total Orders]` (line), with conditional marker color highlighting `IsPartialMonth = 1`.
  - *Donut Chart:* `[Total Revenue]` by `Dim_Customer[CustomerType]` (`Registered` vs `Guest`).
  - *Horizontal Bar Chart:* `[Total Revenue]` by `Dim_Customer[Region]`.

### Page 2: Product & Category Analysis
- **KPI Cards:** `Distinct Active SKUs`, `[Avg Units per Order]`, `[Avg Basket Lines]`, `[Bulk Outlier Revenue Share %]`.
- **Visuals:**
  - *Clustered Bar Chart:* `Dim_Product[ProductCategory]` by `[Total Revenue]` & `[% of Total Revenue]`.
  - *Table / Matrix:* Top 20 Products (`StockCode`, `Description`, `ProductCategory`, `[Total Units Sold]`, `[Total Revenue]`, `[% of Total Revenue]`) with conditional data bars.
  - *Drill-Through Page (`SKU Detail`):* Right-click any product → Drill through to see its monthly sales trend, top buying countries, and unit price distribution.

### Page 3: Customer Analytics & RFM Segmentation
- **KPI Cards:** `[Active Registered Customers]`, `[Repeat Customer Rate %]`, `[Champions Revenue Share %]`, `[Registered Customer Revenue]`.
- **Visuals:**
  - *Clustered Bar Chart:* `Dim_Customer[Segment]` (`Champions`, `Loyal High-Value`, `Recent / Promising`, `At Risk`, `Hibernating`) vs `[Registered Customer Revenue]` and `Customer Count`.
  - *Scatter Chart:* `Dim_Customer[RecencyDays]` (X) vs `Dim_Customer[Monetary]` (Y), Legend = `Segment`, Size = `Frequency`.
  - *Top 10 Customers Table:* `CustomerID`, `Country`, `Frequency`, `Monetary`, `Segment`.

### Page 4: Geographical Analysis
- **KPI Cards:** `Countries Served (38)`, `[UK Revenue Share %]`, `[International Revenue]`, `Top Non-UK Market (Netherlands)`.
- **Visuals:**
  - *Filled Map:* `Fact_Sales[Country]` sized/shaded by `[Total Revenue]`, Tooltip showing `[Total Orders]` & `[Average Order Value (AOV)]`.
  - *Clustered Bar Chart (Top 10 International Countries, excluding UK):* `[Total Revenue]` and `[Average Order Value (AOV)]`.
  - *Matrix:* `Region` → `Country` hierarchy with drill-down to `ProductCategory`.

### Page 5: Business Performance, Hourly Patterns & Trends
- **Visuals:**
  - *Matrix Heatmap:* `Dim_Date[DayName]` (Rows) × `Fact_Sales[HourOfDay]` (Columns) shaded by `[Total Orders]`.
  - *Line Chart:* `[Total Revenue]` vs `[MoM Revenue Growth %]` (with `IsPartialMonth = 0` filter applied).
  - *Waterfall / Decomposition Tree:* Break down `[Total Revenue]` by `Region` → `CustomerType` → `ProductCategory`.

---

## 3. Step-by-Step Build & Verification Checklist in Power BI Desktop
1. Open **Power BI Desktop** (`C:\Program Files\Microsoft Power BI Desktop\bin\PBIDesktop.exe`).
2. Load the 4 CSV files from `07_PowerBI_Dashboard/powerbi_star_schema/` (`Dim_Date.csv`, `Dim_Product.csv`, `Dim_Customer.csv`, `Fact_Sales.csv`) or paste `01_Power_Query_M_Transformations.pq`.
3. Verify the 3 `Many-to-One (*:1)` single-direction relationships in **Model View**.
4. Create `_Measures` table (`Enter Data` → `_Measures`) and paste measures from `03_DAX_Measures_Library.dax`.
5. Validate Page 1 KPI cards reconcile to **`£10,247,905.13`** Revenue and **`19,773`** Orders.
6. Save as `07_PowerBI_Dashboard/Retail_Ecommerce_Dashboard.pbix` and export screenshots into `07_PowerBI_Dashboard/screenshots/`.
