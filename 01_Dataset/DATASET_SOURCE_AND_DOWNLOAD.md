# Dataset Source, Licensing & Download Instructions

## 1. Dataset Identity
- **Dataset Name:** Online Retail
- **Repository:** UCI Machine Learning Repository (Dataset ID: 352)
- **Official Web Page:** https://archive.ics.uci.edu/dataset/352/online-retail
- **Direct Archive URL:** https://archive.ics.uci.edu/static/public/352/online+retail.zip
- **Original Donor / Citation:**
  - Daqing Chen, Sai Liang Sain, and Kun Guo (2012). *Data mining for the online retail industry: A case study of RFM model-based customer segmentation using data mining.* Journal of Database Marketing & Customer Strategy Management, Vol. 19, No. 3, pp. 197–208.
- **License:** Creative Commons Attribution 4.0 International (**CC BY 4.0**) — permits sharing and adaptation for portfolio, educational, and commercial analysis with attribution.

---

## 2. Verified Dataset Summary (Raw File Inspection)
- **Local Raw File:** `01_Dataset/raw/Online Retail.xlsx` (sheet: `Online Retail`, 23,715,344 bytes)
- **Total Records (Rows):** `541,909`
- **Total Attributes (Columns):** `8`
- **Transaction Date Range:** `2010-12-01 08:26:00` to `2011-12-09 12:50:00` (~12 months + 9 days)
- **Business Context:** Transnational transaction dataset from a UK-based, registered non-store online retail company selling unique all-occasion gifts, primarily serving both individual shoppers and wholesalers across 38 countries.

### Observed Column Profile (Raw)
| Column | Raw Dtype | Non-Null Count | Missing Count | Unique Values | Observed Range / Notes |
| :--- | :--- | ---: | ---: | ---: | :--- |
| `InvoiceNo` | `object` | 541,909 | 0 | 25,900 | 6-digit number; prefix `'C'` marks cancellations |
| `StockCode` | `object` | 541,909 | 0 | 4,070 | 5-digit product code (plus special codes like `POST`, `D`, `M`) |
| `Description` | `object` | 540,455 | 1,454 | 4,223 | Product name; 1,454 nulls (~0.27%) |
| `Quantity` | `int64` | 541,909 | 0 | — | Min `-80,995` to Max `80,995` (negatives represent returns/adjustments) |
| `InvoiceDate` | `datetime64` | 541,909 | 0 | — | `2010-12-01 08:26:00` to `2011-12-09 12:50:00` |
| `UnitPrice` | `float64` | 541,909 | 0 | — | Min `-11,062.06` to Max `38,970.00` (in GBP £; negatives/zeros require audit) |
| `CustomerID` | `float64` | 406,829 | 135,080 | 4,372 | 5-digit customer ID; ~24.93% missing (guest/untracked transactions) |
| `Country` | `str` | 541,909 | 0 | 38 | Country of customer residence (dominated by United Kingdom) |

---

## 3. Dataset Requirements Check & Honest Limitations

| Requirement | Status | Details |
| :--- | :--- | :--- |
| Realistic transaction-level data | Met | Real UK online retailer order line items |
| Sufficient records | Met | 541,909 raw line items across 25,900 invoices |
| Customer information | Met | `CustomerID` (4,372 unique customers) |
| Product information | Met | `StockCode` and `Description` |
| Sales & revenue information | Met (Derived) | `TotalSales = Quantity * UnitPrice` |
| Order dates | Met | Timestamped `InvoiceDate` |
| Quantity and pricing | Met | `Quantity` and `UnitPrice` (GBP £) |
| Geographical information | Met | `Country` (38 countries) |
| Product Categories | Not native | No explicit `Category` column exists in raw data; will be carefully documented or derived via rule-based keyword grouping in Module 3 |
| Cost / Profit Margin | Unavailable | No wholesale/COGS column exists — profit/margin will **not** be invented |
| Delivery / Shipping Dates | Unavailable | No ship/delivery timestamps exist — delivery SLA analysis is out of scope |

---

## 4. Download Instructions (For Reproducibility)

### Option A: Manual Download
1. Visit https://archive.ics.uci.edu/dataset/352/online-retail.
2. Click **Download** to download `online+retail.zip`.
3. Extract `Online Retail.xlsx` into `01_Dataset/raw/Online Retail.xlsx`.

### Option B: PowerShell Command
```powershell
Invoke-WebRequest -Uri "https://archive.ics.uci.edu/static/public/352/online+retail.zip" -OutFile "01_Dataset/raw/online_retail.zip"
Expand-Archive -Path "01_Dataset/raw/online_retail.zip" -DestinationPath "01_Dataset/raw" -Force
```
> **Rule:** Never overwrite or edit `01_Dataset/raw/Online Retail.xlsx`. All cleaning steps must output to `01_Dataset/processed/`.
