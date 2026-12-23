"""
Modules 3 & 4: Comprehensive Data Quality Audit, Cleaning & Feature Engineering
Reads:  01_Dataset/raw/Online Retail.xlsx (immutable)
Writes: 01_Dataset/processed/online_retail_cleaned.csv
        01_Dataset/processed/online_retail_customers_cleaned.csv
        01_Dataset/processed/cancelled_transactions.csv
        01_Dataset/processed/cleaning_summary.json
"""
import json
import re
from pathlib import Path
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_PATH = BASE_DIR / "01_Dataset" / "raw" / "Online Retail.xlsx"
PROC_DIR = BASE_DIR / "01_Dataset" / "processed"
PROC_DIR.mkdir(parents=True, exist_ok=True)


def categorize_product(desc: str) -> str:
    """Transparent keyword-based category derivation (since raw data lacks native Category)."""
    d = str(desc).upper()
    if any(k in d for k in ["LIGHT", "LANTERN", "CANDLE", "HOLDER", "LAMP", "TEALIGHT", "T-LIGHT"]):
        return "Lighting & Candles"
    if any(k in d for k in ["BAG", "LUNCH", "PURSE", "WALLET", "TOTE", "POUCH", "UMBRELLA", "SCARF", "JEWELLERY", "NECKLACE", "BRACELET"]):
        return "Bags & Accessories"
    if any(k in d for k in ["MUG", "CUP", "PLATE", "BOWL", "CAKE", "TEAPOT", "KITCHEN", "SPOON", "FORK", "JAR", "TIN", "BOTTLE", "CUTLERY", "GLASS", "TRAY", "APRON", "COASTER"]):
        return "Kitchen & Dining"
    if any(k in d for k in ["CHRISTMAS", "XMAS", "EASTER", "HALLOWEEN", "VALENTINE", "PARTY", "BUNTING", "GARLAND", "GIFT", "WRAP", "RIBBON", "ORNAMENT", "TREE", "SANTA"]):
        return "Seasonal & Party Gifts"
    if any(k in d for k in ["CARD", "NOTEBOOK", "PEN", "PENCIL", "PAPER", "STICKER", "BOOK", "DIARY", "TAG", "ENVELOPE", "WRAP", "TAPE", "JOURNAL"]):
        return "Stationery & Paper"
    if any(k in d for k in ["TOY", "DOLL", "GAME", "PUZZLE", "KID", "CHILDREN", "PLAY", "TEDDY", "BALL", "CHALK", "MONEY BOX"]):
        return "Kids & Toys"
    if any(k in d for k in ["GARDEN", "PLANT", "POT", "SEED", "BIRD", "OUTDOOR", "KNEELER", "WATERING", "FLOWER"]):
        return "Garden & Outdoor"
    if any(k in d for k in ["SIGN", "FRAME", "CLOCK", "CUSHION", "DOORMAT", "MIRROR", "HOOK", "BOX", "BASKET", "HEART", "HANGING", "WALL", "CABINET", "VASE"]):
        return "Home & Decor"
    return "Other Gifts & Novelties"


def assign_region(country: str) -> str:
    if country == "United Kingdom":
        return "United Kingdom"
    europe = {
        "Germany", "France", "EIRE", "Spain", "Netherlands", "Belgium", "Switzerland",
        "Portugal", "Norway", "Italy", "Channel Islands", "Finland", "Cyprus",
        "Sweden", "Austria", "Denmark", "Poland", "Greece", "Iceland", "Malta",
        "Czech Republic", "Lithuania", "European Community"
    }
    if country in europe:
        return "Europe (Excl. UK)"
    return "Rest of World"


def main():
    print("1. Loading raw dataset...")
    df_raw = pd.read_excel(RAW_PATH, sheet_name="Online Retail", dtype={"InvoiceNo": str, "StockCode": str})
    raw_rows = len(df_raw)
    raw_cols = df_raw.shape[1]

    # Audit metrics on raw
    raw_missing_desc = int(df_raw["Description"].isna().sum())
    raw_missing_cust = int(df_raw["CustomerID"].isna().sum())
    raw_exact_dups = int(df_raw.duplicated().sum())

    # Step 1: Trim strings & normalize whitespace
    df = df_raw.copy()
    df["InvoiceNo"] = df["InvoiceNo"].astype(str).str.strip()
    df["StockCode"] = df["StockCode"].astype(str).str.strip()
    df["Country"] = df["Country"].astype(str).str.strip()
    df["Description"] = (
        df["Description"]
        .where(df["Description"].notna(), np.nan)
        .astype(str)
        .str.strip()
        .str.replace(r"\s+", " ", regex=True)
    )
    df.loc[df["Description"].isin(["nan", "None", ""]), "Description"] = np.nan

    # Step 2: Remove exact duplicates
    df_nodup = df.drop_duplicates().copy()
    removed_dups = len(df) - len(df_nodup)

    # Step 3: Extract & separate Cancellations ('C...') and Debt Adjustments ('A...')
    cancel_mask = df_nodup["InvoiceNo"].str.upper().str.startswith("C")
    adjust_mask = df_nodup["InvoiceNo"].str.upper().str.startswith("A")
    df_cancelled = df_nodup[cancel_mask].copy()
    df_cancelled["TotalRevenue"] = (df_cancelled["Quantity"] * df_cancelled["UnitPrice"]).round(2)
    df_cancelled.to_csv(PROC_DIR / "cancelled_transactions.csv", index=False)

    df_valid_inv = df_nodup[~(cancel_mask | adjust_mask)].copy()
    removed_cancellations = int(cancel_mask.sum())
    removed_adjustments = int(adjust_mask.sum())

    # Step 4: Remove non-positive Quantity (Quantity <= 0)
    qty_invalid_mask = df_valid_inv["Quantity"] <= 0
    removed_qty_le_0 = int(qty_invalid_mask.sum())
    df_pos_qty = df_valid_inv[~qty_invalid_mask].copy()

    # Step 5: Remove non-positive UnitPrice (UnitPrice <= 0)
    price_invalid_mask = df_pos_qty["UnitPrice"] <= 0
    removed_price_le_0 = int(price_invalid_mask.sum())
    df_pos_price = df_pos_qty[~price_invalid_mask].copy()

    # Step 6: Remove non-product administrative / fee StockCodes
    admin_codes = {
        "POST", "DOT", "M", "C2", "D", "S", "BANK CHARGES",
        "AMAZONFEE", "CRUK", "B", "PADS"
    }
    admin_mask = df_pos_price["StockCode"].str.upper().isin(admin_codes)
    excluded_admin_rows = int(admin_mask.sum())
    excluded_admin_rev = float((df_pos_price.loc[admin_mask, "Quantity"] * df_pos_price.loc[admin_mask, "UnitPrice"]).sum())
    df_prod = df_pos_price[~admin_mask].copy()

    # Step 7: Standardize Description per StockCode (most frequent clean description)
    valid_desc = df_prod.dropna(subset=["Description"])
    canonical_desc = (
        valid_desc.groupby(["StockCode", "Description"])
        .size()
        .reset_index(name="cnt")
        .sort_values(["StockCode", "cnt"], ascending=[True, False])
        .drop_duplicates("StockCode")
        .set_index("StockCode")["Description"]
        .to_dict()
    )
    df_prod["Description"] = df_prod["StockCode"].map(canonical_desc).fillna(df_prod["Description"])
    still_missing_desc = int(df_prod["Description"].isna().sum())
    df_prod = df_prod.dropna(subset=["Description"]).copy()

    # Remove rows where Description is purely noise like '?' or 'check'
    noise_desc_mask = df_prod["Description"].str.match(r"^[\?\.\*\-\s]+$")
    removed_noise_desc = int(noise_desc_mask.sum())
    df_prod = df_prod[~noise_desc_mask].copy()

    # Step 8: Clean CustomerID & CustomerType
    df_prod["IsRegisteredCustomer"] = df_prod["CustomerID"].notna().astype(int)
    df_prod["CustomerType"] = np.where(df_prod["IsRegisteredCustomer"] == 1, "Registered", "Guest")
    df_prod["CustomerID_Clean"] = (
        df_prod["CustomerID"]
        .dropna()
        .astype(int)
        .astype(str)
    )
    df_prod["CustomerID"] = df_prod["CustomerID_Clean"].fillna("GUEST")
    df_prod = df_prod.drop(columns=["CustomerID_Clean"])

    # Step 9: Feature Engineering
    df_prod["TotalRevenue"] = (df_prod["Quantity"] * df_prod["UnitPrice"]).round(2)
    df_prod["InvoiceDate"] = pd.to_datetime(df_prod["InvoiceDate"])
    df_prod["InvoiceDateOnly"] = df_prod["InvoiceDate"].dt.strftime("%Y-%m-%d")
    df_prod["InvoiceYear"] = df_prod["InvoiceDate"].dt.year
    df_prod["InvoiceMonth"] = df_prod["InvoiceDate"].dt.month
    df_prod["YearMonth"] = df_prod["InvoiceDate"].dt.strftime("%Y-%m")
    df_prod["DayOfWeek"] = df_prod["InvoiceDate"].dt.dayofweek  # 0=Mon, 6=Sun
    df_prod["DayName"] = df_prod["InvoiceDate"].dt.day_name()
    df_prod["HourOfDay"] = df_prod["InvoiceDate"].dt.hour
    df_prod["IsPartialMonth"] = (df_prod["YearMonth"] == "2011-12").astype(int)
    df_prod["ProductCategory"] = df_prod["Description"].apply(categorize_product)
    df_prod["Region"] = df_prod["Country"].apply(assign_region)

    # Outlier detection (IQR on TotalRevenue)
    q1 = df_prod["TotalRevenue"].quantile(0.25)
    q3 = df_prod["TotalRevenue"].quantile(0.75)
    iqr = q3 - q1
    upper_iqr = q3 + 1.5 * iqr
    df_prod["IsRevenueOutlier_IQR"] = (df_prod["TotalRevenue"] > upper_iqr).astype(int)

    # Sort chronologically
    df_prod = df_prod.sort_values(["InvoiceDate", "InvoiceNo", "StockCode"]).reset_index(drop=True)

    # Save master cleaned CSV & registered-customers subset CSV
    clean_csv = PROC_DIR / "online_retail_cleaned.csv"
    cust_csv = PROC_DIR / "online_retail_customers_cleaned.csv"
    df_prod.to_csv(clean_csv, index=False)
    df_cust = df_prod[df_prod["IsRegisteredCustomer"] == 1].copy()
    df_cust.to_csv(cust_csv, index=False)

    # Compute verified summary metrics
    total_rev_all = float(df_prod["TotalRevenue"].sum())
    total_orders_all = int(df_prod["InvoiceNo"].nunique())
    aov_all = total_rev_all / total_orders_all

    total_rev_cust = float(df_cust["TotalRevenue"].sum())
    total_orders_cust = int(df_cust["InvoiceNo"].nunique())
    unique_customers = int(df_cust["CustomerID"].nunique())
    aov_cust = total_rev_cust / total_orders_cust

    summary = {
        "raw_rows": raw_rows,
        "raw_cols": raw_cols,
        "raw_missing_description": raw_missing_desc,
        "raw_missing_customer_id": raw_missing_cust,
        "raw_exact_duplicates": raw_exact_dups,
        "waterfall": {
            "01_raw_rows": raw_rows,
            "02_after_exact_dedup": len(df_nodup),
            "02_removed_exact_dups": removed_dups,
            "03_removed_cancellations_C": removed_cancellations,
            "03_removed_adjustments_A": removed_adjustments,
            "04_removed_quantity_le_0": removed_qty_le_0,
            "05_removed_unitprice_le_0": removed_price_le_0,
            "06_removed_admin_stockcodes": excluded_admin_rows,
            "06_excluded_admin_revenue_gbp": round(excluded_admin_rev, 2),
            "07_removed_missing_or_noise_desc": still_missing_desc + removed_noise_desc,
            "08_final_cleaned_rows_all": len(df_prod),
            "09_final_cleaned_rows_registered_customers": len(df_cust),
            "cancelled_rows_saved": len(df_cancelled),
            "cancelled_gross_value_gbp": round(float(df_cancelled["TotalRevenue"].sum()), 2),
        },
        "kpis_all_valid_sales": {
            "total_rows": len(df_prod),
            "total_cols": df_prod.shape[1],
            "total_revenue_gbp": round(total_rev_all, 2),
            "total_orders": total_orders_all,
            "total_units_sold": int(df_prod["Quantity"].sum()),
            "average_order_value_gbp": round(aov_all, 2),
            "unique_products_stockcode": int(df_prod["StockCode"].nunique()),
            "unique_countries": int(df_prod["Country"].nunique()),
            "guest_rows": int((df_prod["IsRegisteredCustomer"] == 0).sum()),
            "guest_revenue_gbp": round(float(df_prod.loc[df_prod["IsRegisteredCustomer"] == 0, "TotalRevenue"].sum()), 2),
        },
        "kpis_registered_customers": {
            "total_rows": len(df_cust),
            "total_revenue_gbp": round(total_rev_cust, 2),
            "total_orders": total_orders_cust,
            "unique_customers": unique_customers,
            "average_order_value_gbp": round(aov_cust, 2),
            "total_units_sold": int(df_cust["Quantity"].sum()),
        },
        "iqr_outlier_stats": {
            "q1_gbp": round(float(q1), 2),
            "q3_gbp": round(float(q3), 2),
            "iqr_gbp": round(float(iqr), 2),
            "upper_fence_gbp": round(float(upper_iqr), 2),
            "outlier_row_count": int(df_prod["IsRevenueOutlier_IQR"].sum()),
            "outlier_pct": round(100.0 * df_prod["IsRevenueOutlier_IQR"].mean(), 2),
        }
    }

    with open(PROC_DIR / "cleaning_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print("\n=== CLEANING COMPLETE ===")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
