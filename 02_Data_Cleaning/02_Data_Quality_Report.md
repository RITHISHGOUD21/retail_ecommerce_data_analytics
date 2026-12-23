# Data Quality Audit & Cleaning Report (Modules 3 & 4)

**Source Dataset:** `01_Dataset/raw/Online Retail.xlsx` (untouched raw source)  
**Cleaning Script:** [01_clean_and_transform.py](01_clean_and_transform.py)  
**Output Datasets:**
- `01_Dataset/processed/online_retail_cleaned.csv` (`522,568` rows × `22` columns — All Valid Completed Product Sales)
- `01_Dataset/processed/online_retail_customers_cleaned.csv` (`391,150` rows × `22` columns — Registered Customers Only for RFM)
- `01_Dataset/processed/cancelled_transactions.csv` (`9,251` rows — Separated Cancellations for Finance/Ops Audit)

---

## 1. Why Data Cleaning Was Necessary (English & Telugu)

- **English:** Raw e-commerce exports contain duplicate logs, cancelled orders, negative inventory write-offs, zero-priced test entries, administrative fee codes (like postage and bank charges), and missing customer IDs. Calculating Revenue (`Quantity × UnitPrice`) on raw data without cleaning causes distorted KPIs, overstated order counts, and misleading category/customer rankings.
- **Telugu (తెలుగులో):** రా డేటాలో డూప్లికేట్ వరుసలు, క్యాన్సిల్ అయిన ఆర్డర్లు (`C...`), మైనస్ క్వాంటిటీలు, జీరో ధరలు, మరియు పోస్టేజ్/బ్యాంక్ ఛార్జీల వంటి నాన్-ప్రొడక్ట్ కోడ్‌లు కలిసిపోయి ఉంటాయి. వీటిని శుభ్రం చేయకుండా నేరుగా టోటల్ సేల్స్ లెక్కిస్తే కంపెనీకి తప్పు నంబర్లు వస్తాయి. అందుకే ప్రతి అనామలీని (anomaly) గుర్తించి, పద్ధతి ప్రకారం శుభ్రం చేశాము.

---

## 2. Step-by-Step Cleaning Waterfall (Verified Counts)

| Step | Action / Rule Applied | Rows Removed | Rows Remaining | Explanation (Why & Business Logic) |
| :---: | :--- | ---: | ---: | :--- |
| **0** | **Raw Dataset Loaded** | — | **541,909** | Original UCI Online Retail file (`8` columns). |
| **1** | **String & Whitespace Normalization** | 0 | 541,909 | Trimmed leading/trailing spaces and collapsed multi-spaces in `Description`, `InvoiceNo`, `StockCode`, `Country`. |
| **2** | **Remove Exact Duplicate Rows** | 5,268 | 536,641 | Exact identical line items caused by double-logging/POS retries would artificially inflate revenue and units. |
| **3a** | **Separate Cancellations (`InvoiceNo` starts with `'C'`)** | 9,251 | 527,390 | Cancelled invoices represent `-£893,979.73` gross value; saved separately to `cancelled_transactions.csv` for return-rate analysis. |
| **3b** | **Remove Debt Adjustments (`InvoiceNo` starts with `'A'`)** | 3 | 527,387 | Accounting bad-debt adjustments (`Adjust bad debt`), not customer product sales. |
| **4** | **Remove Invalid Quantity (`Quantity <= 0`)** | 1,336 | 526,051 | Non-cancellation negative/zero quantities represent damaged/lost stock write-offs (`?`, `check`, `damaged`) with null prices/customers. |
| **5** | **Remove Invalid UnitPrice (`UnitPrice <= 0`)** | 1,174 | 524,877 | Zero-priced items (free samples/unpriced stock errors) and negative bad-debt entries (`UnitPrice < 0`) distort pricing & AOV. |
| **6** | **Remove Non-Product Admin / Fee Codes** | 2,309 | 522,568 | Excluded administrative codes (`POST`, `DOT`, `M`, `C2`, `D`, `S`, `BANK CHARGES`, `AMAZONFEE`, `CRUK`, `B`, `PADS`) totaling `£383,143.61` in shipping/manual/fee charges so product analytics reflect pure merchandise sales. |
| **7** | **Standardize & Validate `Description`** | 0 | 522,568 | Mapped each `StockCode` to its canonical (most frequent) clean `Description`; 0 missing or noise-only descriptions remained. |
| **8** | **Final Master Cleaned Dataset (`online_retail_cleaned.csv`)** | — | **522,568** | **96.43%** of raw rows retained as valid completed merchandise transactions (`22` enriched columns). |
| **9** | **Registered Customer Subset (`online_retail_customers_cleaned.csv`)** | 131,418 *(Guest)* | **391,150** | Filtered `IsRegisteredCustomer == 1` (`4,334` unique customers) for Customer Retention & RFM Segmentation. |

---

## 3. Handling Key Decisions (Interview-Ready Rationale)

### 3.1 Missing `CustomerID` (Guest vs. Registered)
- **Observation:** `135,080` rows in raw data (~24.93%) lacked a `CustomerID`; after cleaning valid sales, `131,418` rows (`£1,510,677.49`, or ~14.74% of valid merchandise revenue) belong to untracked/guest checkouts.
- **Decision:** Rather than deleting 14.7% of genuine company revenue, we retained guest rows in `online_retail_cleaned.csv` labeled as `CustomerID = 'GUEST'` (`CustomerType = 'Guest'`), and produced `online_retail_customers_cleaned.csv` (`391,150` rows, `£8,737,227.64`) specifically for customer-level RFM & retention metrics.

### 3.2 Outlier Strategy (IQR Method)
- **Observation:** Line-item `TotalRevenue` quartiles: `Q1 = £3.90`, `Q3 = £17.70`, `IQR = £13.80`, `Upper Fence (Q3 + 1.5×IQR) = £38.40`.
- `41,124` rows (`7.87%`) exceed `£38.40`, including large legitimate B2B wholesale bulk orders (up to `80,995` units).
- **Decision:** Outliers are **flagged (`IsRevenueOutlier_IQR = 1`) rather than deleted**, preserving true gross revenue while allowing comparative analysis with and without bulk wholesale orders.

### 3.3 Partial Month Flag (`2011-12`)
- **Observation:** Dataset ends on `2011-12-09 12:50:00` (only 9 days of December 2011).
- **Decision:** Added `IsPartialMonth = 1` for `2011-12` so Month-over-Month (MoM) comparisons and Sales Forecasting do not treat a 9-day month as a sales crash.

---

## 4. Verified KPI Baseline (Single Source of Truth)

| Metric | All Valid Merchandise Sales (`522,568` rows) | Registered Customers Only (`391,150` rows) |
| :--- | ---: | ---: |
| **Total Revenue (GBP)** | **£10,247,905.13** | **£8,737,227.64** |
| **Total Orders (`DISTINCT InvoiceNo`)** | **19,773** | **18,402** |
| **Total Units Sold** | **5,561,417** | **5,141,784** |
| **Average Order Value (AOV)** | **£518.28** | **£474.80** |
| **Unique Products (`StockCode`)** | **3,912** | — |
| **Unique Customers** | `4,334` registered + `Guest` | **4,334** |
| **Unique Countries** | **38** | — |
