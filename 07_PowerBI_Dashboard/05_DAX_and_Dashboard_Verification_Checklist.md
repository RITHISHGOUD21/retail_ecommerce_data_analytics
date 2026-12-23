# Module 11: Step-by-Step DAX Implementation & 5-Page Verification Guide

> **Audit Rule:** Do NOT mark Module 11 complete until `07_PowerBI_Dashboard/Retail_Ecommerce_Dashboard.pbix` and the 5 page screenshots exist inside `07_PowerBI_Dashboard/screenshots/` and reconcile with the source verification tables below.

---

## 1. Preparing the `_Measures` Table in Power BI Desktop
1. In **Home** ribbon → click **Enter data**.
2. Set table Name = **`_Measures`** → click **Load**.
3. For each measure below: right-click **`_Measures`** → **New measure** → paste the exact DAX formula → press **Enter** → set the **Format** in the **Measure tools** ribbon.
4. After creating your first measure, right-click `Column1` inside `_Measures` → **Delete from model**. `_Measures` will move to the top of your Data pane with a calculator icon.

---

## 2. All 19 DAX Measures Explained (English & Telugu) + Exact Verification Values

### Group A: Core KPI Measures (7 Measures)

1. **`Total Revenue`** *(Format: Currency `£#,##0.00`)*
   ```dax
   Total Revenue = SUM(Fact_Sales[TotalRevenue])
   ```
   - *Explanation:* Adds up line-item revenue across active filters. *(తెలుగు: ఫిల్టర్ చేసిన డేటాలోని మొత్తం సేల్స్ ఆదాయాన్ని కలుపుతుంది.)*
   - *Verified Source Value (Unfiltered):* **`£10,247,905.13`**

2. **`Total Orders`** *(Format: Whole Number `#,##0`)*
   ```dax
   Total Orders = DISTINCTCOUNT(Fact_Sales[InvoiceNo])
   ```
   - *Explanation:* Counts unique invoices (`InvoiceNo`), NOT row count (`522,568`), because one order contains multiple line items. *(తెలుగు: ఒకే ఆర్డర్‌లో ఎక్కువ వస్తువులు ఉంటాయి కాబట్టి, ప్రత్యేక బిల్లుల సంఖ్యను మాత్రమే లెక్కిస్తుంది.)*
   - *Verified Source Value (Unfiltered):* **`19,773`**

3. **`Total Units Sold`** *(Format: Whole Number `#,##0`)*
   ```dax
   Total Units Sold = SUM(Fact_Sales[Quantity])
   ```
   - *Verified Source Value (Unfiltered):* **`5,561,417`**

4. **`Total Line Items`** *(Format: Whole Number `#,##0`)*
   ```dax
   Total Line Items = COUNTROWS(Fact_Sales)
   ```
   - *Verified Source Value (Unfiltered):* **`522,568`**

5. **`Average Order Value (AOV)`** *(Format: Currency `£#,##0.00`)*
   ```dax
   Average Order Value (AOV) = DIVIDE([Total Revenue], [Total Orders], 0)
   ```
   - *Explanation:* Uses `DIVIDE()` instead of `/` so empty slicer combinations safely return `0` rather than an error.
   - *Verified Source Value (Unfiltered):* **`£518.28`**

6. **`Avg Units per Order`** *(Format: Decimal `0.00`)*
   ```dax
   Avg Units per Order = DIVIDE([Total Units Sold], [Total Orders], 0)
   ```
   - *Verified Source Value (Unfiltered):* **`281.26`**

7. **`Avg Basket Lines`** *(Format: Decimal `0.00`)*
   ```dax
   Avg Basket Lines = DIVIDE([Total Line Items], [Total Orders], 0)
   ```
   - *Verified Source Value (Unfiltered):* **`26.43`**

---

### Group B: Customer & Retention Measures (6 Measures)

8. **`Active Registered Customers`** *(Format: Whole Number `#,##0`)*
   ```dax
   Active Registered Customers =
   CALCULATE(
       DISTINCTCOUNT(Fact_Sales[CustomerID]),
       Dim_Customer[IsRegisteredCustomer] = 1
   )
   ```
   - *Verified Source Value:* **`4,334`** *(excludes `'GUEST'`)*

9. **`Registered Customer Revenue`** *(Format: Currency `£#,##0.00`)*
   ```dax
   Registered Customer Revenue =
   CALCULATE(
       [Total Revenue],
       Dim_Customer[IsRegisteredCustomer] = 1
   )
   ```
   - *Verified Source Value:* **`£8,737,227.64`**

10. **`Guest Checkout Revenue`** *(Format: Currency `£#,##0.00`)*
    ```dax
    Guest Checkout Revenue =
    CALCULATE(
        [Total Revenue],
        Dim_Customer[IsRegisteredCustomer] = 0
    )
    ```
    - *Verified Source Value:* **`£1,510,677.49`** *(Check: `£8,737,227.64 + £1,510,677.49 = £10,247,905.13`!)*

11. **`Repeat Buyer Customers`** *(Format: Whole Number `#,##0`)*
    ```dax
    Repeat Buyer Customers =
    CALCULATE(
        COUNTROWS(Dim_Customer),
        Dim_Customer[IsRegisteredCustomer] = 1,
        Dim_Customer[Frequency] > 1
    )
    ```
    - *Verified Source Value:* **`2,829`**

12. **`Repeat Customer Rate %`** *(Format: Percentage `0.00%`)*
    ```dax
    Repeat Customer Rate % =
    DIVIDE(
        [Repeat Buyer Customers],
        CALCULATE(COUNTROWS(Dim_Customer), Dim_Customer[IsRegisteredCustomer] = 1),
        0
    )
    ```
    - *Verified Source Value:* **`65.27%`** (`2,829 / 4,334`)

13. **`Champions Revenue Share %`** *(Format: Percentage `0.00%`)*
    ```dax
    Champions Revenue Share % =
    DIVIDE(
        CALCULATE([Total Revenue], Dim_Customer[Segment] = "Champions"),
        [Registered Customer Revenue],
        0
    )
    ```
    - *Verified Source Value:* **`54.63%`** (`£4,773,064.31 / £8,737,227.64`)

---

### Group C: Time Intelligence & Growth Measures (3 Measures)
> **Prerequisite:** `Dim_Date` MUST be Marked as Date Table on `DateKey` (`Table tools → Mark as date table → DateKey`).

14. **`Previous Month Revenue`** *(Format: Currency `£#,##0.00`)*
    ```dax
    Previous Month Revenue =
    CALCULATE(
        [Total Revenue],
        PREVIOUSMONTH(Dim_Date[DateKey])
    )
    ```

15. **`MoM Revenue Growth %`** *(Format: Percentage `0.00%`)*
    ```dax
    MoM Revenue Growth % =
    VAR CurrentRev = [Total Revenue]
    VAR PrevRev = [Previous Month Revenue]
    VAR IsPartial = MAX(Dim_Date[IsPartialMonth])
    RETURN
    IF(
        IsPartial = 1 || ISBLANK(PrevRev) || PrevRev = 0,
        BLANK(),
        DIVIDE(CurrentRev - PrevRev, PrevRev)
    )
    ```
    - *Explanation:* Automatically hides growth % for `2010-12` (no prior month) and `2011-12` (`IsPartialMonth = 1`).

16. **`Cumulative Revenue`** *(Format: Currency `£#,##0.00`)*
    ```dax
    Cumulative Revenue =
    CALCULATE(
        [Total Revenue],
        FILTER(
            ALLSELECTED(Dim_Date[DateKey]),
            Dim_Date[DateKey] <= MAX(Dim_Date[DateKey])
        )
    )
    ```

#### Monthly Time-Intelligence Verification Table (Check in a Table Visual with `Dim_Date[YearMonth]`):
| `YearMonth` | `Total Orders` | `Total Revenue` | `Previous Month Revenue` | `MoM Revenue Growth %` | `Cumulative Revenue` |
| :---: | ---: | ---: | ---: | ---: | ---: |
| `2010-12` | 1,550 | £775,714.95 | *(Blank)* | *(Blank)* | £775,714.95 |
| `2011-01` | 1,081 | £670,439.46 | £775,714.95 | -13.57% | £1,446,154.41 |
| `2011-02` | 1,093 | £507,866.54 | £670,439.46 | -24.25% | £1,954,020.95 |
| `2011-03` | 1,440 | £689,841.84 | £507,866.54 | +35.83% | £2,643,862.79 |
| `2011-04` | 1,235 | £515,469.66 | £689,841.84 | -25.28% | £3,159,332.45 |
| `2011-05` | 1,668 | £740,036.33 | £515,469.66 | +43.57% | £3,899,368.78 |
| `2011-06` | 1,525 | £737,683.99 | £740,036.33 | -0.32% | £4,637,052.77 |
| `2011-07` | 1,452 | £688,252.67 | £737,683.99 | -6.70% | £5,325,305.44 |
| `2011-08` | 1,339 | £724,308.16 | £688,252.67 | +5.24% | £6,049,613.60 |
| `2011-09` | 1,818 | £1,028,345.38 | £724,308.16 | +41.98% | £7,077,958.98 |
| `2011-10` | 2,005 | £1,103,330.92 | £1,028,345.38 | +7.29% | £8,181,289.90 |
| `2011-11` | 2,751 | £1,452,115.98 | £1,103,330.92 | +31.61% | £9,633,405.88 |
| `2011-12` | 816 | £614,499.25 | £1,452,115.98 | *(Blank — Partial)* | £10,247,905.13 |

---

### Group D: Product & Market Share Measures (3 Measures + 1 Calculated Column)

17. **`% of Total Revenue`** *(Format: Percentage `0.00%`)*
    ```dax
    % of Total Revenue =
    DIVIDE(
        [Total Revenue],
        CALCULATE([Total Revenue], ALL(Fact_Sales)),
        0
    )
    ```
    - *Check by Top 3 Categories:* `Kitchen & Dining` = **24.39%** (`£2,499,925.39`), `Home & Decor` = **19.05%** (`£1,951,804.15`), `Bags & Accessories` = **12.86%** (`£1,318,093.60`).

18. **`UK Revenue Share %`** *(Format: Percentage `0.00%`)*
    ```dax
    UK Revenue Share % =
    DIVIDE(
        CALCULATE([Total Revenue], Fact_Sales[Country] = "United Kingdom"),
        [Total Revenue],
        0
    )
    ```
    - *Verified Source Value:* **`85.14%`**

19. **`International Revenue`** *(Format: Currency `£#,##0.00`)*
    ```dax
    International Revenue =
    CALCULATE(
        [Total Revenue],
        Fact_Sales[Country] <> "United Kingdom"
    )
    ```
    - *Verified Source Value:* **`£1,522,775.65`** *(Check: UK `£8,725,129.48` + International `£1,522,775.65` = `£10,247,905.13`!)*

20. **`Bulk Outlier Revenue Share %`** *(Format: Percentage `0.00%`)*
    ```dax
    Bulk Outlier Revenue Share % =
    DIVIDE(
        CALCULATE([Total Revenue], Fact_Sales[IsRevenueOutlier_IQR] = 1),
        [Total Revenue],
        0
    )
    ```
    - *Verified Source Value:* **`50.54%`** (`£5,179,673.12 / £10,247,905.13`)

21. **Calculated Column on `Fact_Sales` (`LineValueBucket`):**
    Select `Fact_Sales` → **New column**:
    ```dax
    LineValueBucket =
    IF(Fact_Sales[TotalRevenue] >= 100, "High Value Line (>=£100)",
        IF(Fact_Sales[TotalRevenue] >= 20, "Standard (£20-£99)", "Small (<£20)")
    )
    ```

---

## 3. Five-Page Build & Validation Checklist

Build **every** page in Power BI Desktop, verify the numbers on each page match the source data above, and save screenshots to `07_PowerBI_Dashboard/screenshots/`:

- [ ] **Page 1 (`Executive Overview`):** 5 KPI Cards (`£10.25M`, `19,773`, `4,334`, `£518.28`, `5.56M`) + Monthly Revenue & Orders Combo Chart + CustomerType Donut (`£8.74M` vs `£1.51M`) + Region Bar Chart.
- [ ] **Page 2 (`Product & Category Analysis`):** 4 KPI Cards (`3,803` SKUs, `281.26`, `26.43`, `50.54%`) + Category Bar Chart + Top 20 Products Table + Drill-through `SKU Detail` page (`StockCode` in drill-through well).
- [ ] **Page 3 (`Customer & RFM Analytics`):** 4 KPI Cards (`4,334`, `65.27%`, `54.63%`, `£8.74M`) + RFM Segment Bar Chart (`Champions £4.77M`, `Loyal £2.53M`, `Hibernating £863k`, `Recent £488k`, `At Risk £81k`) + Scatter (`RecencyDays` vs `Monetary`) + Top Customers Table (`14646` at `#1` with `£279,138.02`).
- [ ] **Page 4 (`Geographical Analysis`):** 4 KPI Cards (`38` Countries, `85.14%`, `£1.52M`, `£518.28`) + Filled Map + Top 10 International Countries Bar Chart (excluding `United Kingdom`; `Netherlands` `#1` at `£283,889.34`, AOV `£3,052.57`).
- [ ] **Page 5 (`Business Performance & Trends`):** Day-of-Week × Hour Matrix Heatmap (`Thursday` top day, `12:00` peak hour, `Saturday` absent) + `MoM Revenue Growth %` Line Chart (with `IsPartialMonth = 0` filter) + Decomposition Tree (`Region` → `CustomerType` → `ProductCategory`).
- [ ] Save `07_PowerBI_Dashboard/Retail_Ecommerce_Dashboard.pbix` and capture all 5 PNGs in `07_PowerBI_Dashboard/screenshots/`.
