-- Retail & E-Commerce Business Intelligence: 32 Verified SQL Queries

-- Q1 [Beginner]: Total Merchandise Revenue, Line Items, and Units Sold
-- Business Question: What is the overall merchandise revenue, total valid line items, and total units sold?
SELECT
    COUNT(*) AS total_line_items,
    SUM(quantity) AS total_units_sold,
    ROUND(SUM(total_revenue), 2) AS total_revenue_gbp,
    ROUND(AVG(unit_price), 2) AS avg_unit_price_gbp
FROM fact_order_items;

-- Q2 [Beginner]: Distinct Countries and Market Presence
-- Business Question: Which distinct countries appear in our cleaned order dataset, ordered alphabetically?
SELECT DISTINCT country, region
FROM fact_orders
ORDER BY country ASC;

-- Q3 [Beginner]: Total Orders and Registered Customers Count
-- Business Question: How many distinct orders and distinct registered customers exist?
SELECT
    COUNT(DISTINCT invoice_no) AS total_orders,
    COUNT(DISTINCT CASE WHEN customer_id <> 'GUEST' THEN customer_id END) AS unique_registered_customers
FROM fact_orders;

-- Q4 [Beginner]: Order Count by Customer Type (Registered vs. Guest)
-- Business Question: How many orders came from Registered accounts versus Guest checkouts?
SELECT
    c.customer_type,
    COUNT(o.invoice_no) AS total_orders
FROM fact_orders o
JOIN dim_customers c ON o.customer_id = c.customer_id
GROUP BY c.customer_type
ORDER BY total_orders DESC;

-- Q5 [Beginner]: Top 10 Highest-Priced Single Line Items (Filtering with WHERE & ORDER BY)
-- Business Question: Which individual merchandise line items had a revenue above £3,000?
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

-- Q6 [Beginner]: Product Count per Derived Product Category
-- Business Question: How many distinct SKUs belong to each derived product category?
SELECT
    product_category,
    COUNT(*) AS sku_count
FROM dim_products
GROUP BY product_category
ORDER BY sku_count DESC;

-- Q7 [Beginner]: Orders by Macro Region
-- Business Question: How are total orders distributed across UK, Europe (Excl. UK), and Rest of World?
SELECT
    region,
    COUNT(*) AS order_count
FROM fact_orders
GROUP BY region
ORDER BY order_count DESC;

-- Q8 [Beginner]: Countries with Over 100 Orders (GROUP BY + HAVING)
-- Business Question: Which international markets have generated at least 100 orders?
SELECT
    country,
    COUNT(*) AS order_count
FROM fact_orders
WHERE country <> 'United Kingdom'
GROUP BY country
HAVING COUNT(*) >= 100
ORDER BY order_count DESC;

-- Q9 [Beginner]: Order Line-Item Size Buckets Using CASE WHEN
-- Business Question: How are transaction line items distributed across Small, Medium, and Bulk quantity tiers?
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

-- Q10 [Beginner]: Peak Shopping Hours of the Day
-- Business Question: During which hours of the day are the most orders placed?
SELECT
    hour_of_day,
    COUNT(*) AS orders_placed
FROM fact_orders
GROUP BY hour_of_day
ORDER BY orders_placed DESC
LIMIT 10;

-- Q11 [Intermediate]: Monthly Revenue, Orders, Units, and AOV Trend (JOIN + GROUP BY)
-- Business Question: What are the monthly revenue, order count, units sold, and AOV from Dec 2010 to Dec 2011?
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

-- Q12 [Intermediate]: Revenue & AOV by Region and Customer Type
-- Business Question: How do Revenue and AOV compare across Regions and Registered vs. Guest buyers?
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

-- Q13 [Intermediate]: Derived Category Performance (Revenue, Units, Share %)
-- Business Question: Which derived product categories contribute the largest share of revenue?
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

-- Q14 [Intermediate]: Top 10 Countries by Revenue and AOV
-- Business Question: Which 10 countries generate the highest revenue, and what is their Average Order Value?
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

-- Q15 [Intermediate]: Top 10 Best-Selling Products (SKUs) by Revenue
-- Business Question: Which 10 specific products generate the most revenue?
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

-- Q16 [Intermediate]: Day-of-Week Sales Performance (Date/Time Analysis)
-- Business Question: Which days of the week generate the highest order volume and revenue?
SELECT
    o.day_name,
    COUNT(DISTINCT o.invoice_no) AS orders,
    ROUND(SUM(i.total_revenue), 2) AS total_revenue_gbp,
    ROUND(SUM(i.total_revenue) * 1.0 / COUNT(DISTINCT o.invoice_no), 2) AS aov_gbp
FROM fact_orders o
JOIN fact_order_items i ON o.invoice_no = i.invoice_no
GROUP BY o.day_name
ORDER BY total_revenue_gbp DESC;

-- Q17 [Intermediate]: String Function Search: Christmas & Seasonal Keyword Revenue
-- Business Question: How much revenue comes from products whose description contains 'CHRISTMAS' or 'XMAS'?
SELECT
    COUNT(DISTINCT p.stock_code) AS seasonal_skus,
    SUM(i.quantity) AS units_sold,
    ROUND(SUM(i.total_revenue), 2) AS revenue_gbp
FROM fact_order_items i
JOIN dim_products p ON i.stock_code = p.stock_code
WHERE UPPER(p.description) LIKE '%CHRISTMAS%'
   OR UPPER(p.description) LIKE '%XMAS%';

-- Q18 [Intermediate]: String Function Analysis: Product Name Length vs Average Price
-- Business Question: Do products with longer vs. shorter descriptions differ in average unit price?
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

-- Q19 [Intermediate]: Above-Average Order Value Orders (Subquery)
-- Business Question: How many orders exceed the overall Average Order Value (£518.28), and what % of revenue do they represent?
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

-- Q20 [Intermediate]: Repeat vs. One-Time Registered Customers
-- Business Question: What percentage of registered customers are repeat buyers vs. one-time buyers?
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

-- Q21 [Intermediate]: IQR Outlier vs. Standard Merchandise Sales Impact
-- Business Question: How much revenue comes from IQR-flagged bulk line items (>£38.40) vs. standard retail line items?
SELECT
    CASE WHEN is_revenue_outlier_iqr = 1 THEN 'Bulk / IQR Outlier (>£38.40)' ELSE 'Standard Line Item (<=£38.40)' END AS item_segment,
    COUNT(*) AS line_items,
    ROUND(SUM(total_revenue), 2) AS revenue_gbp,
    ROUND(100.0 * SUM(total_revenue) / (SELECT SUM(total_revenue) FROM fact_order_items), 2) AS revenue_share_pct
FROM fact_order_items
GROUP BY is_revenue_outlier_iqr
ORDER BY revenue_gbp DESC;

-- Q22 [Intermediate]: Average Basket Size (Line Items & Units per Order) by Region
-- Business Question: How many distinct SKUs and total units are inside an average order across regions?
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

-- Q23 [Advanced]: Running Cumulative Revenue & Month-over-Month Growth (CTE + Window LAG)
-- Business Question: What is the cumulative running revenue and MoM growth rate across full months?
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

-- Q24 [Advanced]: 3-Month Rolling Moving Average Revenue (Window Frame)
-- Business Question: What is the smoothed 3-month rolling average revenue across full months?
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

-- Q25 [Advanced]: Top 3 Products Within Each Product Category (DENSE_RANK Window Function)
-- Business Question: What are the top 3 revenue-generating products inside every derived product category?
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

-- Q26 [Advanced]: Top 10 Registered Customers Ranked by Lifetime Spend (RANK & % Share)
-- Business Question: Who are our top 10 highest-spending registered customers and what share of registered revenue do they drive?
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

-- Q27 [Advanced]: Pareto 80/20 Concentration Summary on Products (Cumulative Window Sum)
-- Business Question: How many SKUs account for the top 80% of total merchandise revenue?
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

-- Q28 [Advanced]: SQL RFM Scoring & Customer Segmentation (CTEs + NTILE)
-- Business Question: Can we segment all 4,334 registered customers into RFM tiers directly in SQL?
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

-- Q29 [Advanced]: Customer Cohort Retention by First Purchase Month
-- Business Question: How many unique customers were acquired each month, and how much revenue did each cohort generate?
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

-- Q30 [Advanced]: Top Product Category per Country (ROW_NUMBER Window Function)
-- Business Question: What is the #1 revenue-generating derived category in each of the top 10 countries?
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

-- Q31 [Advanced]: Inter-Purchase Gap Analysis for Repeat Customers (LAG on Order Dates)
-- Business Question: On average, how many days pass between consecutive orders for repeat customers?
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

-- Q32 [Advanced]: Monthly New vs. Returning Customer Revenue Split
-- Business Question: In each month, how much registered revenue came from first-time buyers vs. returning buyers?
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

