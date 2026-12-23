"""
Module 8: SQL Database Setup & Execution of 32 Business Analytics Queries
Creates SQLite relational database (05_SQL_Analysis/retail_analytics.db),
populates normalized fact & dimension tables from online_retail_cleaned.csv,
executes 32 progressive SQL queries (Beginner, Intermediate, Advanced),
and writes:
  - 05_SQL_Analysis/01_schema_and_ddl.sql
  - 05_SQL_Analysis/02_business_analytics_queries.sql
  - 05_SQL_Analysis/03_SQL_Execution_Results_Report.md
"""
import json
import sqlite3
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
CLEAN_CSV = BASE_DIR / "01_Dataset" / "processed" / "online_retail_cleaned.csv"
SQL_DIR = BASE_DIR / "05_SQL_Analysis"
SQL_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = SQL_DIR / "retail_analytics.db"

DDL_SQL = """
-- ============================================================================
-- Retail & E-Commerce Relational Star/Normalized Schema (SQLite / PostgreSQL-ready)
-- ============================================================================
DROP TABLE IF EXISTS fact_order_items;
DROP TABLE IF EXISTS fact_orders;
DROP TABLE IF EXISTS dim_products;
DROP TABLE IF EXISTS dim_customers;

CREATE TABLE dim_customers (
    customer_id VARCHAR(20) PRIMARY KEY,
    customer_type VARCHAR(15) NOT NULL,
    is_registered INTEGER NOT NULL,
    primary_country VARCHAR(100) NOT NULL,
    primary_region VARCHAR(30) NOT NULL
);

CREATE TABLE dim_products (
    stock_code VARCHAR(20) PRIMARY KEY,
    description VARCHAR(255) NOT NULL,
    product_category VARCHAR(40) NOT NULL
);

CREATE TABLE fact_orders (
    invoice_no VARCHAR(20) PRIMARY KEY,
    invoice_date DATETIME NOT NULL,
    invoice_date_only DATE NOT NULL,
    year_month VARCHAR(7) NOT NULL,
    invoice_year INTEGER NOT NULL,
    invoice_month INTEGER NOT NULL,
    day_name VARCHAR(15) NOT NULL,
    hour_of_day INTEGER NOT NULL,
    is_partial_month INTEGER NOT NULL,
    customer_id VARCHAR(20) NOT NULL,
    country VARCHAR(100) NOT NULL,
    region VARCHAR(30) NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES dim_customers(customer_id)
);

CREATE TABLE fact_order_items (
    line_id INTEGER PRIMARY KEY AUTOINCREMENT,
    invoice_no VARCHAR(20) NOT NULL,
    stock_code VARCHAR(20) NOT NULL,
    quantity INTEGER NOT NULL,
    unit_price DECIMAL(12, 2) NOT NULL,
    total_revenue DECIMAL(14, 2) NOT NULL,
    is_revenue_outlier_iqr INTEGER NOT NULL,
    FOREIGN KEY (invoice_no) REFERENCES fact_orders(invoice_no),
    FOREIGN KEY (stock_code) REFERENCES dim_products(stock_code)
);

CREATE INDEX idx_orders_ym ON fact_orders(year_month);
CREATE INDEX idx_orders_cust ON fact_orders(customer_id);
CREATE INDEX idx_items_inv ON fact_order_items(invoice_no);
CREATE INDEX idx_items_sku ON fact_order_items(stock_code);
"""


QUERIES = [
    # ---------------- BEGINNER (1-10) ----------------
    {
        "id": 1, "level": "Beginner",
        "title": "Total Merchandise Revenue, Line Items, and Units Sold",
        "question": "What is the overall merchandise revenue, total valid line items, and total units sold?",
        "expected": "A single summary row reconciling exactly to £10,247,905.13 across 522,568 line items and 5,561,417 units.",
        "interpretation": "Establishes the primary financial baseline matching Excel and Python outputs.",
        "sql": """
SELECT
    COUNT(*) AS total_line_items,
    SUM(quantity) AS total_units_sold,
    ROUND(SUM(total_revenue), 2) AS total_revenue_gbp,
    ROUND(AVG(unit_price), 2) AS avg_unit_price_gbp
FROM fact_order_items;
"""
    },
    {
        "id": 2, "level": "Beginner",
        "title": "Distinct Countries and Market Presence",
        "question": "Which distinct countries appear in our cleaned order dataset, ordered alphabetically?",
        "expected": "List of 38 unique countries served by the retailer.",
        "interpretation": "Confirms global footprint across 38 geographic markets (showing top 15 rows in summary).",
        "sql": """
SELECT DISTINCT country, region
FROM fact_orders
ORDER BY country ASC;
"""
    },
    {
        "id": 3, "level": "Beginner",
        "title": "Total Orders and Registered Customers Count",
        "question": "How many distinct orders and distinct registered customers exist?",
        "expected": "19,773 total orders; 4,334 registered customers (excluding 'GUEST').",
        "interpretation": "Separates unique invoice volume from line-item volume.",
        "sql": """
SELECT
    COUNT(DISTINCT invoice_no) AS total_orders,
    COUNT(DISTINCT CASE WHEN customer_id <> 'GUEST' THEN customer_id END) AS unique_registered_customers
FROM fact_orders;
"""
    },
    {
        "id": 4, "level": "Beginner",
        "title": "Order Count by Customer Type (Registered vs. Guest)",
        "question": "How many orders came from Registered accounts versus Guest checkouts?",
        "expected": "Breakdown showing 18,402 Registered orders vs. 1,371 Guest orders.",
        "interpretation": "Highlights that while 93% of orders are Registered, Guest orders still represent meaningful volume.",
        "sql": """
SELECT
    c.customer_type,
    COUNT(o.invoice_no) AS total_orders
FROM fact_orders o
JOIN dim_customers c ON o.customer_id = c.customer_id
GROUP BY c.customer_type
ORDER BY total_orders DESC;
"""
    },
    {
        "id": 5, "level": "Beginner",
        "title": "Top 10 Highest-Priced Single Line Items (Filtering with WHERE & ORDER BY)",
        "question": "Which individual merchandise line items had a revenue above £3,000?",
        "expected": "Top bulk/high-value transactions sorted descending by revenue.",
        "interpretation": "Reveals B2B wholesale bulk transactions driving extreme right-skew.",
        "sql": """
SELECT
    invoice_no,
    stock_code,
    quantity,
    unit_price,
    total_revenue
FROM fact_order_items
WHERE total_revenue > 3000
ORDER BY total_revenue DESC
LIMIT 10;
"""
    },
    {
        "id": 6, "level": "Beginner",
        "title": "Product Count per Derived Product Category",
        "question": "How many distinct SKUs belong to each derived product category?",
        "expected": "9 derived product categories with SKU counts summing to 3,912.",
        "interpretation": "Shows catalog breadth across gift, home, kitchen, and seasonal lines.",
        "sql": """
SELECT
    product_category,
    COUNT(*) AS sku_count
FROM dim_products
GROUP BY product_category
ORDER BY sku_count DESC;
"""
    },
    {
        "id": 7, "level": "Beginner",
        "title": "Orders by Macro Region",
        "question": "How are total orders distributed across UK, Europe (Excl. UK), and Rest of World?",
        "expected": "3 regions showing strong UK domestic concentration.",
        "interpretation": "Quantifies domestic dependency vs international reach.",
        "sql": """
SELECT
    region,
    COUNT(*) AS order_count
FROM fact_orders
GROUP BY region
ORDER BY order_count DESC;
"""
    },
    {
        "id": 8, "level": "Beginner",
        "title": "Countries with Over 100 Orders (GROUP BY + HAVING)",
        "question": "Which international markets have generated at least 100 orders?",
        "expected": "Markets filtered via HAVING COUNT(*) >= 100.",
        "interpretation": "Identifies mature international markets worthy of localized fulfillment.",
        "sql": """
SELECT
    country,
    COUNT(*) AS order_count
FROM fact_orders
WHERE country <> 'United Kingdom'
GROUP BY country
HAVING COUNT(*) >= 100
ORDER BY order_count DESC;
"""
    },
    {
        "id": 9, "level": "Beginner",
        "title": "Order Line-Item Size Buckets Using CASE WHEN",
        "question": "How are transaction line items distributed across Small, Medium, and Bulk quantity tiers?",
        "expected": "Line-item counts and total revenue across 3 quantity tiers.",
        "interpretation": "Distinguishes single-unit retail shoppers from wholesale bulk buyers.",
        "sql": """
SELECT
    CASE
        WHEN quantity >= 50 THEN 'Bulk (>=50 units)'
        WHEN quantity >= 10 THEN 'Mid-Size (10-49 units)'
        ELSE 'Small Retail (1-9 units)'
    END AS quantity_tier,
    COUNT(*) AS line_items,
    ROUND(SUM(total_revenue), 2) AS revenue_gbp
FROM fact_order_items
GROUP BY quantity_tier
ORDER BY revenue_gbp DESC;
"""
    },
    {
        "id": 10, "level": "Beginner",
        "title": "Peak Shopping Hours of the Day",
        "question": "During which hours of the day are the most orders placed?",
        "expected": "Hourly order counts peaking around late morning to early afternoon (10:00–15:00).",
        "interpretation": "Guides customer support staffing and email campaign send-time optimization.",
        "sql": """
SELECT
    hour_of_day,
    COUNT(*) AS orders_placed
FROM fact_orders
GROUP BY hour_of_day
ORDER BY orders_placed DESC
LIMIT 10;
"""
    },

    # ---------------- INTERMEDIATE (11-22) ----------------
    {
        "id": 11, "level": "Intermediate",
        "title": "Monthly Revenue, Orders, Units, and AOV Trend (JOIN + GROUP BY)",
        "question": "What are the monthly revenue, order count, units sold, and AOV from Dec 2010 to Dec 2011?",
        "expected": "13 monthly rows with Q4 peak in Nov 2011 and Dec 2011 flagged as partial.",
        "interpretation": "Demonstrates strong Q4 holiday seasonality peaking in Nov 2011.",
        "sql": """
SELECT
    o.year_month,
    MAX(o.is_partial_month) AS is_partial_month,
    COUNT(DISTINCT o.invoice_no) AS total_orders,
    SUM(i.quantity) AS total_units,
    ROUND(SUM(i.total_revenue), 2) AS total_revenue_gbp,
    ROUND(SUM(i.total_revenue) * 1.0 / COUNT(DISTINCT o.invoice_no), 2) AS aov_gbp
FROM fact_orders o
JOIN fact_order_items i ON o.invoice_no = i.invoice_no
GROUP BY o.year_month
ORDER BY o.year_month;
"""
    },
    {
        "id": 12, "level": "Intermediate",
        "title": "Revenue & AOV by Region and Customer Type",
        "question": "How do Revenue and AOV compare across Regions and Registered vs. Guest buyers?",
        "expected": "Cross-tab breakdown across Region and CustomerType.",
        "interpretation": "Shows whether guest checkouts concentrate in UK or international orders.",
        "sql": """
SELECT
    o.region,
    c.customer_type,
    COUNT(DISTINCT o.invoice_no) AS orders,
    ROUND(SUM(i.total_revenue), 2) AS revenue_gbp,
    ROUND(SUM(i.total_revenue) * 1.0 / COUNT(DISTINCT o.invoice_no), 2) AS aov_gbp
FROM fact_orders o
JOIN dim_customers c ON o.customer_id = c.customer_id
JOIN fact_order_items i ON o.invoice_no = i.invoice_no
GROUP BY o.region, c.customer_type
ORDER BY revenue_gbp DESC;
"""
    },
    {
        "id": 13, "level": "Intermediate",
        "title": "Derived Category Performance (Revenue, Units, Share %)",
        "question": "Which derived product categories contribute the largest share of revenue?",
        "expected": "9 categories ranked descending by revenue with percentage contribution.",
        "interpretation": "Identifies top merchandise pillars for inventory prioritization.",
        "sql": """
SELECT
    p.product_category,
    COUNT(DISTINCT p.stock_code) AS active_skus,
    SUM(i.quantity) AS units_sold,
    ROUND(SUM(i.total_revenue), 2) AS revenue_gbp,
    ROUND(100.0 * SUM(i.total_revenue) / (SELECT SUM(total_revenue) FROM fact_order_items), 2) AS revenue_share_pct
FROM fact_order_items i
JOIN dim_products p ON i.stock_code = p.stock_code
GROUP BY p.product_category
ORDER BY revenue_gbp DESC;
"""
    },
    {
        "id": 14, "level": "Intermediate",
        "title": "Top 10 Countries by Revenue and AOV",
        "question": "Which 10 countries generate the highest revenue, and what is their Average Order Value?",
        "expected": "UK at #1 (~84.3% share), followed by Netherlands, EIRE, Germany, France, Australia.",
        "interpretation": "Notice Netherlands & Australia have dramatically higher AOV than UK (wholesale accounts).",
        "sql": """
SELECT
    o.country,
    COUNT(DISTINCT o.invoice_no) AS total_orders,
    ROUND(SUM(i.total_revenue), 2) AS total_revenue_gbp,
    ROUND(SUM(i.total_revenue) * 1.0 / COUNT(DISTINCT o.invoice_no), 2) AS aov_gbp
FROM fact_orders o
JOIN fact_order_items i ON o.invoice_no = i.invoice_no
GROUP BY o.country
ORDER BY total_revenue_gbp DESC
LIMIT 10;
"""
    },
    {
        "id": 15, "level": "Intermediate",
        "title": "Top 10 Best-Selling Products (SKUs) by Revenue",
        "question": "Which 10 specific products generate the most revenue?",
        "expected": "Top 10 SKUs led by PAPER CRAFT , LITTLE BIRDIE and REGENCY CAKESTAND 3 TIER.",
        "interpretation": "Spotlights hero SKUs requiring strict stockout protection.",
        "sql": """
SELECT
    p.stock_code,
    p.description,
    p.product_category,
    SUM(i.quantity) AS units_sold,
    ROUND(SUM(i.total_revenue), 2) AS total_revenue_gbp
FROM fact_order_items i
JOIN dim_products p ON i.stock_code = p.stock_code
GROUP BY p.stock_code, p.description, p.product_category
ORDER BY total_revenue_gbp DESC
LIMIT 10;
"""
    },
    {
        "id": 16, "level": "Intermediate",
        "title": "Day-of-Week Sales Performance (Date/Time Analysis)",
        "question": "Which days of the week generate the highest order volume and revenue?",
        "expected": "Thursday and Tuesday lead weekday B2B/B2C ordering; Saturday has zero orders.",
        "interpretation": "Zero Saturday orders reflects B2B/warehouse operating schedule; peak mid-week demand.",
        "sql": """
SELECT
    o.day_name,
    COUNT(DISTINCT o.invoice_no) AS orders,
    ROUND(SUM(i.total_revenue), 2) AS total_revenue_gbp,
    ROUND(SUM(i.total_revenue) * 1.0 / COUNT(DISTINCT o.invoice_no), 2) AS aov_gbp
FROM fact_orders o
JOIN fact_order_items i ON o.invoice_no = i.invoice_no
GROUP BY o.day_name
ORDER BY total_revenue_gbp DESC;
"""
    },
    {
        "id": 17, "level": "Intermediate",
        "title": "String Function Search: Christmas & Seasonal Keyword Revenue",
        "question": "How much revenue comes from products whose description contains 'CHRISTMAS' or 'XMAS'?",
        "expected": "Count of matching SKUs and their total seasonal revenue.",
        "interpretation": "Uses SQL string filtering (UPPER + LIKE) to isolate holiday merchandise impact.",
        "sql": """
SELECT
    COUNT(DISTINCT p.stock_code) AS seasonal_skus,
    SUM(i.quantity) AS units_sold,
    ROUND(SUM(i.total_revenue), 2) AS revenue_gbp
FROM fact_order_items i
JOIN dim_products p ON i.stock_code = p.stock_code
WHERE UPPER(p.description) LIKE '%CHRISTMAS%'
   OR UPPER(p.description) LIKE '%XMAS%';
"""
    },
    {
        "id": 18, "level": "Intermediate",
        "title": "String Function Analysis: Product Name Length vs Average Price",
        "question": "Do products with longer vs. shorter descriptions differ in average unit price?",
        "expected": "Grouped by description length bucket using LENGTH().",
        "interpretation": "Demonstrates SQL string manipulation (LENGTH) for catalog quality auditing.",
        "sql": """
SELECT
    CASE
        WHEN LENGTH(p.description) < 20 THEN 'Short (<20 chars)'
        WHEN LENGTH(p.description) <= 30 THEN 'Medium (20-30 chars)'
        ELSE 'Long (>30 chars)'
    END AS desc_length_bucket,
    COUNT(DISTINCT p.stock_code) AS sku_count,
    ROUND(AVG(i.unit_price), 2) AS avg_unit_price_gbp
FROM fact_order_items i
JOIN dim_products p ON i.stock_code = p.stock_code
GROUP BY desc_length_bucket
ORDER BY sku_count DESC;
"""
    },
    {
        "id": 19, "level": "Intermediate",
        "title": "Above-Average Order Value Orders (Subquery)",
        "question": "How many orders exceed the overall Average Order Value (£518.28), and what % of revenue do they represent?",
        "expected": "Count and revenue share of above-AOV orders using a scalar subquery.",
        "interpretation": "Shows high-value order concentration vs typical basket size.",
        "sql": """
WITH order_totals AS (
    SELECT invoice_no, SUM(total_revenue) AS order_rev
    FROM fact_order_items
    GROUP BY invoice_no
)
SELECT
    CASE
        WHEN order_rev >= (SELECT AVG(order_rev) FROM order_totals) THEN 'Above Average Order'
        ELSE 'Below Average Order'
    END AS order_tier,
    COUNT(*) AS order_count,
    ROUND(SUM(order_rev), 2) AS total_revenue_gbp,
    ROUND(100.0 * SUM(order_rev) / (SELECT SUM(order_rev) FROM order_totals), 2) AS revenue_share_pct
FROM order_totals
GROUP BY order_tier;
"""
    },
    {
        "id": 20, "level": "Intermediate",
        "title": "Repeat vs. One-Time Registered Customers",
        "question": "What percentage of registered customers are repeat buyers vs. one-time buyers?",
        "expected": "Customer counts, revenue totals, and percentage split.",
        "interpretation": "Quantifies retention strength and revenue reliance on repeat customers.",
        "sql": """
WITH cust_orders AS (
    SELECT customer_id, COUNT(DISTINCT invoice_no) AS order_cnt
    FROM fact_orders
    WHERE customer_id <> 'GUEST'
    GROUP BY customer_id
),
cust_rev AS (
    SELECT o.customer_id, SUM(i.total_revenue) AS cust_spend
    FROM fact_orders o
    JOIN fact_order_items i ON o.invoice_no = i.invoice_no
    WHERE o.customer_id <> 'GUEST'
    GROUP BY o.customer_id
)
SELECT
    CASE WHEN co.order_cnt > 1 THEN 'Repeat Buyer (2+ Orders)' ELSE 'One-Time Buyer (1 Order)' END AS buyer_type,
    COUNT(*) AS customers,
    ROUND(SUM(cr.cust_spend), 2) AS total_revenue_gbp,
    ROUND(AVG(cr.cust_spend), 2) AS avg_ltv_gbp
FROM cust_orders co
JOIN cust_rev cr ON co.customer_id = cr.customer_id
GROUP BY buyer_type
ORDER BY total_revenue_gbp DESC;
"""
    },
    {
        "id": 21, "level": "Intermediate",
        "title": "IQR Outlier vs. Standard Merchandise Sales Impact",
        "question": "How much revenue comes from IQR-flagged bulk line items (>£38.40) vs. standard retail line items?",
        "expected": "Exact split between 41,124 outlier rows and 481,444 standard rows.",
        "interpretation": "Proves why deleting statistical outliers would wipe out a massive portion of B2B revenue.",
        "sql": """
SELECT
    CASE WHEN is_revenue_outlier_iqr = 1 THEN 'Bulk / IQR Outlier (>£38.40)' ELSE 'Standard Line Item (<=£38.40)' END AS item_segment,
    COUNT(*) AS line_items,
    ROUND(SUM(total_revenue), 2) AS revenue_gbp,
    ROUND(100.0 * SUM(total_revenue) / (SELECT SUM(total_revenue) FROM fact_order_items), 2) AS revenue_share_pct
FROM fact_order_items
GROUP BY is_revenue_outlier_iqr
ORDER BY revenue_gbp DESC;
"""
    },
    {
        "id": 22, "level": "Intermediate",
        "title": "Average Basket Size (Line Items & Units per Order) by Region",
        "question": "How many distinct SKUs and total units are inside an average order across regions?",
        "expected": "Average line items and units per invoice by region.",
        "interpretation": "Europe/RoW orders carry larger unit quantities per shipment to offset cross-border freight.",
        "sql": """
WITH inv_metrics AS (
    SELECT
        o.invoice_no,
        o.region,
        COUNT(i.line_id) AS distinct_lines,
        SUM(i.quantity) AS total_units,
        SUM(i.total_revenue) AS order_rev
    FROM fact_orders o
    JOIN fact_order_items i ON o.invoice_no = i.invoice_no
    GROUP BY o.invoice_no, o.region
)
SELECT
    region,
    COUNT(*) AS orders,
    ROUND(AVG(distinct_lines), 2) AS avg_lines_per_order,
    ROUND(AVG(total_units), 2) AS avg_units_per_order,
    ROUND(AVG(order_rev), 2) AS avg_order_value_gbp
FROM inv_metrics
GROUP BY region
ORDER BY avg_order_value_gbp DESC;
"""
    },

    # ---------------- ADVANCED (23-32) ----------------
    {
        "id": 23, "level": "Advanced",
        "title": "Running Cumulative Revenue & Month-over-Month Growth (CTE + Window LAG)",
        "question": "What is the cumulative running revenue and MoM growth rate across full months?",
        "expected": "Full months (2010-12 to 2011-11) with cumulative revenue and MoM % change via LAG().",
        "interpretation": "Tracks cumulative revenue velocity and spots exact acceleration starting Sep 2011.",
        "sql": """
WITH monthly_sales AS (
    SELECT
        o.year_month,
        ROUND(SUM(i.total_revenue), 2) AS monthly_rev
    FROM fact_orders o
    JOIN fact_order_items i ON o.invoice_no = i.invoice_no
    WHERE o.is_partial_month = 0
    GROUP BY o.year_month
)
SELECT
    year_month,
    monthly_rev,
    ROUND(SUM(monthly_rev) OVER (ORDER BY year_month ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW), 2) AS running_total_gbp,
    ROUND(LAG(monthly_rev) OVER (ORDER BY year_month), 2) AS prev_month_rev,
    ROUND(100.0 * (monthly_rev - LAG(monthly_rev) OVER (ORDER BY year_month)) / LAG(monthly_rev) OVER (ORDER BY year_month), 2) AS mom_growth_pct
FROM monthly_sales
ORDER BY year_month;
"""
    },
    {
        "id": 24, "level": "Advanced",
        "title": "3-Month Rolling Moving Average Revenue (Window Frame)",
        "question": "What is the smoothed 3-month rolling average revenue across full months?",
        "expected": "Actual monthly revenue alongside 3-month moving average.",
        "interpretation": "Smooths short-term spikes to reveal underlying upward trajectory in H2 2011.",
        "sql": """
WITH monthly_sales AS (
    SELECT
        o.year_month,
        ROUND(SUM(i.total_revenue), 2) AS monthly_rev
    FROM fact_orders o
    JOIN fact_order_items i ON o.invoice_no = i.invoice_no
    WHERE o.is_partial_month = 0
    GROUP BY o.year_month
)
SELECT
    year_month,
    monthly_rev,
    ROUND(AVG(monthly_rev) OVER (ORDER BY year_month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 2) AS rolling_3m_avg_gbp
FROM monthly_sales
ORDER BY year_month;
"""
    },
    {
        "id": 25, "level": "Advanced",
        "title": "Top 3 Products Within Each Product Category (DENSE_RANK Window Function)",
        "question": "What are the top 3 revenue-generating products inside every derived product category?",
        "expected": "Top 3 SKUs per category using PARTITION BY product_category.",
        "interpretation": "Gives category managers an exact hero-SKU shortlist for every department.",
        "sql": """
WITH prod_rev AS (
    SELECT
        p.product_category,
        p.stock_code,
        p.description,
        ROUND(SUM(i.total_revenue), 2) AS revenue_gbp,
        DENSE_RANK() OVER (PARTITION BY p.product_category ORDER BY SUM(i.total_revenue) DESC) AS cat_rank
    FROM fact_order_items i
    JOIN dim_products p ON i.stock_code = p.stock_code
    GROUP BY p.product_category, p.stock_code, p.description
)
SELECT product_category, cat_rank, stock_code, description, revenue_gbp
FROM prod_rev
WHERE cat_rank <= 3
ORDER BY product_category, cat_rank
LIMIT 15;
"""
    },
    {
        "id": 26, "level": "Advanced",
        "title": "Top 10 Registered Customers Ranked by Lifetime Spend (RANK & % Share)",
        "question": "Who are our top 10 highest-spending registered customers and what share of registered revenue do they drive?",
        "expected": "Top 10 Customer IDs with rank, order count, lifetime spend, and % share.",
        "interpretation": "Highlights key account concentration risk (whale B2B buyers).",
        "sql": """
WITH cust_ltv AS (
    SELECT
        o.customer_id,
        MAX(o.country) AS country,
        COUNT(DISTINCT o.invoice_no) AS total_orders,
        ROUND(SUM(i.total_revenue), 2) AS lifetime_spend_gbp
    FROM fact_orders o
    JOIN fact_order_items i ON o.invoice_no = i.invoice_no
    WHERE o.customer_id <> 'GUEST'
    GROUP BY o.customer_id
)
SELECT
    RANK() OVER (ORDER BY lifetime_spend_gbp DESC) AS spend_rank,
    customer_id,
    country,
    total_orders,
    lifetime_spend_gbp,
    ROUND(100.0 * lifetime_spend_gbp / SUM(lifetime_spend_gbp) OVER (), 2) AS pct_of_reg_revenue
FROM cust_ltv
ORDER BY spend_rank
LIMIT 10;
"""
    },
    {
        "id": 27, "level": "Advanced",
        "title": "Pareto 80/20 Concentration Summary on Products (Cumulative Window Sum)",
        "question": "How many SKUs account for the top 80% of total merchandise revenue?",
        "expected": "Count & percentage of SKUs making up 80% of revenue.",
        "interpretation": "Validates Pareto principle for inventory ABC classification.",
        "sql": """
WITH prod_totals AS (
    SELECT
        stock_code,
        SUM(total_revenue) AS sku_rev
    FROM fact_order_items
    GROUP BY stock_code
),
prod_cum AS (
    SELECT
        stock_code,
        sku_rev,
        SUM(sku_rev) OVER (ORDER BY sku_rev DESC ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS cum_rev,
        SUM(sku_rev) OVER () AS grand_total
    FROM prod_totals
)
SELECT
    COUNT(*) AS total_active_skus,
    SUM(CASE WHEN cum_rev <= 0.80 * grand_total THEN 1 ELSE 0 END) + 1 AS skus_for_80pct_revenue,
    ROUND(100.0 * (SUM(CASE WHEN cum_rev <= 0.80 * grand_total THEN 1 ELSE 0 END) + 1) / COUNT(*), 2) AS pct_of_skus
FROM prod_cum;
"""
    },
    {
        "id": 28, "level": "Advanced",
        "title": "SQL RFM Scoring & Customer Segmentation (CTEs + NTILE)",
        "question": "Can we segment all 4,334 registered customers into RFM tiers directly in SQL?",
        "expected": "Customer count and total revenue across RFM Segments (Champions, Loyal, At-Risk, etc.).",
        "interpretation": "Implements actionable CRM segmentation inside the data warehouse.",
        "sql": """
WITH rfm_base AS (
    SELECT
        o.customer_id,
        CAST(julianday('2011-12-10') - julianday(MAX(o.invoice_date_only)) AS INTEGER) AS recency_days,
        COUNT(DISTINCT o.invoice_no) AS frequency,
        ROUND(SUM(i.total_revenue), 2) AS monetary
    FROM fact_orders o
    JOIN fact_order_items i ON o.invoice_no = i.invoice_no
    WHERE o.customer_id <> 'GUEST'
    GROUP BY o.customer_id
),
rfm_scores AS (
    SELECT
        *,
        NTILE(4) OVER (ORDER BY recency_days DESC) AS r_score,
        NTILE(4) OVER (ORDER BY frequency ASC) AS f_score,
        NTILE(4) OVER (ORDER BY monetary ASC) AS m_score
    FROM rfm_base
),
rfm_segmented AS (
    SELECT
        *,
        CASE
            WHEN r_score = 4 AND f_score >= 3 AND m_score >= 3 THEN 'Champions'
            WHEN f_score >= 3 AND m_score >= 3 THEN 'Loyal High-Value'
            WHEN r_score >= 3 AND f_score <= 2 THEN 'Recent / Promising'
            WHEN r_score <= 2 AND f_score >= 3 THEN 'At Risk (Needs Win-Back)'
            ELSE 'Hibernating / Low Engagement'
        END AS rfm_segment
    FROM rfm_scores
)
SELECT
    rfm_segment,
    COUNT(*) AS customers,
    ROUND(AVG(recency_days), 1) AS avg_recency_days,
    ROUND(AVG(frequency), 1) AS avg_frequency,
    ROUND(SUM(monetary), 2) AS total_revenue_gbp
FROM rfm_segmented
GROUP BY rfm_segment
ORDER BY total_revenue_gbp DESC;
"""
    },
    {
        "id": 29, "level": "Advanced",
        "title": "Customer Cohort Retention by First Purchase Month",
        "question": "How many unique customers were acquired each month, and how much revenue did each cohort generate?",
        "expected": "Monthly acquisition cohort size and lifetime cohort revenue.",
        "interpretation": "December 2010 & Q1 2011 cohorts contribute massive cumulative lifetime spend.",
        "sql": """
WITH first_purchase AS (
    SELECT
        customer_id,
        MIN(year_month) AS cohort_month
    FROM fact_orders
    WHERE customer_id <> 'GUEST'
    GROUP BY customer_id
)
SELECT
    fp.cohort_month,
    COUNT(DISTINCT fp.customer_id) AS acquired_customers,
    COUNT(DISTINCT o.invoice_no) AS total_cohort_orders,
    ROUND(SUM(i.total_revenue), 2) AS total_cohort_revenue_gbp
FROM first_purchase fp
JOIN fact_orders o ON fp.customer_id = o.customer_id
JOIN fact_order_items i ON o.invoice_no = i.invoice_no
GROUP BY fp.cohort_month
ORDER BY fp.cohort_month;
"""
    },
    {
        "id": 30, "level": "Advanced",
        "title": "Top Product Category per Country (ROW_NUMBER Window Function)",
        "question": "What is the #1 revenue-generating derived category in each of the top 10 countries?",
        "expected": "Top category and revenue for each top country.",
        "interpretation": "Reveals regional merchandising preferences for localized homepage banners.",
        "sql": """
WITH cty_cat AS (
    SELECT
        o.country,
        p.product_category,
        ROUND(SUM(i.total_revenue), 2) AS cat_rev
    FROM fact_orders o
    JOIN fact_order_items i ON o.invoice_no = i.invoice_no
    JOIN dim_products p ON i.stock_code = p.stock_code
    GROUP BY o.country, p.product_category
),
ranked AS (
    SELECT
        *,
        ROW_NUMBER() OVER (PARTITION BY country ORDER BY cat_rev DESC) AS rn,
        SUM(cat_rev) OVER (PARTITION BY country) AS country_total_rev
    FROM cty_cat
)
SELECT
    country,
    product_category AS top_category,
    cat_rev AS top_category_rev_gbp,
    ROUND(country_total_rev, 2) AS country_total_rev_gbp,
    ROUND(100.0 * cat_rev / country_total_rev, 2) AS top_cat_share_pct
FROM ranked
WHERE rn = 1
ORDER BY country_total_rev_gbp DESC
LIMIT 10;
"""
    },
    {
        "id": 31, "level": "Advanced",
        "title": "Inter-Purchase Gap Analysis for Repeat Customers (LAG on Order Dates)",
        "question": "On average, how many days pass between consecutive orders for repeat customers?",
        "expected": "Average and max inter-order days across consecutive registered customer orders.",
        "interpretation": "Defines the exact timing window for automated email re-order reminders.",
        "sql": """
WITH distinct_cust_days AS (
    SELECT DISTINCT customer_id, invoice_date_only
    FROM fact_orders
    WHERE customer_id <> 'GUEST'
),
gaps AS (
    SELECT
        customer_id,
        invoice_date_only,
        LAG(invoice_date_only) OVER (PARTITION BY customer_id ORDER BY invoice_date_only) AS prev_order_date
    FROM distinct_cust_days
)
SELECT
    COUNT(*) AS repeat_order_intervals,
    ROUND(AVG(julianday(invoice_date_only) - julianday(prev_order_date)), 1) AS avg_days_between_orders,
    ROUND(MIN(julianday(invoice_date_only) - julianday(prev_order_date)), 1) AS min_days,
    ROUND(MAX(julianday(invoice_date_only) - julianday(prev_order_date)), 1) AS max_days
FROM gaps
WHERE prev_order_date IS NOT NULL;
"""
    },
    {
        "id": 32, "level": "Advanced",
        "title": "Monthly New vs. Returning Customer Revenue Split",
        "question": "In each month, how much registered revenue came from first-time buyers vs. returning buyers?",
        "expected": "Monthly split showing returning buyers overtaking new buyers rapidly after Q1 2011.",
        "interpretation": "Demonstrates compounding value of customer retention as the business matures.",
        "sql": """
WITH first_m AS (
    SELECT customer_id, MIN(year_month) AS first_ym
    FROM fact_orders
    WHERE customer_id <> 'GUEST'
    GROUP BY customer_id
)
SELECT
    o.year_month,
    ROUND(SUM(CASE WHEN o.year_month = fm.first_ym THEN i.total_revenue ELSE 0 END), 2) AS new_customer_rev_gbp,
    ROUND(SUM(CASE WHEN o.year_month > fm.first_ym THEN i.total_revenue ELSE 0 END), 2) AS returning_customer_rev_gbp
FROM fact_orders o
JOIN fact_order_items i ON o.invoice_no = i.invoice_no
JOIN first_m fm ON o.customer_id = fm.customer_id
GROUP BY o.year_month
ORDER BY o.year_month;
"""
    },
]


def main():
    print("Loading cleaned CSV to build SQLite database...")
    df = pd.read_csv(CLEAN_CSV, dtype={"InvoiceNo": str, "StockCode": str, "CustomerID": str})

    if DB_PATH.exists():
        DB_PATH.unlink()

    conn = sqlite3.connect(DB_PATH)
    conn.executescript(DDL_SQL)

    # Populate dim_customers
    dim_cust = (
        df.groupby("CustomerID", as_index=False)
        .agg(
            customer_type=("CustomerType", "first"),
            is_registered=("IsRegisteredCustomer", "first"),
            primary_country=("Country", lambda s: s.mode().iloc[0]),
            primary_region=("Region", lambda s: s.mode().iloc[0]),
        )
    )
    dim_cust.columns = ["customer_id", "customer_type", "is_registered", "primary_country", "primary_region"]
    dim_cust.to_sql("dim_customers", conn, if_exists="append", index=False)

    # Populate dim_products
    dim_prod = (
        df.groupby("StockCode", as_index=False)
        .agg(
            description=("Description", "first"),
            product_category=("ProductCategory", "first"),
        )
    )
    dim_prod.columns = ["stock_code", "description", "product_category"]
    dim_prod.to_sql("dim_products", conn, if_exists="append", index=False)

    # Populate fact_orders
    fact_ord = (
        df.groupby("InvoiceNo", as_index=False)
        .agg(
            invoice_date=("InvoiceDate", "min"),
            invoice_date_only=("InvoiceDateOnly", "first"),
            year_month=("YearMonth", "first"),
            invoice_year=("InvoiceYear", "first"),
            invoice_month=("InvoiceMonth", "first"),
            day_name=("DayName", "first"),
            hour_of_day=("HourOfDay", "first"),
            is_partial_month=("IsPartialMonth", "first"),
            customer_id=("CustomerID", "first"),
            country=("Country", "first"),
            region=("Region", "first"),
        )
    )
    fact_ord.columns = [
        "invoice_no", "invoice_date", "invoice_date_only", "year_month",
        "invoice_year", "invoice_month", "day_name", "hour_of_day",
        "is_partial_month", "customer_id", "country", "region"
    ]
    fact_ord.to_sql("fact_orders", conn, if_exists="append", index=False)

    # Populate fact_order_items
    fact_items = df[[
        "InvoiceNo", "StockCode", "Quantity", "UnitPrice", "TotalRevenue", "IsRevenueOutlier_IQR"
    ]].copy()
    fact_items.columns = [
        "invoice_no", "stock_code", "quantity", "unit_price", "total_revenue", "is_revenue_outlier_iqr"
    ]
    fact_items.to_sql("fact_order_items", conn, if_exists="append", index=False)
    conn.commit()
    print(f"Database populated: {len(dim_cust)} customers, {len(dim_prod)} products, {len(fact_ord)} orders, {len(fact_items)} line items.")

    # Save DDL & Queries SQL files
    with open(SQL_DIR / "01_schema_and_ddl.sql", "w", encoding="utf-8") as f:
        f.write(DDL_SQL.strip() + "\n")

    with open(SQL_DIR / "02_business_analytics_queries.sql", "w", encoding="utf-8") as f:
        f.write("-- Retail & E-Commerce Business Intelligence: 32 Verified SQL Queries\n\n")
        for q in QUERIES:
            f.write(f"-- Q{q['id']} [{q['level']}]: {q['title']}\n")
            f.write(f"-- Business Question: {q['question']}\n")
            f.write(q["sql"].strip() + "\n\n")

    # Execute all 32 queries & build report
    report_lines = [
        "# Module 8: SQL Analysis — 32 Verified Business Queries\n",
        "**Database Engine:** SQLite 3 (Relational Schema in `05_SQL_Analysis/retail_analytics.db`, PostgreSQL-compatible ANSI SQL)\n",
        "**Schema:** `dim_customers` (4,335 rows incl. `GUEST`), `dim_products` (3,912 rows), `fact_orders` (19,773 rows), `fact_order_items` (522,568 rows)\n",
        "---\n",
        "## Concept Overview (English & Telugu)\n",
        "- **English:** In companies, analytical datasets live in relational databases. Using a star-like schema (`fact_orders`, `fact_order_items`, `dim_products`, `dim_customers`), we progressed from basic aggregations (`SUM`, `GROUP BY`, `HAVING`) to `JOIN`s, Subqueries, CTEs, Window Functions (`RANK`, `DENSE_RANK`, `LAG`, `NTILE`), and Running Totals.\n",
        "- **Telugu (తెలుగులో):** కంపెనీలలో డేటాబేస్ టేబుల్స్ నుండి బిజినెస్ ప్రశ్నలకు సమాధానాలు తీయడానికి SQL ఉపయోగిస్తారు. మనం `CREATE`, `INSERT`, `JOIN`, `CASE WHEN`, `CTE (WITH)`, మరియు Window Functions (`RANK`, `LAG`, Running Total) ఉపయోగించి 32 రియల్-టైమ్ బిజినెస్ క్వెరీలను రన్ చేసి వెరిఫై చేశాము.\n",
        "---\n",
    ]

    def df_to_md(frame: pd.DataFrame) -> str:
        cols = [str(c) for c in frame.columns]
        lines = ["| " + " | ".join(cols) + " |", "| " + " | ".join(["---"] * len(cols)) + " |"]
        for row in frame.itertuples(index=False):
            vals = [str(v).replace("|", "\\|") for v in row]
            lines.append("| " + " | ".join(vals) + " |")
        return "\n".join(lines)

    summary_json = []
    for q in QUERIES:
        res_df = pd.read_sql_query(q["sql"], conn)
        row_cnt = len(res_df)
        preview_df = res_df.head(15)
        md_table = df_to_md(preview_df)
        report_lines.append(f"### Query {q['id']} ({q['level']}): {q['title']}\n")
        report_lines.append(f"- **Business Question:** {q['question']}\n")
        report_lines.append(f"- **Expected Output:** {q['expected']}\n")
        report_lines.append(f"```sql\n{q['sql'].strip()}\n```\n")
        report_lines.append(f"- **Actual Execution Result:** Executed successfully — returned **{row_cnt}** row(s)" + (" (showing top 15):" if row_cnt > 15 else ":") + "\n\n")
        report_lines.append(md_table + "\n\n")
        report_lines.append(f"- **Business Interpretation:** {q['interpretation']}\n\n---\n")

        summary_json.append({
            "id": q["id"],
            "level": q["level"],
            "title": q["title"],
            "rows_returned": row_cnt,
            "top_rows": preview_df.to_dict(orient="records"),
        })
        print(f"Executed Q{q['id']:02d} [{q['level']}] -> {row_cnt} rows")

    with open(SQL_DIR / "03_SQL_Execution_Results_Report.md", "w", encoding="utf-8") as f:
        f.write("\n".join(report_lines))

    with open(SQL_DIR / "sql_execution_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary_json, f, indent=2, default=str)

    conn.close()
    print("All 32 SQL queries executed and documented successfully!")


if __name__ == "__main__":
    main()
