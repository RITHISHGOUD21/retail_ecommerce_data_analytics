# Final Data Dictionary (Cleaned & Engineered Dataset)

**File:** `01_Dataset/processed/online_retail_cleaned.csv`  
**Rows:** `522,568` | **Columns:** `22` | **Granularity:** One valid completed merchandise line item per invoice.

| # | Column Name | Type | Origin | Definition (English) | Telugu Explanation (తెలుగులో) |
| :---: | :--- | :--- | :--- | :--- | :--- |
| 1 | `InvoiceNo` | `VARCHAR(20)` | Raw | 6-digit invoice/order ID (cancellations `'C...'` & adjustments `'A...'` removed). | ఆర్డర్ బిల్ నంబర్ (క్లీన్ చేసినవి మాత్రమే). |
| 2 | `StockCode` | `VARCHAR(20)` | Raw | Unique product/SKU code (non-product admin codes removed). | ప్రతి ప్రొడక్ట్ ప్రత్యేక కోడ్. |
| 3 | `Description` | `VARCHAR(255)` | Cleaned | Standardized canonical product name per `StockCode`. | శుభ్రం చేసిన ప్రొడక్ట్ పేరు. |
| 4 | `Quantity` | `INTEGER` | Raw | Units purchased (`> 0`). | కొన్న వస్తువుల సంఖ్య (0 కంటే ఎక్కువ). |
| 5 | `InvoiceDate` | `DATETIME` | Raw | Exact timestamp of the transaction (`2010-12-01` to `2011-12-09`). | ఆర్డర్ జరిగిన తేదీ మరియు సమయం. |
| 6 | `UnitPrice` | `DECIMAL(12,2)` | Raw | Price per unit in GBP £ (`> 0`). | ఒక్క వస్తువు ధర (£ లో). |
| 7 | `CustomerID` | `VARCHAR(10)` | Cleaned | 5-digit customer ID as clean string, or `'GUEST'` if missing. | కస్టమర్ ID (లేని చోట `'GUEST'`). |
| 8 | `Country` | `VARCHAR(100)` | Raw | Customer country (`38` countries). | కస్టమర్ దేశం. |
| 9 | `IsRegisteredCustomer` | `INTEGER` | Derived | `1` if `CustomerID` is known, `0` if `'GUEST'`. | రిజిస్టర్డ్ కస్టమర్ అయితే `1`, గెస్ట్ అయితే `0`. |
| 10 | `CustomerType` | `VARCHAR(15)` | Derived | `'Registered'` or `'Guest'`. | కస్టమర్ రకం (`Registered` లేదా `Guest`). |
| 11 | `TotalRevenue` | `DECIMAL(14,2)` | Derived | Line-item revenue: `Quantity * UnitPrice` (GBP £). | ఆ వరుస మొత్తం అమ్మకం (`Quantity * UnitPrice`). |
| 12 | `InvoiceDateOnly` | `DATE` | Derived | Date portion (`YYYY-MM-DD`). | కేవలం తేదీ (`YYYY-MM-DD`). |
| 13 | `InvoiceYear` | `INTEGER` | Derived | Calendar year (`2010` or `2011`). | ఆర్డర్ సంవత్సరం (`2010` లేదా `2011`). |
| 14 | `InvoiceMonth` | `INTEGER` | Derived | Calendar month number (`1`–`12`). | నెల నంబర్ (`1`–`12`). |
| 15 | `YearMonth` | `VARCHAR(7)` | Derived | Year-Month key (`YYYY-MM`) for time-series grouping. | నెలవారీ గ్రూపింగ్ కోసం `YYYY-MM`. |
| 16 | `DayOfWeek` | `INTEGER` | Derived | Day index (`0` = Monday ... `6` = Sunday). | వారంలో రోజు నంబర్ (`0`–`6`). |
| 17 | `DayName` | `VARCHAR(15)` | Derived | Day name (`Monday`–`Sunday`). | వారం పేరు (`Monday`–`Sunday`). |
| 18 | `HourOfDay` | `INTEGER` | Derived | Hour of transaction (`0`–`23`). | ఆర్డర్ జరిగిన గంట (`0`–`23`). |
| 19 | `IsPartialMonth` | `INTEGER` | Derived | `1` for `2011-12` (incomplete 9-day month), `0` otherwise. | అసంపూర్ణ నెల (`2011-12`) సూచిక. |
| 20 | `ProductCategory` | `VARCHAR(40)` | Derived | Keyword-mapped merchandise category (`9` groups; derived because raw data has no native category). | ప్రొడక్ట్ పేరు ఆధారంగా రూపొందించిన కేటగిరీ. |
| 21 | `Region` | `VARCHAR(30)` | Derived | Macro region: `'United Kingdom'`, `'Europe (Excl. UK)'`, `'Rest of World'`. | భౌగోళిక ప్రాంతం (`UK`, `Europe`, `Rest of World`). |
| 22 | `IsRevenueOutlier_IQR` | `INTEGER` | Derived | `1` if `TotalRevenue > £38.40` (IQR upper fence), `0` otherwise. | భారీ ఆర్డర్ (Outlier) అయితే `1`. |
