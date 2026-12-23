"""
Module 14: Professional Project Documentation Generator (DOCX & PDF)
Reads verified outputs across Modules 1-13 and generates:
  - 09_Project_Documentation/Retail_Ecommerce_Analytics_Final_Report.docx
  - 09_Project_Documentation/Retail_Ecommerce_Analytics_Final_Report.pdf
Includes all 20 required sections, tables, embedded verified charts, and page numbers.
"""
import json
from pathlib import Path
import pandas as pd

from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak
)

BASE_DIR = Path(__file__).resolve().parent.parent
DOC_DIR = BASE_DIR / "09_Project_Documentation"
PROC_DIR = BASE_DIR / "01_Dataset" / "processed"
PY_CHARTS = BASE_DIR / "04_Python_Analysis" / "charts"
STAT_CHARTS = BASE_DIR / "06_Statistics_EDA" / "charts"
BI_CHARTS = BASE_DIR / "08_Business_Insights" / "charts"


def load_verified_data():
    with open(PROC_DIR / "cleaning_summary.json", encoding="utf-8") as f:
        clean_sum = json.load(f)
    with open(BASE_DIR / "08_Business_Insights" / "rfm_and_forecast_summary.json", encoding="utf-8") as f:
        rfm_fc = json.load(f)
    monthly = pd.read_csv(BASE_DIR / "04_Python_Analysis" / "summary_monthly_sales.csv")
    category = pd.read_csv(BASE_DIR / "04_Python_Analysis" / "summary_category_sales.csv")
    country = pd.read_csv(BASE_DIR / "04_Python_Analysis" / "summary_country_sales.csv")
    stats_df = pd.read_csv(BASE_DIR / "06_Statistics_EDA" / "descriptive_statistics_summary.csv")
    return clean_sum, rfm_fc, monthly, category, country, stats_df


def add_docx_page_number(run):
    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls('w'))
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls('w'))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls('w'))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls('w'))
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)


def set_cell_bg(cell, hex_color):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def add_docx_table(doc, headers, rows):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr_cells = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr_cells[i].text = str(h)
        set_cell_bg(hdr_cells[i], "1B365D")
        for p in hdr_cells[i].paragraphs:
            for r in p.runs:
                r.font.bold = True
                r.font.size = Pt(9)
                r.font.color.rgb = RGBColor(255, 255, 255)
    for r_idx, row in enumerate(rows):
        row_cells = table.rows[r_idx + 1].cells
        bg = "F7FAFC" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row):
            row_cells[c_idx].text = str(val)
            set_cell_bg(row_cells[c_idx], bg)
            for p in row_cells[c_idx].paragraphs:
                for r in p.runs:
                    r.font.size = Pt(8.5)
    doc.add_paragraph()


def build_docx(clean_sum, rfm_fc, monthly, category, country, stats_df):
    doc = Document()
    for sec in doc.sections:
        sec.top_margin = Inches(0.8)
        sec.bottom_margin = Inches(0.8)
        sec.left_margin = Inches(0.8)
        sec.right_margin = Inches(0.8)
        footer = sec.footer
        fp = footer.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        fp.add_run("Retail & E-Commerce BI and Sales Analytics  |  Page ")
        add_docx_page_number(fp.add_run())

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)

    # 1. COVER PAGE
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(90)
    r1 = p_title.add_run("RETAIL & E-COMMERCE BUSINESS INTELLIGENCE\nAND SALES ANALYTICS")
    r1.font.size = Pt(24)
    r1.font.bold = True
    r1.font.color.rgb = RGBColor(27, 54, 93)

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r2 = p_sub.add_run("\nAn End-to-End Data Analytics Portfolio Project Using Excel, Python, SQL, Statistics, and Power BI")
    r2.font.size = Pt(13)
    r2.font.italic = True
    r2.font.color.rgb = RGBColor(44, 82, 130)

    p_meta = doc.add_paragraph()
    p_meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_meta.paragraph_format.space_before = Pt(60)
    p_meta.add_run(
        "Dataset: UCI Machine Learning Repository — Online Retail (CC BY 4.0)\n"
        "Period Covered: December 1, 2010 – December 9, 2011\n"
        "Tools: Microsoft Excel | Python (Pandas, NumPy, Matplotlib, Seaborn, Statsmodels) | SQLite SQL | Power BI Star Schema\n"
        "Prepared by: B.Tech Data Analyst Portfolio Candidate"
    )
    doc.add_page_break()

    # 2. TABLE OF CONTENTS
    doc.add_heading("Table of Contents", level=1)
    toc_items = [
        "1. Cover Page", "2. Table of Contents", "3. Executive Summary", "4. Business Problem",
        "5. Project Objectives", "6. Dataset Source and Description", "7. Data Dictionary",
        "8. Data Cleaning Methodology", "9. Excel Analysis", "10. Python Analysis",
        "11. Statistical Analysis", "12. SQL Analysis (32 Executed Queries)",
        "13. EDA Visualizations", "14. Power BI Dashboard Architecture",
        "15. Business Insights (12 Evidence-Based Findings)", "16. Strategic Recommendations",
        "17. Forecasting Methodology & Validation", "18. Project Limitations",
        "19. Conclusion", "20. References"
    ]
    for item in toc_items:
        doc.add_paragraph(item, style="List Bullet")
    doc.add_page_break()

    # 3. EXECUTIVE SUMMARY
    doc.add_heading("3. Executive Summary", level=1)
    wf = clean_sum["waterfall"]
    kpis = clean_sum["kpis_all_valid_sales"]
    kreg = clean_sum["kpis_registered_customers"]
    doc.add_paragraph(
        f"This end-to-end analytics project audited and transformed {wf['01_raw_rows']:,} raw transaction records "
        f"from the public UCI Online Retail dataset into a single validated analytical database of {kpis['total_rows']:,} "
        f"valid merchandise line items across {kpis['total_orders']:,} completed orders and {kpis['unique_countries']} countries. "
        f"Across Microsoft Excel, Python, and SQLite SQL, all primary KPIs reconcile 100%:"
    )
    add_docx_table(
        doc,
        ["Core Metric", "All Valid Merchandise Sales", "Registered Customers Subset"],
        [
            ["Total Line Items", f"{kpis['total_rows']:,}", f"{kreg['total_rows']:,}"],
            ["Total Orders (Invoices)", f"{kpis['total_orders']:,}", f"{kreg['total_orders']:,}"],
            ["Total Revenue (GBP)", f"£{kpis['total_revenue_gbp']:,.2f}", f"£{kreg['total_revenue_gbp']:,.2f}"],
            ["Total Units Sold", f"{kpis['total_units_sold']:,}", f"{kreg['total_units_sold']:,}"],
            ["Average Order Value (AOV)", f"£{kpis['average_order_value_gbp']:,.2f}", f"£{kreg['average_order_value_gbp']:,.2f}"],
            ["Unique Registered Customers", f"{kreg['unique_customers']:,} (+ Guest)", f"{kreg['unique_customers']:,}"],
        ]
    )

    # 4. BUSINESS PROBLEM
    doc.add_heading("4. Business Problem", level=1)
    doc.add_paragraph(
        "Raw retail transaction logs frequently suffer from duplicate entries, cancelled invoices, negative inventory write-offs, "
        "missing customer identifiers, and uncategorized SKUs. Without systematic cleaning and multi-tool BI reporting, "
        "leadership lacks clarity on revenue concentration across SKUs/countries, Q4 seasonal staffing needs, repeat customer retention, "
        "and high-value RFM customer segments."
    )

    # 5. PROJECT OBJECTIVES
    doc.add_heading("5. Project Objectives", level=1)
    for obj in [
        "Acquire and validate a genuine public transaction-level retail dataset without modifying raw files.",
        "Build a reproducible cleaning pipeline separating raw data, cancelled transactions, and valid merchandise sales.",
        "Deliver reconciled KPI reporting across Microsoft Excel, Python, SQL, and Power BI Star Schema design.",
        "Execute descriptive statistics, correlation/covariance analysis, RFM segmentation, and baseline weekly forecasting.",
        "Synthesize 12 evidence-based business insights and practical recommendations."
    ]:
        doc.add_paragraph(obj, style="List Bullet")

    # 6. DATASET SOURCE AND DESCRIPTION
    doc.add_heading("6. Dataset Source and Description", level=1)
    doc.add_paragraph(
        "Source: UCI Machine Learning Repository — Online Retail (Dataset ID: 352), donated by Daqing Chen, Sai Liang Sain, "
        "and Kun Guo (2012) under the Creative Commons Attribution 4.0 International (CC BY 4.0) license. "
        "The dataset covers transactions between 2010-12-01 08:26:00 and 2011-12-09 12:50:00 for a UK-based non-store online gift retailer."
    )

    # 7. DATA DICTIONARY
    doc.add_heading("7. Data Dictionary (Key Raw & Engineered Fields)", level=1)
    add_docx_table(
        doc,
        ["Column", "Type", "Origin", "Business Definition"],
        [
            ["InvoiceNo", "VARCHAR(20)", "Raw", "6-digit invoice identifier (cancellations 'C...' & adjustments 'A...' separated)"],
            ["StockCode / Description", "VARCHAR", "Raw/Cleaned", "Unique SKU code & canonicalized product description"],
            ["Quantity / UnitPrice", "INT / DECIMAL", "Raw", "Units sold (>0) and unit price in GBP £ (>0)"],
            ["CustomerID / CustomerType", "VARCHAR", "Cleaned", "5-digit ID or 'GUEST'; Registered vs Guest flag"],
            ["TotalRevenue", "DECIMAL(14,2)", "Derived", "Line-item revenue = Quantity × UnitPrice"],
            ["YearMonth / IsPartialMonth", "VARCHAR / INT", "Derived", "YYYY-MM key; flags 2011-12 (9 days only) as partial"],
            ["ProductCategory / Region", "VARCHAR", "Derived", "Keyword-mapped category (9 groups) & macro region (3 groups)"],
            ["IsRevenueOutlier_IQR", "INT", "Derived", "1 if TotalRevenue > £38.40 (Q3 + 1.5×IQR wholesale bulk flag)"],
        ]
    )

    # 8. DATA CLEANING METHODOLOGY
    doc.add_heading("8. Data Cleaning Methodology", level=1)
    add_docx_table(
        doc,
        ["Cleaning Step", "Rows Removed", "Rows Remaining", "Notes"],
        [
            ["Raw Excel Loaded", "—", f"{wf['01_raw_rows']:,}", "Immutable raw source"],
            ["Exact Duplicate Removal", f"{wf['02_removed_exact_dups']:,}", f"{wf['02_after_exact_dedup']:,}", "POS/export double-logs"],
            ["Cancelled Invoices ('C...')", f"{wf['03_removed_cancellations_C']:,}", "527,390", f"Saved separately (-£893,979.73)"],
            ["Debt Adjustments ('A...')", f"{wf['03_removed_adjustments_A']:,}", "527,387", "Accounting adjustments"],
            ["Quantity <= 0 Write-offs", f"{wf['04_removed_quantity_le_0']:,}", "526,051", "Damaged/lost inventory logs"],
            ["UnitPrice <= 0 Errors", f"{wf['05_removed_unitprice_le_0']:,}", "524,877", "Zero/negative prices"],
            ["Non-Product Admin Codes", f"{wf['06_removed_admin_stockcodes']:,}", f"{wf['08_final_cleaned_rows_all']:,}", f"POST/DOT/M/fees (£{wf['06_excluded_admin_revenue_gbp']:,.2f})"],
        ]
    )

    # 9. EXCEL ANALYSIS
    doc.add_heading("9. Microsoft Excel Analysis", level=1)
    doc.add_paragraph(
        "Workbook: 03_Excel_Analysis/Retail_Ecommerce_Sales_Analysis.xlsx (8 worksheets: Executive_Dashboard, Monthly_Trend, "
        "Category_Country_Analysis, Product_Lookup_Tool, Native_Pivot_Analysis, Customer_RFM_Summary, Product_Master, Order_Level_Data). "
        "All 19,773 orders, 3,912 SKUs, and 4,334 customers are modeled using SUMIFS, COUNTIFS, AVERAGEIF, IF/IFS, XLOOKUP, INDEX/MATCH, "
        "Text/Date functions, Conditional Formatting, and a native PivotTable/PivotChart. Verified via Excel COM automation with 0 formula errors."
    )

    # 10. PYTHON ANALYSIS
    doc.add_heading("10. Python Data Analysis", level=1)
    doc.add_paragraph(
        "Executed notebook: 04_Python_Analysis/01_Python_Data_Analysis_and_Visualization.ipynb. Covers Python fundamentals, "
        "Pandas DataFrames, filtering, grouping, Pareto analysis (825 of 3,912 SKUs = 21.09% generate 80% of revenue), "
        "Repeat vs One-Time Buyer breakdown (2,829 repeat buyers generate £8,110,621.74 or 92.83% of registered revenue), "
        "and hourly/weekday demand profiling."
    )
    cat_rows = [
        [r["ProductCategory"], f"{r['SKUs']:,}", f"{r['UnitsSold']:,}", f"£{r['TotalRevenue']:,.2f}", f"{r['RevenueShare_Pct']:.2f}%"]
        for _, r in category.iterrows()
    ]
    add_docx_table(doc, ["Derived Category", "SKUs", "Units Sold", "Revenue (£)", "Share %"], cat_rows)

    # 11. STATISTICAL ANALYSIS
    doc.add_heading("11. Statistical Analysis", level=1)
    doc.add_paragraph(
        "Executed notebook: 06_Statistics_EDA/01_Statistics_and_Exploratory_Data_Analysis.ipynb. "
        "Order revenue exhibits severe positive skewness (52.88): Mean AOV is £518.28 whereas Median Order Revenue is £302.20 "
        "(IQR = £329.81, P95 = £1,509.34, P99 = £4,408.93). Order TotalUnits strongly correlates with OrderRevenue (Pearson r = 0.8920), "
        "whereas AvgItemPrice shows negligible linear correlation (r = 0.0805)."
    )
    st_rows = [
        [r["Metric"], f"{r['Count']:,}", f"{r['Mean']:,.2f}", f"{r['Median']:,.2f}", f"{r['StdDev']:,.2f}", f"{r['IQR']:,.2f}", f"{r['Skewness']:,.2f}"]
        for _, r in stats_df.iterrows()
    ]
    add_docx_table(doc, ["Metric", "Count", "Mean", "Median", "StdDev", "IQR", "Skewness"], st_rows)

    # 12. SQL ANALYSIS
    doc.add_heading("12. SQL Analysis (32 Executed Queries)", level=1)
    doc.add_paragraph(
        "Populated a 4-table normalized SQLite database (dim_customers, dim_products, fact_orders, fact_order_items) and executed "
        "32 progressive queries (10 Beginner, 12 Intermediate, 10 Advanced) covering JOINs, CASE WHEN, Subqueries, CTEs, "
        "Window Functions (RANK, DENSE_RANK, ROW_NUMBER, LAG, NTILE), Running Totals, Rolling Averages, Pareto 80/20, and Cohort Retention. "
        "Average inter-purchase interval across 12,344 repeat-order gaps is 45.9 days (Query 31)."
    )

    # 13. EDA VISUALIZATIONS
    doc.add_heading("13. EDA Visualizations", level=1)
    chart_list = [
        (PY_CHARTS / "01_monthly_revenue_trend.png", "Figure 1: Monthly Revenue Trend (Highlighting Partial Dec 2011)"),
        (PY_CHARTS / "02_category_revenue_comparison.png", "Figure 2: Revenue by Derived Product Category"),
        (PY_CHARTS / "04_top10_international_countries.png", "Figure 3: Top 10 International Markets (Excluding UK)"),
        (PY_CHARTS / "06_orders_day_hour_heatmap.png", "Figure 4: Order Volume Heatmap by Day of Week & Hour"),
        (STAT_CHARTS / "02_correlation_heatmaps.png", "Figure 5: Pearson & Spearman Order Correlation Heatmaps"),
        (BI_CHARTS / "01_rfm_segment_distribution.png", "Figure 6: RFM Customer Segments — Volume vs. Revenue Share"),
        (BI_CHARTS / "03_weekly_sales_forecast_validation.png", "Figure 7: Weekly Sales Forecast Holdout Validation"),
    ]
    for cpath, caption in chart_list:
        if cpath.exists():
            doc.add_picture(str(cpath), width=Inches(6.3))
            cp = doc.add_paragraph(caption)
            cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
            cp.runs[0].italic = True
            cp.runs[0].font.size = Pt(9)

    # 14. POWER BI DASHBOARD ARCHITECTURE
    doc.add_heading("14. Power BI Dashboard Architecture", level=1)
    doc.add_paragraph(
        "Created a Star Schema export (Dim_Date, Dim_Product, Dim_Customer, Fact_Sales) inside 07_PowerBI_Dashboard/powerbi_star_schema/, "
        "Power Query (M) load scripts, 19+ DAX measures (including DIVIDE, CALCULATE, PREVIOUSMONTH), and a 5-page dashboard layout guide "
        "(Executive Overview, Product & Category, Customer & RFM, Geographical Analysis, Business Performance & Trends). "
        "Note: Because Microsoft does not support programmatically generating binary .pbix files outside Power BI Desktop UI, no synthetic .pbix was created."
    )

    # 15. BUSINESS INSIGHTS
    doc.add_heading("15. Business Insights (12 Evidence-Based Findings)", level=1)
    insights_short = [
        "1. Pareto SKU Concentration: 825 of 3,912 SKUs (21.09%) generate 80% of revenue.",
        "2. Repeat Buyer Engine: 2,829 repeat buyers (65.27%) generate £8,110,621.74 (92.83% of registered revenue; avg LTV £2,866.96 vs £416.35).",
        "3. RFM Champions Dominance: 774 Champions (17.86%) drive £4,773,064.31 (54.63%); 197 At-Risk buyers represent £81,246.02 win-back potential.",
        "4. Q4 Surge: Sep–Nov 2011 generate £3,583,792.28 (34.97% of total revenue), peaking in Nov 2011 at £1,452,115.98.",
        "5. UK Reliance vs Wholesale Exports: UK drives 85.14% (£8.73M, AOV £487.41), while Netherlands (£3,052.57 AOV) & Australia (£2,466.14 AOV) act as B2B hubs.",
        "6. Cancellation Leakage: 9,251 cancelled rows total -£893,979.73 (~8.72% of valid merchandise revenue).",
        "7. Guest Checkout Blind Spot: 1,371 guest orders account for £1,510,677.49 (14.74% of revenue; UK guest AOV £1,121.24).",
        "8. Wholesale Bulk Skew: 41,124 IQR-flagged line items (>£38.40, 7.87% of rows) produce £5,179,673.12 (50.54% of revenue).",
        "9. Category Pillars: Kitchen & Dining (24.39%) and Home & Decor (19.05%) drive 43.44% of total sales.",
        "10. Weekday/Midday Window: Thursday (£2.13M) & Tuesday (£2.09M) lead; 10:00–15:00 peaks at 12:00 PM (3,204 orders); Saturday has 0 orders.",
        "11. Cohort Compounding: Dec 2010–Feb 2011 cohorts generate £6.13M (70.17% of registered revenue).",
        "12. Volume Drives Revenue: TotalUnits vs OrderRevenue r = +0.8920 vs AvgItemPrice r = +0.0805."
    ]
    for ins in insights_short:
        doc.add_paragraph(ins, style="List Bullet")

    # 16. STRATEGIC RECOMMENDATIONS
    doc.add_heading("16. Strategic Recommendations", level=1)
    for rec in [
        "Implement ABC Inventory Buffers protecting the top 825 'Class A' SKUs before late-August Q4 restocking.",
        "Launch automated Day 30–40 second-order email nudges matching the 45.9-day repeat interval.",
        "Assign VIP account management to the 774 Champions and run win-back campaigns for the 197 At-Risk accounts.",
        "Introduce quantity-break pricing tiers (6+, 24+ units) to lift basket units and AOV across Germany/France.",
        "Add post-checkout trade-account registration prompts to capture £1.51M in Guest checkouts.",
        "Audit top cancelled SKUs/accounts in cancelled_transactions.csv to cut avoidable return/entry-error losses."
    ]:
        doc.add_paragraph(rec, style="List Bullet")

    # 17. FORECASTING METHODOLOGY
    doc.add_heading("17. Sales Forecasting Methodology & Validation", level=1)
    fc = rfm_fc["forecasting"]
    doc.add_paragraph(
        f"Because only 12 full months exist (insufficient for multi-year monthly seasonality), forecasting was evaluated on "
        f"{fc['total_full_weeks']} full weeks ({fc['train_weeks']} train weeks: {fc['train_period']}; "
        f"{fc['test_weeks']} holdout test weeks: {fc['test_period']}, excluding partial week {fc['partial_week_excluded']})."
    )
    fc_rows = [[m["Model"], f"£{m['MAE_GBP']:,.2f}", f"£{m['RMSE_GBP']:,.2f}", f"{m['MAPE_Pct']:.2f}%"] for m in fc["model_metrics"]]
    add_docx_table(doc, ["Forecasting Model", "MAE (£)", "RMSE (£)", "MAPE (%)"], fc_rows)

    # 18. PROJECT LIMITATIONS
    doc.add_heading("18. Project Limitations", level=1)
    for lim in [
        "No Cost of Goods Sold (COGS) or expense columns -> profit margin cannot be computed without inventing assumptions.",
        "No shipping/delivery timestamps -> carrier SLA and delivery delay analysis are out of scope.",
        "No native Product Category column -> ProductCategory was engineered transparently via keyword rules.",
        "Partial final month (Dec 2011 ends Dec 9) and single-year history limit long-horizon seasonal forecasting."
    ]:
        doc.add_paragraph(lim, style="List Bullet")

    # 19. CONCLUSION
    doc.add_heading("19. Conclusion", level=1)
    doc.add_paragraph(
        "This project demonstrates a complete, audited, multi-tool analytics workflow—turning 541,909 noisy raw records into "
        "£10,247,905.13 of reconciled revenue intelligence across Excel, Python, SQL, and Power BI design assets, "
        "delivering concrete retention, inventory, and pricing strategies."
    )

    # 20. REFERENCES
    doc.add_heading("20. References", level=1)
    doc.add_paragraph("1. UCI Machine Learning Repository — Online Retail Dataset (ID 352): https://archive.ics.uci.edu/dataset/352/online-retail (CC BY 4.0)")
    doc.add_paragraph("2. Chen, D., Sain, S. L., & Guo, K. (2012). Data mining for the online retail industry: A case study of RFM model-based customer segmentation using data mining. Journal of Database Marketing & Customer Strategy Management, 19(3), 197–208.")

    docx_path = DOC_DIR / "Retail_Ecommerce_Analytics_Final_Report.docx"
    doc.save(docx_path)
    print(f"Saved Word DOCX: {docx_path}")


def build_pdf(clean_sum, rfm_fc, monthly, category, country, stats_df):
    pdf_path = DOC_DIR / "Retail_Ecommerce_Analytics_Final_Report.pdf"
    doc = SimpleDocTemplate(
        str(pdf_path), pagesize=A4,
        leftMargin=0.65 * inch, rightMargin=0.65 * inch,
        topMargin=0.7 * inch, bottomMargin=0.7 * inch
    )
    styles = getSampleStyleSheet()
    s_title = ParagraphStyle("TitleCustom", parent=styles["Title"], fontSize=20, leading=25, textColor=colors.HexColor("#1B365D"), spaceAfter=14)
    s_sub = ParagraphStyle("SubCustom", parent=styles["Normal"], fontSize=11, leading=15, textColor=colors.HexColor("#2C5282"), alignment=1, spaceAfter=18)
    s_h1 = ParagraphStyle("H1Custom", parent=styles["Heading1"], fontSize=14, leading=18, textColor=colors.HexColor("#1B365D"), spaceBefore=12, spaceAfter=6)
    s_body = ParagraphStyle("BodyCustom", parent=styles["Normal"], fontSize=9.5, leading=13.5, spaceAfter=6)
    s_cap = ParagraphStyle("CapCustom", parent=styles["Normal"], fontSize=8.5, leading=11, alignment=1, textColor=colors.HexColor("#4A5568"), spaceAfter=10)

    def make_table(data, col_widths=None):
        t = Table(data, colWidths=col_widths, repeatRows=1)
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1B365D")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F7FAFC")]),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E0")),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        return t

    story = []
    wf = clean_sum["waterfall"]
    kpis = clean_sum["kpis_all_valid_sales"]
    kreg = clean_sum["kpis_registered_customers"]

    # 1. Cover Page
    story.append(Spacer(1, 1.5 * inch))
    story.append(Paragraph("RETAIL & E-COMMERCE BUSINESS INTELLIGENCE AND SALES ANALYTICS", s_title))
    story.append(Paragraph("An End-to-End Data Analytics Project Using Excel, Python, SQL, Statistics, and Power BI", s_sub))
    story.append(Spacer(1, 0.5 * inch))
    story.append(Paragraph(
        "<b>Dataset:</b> UCI Machine Learning Repository — Online Retail (ID 352, CC BY 4.0)<br/>"
        "<b>Timeframe:</b> December 1, 2010 – December 9, 2011<br/>"
        "<b>Tools:</b> Microsoft Excel | Python | SQLite SQL | Statistics | Power BI Star Schema<br/>"
        "<b>Author:</b> B.Tech Data Analyst Portfolio Project", s_sub
    ))
    story.append(PageBreak())

    # 2. Table of Contents
    story.append(Paragraph("Table of Contents", s_h1))
    toc = [
        "1. Cover Page &nbsp;&nbsp;|&nbsp;&nbsp; 2. Table of Contents &nbsp;&nbsp;|&nbsp;&nbsp; 3. Executive Summary",
        "4. Business Problem &nbsp;&nbsp;|&nbsp;&nbsp; 5. Project Objectives &nbsp;&nbsp;|&nbsp;&nbsp; 6. Dataset Source & Description",
        "7. Data Dictionary &nbsp;&nbsp;|&nbsp;&nbsp; 8. Data Cleaning Methodology &nbsp;&nbsp;|&nbsp;&nbsp; 9. Excel Analysis",
        "10. Python Analysis &nbsp;&nbsp;|&nbsp;&nbsp; 11. Statistical Analysis &nbsp;&nbsp;|&nbsp;&nbsp; 12. SQL Analysis (32 Queries)",
        "13. EDA Visualizations &nbsp;&nbsp;|&nbsp;&nbsp; 14. Power BI Architecture &nbsp;&nbsp;|&nbsp;&nbsp; 15. Business Insights (12)",
        "16. Strategic Recommendations &nbsp;&nbsp;|&nbsp;&nbsp; 17. Forecasting Methodology &nbsp;&nbsp;|&nbsp;&nbsp; 18. Limitations",
        "19. Conclusion &nbsp;&nbsp;|&nbsp;&nbsp; 20. References"
    ]
    for line in toc:
        story.append(Paragraph(line, s_body))
    story.append(Spacer(1, 10))

    # 3. Executive Summary
    story.append(Paragraph("3. Executive Summary", s_h1))
    story.append(Paragraph(
        f"Audited {wf['01_raw_rows']:,} raw transaction rows into {kpis['total_rows']:,} valid merchandise line items "
        f"({kpis['total_orders']:,} orders, {kpis['unique_countries']} countries). Core KPIs reconcile 100% across Excel, Python, SQL, and Power BI specs:", s_body
    ))
    story.append(make_table([
        ["Metric", "All Valid Merchandise Sales", "Registered Customers Subset"],
        ["Line Items", f"{kpis['total_rows']:,}", f"{kreg['total_rows']:,}"],
        ["Total Orders", f"{kpis['total_orders']:,}", f"{kreg['total_orders']:,}"],
        ["Total Revenue (GBP)", f"£{kpis['total_revenue_gbp']:,.2f}", f"£{kreg['total_revenue_gbp']:,.2f}"],
        ["Total Units Sold", f"{kpis['total_units_sold']:,}", f"{kreg['total_units_sold']:,}"],
        ["Average Order Value", f"£{kpis['average_order_value_gbp']:,.2f}", f"£{kreg['average_order_value_gbp']:,.2f}"],
        ["Unique Customers", f"{kreg['unique_customers']:,} (+ Guest)", f"{kreg['unique_customers']:,}"],
    ]))

    # 4. Business Problem
    story.append(Paragraph("4. Business Problem", s_h1))
    story.append(Paragraph(
        "Raw retail transaction logs frequently contain exact duplicates, cancelled invoices, negative inventory write-offs, "
        "missing customer IDs, and uncategorized SKUs. Without systematic cleaning and reconciled BI reporting, leadership lacks "
        "visibility into SKU/country concentration, Q4 seasonal staffing requirements, repeat buyer retention, and high-value RFM segments.", s_body
    ))

    # 5. Project Objectives
    story.append(Paragraph("5. Project Objectives", s_h1))
    for obj in [
        "Acquire and validate a genuine public transaction-level retail dataset without altering raw files.",
        "Build a reproducible cleaning workflow separating raw data, cancelled transactions, and valid merchandise sales.",
        "Deliver 100% reconciled KPI reporting across Microsoft Excel, Python, SQL, and Power BI Star Schema specifications.",
        "Execute descriptive statistics, correlation/covariance analysis, RFM customer segmentation, and weekly baseline forecasting.",
        "Synthesize 12 evidence-based business insights and actionable recommendations."
    ]:
        story.append(Paragraph("• " + obj, s_body))

    # 6. Dataset Source and Description
    story.append(Paragraph("6. Dataset Source and Description", s_h1))
    story.append(Paragraph(
        "Source: UCI Machine Learning Repository — Online Retail (Dataset ID: 352), donated by Daqing Chen, Sai Liang Sain, "
        "and Kun Guo (2012) under the Creative Commons Attribution 4.0 International (CC BY 4.0) license. Covers 541,909 raw "
        "line items from 2010-12-01 08:26:00 to 2011-12-09 12:50:00 across 38 countries for a UK-based online gift retailer.", s_body
    ))

    # 7. Data Dictionary
    story.append(Paragraph("7. Data Dictionary", s_h1))
    story.append(make_table([
        ["Column", "Type", "Origin", "Definition"],
        ["InvoiceNo", "VARCHAR(20)", "Raw", "6-digit invoice ID (cancellations 'C...' & 'A...' separated)"],
        ["StockCode / Description", "VARCHAR", "Raw/Clean", "Unique SKU code & canonicalized product description"],
        ["Quantity / UnitPrice", "INT / DEC", "Raw", "Units purchased (>0) and unit price in GBP £ (>0)"],
        ["CustomerID / Type", "VARCHAR", "Cleaned", "5-digit ID or 'GUEST'; Registered vs Guest checkout flag"],
        ["TotalRevenue", "DEC(14,2)", "Derived", "Line-item revenue = Quantity × UnitPrice"],
        ["YearMonth / IsPartialMonth", "VARCHAR/INT", "Derived", "YYYY-MM key; flags 2011-12 (9 days only) as partial"],
        ["ProductCategory / Region", "VARCHAR", "Derived", "Keyword-mapped category (9 groups) & macro region (3 groups)"],
        ["IsRevenueOutlier_IQR", "INT", "Derived", "1 if TotalRevenue > £38.40 (Q3 + 1.5×IQR wholesale flag)"],
    ]))

    # 8. Data Cleaning Methodology
    story.append(Paragraph("8. Data Cleaning Methodology", s_h1))
    story.append(make_table([
        ["Step", "Removed", "Remaining", "Reason"],
        ["Raw Dataset", "—", f"{wf['01_raw_rows']:,}", "Immutable raw Excel file"],
        ["Exact Duplicates", f"{wf['02_removed_exact_dups']:,}", f"{wf['02_after_exact_dedup']:,}", "Double-logged POS/web exports"],
        ["Cancellations ('C...')", f"{wf['03_removed_cancellations_C']:,}", "527,390", "Saved separately (-£893,979.73)"],
        ["Adjustments ('A...')", f"{wf['03_removed_adjustments_A']:,}", "527,387", "Bad debt adjustments"],
        ["Quantity <= 0", f"{wf['04_removed_quantity_le_0']:,}", "526,051", "Write-offs / damaged stock"],
        ["UnitPrice <= 0", f"{wf['05_removed_unitprice_le_0']:,}", "524,877", "Zero/negative price anomalies"],
        ["Admin Codes (POST/M/etc.)", f"{wf['06_removed_admin_stockcodes']:,}", f"{wf['08_final_cleaned_rows_all']:,}", f"Non-merchandise fees (£{wf['06_excluded_admin_revenue_gbp']:,.2f})"],
    ]))

    # 9. Excel Analysis
    story.append(Paragraph("9. Microsoft Excel Analysis", s_h1))
    story.append(Paragraph(
        "Workbook: 03_Excel_Analysis/Retail_Ecommerce_Sales_Analysis.xlsx (8 sheets: Executive_Dashboard, Monthly_Trend, "
        "Category_Country_Analysis, Product_Lookup_Tool, Native_Pivot_Analysis, Customer_RFM_Summary, Product_Master, Order_Level_Data). "
        "Models all 19,773 orders, 3,912 SKUs, and 4,334 customers using SUMIFS, COUNTIFS, AVERAGEIF, IF/IFS, XLOOKUP, INDEX/MATCH, "
        "Text/Date functions, Conditional Formatting, and a native PivotTable/PivotChart. Verified via Excel COM with 0 formula errors.", s_body
    ))

    # 10. Python Analysis
    story.append(Paragraph("10. Python Data Analysis", s_h1))
    story.append(Paragraph(
        "Executed notebook: 04_Python_Analysis/01_Python_Data_Analysis_and_Visualization.ipynb (11/11 code cells, 0 errors). "
        "Covers Pandas ETL, Pareto analysis (825 of 3,912 SKUs = 21.09% generate 80% of revenue), Repeat vs One-Time Buyer LTV "
        "(2,829 repeat buyers drive £8,110,621.74 or 92.83% of registered revenue), and derived category breakdown:", s_body
    ))
    cat_tbl = [["Derived Category", "SKUs", "Units Sold", "Revenue (£)", "Share %"]] + [
        [r["ProductCategory"], f"{r['SKUs']:,}", f"{r['UnitsSold']:,}", f"£{r['TotalRevenue']:,.2f}", f"{r['RevenueShare_Pct']:.2f}%"]
        for _, r in category.iterrows()
    ]
    story.append(make_table(cat_tbl))

    # 11. Statistical Analysis
    story.append(Paragraph("11. Statistical Analysis", s_h1))
    story.append(Paragraph(
        "Executed notebook: 06_Statistics_EDA/01_Statistics_and_Exploratory_Data_Analysis.ipynb (7/7 code cells, 0 errors). "
        "Order revenue is strongly right-skewed (Skewness 52.88; Mean £518.28 vs Median £302.20; IQR £329.81). "
        "Order TotalUnits correlates strongly with OrderRevenue (Pearson r = 0.8920) vs AvgItemPrice (r = 0.0805).", s_body
    ))
    st_tbl = [["Metric", "Count", "Mean", "Median", "StdDev", "IQR", "Skewness"]] + [
        [r["Metric"], f"{r['Count']:,}", f"{r['Mean']:,.2f}", f"{r['Median']:,.2f}", f"{r['StdDev']:,.2f}", f"{r['IQR']:,.2f}", f"{r['Skewness']:,.2f}"]
        for _, r in stats_df.iterrows()
    ]
    story.append(make_table(st_tbl))

    # 12. SQL Analysis
    story.append(Paragraph("12. SQL Analysis (32 Executed Queries)", s_h1))
    story.append(Paragraph(
        "Built a 4-table normalized SQLite database (dim_customers, dim_products, fact_orders, fact_order_items) and executed "
        "32 progressive queries (10 Beginner, 12 Intermediate, 10 Advanced; 32/32 passed, 0 failures) covering JOINs, CASE WHEN, "
        "CTEs, Window Functions (RANK, DENSE_RANK, ROW_NUMBER, LAG, NTILE), Running Totals, Rolling Averages, Pareto 80/20, and "
        "Cohort Retention (average repeat inter-order interval: 45.9 days).", s_body
    ))
    cty_tbl = [["Top 10 Countries", "Orders", "Customers", "Revenue (£)", "Share %", "AOV (£)"]] + [
        [r["Country"], f"{r['Orders']:,}", f"{r['Customers']:,}", f"£{r['TotalRevenue']:,.2f}", f"{r['RevShare_Pct']:.2f}%", f"£{r['AOV']:,.2f}"]
        for _, r in country.head(10).iterrows()
    ]
    story.append(make_table(cty_tbl))
    story.append(PageBreak())

    # 13. Visualizations
    story.append(Paragraph("13. EDA Visualizations", s_h1))
    charts = [
        (PY_CHARTS / "01_monthly_revenue_trend.png", "Figure 1: Monthly Revenue Trend (Dec 2011 Flagged as Partial)"),
        (PY_CHARTS / "02_category_revenue_comparison.png", "Figure 2: Revenue by Derived Product Category"),
        (PY_CHARTS / "04_top10_international_countries.png", "Figure 3: Top 10 International Countries (Excl. UK)"),
        (PY_CHARTS / "06_orders_day_hour_heatmap.png", "Figure 4: Order Volume Heatmap by Day of Week & Hour"),
        (STAT_CHARTS / "02_correlation_heatmaps.png", "Figure 5: Pearson & Spearman Order Correlation Heatmaps"),
        (BI_CHARTS / "01_rfm_segment_distribution.png", "Figure 6: RFM Segmentation — Customers vs Revenue Share"),
        (BI_CHARTS / "03_weekly_sales_forecast_validation.png", "Figure 7: Weekly Holdout Sales Forecast Validation"),
    ]
    for cp, cap in charts:
        if cp.exists():
            story.append(Image(str(cp), width=6.3 * inch, height=2.9 * inch, kind="proportional"))
            story.append(Paragraph(cap, s_cap))

    story.append(PageBreak())

    # 14. Power BI
    story.append(Paragraph("14. Power BI Dashboard Architecture", s_h1))
    story.append(Paragraph(
        "Built a 4-table Star Schema (Dim_Date, Dim_Product, Dim_Customer, Fact_Sales), Power Query (M) scripts, 19+ DAX measures, "
        "and a 5-page dashboard specification (Executive Overview, Product & Category, Customer & RFM, Geographical Analysis, Performance Trends). "
        "Honest Note: Because Power BI Desktop lacks a headless CLI/API to create binary .pbix files automatically, no synthetic .pbix was created; "
        "manual assembly in Power BI Desktop is documented.", s_body
    ))
    rfm_tbl = [["RFM Segment", "Customers", "Share %", "Avg Recency (d)", "Avg Freq", "Revenue (£)", "Rev Share %"]] + [
        [s["Segment"], f"{s['Customers']:,}", f"{s['CustomerShare_Pct']:.2f}%", f"{s['AvgRecencyDays']:.1f}", f"{s['AvgFrequency']:.2f}", f"£{s['TotalRevenue']:,.2f}", f"{s['RevenueShare_Pct']:.2f}%"]
        for s in rfm_fc["rfm"]["segments"]
    ]
    story.append(make_table(rfm_tbl))

    # 15. Business Insights
    story.append(Paragraph("15. Business Insights (12 Evidence-Based Findings)", s_h1))
    for item in [
        "1. Pareto SKUs: 825 of 3,912 SKUs (21.09%) generate 80% of revenue.",
        "2. Repeat Revenue Engine: 2,829 repeat buyers (65.27%) drive 92.83% of registered revenue (£8.11M; avg LTV £2,866.96 vs £416.35).",
        "3. RFM Champions: 774 Champions (17.86%) drive 54.63% (£4.77M); 197 At-Risk accounts hold £81.2k win-back potential.",
        "4. Q4 Surge: Sep–Nov 2011 generate 34.97% (£3.58M) of total sales, peaking in Nov 2011 (£1.45M, 2,751 orders).",
        "5. Geographic Contrast: UK is 85.14% (£8.73M, AOV £487.41), while Netherlands (£3,052.57 AOV) & Australia (£2,466.14 AOV) act as B2B hubs.",
        "6. Cancellation Leakage: 9,251 cancelled rows total -£893,979.73 (~8.72% of valid sales).",
        "7. Guest Checkout Blind Spot: 1,371 guest orders generate £1,510,677.49 (14.74% of revenue; UK guest AOV £1,121.24).",
        "8. Wholesale Skew: 41,124 IQR-flagged line items (>£38.40, 7.87% of rows) produce £5,179,673.12 (50.54% of revenue).",
        "9. Category Pillars: Kitchen & Dining (24.39%) and Home & Decor (19.05%) drive 43.44% of merchandise revenue.",
        "10. Weekday/Midday Window: Thu (£2.13M) & Tue (£2.09M) lead; 10:00–15:00 peaks at 12:00 PM (3,204 orders); Saturday has 0 orders.",
        "11. Cohort Compounding: Dec 2010–Feb 2011 cohorts generate £6.13M (70.17% of registered revenue).",
        "12. Volume Driver: TotalUnits correlates strongly with OrderRevenue (r = +0.8920) vs AvgItemPrice (r = +0.0805)."
    ]:
        story.append(Paragraph("• " + item, s_body))

    # 16. Strategic Recommendations
    story.append(Paragraph("16. Strategic Recommendations", s_h1))
    for rec in [
        "Adopt ABC inventory safety buffers protecting the top 825 'Class A' SKUs ahead of late-August Q4 restocking.",
        "Trigger automated Day 30–40 second-order email nudges aligned with the 45.9-day repeat interval.",
        "Assign VIP account management to the 774 Champions and launch win-back campaigns for the 197 At-Risk accounts.",
        "Introduce quantity-break pricing tiers (6+, 24+ units) to raise units/order and AOV across Germany and France.",
        "Add post-checkout trade-account registration prompts to capture £1.51M in untracked Guest checkouts.",
        "Audit top cancelled SKUs/customers in cancelled_transactions.csv to cut avoidable return/entry-error losses."
    ]:
        story.append(Paragraph("• " + rec, s_body))

    # 17. Forecasting
    story.append(Paragraph("17. Sales Forecasting Methodology & Validation", s_h1))
    fc = rfm_fc["forecasting"]
    story.append(Paragraph(
        f"Because only 12 full months exist, forecasting was evaluated on {fc['total_full_weeks']} full weeks "
        f"({fc['train_weeks']} train weeks: {fc['train_period']}; {fc['test_weeks']} holdout weeks: {fc['test_period']}).", s_body
    ))
    fc_tbl = [["Model", "MAE (£)", "RMSE (£)", "MAPE (%)"]] + [
        [m["Model"], f"£{m['MAE_GBP']:,.2f}", f"£{m['RMSE_GBP']:,.2f}", f"{m['MAPE_Pct']:.2f}%"]
        for m in fc["model_metrics"]
    ]
    story.append(make_table(fc_tbl))

    # 18. Project Limitations
    story.append(Paragraph("18. Project Limitations", s_h1))
    for lim in [
        "No COGS/cost column -> profit margin cannot be computed without inventing assumptions.",
        "No shipping/delivery timestamps -> carrier SLA analysis is out of scope.",
        "No native Category column -> ProductCategory is transparently engineered via keyword rules.",
        "Partial final month (Dec 2011 ends Dec 9) and single-year history limit multi-year seasonal forecasts."
    ]:
        story.append(Paragraph("• " + lim, s_body))

    # 19. Conclusion
    story.append(Paragraph("19. Conclusion", s_h1))
    story.append(Paragraph(
        "This project delivers a complete, audited multi-tool analytics pipeline—transforming 541,909 noisy raw records into "
        "£10,247,905.13 of reconciled revenue intelligence across Excel, Python, SQL, and Power BI Star Schema design.", s_body
    ))

    # 20. References
    story.append(Paragraph("20. References", s_h1))
    story.append(Paragraph(
        "1. UCI Machine Learning Repository — Online Retail Dataset (ID 352, CC BY 4.0): https://archive.ics.uci.edu/dataset/352/online-retail<br/>"
        "2. Chen, D., Sain, S. L., & Guo, K. (2012). Data mining for the online retail industry: A case study of RFM model-based customer segmentation using data mining. Journal of Database Marketing & Customer Strategy Management, 19(3), 197–208.", s_body
    ))

    def add_page_num(canvas, doc_obj):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor("#4A5568"))
        canvas.drawRightString(A4[0] - 0.65 * inch, 0.42 * inch, f"Retail & E-Commerce BI Analytics  |  Page {doc_obj.page}")
        canvas.restoreState()

    doc.build(story, onFirstPage=add_page_num, onLaterPages=add_page_num)
    print(f"Saved PDF: {pdf_path}")


def main():
    clean_sum, rfm_fc, monthly, category, country, stats_df = load_verified_data()
    build_docx(clean_sum, rfm_fc, monthly, category, country, stats_df)
    build_pdf(clean_sum, rfm_fc, monthly, category, country, stats_df)


if __name__ == "__main__":
    main()
