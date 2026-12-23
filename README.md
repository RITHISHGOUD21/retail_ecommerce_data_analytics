# Retail & E-Commerce Business Intelligence and Sales Analytics

**An End-to-End Data Analytics Portfolio Project Using Microsoft Excel, Python, Statistics, SQL, and Power BI**

[![License: CC BY 4.0](https://img.shields.io/badge/Dataset%20License-CC%20BY%204.0-blue.svg)](https://archive.ics.uci.edu/dataset/352/online-retail)
[![Python 3.14](https://img.shields.io/badge/Python-Pandas%20%7C%20NumPy%20%7C%20Seaborn-3776AB.svg)](#)
[![SQL](https://img.shields.io/badge/SQL-32%20Executed%20Queries-orange.svg)](#)
[![Excel](https://img.shields.io/badge/Excel-Verified%200%20Errors-217346.svg)](#)

---

## 1. Executive Overview & Verified KPIs

This project transforms **`541,909` raw e-commerce transaction line items** from the public **UCI Online Retail Dataset** (`2010-12-01` to `2011-12-09`) into an audited analytical pipeline reconciling **`£10,247,905.13`** in merchandise revenue across Microsoft Excel, Python, SQLite SQL, and Power BI Star Schema specifications.

| Core KPI | All Valid Merchandise Sales | Registered Customers Subset |
| :--- | ---: | ---: |
| **Line Items** | `522,568` | `391,150` |
| **Total Orders (`DISTINCT InvoiceNo`)** | **`19,773`** | `18,402` |
| **Total Merchandise Revenue (GBP)** | **`£10,247,905.13`** | `£8,737,227.64` |
| **Total Units Sold** | `5,561,417` | `5,141,784` |
| **Average Order Value (AOV)** | **`£518.28`** *(Median: £302.20)* | `£474.80` |
| **Unique Customers** | `4,334` Registered + `Guest` (`1,371` orders) | `4,334` |
| **Unique Products (`StockCode`)** | `3,912` *(across 9 derived categories)* | — |
| **Countries Served** | `38` | — |

---

## 2. Key Business Findings (Evidence-Based)

1. **Pareto 80/20 SKU Concentration:** Only **`825` of `3,912` SKUs (`21.09%`)** generate **80% of total revenue**, led by *Regency Cakestand 3 Tier* (`£174,156.54`).
2. **Repeat Customer Engine:** **`2,829` repeat buyers (`65.27%`)** drive **`£8,110,621.74` (`92.83%`** of registered revenue; avg LTV `£2,866.96` vs `£416.35` for one-time buyers). Average repeat interval is **`45.9` days**.
3. **RFM Segmentation (`4,334` accounts):** **`774` Champions (`17.86%`)** contribute **`£4,773,064.31` (`54.63%`)**, while **`197` At-Risk multi-order buyers** represent `£81,246.02` in immediate win-back potential.
4. **Q4 Holiday Surge:** September–November 2011 generate **`£3,583,792.28` (`34.97%` of revenue)**, peaking in November 2011 (`£1,452,115.98`, `2,751` orders). *(Note: Dec 2011 has only 9 days and is explicitly flagged `IsPartialMonth = 1`.)*
5. **Geographic Contrast:** UK generates **`85.14%` (`£8,725,129.48`)**, while **Netherlands** (`£283,889.34`, AOV `£3,052.57`) and **Australia** (`£138,103.81`, AOV `£2,466.14`) operate as high-basket wholesale markets.
6. **Operational & Quality Insights:** Cancelled invoices (`'C...'`) total `9,251` rows (**`-£893,979.73`**, ~8.72% of valid sales); **Thursday (`£2.13M`) & Tuesday (`£2.09M`)** peak between **10:00–15:00**; Saturday has `0` orders.
7. **Baseline Weekly Forecasting:** On `52` full weeks (`42` train / `10` holdout test), **Holt's Linear Trend** achieved `MAE = £35,690.08`, `RMSE = £45,954.30`, and **`MAPE = 11.79%`** (outperforming Naive `22.05%` and 4-Week MA `21.91%`).

---

## 3. Repository Structure

```text
Retail_Ecommerce_Data_Analytics/
├── 01_Dataset/
│   ├── raw/                        # Download target for Online Retail.xlsx (gitignored >20MB)
│   ├── processed/                  # Cleaning summary JSON & reproducible CSV outputs
│   └── DATASET_SOURCE_AND_DOWNLOAD.md
├── 02_Data_Cleaning/               # Audit script, cleaning pipeline, Data Quality Report, Data Dictionary
├── 03_Excel_Analysis/              # 8-sheet Excel workbook (0 formula errors) + COM verification script
├── 04_Python_Analysis/             # Executed Python EDA & Visualization notebook + 6 PNG charts
├── 05_SQL_Analysis/                # 4-table DDL, 32 executed SQL queries & markdown execution report
├── 06_Statistics_EDA/              # Executed Statistics & EDA notebook + 5 PNG charts
├── 07_PowerBI_Dashboard/           # Star Schema generator, Power Query (M), DAX library, 5-page dashboard spec
├── 08_Business_Insights/           # RFM & Forecasting scripts, 12 Business Insights, Forecasting Limitations, 3 charts
├── 09_Project_Documentation/       # Project Proposal, Report Generator, Final PDF & Editable DOCX Reports
├── 10_Interview_Preparation/       # ATS Resume bullets, 2-min & 5-min pitches, 45 Interview Q&A
├── .gitignore
├── FINAL_COMPLETION_CHECKLIST.md
├── PROGRESS.md
├── README.md
└── requirements.txt
```

---

## 4. How to Reproduce Locally

1. **Install dependencies:**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
2. **Download raw dataset:** Follow [01_Dataset/DATASET_SOURCE_AND_DOWNLOAD.md](01_Dataset/DATASET_SOURCE_AND_DOWNLOAD.md) to place `Online Retail.xlsx` into `01_Dataset/raw/`.
3. **Run the pipeline end-to-end:**
   ```powershell
   python 02_Data_Cleaning/01_clean_and_transform.py
   python 03_Excel_Analysis/build_excel_workbook.py
   python 05_SQL_Analysis/build_and_run_sql.py
   python 08_Business_Insights/build_rfm_and_forecasting.py
   python 07_PowerBI_Dashboard/build_powerbi_assets.py
   python 09_Project_Documentation/generate_final_reports.py
   ```
4. **Power BI Desktop:** Open `PBIDesktop.exe`, import the 4 tables generated in `07_PowerBI_Dashboard/powerbi_star_schema/`, apply [02_Star_Schema_and_Data_Model.md](07_PowerBI_Dashboard/02_Star_Schema_and_Data_Model.md), paste [03_DAX_Measures_Library.dax](07_PowerBI_Dashboard/03_DAX_Measures_Library.dax), and assemble the 5 pages from [04_PowerBI_5Page_Dashboard_Spec.md](07_PowerBI_Dashboard/04_PowerBI_5Page_Dashboard_Spec.md).

---

## 5. Key Deliverables Index
- **Final Reports:** [PDF Report](09_Project_Documentation/Retail_Ecommerce_Analytics_Final_Report.pdf) | [Editable Word DOCX](09_Project_Documentation/Retail_Ecommerce_Analytics_Final_Report.docx)
- **Excel Workbook:** [Retail_Ecommerce_Sales_Analysis.xlsx](03_Excel_Analysis/Retail_Ecommerce_Sales_Analysis.xlsx)
- **Python Notebooks:** [Python EDA & Visualization](04_Python_Analysis/01_Python_Data_Analysis_and_Visualization.ipynb) | [Statistics & EDA](06_Statistics_EDA/01_Statistics_and_Exploratory_Data_Analysis.ipynb)
- **SQL Outputs:** [32 Executed SQL Queries Report](05_SQL_Analysis/03_SQL_Execution_Results_Report.md) | [SQL Scripts](05_SQL_Analysis/02_business_analytics_queries.sql)
- **Insights & Career Prep:** [12 Business Insights](08_Business_Insights/01_Business_Insights_and_Recommendations.md) | [Resume & Pitches](10_Interview_Preparation/01_Resume_and_Project_Pitches.md) | [45 Interview Q&A](10_Interview_Preparation/02_Interview_Questions_and_Answers.md)
