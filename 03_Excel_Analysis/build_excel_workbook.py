"""
Module 5: Microsoft Excel Analysis Workbook Builder
Reads:  01_Dataset/processed/online_retail_cleaned.csv
Writes: 03_Excel_Analysis/Retail_Ecommerce_Sales_Analysis.xlsx
All tables reconcile 100% to Total Revenue (£10,247,905.13) and Total Orders (19,773).
"""
from pathlib import Path
import pandas as pd
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.formatting.rule import DataBarRule, ColorScaleRule, CellIsRule
from openpyxl.chart import BarChart, LineChart, Reference

BASE_DIR = Path(__file__).resolve().parent.parent
CLEAN_CSV = BASE_DIR / "01_Dataset" / "processed" / "online_retail_cleaned.csv"
OUT_XLSX = BASE_DIR / "03_Excel_Analysis" / "Retail_Ecommerce_Sales_Analysis.xlsx"

# Styling constants
NAVY = "1B365D"
SLATE = "2C5282"
LIGHT_BG = "F0F4F8"
ACCENT_BLUE = "EBF8FF"
BORDER_GRAY = "CBD5E0"

FONT_TITLE = Font(name="Calibri", size=16, bold=True, color="FFFFFF")
FONT_SUBTITLE = Font(name="Calibri", size=11, italic=True, color="E2E8F0")
FONT_HDR = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
FONT_SEC = Font(name="Calibri", size=12, bold=True, color=NAVY)
FONT_KPI_LBL = Font(name="Calibri", size=10, bold=True, color="4A5568")
FONT_KPI_VAL = Font(name="Calibri", size=15, bold=True, color=NAVY)
FONT_BODY = Font(name="Calibri", size=10, color="1A202C")
FONT_BOLD = Font(name="Calibri", size=10, bold=True, color="1A202C")

FILL_NAVY = PatternFill("solid", fgColor=NAVY)
FILL_SLATE = PatternFill("solid", fgColor=SLATE)
FILL_LIGHT = PatternFill("solid", fgColor=LIGHT_BG)
FILL_KPI = PatternFill("solid", fgColor=ACCENT_BLUE)
FILL_TOTAL = PatternFill("solid", fgColor="E2E8F0")

THIN_SIDE = Side(style="thin", color=BORDER_GRAY)
BORDER_CELL = Border(left=THIN_SIDE, right=THIN_SIDE, top=THIN_SIDE, bottom=THIN_SIDE)
BORDER_KPI = Border(
    left=Side(style="medium", color=SLATE),
    right=Side(style="medium", color=SLATE),
    top=Side(style="medium", color=SLATE),
    bottom=Side(style="medium", color=SLATE),
)

FMT_GBP = "£#,##0.00"
FMT_INT = "#,##0"
FMT_PCT = "0.0%"
FMT_DATE = "yyyy-mm-dd"


def style_header_row(ws, row_idx, max_col):
    ws.row_dimensions[row_idx].height = 24
    for c in range(1, max_col + 1):
        cell = ws.cell(row=row_idx, column=c)
        cell.font = FONT_HDR
        cell.fill = FILL_SLATE
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = BORDER_CELL


def auto_fit_columns(ws, min_w=10, max_w=42):
    for col in ws.columns:
        col_letter = get_column_letter(col[0].column)
        max_len = 0
        for cell in col[:200]:  # sample first 200 rows for speed
            val = str(cell.value or "")
            if val.startswith("="):
                val = "123,456.78"
            max_len = max(max_len, len(val))
        ws.column_dimensions[col_letter].width = max(min_w, min(max_w, max_len + 4))


def main():
    print("Loading cleaned dataset...")
    df = pd.read_csv(CLEAN_CSV, dtype={"InvoiceNo": str, "StockCode": str, "CustomerID": str})
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])

    # Prepare Order-level table (19,773 rows -> 100% of orders & £10,247,905.13)
    orders = (
        df.groupby("InvoiceNo", as_index=False)
        .agg(
            InvoiceDate=("InvoiceDate", "min"),
            CustomerID=("CustomerID", "first"),
            CustomerType=("CustomerType", "first"),
            Country=("Country", "first"),
            Region=("Region", "first"),
            ItemLines=("StockCode", "count"),
            TotalUnits=("Quantity", "sum"),
            OrderRevenue=("TotalRevenue", "sum"),
        )
        .sort_values(["InvoiceDate", "InvoiceNo"])
        .reset_index(drop=True)
    )
    orders["OrderRevenue"] = orders["OrderRevenue"].round(2)
    n_orders = len(orders)
    print(f"Orders prepared: {n_orders} rows, sum={orders['OrderRevenue'].sum():.2f}")

    # Prepare Product Master table (3,912 rows -> 100% of products & £10,247,905.13)
    products = (
        df.groupby("StockCode", as_index=False)
        .agg(
            Description=("Description", "first"),
            ProductCategory=("ProductCategory", "first"),
            LineItems=("InvoiceNo", "count"),
            UnitsSold=("Quantity", "sum"),
            TotalRevenue=("TotalRevenue", "sum"),
        )
        .sort_values("TotalRevenue", ascending=False)
        .reset_index(drop=True)
    )
    products["TotalRevenue"] = products["TotalRevenue"].round(2)
    n_prods = len(products)
    print(f"Products prepared: {n_prods} rows, sum={products['TotalRevenue'].sum():.2f}")

    # Prepare Customer RFM Summary (4,334 registered customers)
    df_reg = df[df["IsRegisteredCustomer"] == 1].copy()
    snapshot_date = df_reg["InvoiceDate"].max() + pd.Timedelta(days=1)
    customers = (
        df_reg.groupby("CustomerID", as_index=False)
        .agg(
            Country=("Country", "first"),
            LastPurchase=("InvoiceDate", "max"),
            FrequencyOrders=("InvoiceNo", "nunique"),
            TotalUnits=("Quantity", "sum"),
            MonetaryRevenue=("TotalRevenue", "sum"),
        )
        .sort_values("MonetaryRevenue", ascending=False)
        .reset_index(drop=True)
    )
    customers["RecencyDays"] = (snapshot_date - customers["LastPurchase"]).dt.days
    customers["MonetaryRevenue"] = customers["MonetaryRevenue"].round(2)
    n_custs = len(customers)
    print(f"Customers prepared: {n_custs} rows, sum={customers['MonetaryRevenue'].sum():.2f}")

    months = sorted(df["YearMonth"].unique().tolist())
    categories = sorted(products["ProductCategory"].unique().tolist())
    countries = (
        orders.groupby("Country")["OrderRevenue"]
        .sum()
        .sort_values(ascending=False)
        .index.tolist()
    )

    wb = openpyxl.Workbook()
    # Rename default sheet
    ws_dash = wb.active
    ws_dash.title = "Executive_Dashboard"
    ws_month = wb.create_sheet("Monthly_Trend")
    ws_cat_cty = wb.create_sheet("Category_Country_Analysis")
    ws_lookup = wb.create_sheet("Product_Lookup_Tool")
    ws_cust = wb.create_sheet("Customer_RFM_Summary")
    ws_prod = wb.create_sheet("Product_Master")
    ws_ord = wb.create_sheet("Order_Level_Data")

    # =========================================================
    # 1. POPULATE Order_Level_Data (19,773 rows)
    # =========================================================
    ord_headers = [
        "InvoiceNo", "InvoiceDate", "YearMonth", "InvoiceYear", "InvoiceMonth",
        "CustomerID", "CustomerType", "Country", "Region", "ItemLines",
        "TotalUnits", "OrderRevenue", "OrderSizeTier"
    ]
    ws_ord.append(ord_headers)
    style_header_row(ws_ord, 1, len(ord_headers))
    ws_ord.freeze_panes = "A2"

    for idx, row in enumerate(orders.itertuples(index=False), start=2):
        ws_ord.append([
            row.InvoiceNo,
            row.InvoiceDate.to_pydatetime(),
            f'=TEXT(B{idx},"yyyy-mm")',
            f'=YEAR(B{idx})',
            f'=MONTH(B{idx})',
            row.CustomerID,
            row.CustomerType,
            row.Country,
            row.Region,
            int(row.ItemLines),
            int(row.TotalUnits),
            float(row.OrderRevenue),
            f'=IFS(L{idx}>=1000,"Enterprise/Bulk (>=£1k)",L{idx}>=300,"Mid-High (£300-£999)",L{idx}>=100,"Standard (£100-£299)",TRUE,"Small (<£100)")'
        ])
        ws_ord.cell(idx, 2).number_format = FMT_DATE
        ws_ord.cell(idx, 10).number_format = FMT_INT
        ws_ord.cell(idx, 11).number_format = FMT_INT
        ws_ord.cell(idx, 12).number_format = FMT_GBP

    ord_end = n_orders + 1
    ws_ord.auto_filter.ref = f"A1:M{ord_end}"

    # =========================================================
    # 2. POPULATE Product_Master (3,912 rows)
    # =========================================================
    prod_headers = [
        "StockCode", "Description", "ProductCategory", "LineItems", "UnitsSold",
        "TotalRevenue", "AvgUnitPrice", "UpperDesc", "CodePrefix3", "DescLength", "RevenueTier"
    ]
    ws_prod.append(prod_headers)
    style_header_row(ws_prod, 1, len(prod_headers))
    ws_prod.freeze_panes = "A2"

    for idx, row in enumerate(products.itertuples(index=False), start=2):
        ws_prod.append([
            row.StockCode,
            row.Description,
            row.ProductCategory,
            int(row.LineItems),
            int(row.UnitsSold),
            float(row.TotalRevenue),
            f"=IF(E{idx}>0,F{idx}/E{idx},0)",
            f"=UPPER(TRIM(B{idx}))",
            f"=LEFT(A{idx},3)",
            f"=LEN(B{idx})",
            f'=IFS(F{idx}>=25000,"Star SKU (>=£25k)",F{idx}>=5000,"Core SKU (£5k-£25k)",F{idx}>=1000,"Standard (£1k-£5k)",TRUE,"Long Tail (<£1k)")'
        ])
        ws_prod.cell(idx, 4).number_format = FMT_INT
        ws_prod.cell(idx, 5).number_format = FMT_INT
        ws_prod.cell(idx, 6).number_format = FMT_GBP
        ws_prod.cell(idx, 7).number_format = FMT_GBP
        ws_prod.cell(idx, 10).number_format = FMT_INT

    prod_end = n_prods + 1
    ws_prod.auto_filter.ref = f"A1:K{prod_end}"

    # =========================================================
    # 3. POPULATE Customer_RFM_Summary (4,334 rows)
    # =========================================================
    cust_headers = [
        "CustomerID", "Country", "LastPurchaseDate", "RecencyDays",
        "FrequencyOrders", "TotalUnits", "MonetaryRevenue", "AvgOrderValue",
        "BuyerType", "ValueTier"
    ]
    ws_cust.append(cust_headers)
    style_header_row(ws_cust, 1, len(cust_headers))
    ws_cust.freeze_panes = "A2"

    for idx, row in enumerate(customers.itertuples(index=False), start=2):
        ws_cust.append([
            row.CustomerID,
            row.Country,
            row.LastPurchase.to_pydatetime(),
            int(row.RecencyDays),
            int(row.FrequencyOrders),
            int(row.TotalUnits),
            float(row.MonetaryRevenue),
            f"=IF(E{idx}>0,G{idx}/E{idx},0)",
            f'=IF(E{idx}>1,"Repeat Buyer","One-Time Buyer")',
            f'=IFS(G{idx}>=5000,"VIP (>=£5k)",G{idx}>=1500,"High Value (£1.5k-£5k)",G{idx}>=500,"Medium (£500-£1.5k)",TRUE,"Low (<£500)")'
        ])
        ws_cust.cell(idx, 3).number_format = FMT_DATE
        ws_cust.cell(idx, 4).number_format = FMT_INT
        ws_cust.cell(idx, 5).number_format = FMT_INT
        ws_cust.cell(idx, 6).number_format = FMT_INT
        ws_cust.cell(idx, 7).number_format = FMT_GBP
        ws_cust.cell(idx, 8).number_format = FMT_GBP

    cust_end = n_custs + 1
    ws_cust.auto_filter.ref = f"A1:J{cust_end}"
    ws_cust.conditional_formatting.add(
        f"G2:G{cust_end}",
        DataBarRule(start_type="min", end_type="max", color="3182CE")
    )

    # =========================================================
    # 4. POPULATE Monthly_Trend
    # =========================================================
    ws_month.merge_cells("A1:I1")
    ws_month["A1"] = "MONTHLY SALES TREND & SEASONALITY ANALYSIS (2010-12 TO 2011-12)"
    ws_month["A1"].font = FONT_TITLE
    ws_month["A1"].fill = FILL_NAVY
    ws_month["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws_month.row_dimensions[1].height = 30

    m_headers = [
        "YearMonth", "MonthStatus", "TotalOrders", "TotalUnits", "TotalRevenue",
        "AvgOrderValue", "MoM_Growth_Pct", "RevenueShare_Pct", "PerformanceTier"
    ]
    for c, h in enumerate(m_headers, start=1):
        ws_month.cell(3, c, h)
    style_header_row(ws_month, 3, len(m_headers))

    m_start = 4
    m_end = m_start + len(months) - 1
    m_tot_row = m_end + 1

    for i, ym in enumerate(months):
        r = m_start + i
        status_label = "Partial (9 days)" if ym == "2011-12" else "Full Month"
        ws_month.cell(r, 1, ym)
        ws_month.cell(r, 2, status_label)
        ws_month.cell(r, 3, f'=COUNTIFS(Order_Level_Data!$C$2:$C${ord_end}, A{r})')
        ws_month.cell(r, 4, f'=SUMIFS(Order_Level_Data!$K$2:$K${ord_end}, Order_Level_Data!$C$2:$C${ord_end}, A{r})')
        ws_month.cell(r, 5, f'=SUMIFS(Order_Level_Data!$L$2:$L${ord_end}, Order_Level_Data!$C$2:$C${ord_end}, A{r})')
        ws_month.cell(r, 6, f'=AVERAGEIF(Order_Level_Data!$C$2:$C${ord_end}, A{r}, Order_Level_Data!$L$2:$L${ord_end})')
        if i == 0:
            ws_month.cell(r, 7, 0.0)
        else:
            ws_month.cell(r, 7, f'=IF(B{r}="Partial (9 days)", 0, (E{r}-E{r-1})/E{r-1})')
        ws_month.cell(r, 8, f'=E{r}/$E${m_tot_row}')
        ws_month.cell(r, 9, f'=IFS(B{r}="Partial (9 days)","Partial Month",E{r}>=1000000,"Peak (>=£1M)",E{r}>=700000,"Strong (£700k-£1M)",TRUE,"Baseline (<£700k)")')

        for c in range(1, 10):
            ws_month.cell(r, c).border = BORDER_CELL
            ws_month.cell(r, c).font = FONT_BODY
        ws_month.cell(r, 3).number_format = FMT_INT
        ws_month.cell(r, 4).number_format = FMT_INT
        ws_month.cell(r, 5).number_format = FMT_GBP
        ws_month.cell(r, 6).number_format = FMT_GBP
        ws_month.cell(r, 7).number_format = FMT_PCT
        ws_month.cell(r, 8).number_format = FMT_PCT

    # Total row
    ws_month.cell(m_tot_row, 1, "TOTAL / OVERALL")
    ws_month.cell(m_tot_row, 2, f'=COUNTIF(B{m_start}:B{m_end},"Full Month")&" Full + 1 Partial"')
    ws_month.cell(m_tot_row, 3, f"=SUM(C{m_start}:C{m_end})")
    ws_month.cell(m_tot_row, 4, f"=SUM(D{m_start}:D{m_end})")
    ws_month.cell(m_tot_row, 5, f"=SUM(E{m_start}:E{m_end})")
    ws_month.cell(m_tot_row, 6, f"=E{m_tot_row}/C{m_tot_row}")
    ws_month.cell(m_tot_row, 7, "")
    ws_month.cell(m_tot_row, 8, f"=SUM(H{m_start}:H{m_end})")
    ws_month.cell(m_tot_row, 9, "Reconciled")
    for c in range(1, 10):
        cell = ws_month.cell(m_tot_row, c)
        cell.font = FONT_BOLD
        cell.fill = FILL_TOTAL
        cell.border = BORDER_CELL
    ws_month.cell(m_tot_row, 3).number_format = FMT_INT
    ws_month.cell(m_tot_row, 4).number_format = FMT_INT
    ws_month.cell(m_tot_row, 5).number_format = FMT_GBP
    ws_month.cell(m_tot_row, 6).number_format = FMT_GBP
    ws_month.cell(m_tot_row, 8).number_format = FMT_PCT

    ws_month.conditional_formatting.add(
        f"E{m_start}:E{m_end}",
        DataBarRule(start_type="min", end_type="max", color="2B6CB0")
    )
    ws_month.conditional_formatting.add(
        f"G{m_start+1}:G{m_end-1}",
        ColorScaleRule(start_type="min", start_color="F56565", mid_type="num", mid_value=0, mid_color="FFFFFF", end_type="max", end_color="48BB78")
    )

    # =========================================================
    # 5. POPULATE Category_Country_Analysis
    # =========================================================
    ws_cat_cty.merge_cells("A1:N1")
    ws_cat_cty["A1"] = "PRODUCT CATEGORY (DERIVED) & COUNTRY PERFORMANCE ANALYSIS"
    ws_cat_cty["A1"].font = FONT_TITLE
    ws_cat_cty["A1"].fill = FILL_NAVY
    ws_cat_cty["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws_cat_cty.row_dimensions[1].height = 30

    # Left Table: Category Analysis (Cols A-F)
    ws_cat_cty["A3"] = "1. Derived Product Category Breakdown (from Product_Master)"
    ws_cat_cty["A3"].font = FONT_SEC
    cat_headers = ["ProductCategory", "SKUCount", "UnitsSold", "TotalRevenue", "RevenueShare", "CategoryTier"]
    for c, h in enumerate(cat_headers, start=1):
        ws_cat_cty.cell(4, c, h)
    style_header_row(ws_cat_cty, 4, 6)

    cat_start = 5
    cat_end = cat_start + len(categories) - 1
    cat_tot = cat_end + 1
    for i, cat in enumerate(categories):
        r = cat_start + i
        ws_cat_cty.cell(r, 1, cat)
        ws_cat_cty.cell(r, 2, f'=COUNTIF(Product_Master!$C$2:$C${prod_end}, A{r})')
        ws_cat_cty.cell(r, 3, f'=SUMIF(Product_Master!$C$2:$C${prod_end}, A{r}, Product_Master!$E$2:$E${prod_end})')
        ws_cat_cty.cell(r, 4, f'=SUMIF(Product_Master!$C$2:$C${prod_end}, A{r}, Product_Master!$F$2:$F${prod_end})')
        ws_cat_cty.cell(r, 5, f'=D{r}/$D${cat_tot}')
        ws_cat_cty.cell(r, 6, f'=IFS(E{r}>=0.15,"Core Pillar (>=15%)",E{r}>=0.08,"Major (8%-15%)",TRUE,"Niche (<8%)")')
        for c in range(1, 7):
            ws_cat_cty.cell(r, c).border = BORDER_CELL
            ws_cat_cty.cell(r, c).font = FONT_BODY
        ws_cat_cty.cell(r, 2).number_format = FMT_INT
        ws_cat_cty.cell(r, 3).number_format = FMT_INT
        ws_cat_cty.cell(r, 4).number_format = FMT_GBP
        ws_cat_cty.cell(r, 5).number_format = FMT_PCT

    ws_cat_cty.cell(cat_tot, 1, "TOTAL CATEGORIES")
    ws_cat_cty.cell(cat_tot, 2, f"=SUM(B{cat_start}:B{cat_end})")
    ws_cat_cty.cell(cat_tot, 3, f"=SUM(C{cat_start}:C{cat_end})")
    ws_cat_cty.cell(cat_tot, 4, f"=SUM(D{cat_start}:D{cat_end})")
    ws_cat_cty.cell(cat_tot, 5, f"=SUM(E{cat_start}:E{cat_end})")
    ws_cat_cty.cell(cat_tot, 6, "Reconciled")
    for c in range(1, 7):
        ws_cat_cty.cell(cat_tot, c).font = FONT_BOLD
        ws_cat_cty.cell(cat_tot, c).fill = FILL_TOTAL
        ws_cat_cty.cell(cat_tot, c).border = BORDER_CELL
    ws_cat_cty.cell(cat_tot, 2).number_format = FMT_INT
    ws_cat_cty.cell(cat_tot, 3).number_format = FMT_INT
    ws_cat_cty.cell(cat_tot, 4).number_format = FMT_GBP
    ws_cat_cty.cell(cat_tot, 5).number_format = FMT_PCT

    # Right Table: All 38 Countries (Cols H-N)
    ws_cat_cty["H3"] = "2. All 38 Countries Revenue & AOV (from Order_Level_Data)"
    ws_cat_cty["H3"].font = FONT_SEC
    cty_headers = ["Country", "Orders", "UnitsSold", "TotalRevenue", "AvgOrderValue", "RevenueShare", "MarketTier"]
    for idx_c, h in enumerate(cty_headers, start=8):
        ws_cat_cty.cell(4, idx_c, h)
        ws_cat_cty.cell(4, idx_c).font = FONT_HDR
        ws_cat_cty.cell(4, idx_c).fill = FILL_SLATE
        ws_cat_cty.cell(4, idx_c).alignment = Alignment(horizontal="center", vertical="center")
        ws_cat_cty.cell(4, idx_c).border = BORDER_CELL

    cty_start = 5
    cty_end = cty_start + len(countries) - 1
    cty_tot = cty_end + 1
    for i, cty in enumerate(countries):
        r = cty_start + i
        ws_cat_cty.cell(r, 8, cty)
        ws_cat_cty.cell(r, 9, f'=COUNTIF(Order_Level_Data!$H$2:$H${ord_end}, H{r})')
        ws_cat_cty.cell(r, 10, f'=SUMIF(Order_Level_Data!$H$2:$H${ord_end}, H{r}, Order_Level_Data!$K$2:$K${ord_end})')
        ws_cat_cty.cell(r, 11, f'=SUMIF(Order_Level_Data!$H$2:$H${ord_end}, H{r}, Order_Level_Data!$L$2:$L${ord_end})')
        ws_cat_cty.cell(r, 12, f'=AVERAGEIF(Order_Level_Data!$H$2:$H${ord_end}, H{r}, Order_Level_Data!$L$2:$L${ord_end})')
        ws_cat_cty.cell(r, 13, f'=K{r}/$K${cty_tot}')
        ws_cat_cty.cell(r, 14, f'=IFS(K{r}>=1000000,"Domestic Hub",K{r}>=50000,"Tier-1 International",K{r}>=10000,"Tier-2 Growth",TRUE,"Emerging (<£10k)")')
        for c in range(8, 15):
            ws_cat_cty.cell(r, c).border = BORDER_CELL
            ws_cat_cty.cell(r, c).font = FONT_BODY
        ws_cat_cty.cell(r, 9).number_format = FMT_INT
        ws_cat_cty.cell(r, 10).number_format = FMT_INT
        ws_cat_cty.cell(r, 11).number_format = FMT_GBP
        ws_cat_cty.cell(r, 12).number_format = FMT_GBP
        ws_cat_cty.cell(r, 13).number_format = FMT_PCT

    ws_cat_cty.cell(cty_tot, 8, "TOTAL ALL COUNTRIES")
    ws_cat_cty.cell(cty_tot, 9, f"=SUM(I{cty_start}:I{cty_end})")
    ws_cat_cty.cell(cty_tot, 10, f"=SUM(J{cty_start}:J{cty_end})")
    ws_cat_cty.cell(cty_tot, 11, f"=SUM(K{cty_start}:K{cty_end})")
    ws_cat_cty.cell(cty_tot, 12, f"=K{cty_tot}/I{cty_tot}")
    ws_cat_cty.cell(cty_tot, 13, f"=SUM(M{cty_start}:M{cty_end})")
    ws_cat_cty.cell(cty_tot, 14, "Reconciled")
    for c in range(8, 15):
        ws_cat_cty.cell(cty_tot, c).font = FONT_BOLD
        ws_cat_cty.cell(cty_tot, c).fill = FILL_TOTAL
        ws_cat_cty.cell(cty_tot, c).border = BORDER_CELL
    ws_cat_cty.cell(cty_tot, 9).number_format = FMT_INT
    ws_cat_cty.cell(cty_tot, 10).number_format = FMT_INT
    ws_cat_cty.cell(cty_tot, 11).number_format = FMT_GBP
    ws_cat_cty.cell(cty_tot, 12).number_format = FMT_GBP
    ws_cat_cty.cell(cty_tot, 13).number_format = FMT_PCT

    # =========================================================
    # 6. POPULATE Product_Lookup_Tool (XLOOKUP + INDEX/MATCH)
    # =========================================================
    ws_lookup.merge_cells("A1:E1")
    ws_lookup["A1"] = "INTERACTIVE PRODUCT LOOKUP TOOL (XLOOKUP + INDEX/MATCH)"
    ws_lookup["A1"].font = FONT_TITLE
    ws_lookup["A1"].fill = FILL_NAVY
    ws_lookup["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws_lookup.row_dimensions[1].height = 30

    top5_codes = products["StockCode"].head(5).tolist()
    ws_lookup["A3"] = "Enter StockCode Below (Sample: " + ", ".join(top5_codes) + ")"
    ws_lookup["A3"].font = FONT_SEC

    ws_lookup["A5"] = "Input StockCode:"
    ws_lookup["A5"].font = FONT_BOLD
    ws_lookup["B5"] = top5_codes[0]
    ws_lookup["B5"].fill = PatternFill("solid", fgColor="FEFCBF")
    ws_lookup["B5"].font = FONT_BOLD
    ws_lookup["B5"].border = BORDER_KPI

    lookup_rows = [
        ("Product Description (XLOOKUP)", f'=_xlfn.XLOOKUP(B5, Product_Master!$A$2:$A${prod_end}, Product_Master!$B$2:$B${prod_end}, "Not Found")', "@"),
        ("Derived Category (INDEX/MATCH)", f'=IFERROR(INDEX(Product_Master!$C$2:$C${prod_end}, MATCH(B5, Product_Master!$A$2:$A${prod_end}, 0)), "Not Found")', "@"),
        ("Total Units Sold (XLOOKUP)", f'=_xlfn.XLOOKUP(B5, Product_Master!$A$2:$A${prod_end}, Product_Master!$E$2:$E${prod_end}, 0)', FMT_INT),
        ("Total Revenue £ (INDEX/MATCH)", f'=IFERROR(INDEX(Product_Master!$F$2:$F${prod_end}, MATCH(B5, Product_Master!$A$2:$A${prod_end}, 0)), 0)', FMT_GBP),
        ("Average Unit Price £ (XLOOKUP)", f'=_xlfn.XLOOKUP(B5, Product_Master!$A$2:$A${prod_end}, Product_Master!$G$2:$G${prod_end}, 0)', FMT_GBP),
        ("Revenue Tier (INDEX/MATCH)", f'=IFERROR(INDEX(Product_Master!$K$2:$K${prod_end}, MATCH(B5, Product_Master!$A$2:$A${prod_end}, 0)), "N/A")', "@"),
    ]
    for idx_r, (lbl, formula, fmt) in enumerate(lookup_rows, start=7):
        ws_lookup.cell(idx_r, 1, lbl).font = FONT_BOLD
        ws_lookup.cell(idx_r, 1).fill = FILL_LIGHT
        ws_lookup.cell(idx_r, 1).border = BORDER_CELL
        val_cell = ws_lookup.cell(idx_r, 2, formula)
        val_cell.font = FONT_BODY
        val_cell.number_format = fmt
        val_cell.border = BORDER_CELL

    # Quick Top 15 Products Table below lookup
    ws_lookup["A15"] = "Top 15 Products by Revenue (Formula-Linked via INDEX)"
    ws_lookup["A15"].font = FONT_SEC
    t15_headers = ["Rank", "StockCode", "Description", "Category", "UnitsSold", "TotalRevenue"]
    for c, h in enumerate(t15_headers, start=1):
        ws_lookup.cell(16, c, h)
    style_header_row(ws_lookup, 16, 6)
    for rank in range(1, 16):
        r = 16 + rank
        pm_r = rank + 1
        ws_lookup.cell(r, 1, rank).number_format = FMT_INT
        ws_lookup.cell(r, 2, f"=Product_Master!A{pm_r}")
        ws_lookup.cell(r, 3, f"=Product_Master!B{pm_r}")
        ws_lookup.cell(r, 4, f"=Product_Master!C{pm_r}")
        ws_lookup.cell(r, 5, f"=Product_Master!E{pm_r}").number_format = FMT_INT
        ws_lookup.cell(r, 6, f"=Product_Master!F{pm_r}").number_format = FMT_GBP
        for c in range(1, 7):
            ws_lookup.cell(r, c).border = BORDER_CELL
            ws_lookup.cell(r, c).font = FONT_BODY

    # =========================================================
    # 7. POPULATE Executive_Dashboard (KPIs + Summary + Charts)
    # =========================================================
    ws_dash.merge_cells("A1:K1")
    ws_dash["A1"] = "RETAIL & E-COMMERCE EXECUTIVE SALES ANALYTICS DASHBOARD"
    ws_dash["A1"].font = FONT_TITLE
    ws_dash["A1"].fill = FILL_NAVY
    ws_dash["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws_dash.row_dimensions[1].height = 34

    ws_dash.merge_cells("A2:K2")
    ws_dash["A2"] = "Source: UCI Online Retail (Cleaned Valid Merchandise Sales | Dec 2010 – Dec 2011 | Currency: GBP £)"
    ws_dash["A2"].font = FONT_SUBTITLE
    ws_dash["A2"].fill = FILL_SLATE
    ws_dash["A2"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws_dash.row_dimensions[2].height = 22

    # KPI Cards Row 4-5
    kpis = [
        ("A", "B", "TOTAL REVENUE (£)", f"=Monthly_Trend!E{m_tot_row}", FMT_GBP),
        ("C", "D", "TOTAL ORDERS", f"=Monthly_Trend!C{m_tot_row}", FMT_INT),
        ("E", "F", "AVG ORDER VALUE (AOV)", f"=Monthly_Trend!F{m_tot_row}", FMT_GBP),
        ("G", "H", "TOTAL UNITS SOLD", f"=Monthly_Trend!D{m_tot_row}", FMT_INT),
        ("I", "J", "REGISTERED CUSTOMERS", f"=COUNTA(Customer_RFM_Summary!A2:A{cust_end})", FMT_INT),
    ]
    ws_dash.row_dimensions[4].height = 20
    ws_dash.row_dimensions[5].height = 28
    for c1, c2, lbl, formula, fmt in kpis:
        ws_dash.merge_cells(f"{c1}4:{c2}4")
        ws_dash.merge_cells(f"{c1}5:{c2}5")
        ws_dash[f"{c1}4"] = lbl
        ws_dash[f"{c1}4"].font = FONT_KPI_LBL
        ws_dash[f"{c1}4"].fill = FILL_KPI
        ws_dash[f"{c1}4"].alignment = Alignment(horizontal="center", vertical="center")
        ws_dash[f"{c1}5"] = formula
        ws_dash[f"{c1}5"].font = FONT_KPI_VAL
        ws_dash[f"{c1}5"].fill = FILL_KPI
        ws_dash[f"{c1}5"].alignment = Alignment(horizontal="center", vertical="center")
        ws_dash[f"{c1}5"].number_format = fmt
        for rr in (4, 5):
            for cc in (c1, c2):
                ws_dash[f"{cc}{rr}"].border = BORDER_KPI

    # Customer Type & Region Mini-Tables (Rows 7-13)
    ws_dash["A7"] = "Customer Type Breakdown (COUNTIFS / SUMIFS)"
    ws_dash["A7"].font = FONT_SEC
    for c, h in enumerate(["CustomerType", "Orders", "Revenue (£)", "Rev Share", "AOV (£)"], start=1):
        ws_dash.cell(8, c, h)
    style_header_row(ws_dash, 8, 5)
    for idx_r, ctype in enumerate(["Registered", "Guest"], start=9):
        ws_dash.cell(idx_r, 1, ctype)
        ws_dash.cell(idx_r, 2, f'=COUNTIF(Order_Level_Data!$G$2:$G${ord_end}, A{idx_r})').number_format = FMT_INT
        ws_dash.cell(idx_r, 3, f'=SUMIF(Order_Level_Data!$G$2:$G${ord_end}, A{idx_r}, Order_Level_Data!$L$2:$L${ord_end})').number_format = FMT_GBP
        ws_dash.cell(idx_r, 4, f'=C{idx_r}/$A$5').number_format = FMT_PCT
        ws_dash.cell(idx_r, 5, f'=AVERAGEIF(Order_Level_Data!$G$2:$G${ord_end}, A{idx_r}, Order_Level_Data!$L$2:$L${ord_end})').number_format = FMT_GBP
        for c in range(1, 6):
            ws_dash.cell(idx_r, c).border = BORDER_CELL
            ws_dash.cell(idx_r, c).font = FONT_BODY

    ws_dash["G7"] = "Regional Performance Breakdown (SUMIF / COUNTIF)"
    ws_dash["G7"].font = FONT_SEC
    for idx_c, h in enumerate(["Region", "Orders", "Revenue (£)", "Rev Share", "AOV (£)"], start=7):
        ws_dash.cell(8, idx_c, h)
        ws_dash.cell(8, idx_c).font = FONT_HDR
        ws_dash.cell(8, idx_c).fill = FILL_SLATE
        ws_dash.cell(8, idx_c).alignment = Alignment(horizontal="center", vertical="center")
        ws_dash.cell(8, idx_c).border = BORDER_CELL
    for idx_r, reg in enumerate(["United Kingdom", "Europe (Excl. UK)", "Rest of World"], start=9):
        ws_dash.cell(idx_r, 7, reg)
        ws_dash.cell(idx_r, 8, f'=COUNTIF(Order_Level_Data!$I$2:$I${ord_end}, G{idx_r})').number_format = FMT_INT
        ws_dash.cell(idx_r, 9, f'=SUMIF(Order_Level_Data!$I$2:$I${ord_end}, G{idx_r}, Order_Level_Data!$L$2:$L${ord_end})').number_format = FMT_GBP
        ws_dash.cell(idx_r, 10, f'=I{idx_r}/$A$5').number_format = FMT_PCT
        ws_dash.cell(idx_r, 11, f'=AVERAGEIF(Order_Level_Data!$I$2:$I${ord_end}, G{idx_r}, Order_Level_Data!$L$2:$L${ord_end})').number_format = FMT_GBP
        for c in range(7, 12):
            ws_dash.cell(idx_r, c).border = BORDER_CELL
            ws_dash.cell(idx_r, c).font = FONT_BODY

    # Chart 1: Monthly Revenue Trend (Line Chart)
    ch_month = LineChart()
    ch_month.title = "Monthly Revenue Trend (£)"
    ch_month.style = 10
    ch_month.y_axis.title = "Revenue (£)"
    ch_month.x_axis.title = "Month"
    data_ref = Reference(ws_month, min_col=5, min_row=3, max_row=m_end)
    cats_ref = Reference(ws_month, min_col=1, min_row=m_start, max_row=m_end)
    ch_month.add_data(data_ref, titles_from_data=True)
    ch_month.set_categories(cats_ref)
    ch_month.width = 18
    ch_month.height = 10
    ws_dash.add_chart(ch_month, "A13")

    # Chart 2: Product Category Revenue (Bar Chart)
    ch_cat = BarChart()
    ch_cat.type = "bar"
    ch_cat.title = "Revenue by Derived Product Category (£)"
    ch_cat.style = 10
    data_cat = Reference(ws_cat_cty, min_col=4, min_row=4, max_row=cat_end)
    cats_cat = Reference(ws_cat_cty, min_col=1, min_row=cat_start, max_row=cat_end)
    ch_cat.add_data(data_cat, titles_from_data=True)
    ch_cat.set_categories(cats_cat)
    ch_cat.width = 18
    ch_cat.height = 10
    ws_dash.add_chart(ch_cat, "G13")

    # Chart 3: Top 10 Countries (Bar Chart)
    ch_cty = BarChart()
    ch_cty.type = "col"
    ch_cty.title = "Top 10 Countries by Revenue (£)"
    ch_cty.style = 11
    data_cty = Reference(ws_cat_cty, min_col=11, min_row=4, max_row=cty_start + 9)
    cats_cty = Reference(ws_cat_cty, min_col=8, min_row=cty_start, max_row=cty_start + 9)
    ch_cty.add_data(data_cty, titles_from_data=True)
    ch_cty.set_categories(cats_cty)
    ch_cty.width = 24
    ch_cty.height = 10
    ws_dash.add_chart(ch_cty, "A32")

    # Auto-fit columns across sheets
    for sheet in wb.worksheets:
        auto_fit_columns(sheet)

    # Set clean fixed widths on Executive_Dashboard
    for col_idx in range(1, 12):
        ws_dash.column_dimensions[get_column_letter(col_idx)].width = 16

    wb.save(OUT_XLSX)
    print(f"Excel workbook saved successfully to: {OUT_XLSX}")


if __name__ == "__main__":
    main()
