# Initial Data Dictionary (Raw Dataset)

**Source File:** `01_Dataset/raw/Online Retail.xlsx`  
**Sheet:** `Online Retail`  
**Granularity:** One row = one product line item inside an invoice (`InvoiceNo` + `StockCode` line item).

| # | Column Name | Raw Data Type | Expected Clean Type | Business Definition | Example Values | Known Data Quality Observations |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `InvoiceNo` | `object` (string) | `VARCHAR(20)` / `string` | Unique 6-digit identifier per customer order/invoice. Invoices starting with `'C'` indicate cancelled transactions. | `536365`, `C536379` | 0 nulls; contains cancellation invoices (`C...`) and possible accounting adjustments (`A...`). |
| 2 | `StockCode` | `object` (string) | `VARCHAR(20)` / `string` | Unique 5-digit product/SKU code (sometimes with a trailing letter indicating variant, e.g., color). | `85123A`, `71053` | 0 nulls; includes non-product administrative codes such as `POST` (postage), `D` (discount), `DOT`, `M` (manual), `BANK CHARGES`. |
| 3 | `Description` | `object` (string) | `VARCHAR(255)` / `string` | Human-readable product item name. | `WHITE HANGING HEART T-LIGHT HOLDER` | 1,454 missing values; occasional extra whitespace or administrative notes (`?`, `damaged`, `check`). |
| 4 | `Quantity` | `int64` | `INTEGER` | Units of the product purchased (or returned) in that line item. | `6`, `8`, `-1` | Range `-80,995` to `80,995`; negative values correspond to cancellations/returns/inventory write-offs. |
| 5 | `InvoiceDate` | `datetime64` | `TIMESTAMP` / `DATETIME` | Exact date and time when the invoice was generated. | `2010-12-01 08:26:00` | 0 nulls; spans `2010-12-01` to `2011-12-09` (note: Dec 2011 is partial — 9 days only). |
| 6 | `UnitPrice` | `float64` | `DECIMAL(12,2)` | Price of a single unit of the product in British Pounds Sterling (£). | `2.55`, `3.39` | Range `-11,062.06` to `38,970.00`; contains zero prices (free items/errors) and negative prices (bad debt adjustments). |
| 7 | `CustomerID` | `float64` | `INTEGER` / `VARCHAR(10)` | Unique 5-digit identifier assigned to each registered customer. | `17850` | 135,080 missing (~24.93%) — stored as `float64` in raw read due to `NaN`s. |
| 8 | `Country` | `str` | `VARCHAR(100)` / `string` | Country where the customer resides / order was billed. | `United Kingdom`, `France` | 0 nulls; 38 distinct values including `'Unspecified'` and `'European Community'`. |

---

> **Note:** In **Module 3 (Data Understanding, Quality Audit & Cleaning)**, we will run a full audit on missing values, exact duplicates, `'C'` cancellations, negative/zero `UnitPrice` & `Quantity`, non-product `StockCode`s, and outliers, and expand this dictionary with our cleaned & derived columns (such as `TotalPrice`, `YearMonth`, and `ProductCategory`).
