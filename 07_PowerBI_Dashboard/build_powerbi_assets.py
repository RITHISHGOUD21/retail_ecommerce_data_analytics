"""
Module 11: Power BI Star Schema Dataset Generator
Builds clean, Star-Schema-ready CSV tables inside 07_PowerBI_Dashboard/powerbi_star_schema/
so Power BI Desktop can load Dim_Date, Dim_Customer, Dim_Product, and Fact_Sales directly.
"""
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
CLEAN_CSV = BASE_DIR / "01_Dataset" / "processed" / "online_retail_cleaned.csv"
RFM_CSV = BASE_DIR / "08_Business_Insights" / "rfm_customer_segments.csv"
PBI_DIR = BASE_DIR / "07_PowerBI_Dashboard" / "powerbi_star_schema"
PBI_DIR.mkdir(parents=True, exist_ok=True)


def main():
    print("Loading cleaned dataset for Power BI Star Schema export...")
    df = pd.read_csv(
        CLEAN_CSV,
        dtype={"InvoiceNo": str, "StockCode": str, "CustomerID": str},
        parse_dates=["InvoiceDate"]
    )
    # Power BI VertiPaq is case-insensitive on text keys; normalize StockCode to uppercase
    df["StockCode"] = df["StockCode"].str.upper()

    # 1. Dim_Date (contiguous calendar table from 2010-12-01 to 2011-12-10)
    date_range = pd.date_range("2010-12-01", "2011-12-10", freq="D")
    dim_date = pd.DataFrame({"DateKey": date_range.strftime("%Y-%m-%d")})
    dim_date["Date"] = date_range
    dim_date["Year"] = date_range.year
    dim_date["Quarter"] = "Q" + date_range.quarter.astype(str)
    dim_date["MonthNum"] = date_range.month
    dim_date["MonthName"] = date_range.strftime("%b")
    dim_date["YearMonth"] = date_range.strftime("%Y-%m")
    dim_date["DayOfWeekNum"] = date_range.dayofweek + 1
    dim_date["DayName"] = date_range.strftime("%A")
    dim_date["IsWeekend"] = date_range.dayofweek.isin([5, 6]).astype(int)
    dim_date["IsPartialMonth"] = (dim_date["YearMonth"] == "2011-12").astype(int)
    dim_date.to_csv(PBI_DIR / "Dim_Date.csv", index=False)

    # 2. Dim_Product
    dim_product = (
        df.groupby("StockCode", as_index=False)
        .agg(
            Description=("Description", "first"),
            ProductCategory=("ProductCategory", "first"),
        )
    )
    dim_product.to_csv(PBI_DIR / "Dim_Product.csv", index=False)

    # 3. Dim_Customer (enriched with RFM_Segment where registered)
    dim_customer = (
        df.groupby("CustomerID", as_index=False)
        .agg(
            CustomerType=("CustomerType", "first"),
            IsRegisteredCustomer=("IsRegisteredCustomer", "first"),
            Country=("Country", "first"),
            Region=("Region", "first"),
        )
    )
    if RFM_CSV.exists():
        rfm = pd.read_csv(RFM_CSV, dtype={"CustomerID": str})[["CustomerID", "RecencyDays", "Frequency", "Monetary", "Segment"]]
        dim_customer = dim_customer.merge(rfm, on="CustomerID", how="left")
        dim_customer["Segment"] = dim_customer["Segment"].fillna("Guest / Unregistered")
    else:
        dim_customer["Segment"] = "Guest / Unregistered"
    dim_customer.to_csv(PBI_DIR / "Dim_Customer.csv", index=False)

    # 4. Fact_Sales
    fact_sales = df[[
        "InvoiceNo", "StockCode", "CustomerID", "InvoiceDateOnly",
        "InvoiceDate", "YearMonth", "HourOfDay", "Country", "Region",
        "Quantity", "UnitPrice", "TotalRevenue", "IsRevenueOutlier_IQR"
    ]].rename(columns={"InvoiceDateOnly": "DateKey"})
    fact_sales.to_csv(PBI_DIR / "Fact_Sales.csv", index=False)

    print(
        f"Exported Star Schema tables:\n"
        f"  Dim_Date.csv:     {len(dim_date):,} rows\n"
        f"  Dim_Product.csv:  {len(dim_product):,} rows\n"
        f"  Dim_Customer.csv: {len(dim_customer):,} rows\n"
        f"  Fact_Sales.csv:   {len(fact_sales):,} rows"
    )


if __name__ == "__main__":
    main()
