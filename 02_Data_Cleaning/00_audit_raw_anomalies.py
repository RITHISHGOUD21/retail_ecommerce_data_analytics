"""
Module 3: Raw Data Quality Audit Script
Reads 01_Dataset/raw/Online Retail.xlsx (read-only) and prints detailed anomaly counts
so cleaning rules in Module 4 are 100% evidence-based and transparent.
"""
import json
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_PATH = BASE_DIR / "01_Dataset" / "raw" / "Online Retail.xlsx"

print("Loading raw Excel file (this may take ~25-40 seconds)...")
df = pd.read_excel(RAW_PATH, sheet_name="Online Retail", dtype={"InvoiceNo": str, "StockCode": str})

print(f"Raw Shape: {df.shape}")
print(f"Exact Duplicate Rows: {df.duplicated().sum()}")

# Normalize strings for inspection
inv = df["InvoiceNo"].astype(str).str.strip()
stk = df["StockCode"].astype(str).str.strip()

c_cancel = inv.str.upper().str.startswith("C")
a_adjust = inv.str.upper().str.startswith("A")
qty_le_0 = df["Quantity"] <= 0
price_le_0 = df["UnitPrice"] <= 0
price_lt_0 = df["UnitPrice"] < 0
null_desc = df["Description"].isna()
null_cust = df["CustomerID"].isna()

print(f"Invoices starting with 'C' (Cancellations): {c_cancel.sum()}")
print(f"Invoices starting with 'A' (Debt/Adjustments): {a_adjust.sum()}")
print(f"Quantity <= 0: {qty_le_0.sum()}")
print(f"UnitPrice <= 0: {price_le_0.sum()} (strictly < 0: {price_lt_0.sum()})")
print(f"Missing Description: {null_desc.sum()}")
print(f"Missing CustomerID: {null_cust.sum()}")

# Check non-standard StockCodes (not starting with 5 digits)
non_std_mask = ~stk.str.match(r"^\d{5}[A-Za-z]*$")
non_std_codes = df.loc[non_std_mask, ["StockCode", "Description"]].drop_duplicates()
print(f"\nNon-standard StockCode rows: {non_std_mask.sum()}, unique codes: {stk[non_std_mask].nunique()}")
print(stk[non_std_mask].value_counts().head(25).to_string())

# Check StockCodes mapped to multiple Descriptions
desc_per_code = df.dropna(subset=["Description"]).groupby("StockCode")["Description"].nunique()
multi_desc_codes = desc_per_code[desc_per_code > 1]
print(f"\nStockCodes with >1 distinct Description: {len(multi_desc_codes)}")

# Check Country values
print("\nCountry counts (bottom 10 + special):")
print(df["Country"].value_counts().tail(15).to_string())
