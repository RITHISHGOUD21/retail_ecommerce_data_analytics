# Module 8: SQL Analysis — 32 Verified Business Queries

**Database Engine:** SQLite 3 (Relational Schema in `05_SQL_Analysis/retail_analytics.db`, PostgreSQL-compatible ANSI SQL)

**Schema:** `dim_customers` (4,335 rows incl. `GUEST`), `dim_products` (3,912 rows), `fact_orders` (19,773 rows), `fact_order_items` (522,568 rows)

---

## Concept Overview (English & Telugu)

- **English:** In companies, analytical datasets live in relational databases. Using a star-like schema (`fact_orders`, `fact_order_items`, `dim_products`, `dim_customers`), we progressed from basic aggregations (`SUM`, `GROUP BY`, `HAVING`) to `JOIN`s, Subqueries, CTEs, Window Functions (`RANK`, `DENSE_RANK`, `LAG`, `NTILE`), and Running Totals.

- **Telugu (తెలుగులో):** కంపెనీలలో డేటాబేస్ టేబుల్స్ నుండి బిజినెస్ ప్రశ్నలకు సమాధానాలు తీయడానికి SQL ఉపయోగిస్తారు. మనం `CREATE`, `INSERT`, `JOIN`, `CASE WHEN`, `CTE (WITH)`, మరియు Window Functions (`RANK`, `LAG`, Running Total) ఉపయోగించి 32 రియల్-టైమ్ బిజినెస్ క్వెరీలను రన్ చేసి వెరిఫై చేశాము.

---

### Query 1 (Beginner): Total Merchandise Revenue, Line Items, and Units Sold

- **Business Question:** What is the overall merchandise revenue, total valid line items, and total units sold?

- **Expected Output:** A single summary row reconciling exactly to £10,247,905.13 across 522,568 line items and 5,561,417 units.

```sql
SELECT
    COUNT(*) AS total_line_items,
    SUM(quantity) AS total_units_sold,
    ROUND(SUM(total_revenue), 2) AS total_revenue_gbp,
    ROUND(AVG(unit_price), 2) AS avg_unit_price_gbp
FROM fact_order_items;
```

- **Actual Execution Result:** Executed successfully — returned **1** row(s):


| total_line_items | total_units_sold | total_revenue_gbp | avg_unit_price_gbp |
| --- | --- | --- | --- |
| 522568 | 5561417 | 10247905.13 | 3.28 |


- **Business Interpretation:** Establishes the primary financial baseline matching Excel and Python outputs.

---

### Query 2 (Beginner): Distinct Countries and Market Presence

- **Business Question:** Which distinct countries appear in our cleaned order dataset, ordered alphabetically?

- **Expected Output:** List of 38 unique countries served by the retailer.

```sql
SELECT DISTINCT country, region
FROM fact_orders
ORDER BY country ASC;
```

- **Actual Execution Result:** Executed successfully — returned **38** row(s) (showing top 15):


| country | region |
| --- | --- |
| Australia | Rest of World |
| Austria | Europe (Excl. UK) |
| Bahrain | Rest of World |
| Belgium | Europe (Excl. UK) |
| Brazil | Rest of World |
| Canada | Rest of World |
| Channel Islands | Europe (Excl. UK) |
| Cyprus | Europe (Excl. UK) |
| Czech Republic | Europe (Excl. UK) |
| Denmark | Europe (Excl. UK) |
| EIRE | Europe (Excl. UK) |
| European Community | Europe (Excl. UK) |
| Finland | Europe (Excl. UK) |
| France | Europe (Excl. UK) |
| Germany | Europe (Excl. UK) |


- **Business Interpretation:** Confirms global footprint across 38 geographic markets (showing top 15 rows in summary).

---

### Query 3 (Beginner): Total Orders and Registered Customers Count

- **Business Question:** How many distinct orders and distinct registered customers exist?

- **Expected Output:** 19,773 total orders; 4,334 registered customers (excluding 'GUEST').

```sql
SELECT
    COUNT(DISTINCT invoice_no) AS total_orders,
    COUNT(DISTINCT CASE WHEN customer_id <> 'GUEST' THEN customer_id END) AS unique_registered_customers
FROM fact_orders;
```

- **Actual Execution Result:** Executed successfully — returned **1** row(s):


| total_orders | unique_registered_customers |
| --- | --- |
| 19773 | 4334 |


- **Business Interpretation:** Separates unique invoice volume from line-item volume.

---

### Query 4 (Beginner): Order Count by Customer Type (Registered vs. Guest)

- **Business Question:** How many orders came from Registered accounts versus Guest checkouts?

- **Expected Output:** Breakdown showing 18,402 Registered orders vs. 1,371 Guest orders.

```sql
SELECT
    c.customer_type,
    COUNT(o.invoice_no) AS total_orders
FROM fact_orders o
JOIN dim_customers c ON o.customer_id = c.customer_id
GROUP BY c.customer_type
ORDER BY total_orders DESC;
```

- **Actual Execution Result:** Executed successfully — returned **2** row(s):


| customer_type | total_orders |
| --- | --- |
| Registered | 18402 |
| Guest | 1371 |


- **Business Interpretation:** Highlights that while 93% of orders are Registered, Guest orders still represent meaningful volume.

---

### Query 5 (Beginner): Top 10 Highest-Priced Single Line Items (Filtering with WHERE & ORDER BY)

- **Business Question:** Which individual merchandise line items had a revenue above £3,000?

- **Expected Output:** Top bulk/high-value transactions sorted descending by revenue.

```sql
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
```

- **Actual Execution Result:** Executed successfully — returned **10** row(s):


| invoice_no | stock_code | quantity | unit_price | total_revenue |
| --- | --- | --- | --- | --- |
| 581483 | 23843 | 80995 | 2.08 | 168469.6 |
| 541431 | 23166 | 74215 | 1.04 | 77183.6 |
| 556444 | 22502 | 60 | 649.5 | 38970.0 |
| 567423 | 23243 | 1412 | 5.06 | 7144.72 |
| 540815 | 21108 | 3114 | 2.1 | 6539.4 |
| 550461 | 21108 | 3114 | 2.1 | 6539.4 |
| 573003 | 23084 | 2400 | 2.08 | 4992.0 |
| 540815 | 85123A | 1930 | 2.55 | 4921.5 |
| 576365 | 22086 | 688 | 6.95 | 4781.6 |
| 550461 | 85123A | 1930 | 2.4 | 4632.0 |


- **Business Interpretation:** Reveals B2B wholesale bulk transactions driving extreme right-skew.

---

### Query 6 (Beginner): Product Count per Derived Product Category

- **Business Question:** How many distinct SKUs belong to each derived product category?

- **Expected Output:** 9 derived product categories with SKU counts summing to 3,912.

```sql
SELECT
    product_category,
    COUNT(*) AS sku_count
FROM dim_products
GROUP BY product_category
ORDER BY sku_count DESC;
```

- **Actual Execution Result:** Executed successfully — returned **9** row(s):


| product_category | sku_count |
| --- | --- |
| Other Gifts & Novelties | 759 |
| Kitchen & Dining | 676 |
| Home & Decor | 585 |
| Bags & Accessories | 431 |
| Lighting & Candles | 396 |
| Stationery & Paper | 377 |
| Seasonal & Party Gifts | 354 |
| Garden & Outdoor | 240 |
| Kids & Toys | 94 |


- **Business Interpretation:** Shows catalog breadth across gift, home, kitchen, and seasonal lines.

---

### Query 7 (Beginner): Orders by Macro Region

- **Business Question:** How are total orders distributed across UK, Europe (Excl. UK), and Rest of World?

- **Expected Output:** 3 regions showing strong UK domestic concentration.

```sql
SELECT
    region,
    COUNT(*) AS order_count
FROM fact_orders
GROUP BY region
ORDER BY order_count DESC;
```

- **Actual Execution Result:** Executed successfully — returned **3** row(s):


| region | order_count |
| --- | --- |
| United Kingdom | 17901 |
| Europe (Excl. UK) | 1746 |
| Rest of World | 126 |


- **Business Interpretation:** Quantifies domestic dependency vs international reach.

---

### Query 8 (Beginner): Countries with Over 100 Orders (GROUP BY + HAVING)

- **Business Question:** Which international markets have generated at least 100 orders?

- **Expected Output:** Markets filtered via HAVING COUNT(*) >= 100.

```sql
SELECT
    country,
    COUNT(*) AS order_count
FROM fact_orders
WHERE country <> 'United Kingdom'
GROUP BY country
HAVING COUNT(*) >= 100
ORDER BY order_count DESC;
```

- **Actual Execution Result:** Executed successfully — returned **3** row(s):


| country | order_count |
| --- | --- |
| Germany | 443 |
| France | 382 |
| EIRE | 282 |


- **Business Interpretation:** Identifies mature international markets worthy of localized fulfillment.

---

### Query 9 (Beginner): Order Line-Item Size Buckets Using CASE WHEN

- **Business Question:** How are transaction line items distributed across Small, Medium, and Bulk quantity tiers?

- **Expected Output:** Line-item counts and total revenue across 3 quantity tiers.

```sql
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
```

- **Actual Execution Result:** Executed successfully — returned **3** row(s):


| quantity_tier | line_items | revenue_gbp |
| --- | --- | --- |
| Mid-Size (10-49 units) | 141031 | 3756946.51 |
| Small Retail (1-9 units) | 368493 | 3496986.84 |
| Bulk (>=50 units) | 13044 | 2993971.78 |


- **Business Interpretation:** Distinguishes single-unit retail shoppers from wholesale bulk buyers.

---

### Query 10 (Beginner): Peak Shopping Hours of the Day

- **Business Question:** During which hours of the day are the most orders placed?

- **Expected Output:** Hourly order counts peaking around late morning to early afternoon (10:00–15:00).

```sql
SELECT
    hour_of_day,
    COUNT(*) AS orders_placed
FROM fact_orders
GROUP BY hour_of_day
ORDER BY orders_placed DESC
LIMIT 10;
```

- **Actual Execution Result:** Executed successfully — returned **10** row(s):


| hour_of_day | orders_placed |
| --- | --- |
| 12 | 3204 |
| 13 | 2730 |
| 14 | 2419 |
| 11 | 2373 |
| 10 | 2339 |
| 15 | 2310 |
| 9 | 1471 |
| 16 | 1315 |
| 17 | 662 |
| 8 | 565 |


- **Business Interpretation:** Guides customer support staffing and email campaign send-time optimization.

---

### Query 11 (Intermediate): Monthly Revenue, Orders, Units, and AOV Trend (JOIN + GROUP BY)

- **Business Question:** What are the monthly revenue, order count, units sold, and AOV from Dec 2010 to Dec 2011?

- **Expected Output:** 13 monthly rows with Q4 peak in Nov 2011 and Dec 2011 flagged as partial.

```sql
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
```

- **Actual Execution Result:** Executed successfully — returned **13** row(s):


| year_month | is_partial_month | total_orders | total_units | total_revenue_gbp | aov_gbp |
| --- | --- | --- | --- | --- | --- |
| 2010-12 | 0 | 1550 | 357531 | 775714.95 | 500.46 |
| 2011-01 | 0 | 1081 | 386741 | 670439.46 | 620.2 |
| 2011-02 | 0 | 1093 | 282630 | 507866.54 | 464.65 |
| 2011-03 | 0 | 1440 | 376183 | 689841.84 | 479.06 |
| 2011-04 | 0 | 1235 | 307655 | 515469.66 | 417.38 |
| 2011-05 | 0 | 1668 | 394657 | 740036.33 | 443.67 |
| 2011-06 | 0 | 1525 | 388129 | 737683.99 | 483.73 |
| 2011-07 | 0 | 1452 | 399291 | 688252.67 | 474.0 |
| 2011-08 | 0 | 1339 | 420701 | 724308.16 | 540.93 |
| 2011-09 | 0 | 1818 | 568701 | 1028345.38 | 565.65 |
| 2011-10 | 0 | 2005 | 619598 | 1103330.92 | 550.29 |
| 2011-11 | 0 | 2751 | 746952 | 1452115.98 | 527.85 |
| 2011-12 | 1 | 816 | 312648 | 614499.25 | 753.06 |


- **Business Interpretation:** Demonstrates strong Q4 holiday seasonality peaking in Nov 2011.

---

### Query 12 (Intermediate): Revenue & AOV by Region and Customer Type

- **Business Question:** How do Revenue and AOV compare across Regions and Registered vs. Guest buyers?

- **Expected Output:** Cross-tab breakdown across Region and CustomerType.

```sql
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
```

- **Actual Execution Result:** Executed successfully — returned **6** row(s):


| region | customer_type | orders | revenue_gbp | aov_gbp |
| --- | --- | --- | --- | --- |
| United Kingdom | Registered | 16579 | 7242855.32 | 436.87 |
| United Kingdom | Guest | 1322 | 1482274.16 | 1121.24 |
| Europe (Excl. UK) | Registered | 1713 | 1286760.42 | 751.17 |
| Rest of World | Registered | 110 | 207611.9 | 1887.38 |
| Europe (Excl. UK) | Guest | 33 | 15459.66 | 468.47 |
| Rest of World | Guest | 16 | 12943.67 | 808.98 |


- **Business Interpretation:** Shows whether guest checkouts concentrate in UK or international orders.

---

### Query 13 (Intermediate): Derived Category Performance (Revenue, Units, Share %)

- **Business Question:** Which derived product categories contribute the largest share of revenue?

- **Expected Output:** 9 categories ranked descending by revenue with percentage contribution.

```sql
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
```

- **Actual Execution Result:** Executed successfully — returned **9** row(s):


| product_category | active_skus | units_sold | revenue_gbp | revenue_share_pct |
| --- | --- | --- | --- | --- |
| Kitchen & Dining | 676 | 1124363 | 2499925.39 | 24.39 |
| Home & Decor | 585 | 830542 | 1951804.15 | 19.05 |
| Bags & Accessories | 431 | 751518 | 1318093.6 | 12.86 |
| Other Gifts & Novelties | 759 | 749825 | 1212782.09 | 11.83 |
| Lighting & Candles | 396 | 571954 | 1033841.43 | 10.09 |
| Stationery & Paper | 377 | 608738 | 797879.77 | 7.79 |
| Seasonal & Party Gifts | 354 | 560307 | 650801.31 | 6.35 |
| Garden & Outdoor | 240 | 241062 | 547976.7 | 5.35 |
| Kids & Toys | 94 | 123108 | 234800.69 | 2.29 |


- **Business Interpretation:** Identifies top merchandise pillars for inventory prioritization.

---

### Query 14 (Intermediate): Top 10 Countries by Revenue and AOV

- **Business Question:** Which 10 countries generate the highest revenue, and what is their Average Order Value?

- **Expected Output:** UK at #1 (~84.3% share), followed by Netherlands, EIRE, Germany, France, Australia.

```sql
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
```

- **Actual Execution Result:** Executed successfully — returned **10** row(s):


| country | total_orders | total_revenue_gbp | aov_gbp |
| --- | --- | --- | --- |
| United Kingdom | 17901 | 8725129.48 | 487.41 |
| Netherlands | 93 | 283889.34 | 3052.57 |
| EIRE | 282 | 270850.86 | 960.46 |
| Germany | 443 | 205381.15 | 463.61 |
| France | 382 | 184493.0 | 482.97 |
| Australia | 56 | 138103.81 | 2466.14 |
| Spain | 88 | 55706.56 | 633.03 |
| Switzerland | 50 | 53065.6 | 1061.31 |
| Japan | 19 | 37416.37 | 1969.28 |
| Belgium | 98 | 36927.34 | 376.81 |


- **Business Interpretation:** Notice Netherlands & Australia have dramatically higher AOV than UK (wholesale accounts).

---

### Query 15 (Intermediate): Top 10 Best-Selling Products (SKUs) by Revenue

- **Business Question:** Which 10 specific products generate the most revenue?

- **Expected Output:** Top 10 SKUs led by PAPER CRAFT , LITTLE BIRDIE and REGENCY CAKESTAND 3 TIER.

```sql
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
```

- **Actual Execution Result:** Executed successfully — returned **10** row(s):


| stock_code | description | product_category | units_sold | total_revenue_gbp |
| --- | --- | --- | --- | --- |
| 22423 | REGENCY CAKESTAND 3 TIER | Kitchen & Dining | 13851 | 174156.54 |
| 23843 | PAPER CRAFT , LITTLE BIRDIE | Stationery & Paper | 80995 | 168469.6 |
| 85123A | WHITE HANGING HEART T-LIGHT HOLDER | Lighting & Candles | 37641 | 104462.75 |
| 47566 | PARTY BUNTING | Kitchen & Dining | 18283 | 99445.23 |
| 85099B | JUMBO BAG RED RETROSPOT | Bags & Accessories | 48371 | 94159.81 |
| 23166 | MEDIUM CERAMIC TOP STORAGE JAR | Kitchen & Dining | 78033 | 81700.92 |
| 23084 | RABBIT NIGHT LIGHT | Lighting & Candles | 30739 | 66870.03 |
| 22086 | PAPER CHAIN KIT 50'S CHRISTMAS | Seasonal & Party Gifts | 19329 | 64875.59 |
| 84879 | ASSORTED COLOUR BIRD ORNAMENT | Seasonal & Party Gifts | 36362 | 58927.62 |
| 79321 | CHILLI LIGHTS | Lighting & Candles | 10302 | 54096.36 |


- **Business Interpretation:** Spotlights hero SKUs requiring strict stockout protection.

---

### Query 16 (Intermediate): Day-of-Week Sales Performance (Date/Time Analysis)

- **Business Question:** Which days of the week generate the highest order volume and revenue?

- **Expected Output:** Thursday and Tuesday lead weekday B2B/B2C ordering; Saturday has zero orders.

```sql
SELECT
    o.day_name,
    COUNT(DISTINCT o.invoice_no) AS orders,
    ROUND(SUM(i.total_revenue), 2) AS total_revenue_gbp,
    ROUND(SUM(i.total_revenue) * 1.0 / COUNT(DISTINCT o.invoice_no), 2) AS aov_gbp
FROM fact_orders o
JOIN fact_order_items i ON o.invoice_no = i.invoice_no
GROUP BY o.day_name
ORDER BY total_revenue_gbp DESC;
```

- **Actual Execution Result:** Executed successfully — returned **6** row(s):


| day_name | orders | total_revenue_gbp | aov_gbp |
| --- | --- | --- | --- |
| Thursday | 4209 | 2131755.6 | 506.48 |
| Tuesday | 3509 | 2085115.32 | 594.22 |
| Wednesday | 3667 | 1782465.88 | 486.08 |
| Friday | 3109 | 1767237.27 | 568.43 |
| Monday | 3076 | 1683019.56 | 547.15 |
| Sunday | 2203 | 798311.5 | 362.37 |


- **Business Interpretation:** Zero Saturday orders reflects B2B/warehouse operating schedule; peak mid-week demand.

---

### Query 17 (Intermediate): String Function Search: Christmas & Seasonal Keyword Revenue

- **Business Question:** How much revenue comes from products whose description contains 'CHRISTMAS' or 'XMAS'?

- **Expected Output:** Count of matching SKUs and their total seasonal revenue.

```sql
SELECT
    COUNT(DISTINCT p.stock_code) AS seasonal_skus,
    SUM(i.quantity) AS units_sold,
    ROUND(SUM(i.total_revenue), 2) AS revenue_gbp
FROM fact_order_items i
JOIN dim_products p ON i.stock_code = p.stock_code
WHERE UPPER(p.description) LIKE '%CHRISTMAS%'
   OR UPPER(p.description) LIKE '%XMAS%';
```

- **Actual Execution Result:** Executed successfully — returned **1** row(s):


| seasonal_skus | units_sold | revenue_gbp |
| --- | --- | --- |
| 153 | 312237 | 458906.08 |


- **Business Interpretation:** Uses SQL string filtering (UPPER + LIKE) to isolate holiday merchandise impact.

---

### Query 18 (Intermediate): String Function Analysis: Product Name Length vs Average Price

- **Business Question:** Do products with longer vs. shorter descriptions differ in average unit price?

- **Expected Output:** Grouped by description length bucket using LENGTH().

```sql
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
```

- **Actual Execution Result:** Executed successfully — returned **3** row(s):


| desc_length_bucket | sku_count | avg_unit_price_gbp |
| --- | --- | --- |
| Medium (20-30 chars) | 2452 | 3.43 |
| Long (>30 chars) | 1093 | 3.07 |
| Short (<20 chars) | 367 | 2.85 |


- **Business Interpretation:** Demonstrates SQL string manipulation (LENGTH) for catalog quality auditing.

---

### Query 19 (Intermediate): Above-Average Order Value Orders (Subquery)

- **Business Question:** How many orders exceed the overall Average Order Value (£518.28), and what % of revenue do they represent?

- **Expected Output:** Count and revenue share of above-AOV orders using a scalar subquery.

```sql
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
```

- **Actual Execution Result:** Executed successfully — returned **2** row(s):


| order_tier | order_count | total_revenue_gbp | revenue_share_pct |
| --- | --- | --- | --- |
| Above Average Order | 4484 | 6689471.83 | 65.28 |
| Below Average Order | 15289 | 3558433.3 | 34.72 |


- **Business Interpretation:** Shows high-value order concentration vs typical basket size.

---

### Query 20 (Intermediate): Repeat vs. One-Time Registered Customers

- **Business Question:** What percentage of registered customers are repeat buyers vs. one-time buyers?

- **Expected Output:** Customer counts, revenue totals, and percentage split.

```sql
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
```

- **Actual Execution Result:** Executed successfully — returned **2** row(s):


| buyer_type | customers | total_revenue_gbp | avg_ltv_gbp |
| --- | --- | --- | --- |
| Repeat Buyer (2+ Orders) | 2829 | 8110621.74 | 2866.96 |
| One-Time Buyer (1 Order) | 1505 | 626605.9 | 416.35 |


- **Business Interpretation:** Quantifies retention strength and revenue reliance on repeat customers.

---

### Query 21 (Intermediate): IQR Outlier vs. Standard Merchandise Sales Impact

- **Business Question:** How much revenue comes from IQR-flagged bulk line items (>£38.40) vs. standard retail line items?

- **Expected Output:** Exact split between 41,124 outlier rows and 481,444 standard rows.

```sql
SELECT
    CASE WHEN is_revenue_outlier_iqr = 1 THEN 'Bulk / IQR Outlier (>£38.40)' ELSE 'Standard Line Item (<=£38.40)' END AS item_segment,
    COUNT(*) AS line_items,
    ROUND(SUM(total_revenue), 2) AS revenue_gbp,
    ROUND(100.0 * SUM(total_revenue) / (SELECT SUM(total_revenue) FROM fact_order_items), 2) AS revenue_share_pct
FROM fact_order_items
GROUP BY is_revenue_outlier_iqr
ORDER BY revenue_gbp DESC;
```

- **Actual Execution Result:** Executed successfully — returned **2** row(s):


| item_segment | line_items | revenue_gbp | revenue_share_pct |
| --- | --- | --- | --- |
| Bulk / IQR Outlier (>£38.40) | 41124 | 5179673.12 | 50.54 |
| Standard Line Item (<=£38.40) | 481444 | 5068232.01 | 49.46 |


- **Business Interpretation:** Proves why deleting statistical outliers would wipe out a massive portion of B2B revenue.

---

### Query 22 (Intermediate): Average Basket Size (Line Items & Units per Order) by Region

- **Business Question:** How many distinct SKUs and total units are inside an average order across regions?

- **Expected Output:** Average line items and units per invoice by region.

```sql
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
```

- **Actual Execution Result:** Executed successfully — returned **3** row(s):


| region | orders | avg_lines_per_order | avg_units_per_order | avg_order_value_gbp |
| --- | --- | --- | --- | --- |
| Rest of World | 126 | 26.05 | 1073.31 | 1750.44 |
| Europe (Excl. UK) | 1746 | 23.13 | 450.77 | 745.83 |
| United Kingdom | 17901 | 26.75 | 259.16 | 487.41 |


- **Business Interpretation:** Europe/RoW orders carry larger unit quantities per shipment to offset cross-border freight.

---

### Query 23 (Advanced): Running Cumulative Revenue & Month-over-Month Growth (CTE + Window LAG)

- **Business Question:** What is the cumulative running revenue and MoM growth rate across full months?

- **Expected Output:** Full months (2010-12 to 2011-11) with cumulative revenue and MoM % change via LAG().

```sql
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
```

- **Actual Execution Result:** Executed successfully — returned **12** row(s):


| year_month | monthly_rev | running_total_gbp | prev_month_rev | mom_growth_pct |
| --- | --- | --- | --- | --- |
| 2010-12 | 775714.95 | 775714.95 | nan | nan |
| 2011-01 | 670439.46 | 1446154.41 | 775714.95 | -13.57 |
| 2011-02 | 507866.54 | 1954020.95 | 670439.46 | -24.25 |
| 2011-03 | 689841.84 | 2643862.79 | 507866.54 | 35.83 |
| 2011-04 | 515469.66 | 3159332.45 | 689841.84 | -25.28 |
| 2011-05 | 740036.33 | 3899368.78 | 515469.66 | 43.57 |
| 2011-06 | 737683.99 | 4637052.77 | 740036.33 | -0.32 |
| 2011-07 | 688252.67 | 5325305.44 | 737683.99 | -6.7 |
| 2011-08 | 724308.16 | 6049613.6 | 688252.67 | 5.24 |
| 2011-09 | 1028345.38 | 7077958.98 | 724308.16 | 41.98 |
| 2011-10 | 1103330.92 | 8181289.9 | 1028345.38 | 7.29 |
| 2011-11 | 1452115.98 | 9633405.88 | 1103330.92 | 31.61 |


- **Business Interpretation:** Tracks cumulative revenue velocity and spots exact acceleration starting Sep 2011.

---

### Query 24 (Advanced): 3-Month Rolling Moving Average Revenue (Window Frame)

- **Business Question:** What is the smoothed 3-month rolling average revenue across full months?

- **Expected Output:** Actual monthly revenue alongside 3-month moving average.

```sql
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
```

- **Actual Execution Result:** Executed successfully — returned **12** row(s):


| year_month | monthly_rev | rolling_3m_avg_gbp |
| --- | --- | --- |
| 2010-12 | 775714.95 | 775714.95 |
| 2011-01 | 670439.46 | 723077.2 |
| 2011-02 | 507866.54 | 651340.32 |
| 2011-03 | 689841.84 | 622715.95 |
| 2011-04 | 515469.66 | 571059.35 |
| 2011-05 | 740036.33 | 648449.28 |
| 2011-06 | 737683.99 | 664396.66 |
| 2011-07 | 688252.67 | 721991.0 |
| 2011-08 | 724308.16 | 716748.27 |
| 2011-09 | 1028345.38 | 813635.4 |
| 2011-10 | 1103330.92 | 951994.82 |
| 2011-11 | 1452115.98 | 1194597.43 |


- **Business Interpretation:** Smooths short-term spikes to reveal underlying upward trajectory in H2 2011.

---

### Query 25 (Advanced): Top 3 Products Within Each Product Category (DENSE_RANK Window Function)

- **Business Question:** What are the top 3 revenue-generating products inside every derived product category?

- **Expected Output:** Top 3 SKUs per category using PARTITION BY product_category.

```sql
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
```

- **Actual Execution Result:** Executed successfully — returned **15** row(s):


| product_category | cat_rank | stock_code | description | revenue_gbp |
| --- | --- | --- | --- | --- |
| Bags & Accessories | 1 | 85099B | JUMBO BAG RED RETROSPOT | 94159.81 |
| Bags & Accessories | 2 | 22386 | JUMBO BAG PINK POLKADOT | 42401.01 |
| Bags & Accessories | 3 | 23203 | JUMBO BAG VINTAGE DOILY | 42030.34 |
| Garden & Outdoor | 1 | 20685 | DOORMAT RED RETROSPOT | 28049.54 |
| Garden & Outdoor | 2 | 22138 | BAKING SET 9 PIECE RETROSPOT | 24185.27 |
| Garden & Outdoor | 3 | 22139 | RETROSPOT TEA SET CERAMIC 11 PC | 22868.26 |
| Home & Decor | 1 | 22502 | PICNIC BASKET WICKER SMALL | 51408.77 |
| Home & Decor | 2 | 21137 | BLACK RECORD COVER FRAME | 40633.38 |
| Home & Decor | 3 | 23284 | DOORMAT KEEP CALM AND COME IN | 38133.64 |
| Kids & Toys | 1 | 22457 | NATURAL SLATE HEART CHALKBOARD | 27991.61 |
| Kids & Toys | 2 | 22467 | GUMBALL COAT RACK | 18798.67 |
| Kids & Toys | 3 | 22273 | FELTCRAFT DOLL MOLLY | 12001.59 |
| Kitchen & Dining | 1 | 22423 | REGENCY CAKESTAND 3 TIER | 174156.54 |
| Kitchen & Dining | 2 | 47566 | PARTY BUNTING | 99445.23 |
| Kitchen & Dining | 3 | 23166 | MEDIUM CERAMIC TOP STORAGE JAR | 81700.92 |


- **Business Interpretation:** Gives category managers an exact hero-SKU shortlist for every department.

---

### Query 26 (Advanced): Top 10 Registered Customers Ranked by Lifetime Spend (RANK & % Share)

- **Business Question:** Who are our top 10 highest-spending registered customers and what share of registered revenue do they drive?

- **Expected Output:** Top 10 Customer IDs with rank, order count, lifetime spend, and % share.

```sql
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
```

- **Actual Execution Result:** Executed successfully — returned **10** row(s):


| spend_rank | customer_id | country | total_orders | lifetime_spend_gbp | pct_of_reg_revenue |
| --- | --- | --- | --- | --- | --- |
| 1 | 14646 | Netherlands | 72 | 279138.02 | 3.19 |
| 2 | 18102 | United Kingdom | 60 | 259657.3 | 2.97 |
| 3 | 17450 | United Kingdom | 46 | 194390.79 | 2.22 |
| 4 | 16446 | United Kingdom | 2 | 168472.5 | 1.93 |
| 5 | 14911 | EIRE | 198 | 136161.83 | 1.56 |
| 6 | 12415 | Australia | 20 | 124564.53 | 1.43 |
| 7 | 14156 | EIRE | 54 | 116560.08 | 1.33 |
| 8 | 17511 | United Kingdom | 31 | 91062.38 | 1.04 |
| 9 | 12346 | United Kingdom | 1 | 77183.6 | 0.88 |
| 10 | 16029 | United Kingdom | 62 | 72708.09 | 0.83 |


- **Business Interpretation:** Highlights key account concentration risk (whale B2B buyers).

---

### Query 27 (Advanced): Pareto 80/20 Concentration Summary on Products (Cumulative Window Sum)

- **Business Question:** How many SKUs account for the top 80% of total merchandise revenue?

- **Expected Output:** Count & percentage of SKUs making up 80% of revenue.

```sql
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
```

- **Actual Execution Result:** Executed successfully — returned **1** row(s):


| total_active_skus | skus_for_80pct_revenue | pct_of_skus |
| --- | --- | --- |
| 3912 | 825 | 21.09 |


- **Business Interpretation:** Validates Pareto principle for inventory ABC classification.

---

### Query 28 (Advanced): SQL RFM Scoring & Customer Segmentation (CTEs + NTILE)

- **Business Question:** Can we segment all 4,334 registered customers into RFM tiers directly in SQL?

- **Expected Output:** Customer count and total revenue across RFM Segments (Champions, Loyal, At-Risk, etc.).

```sql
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
```

- **Actual Execution Result:** Executed successfully — returned **5** row(s):


| rfm_segment | customers | avg_recency_days | avg_frequency | total_revenue_gbp |
| --- | --- | --- | --- | --- |
| Champions | 812 | 8.3 | 11.0 | 5015841.42 |
| Loyal High-Value | 1078 | 70.6 | 5.3 | 2660226.54 |
| Hibernating / Low Engagement | 1656 | 173.0 | 1.4 | 744914.19 |
| Recent / Promising | 655 | 25.2 | 1.4 | 257700.12 |
| At Risk (Needs Win-Back) | 133 | 136.3 | 3.5 | 58545.37 |


- **Business Interpretation:** Implements actionable CRM segmentation inside the data warehouse.

---

### Query 29 (Advanced): Customer Cohort Retention by First Purchase Month

- **Business Question:** How many unique customers were acquired each month, and how much revenue did each cohort generate?

- **Expected Output:** Monthly acquisition cohort size and lifetime cohort revenue.

```sql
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
```

- **Actual Execution Result:** Executed successfully — returned **13** row(s):


| cohort_month | acquired_customers | total_cohort_orders | total_cohort_revenue_gbp |
| --- | --- | --- | --- |
| 2010-12 | 884 | 8267 | 4448777.49 |
| 2011-01 | 416 | 2134 | 1097079.8 |
| 2011-02 | 380 | 1552 | 585212.18 |
| 2011-03 | 452 | 1602 | 632624.18 |
| 2011-04 | 300 | 919 | 320808.65 |
| 2011-05 | 284 | 812 | 447781.92 |
| 2011-06 | 242 | 654 | 265418.82 |
| 2011-07 | 187 | 437 | 140559.91 |
| 2011-08 | 169 | 354 | 181772.33 |
| 2011-09 | 299 | 591 | 228059.41 |
| 2011-10 | 357 | 600 | 213796.87 |
| 2011-11 | 323 | 437 | 148677.62 |
| 2011-12 | 41 | 43 | 26658.46 |


- **Business Interpretation:** December 2010 & Q1 2011 cohorts contribute massive cumulative lifetime spend.

---

### Query 30 (Advanced): Top Product Category per Country (ROW_NUMBER Window Function)

- **Business Question:** What is the #1 revenue-generating derived category in each of the top 10 countries?

- **Expected Output:** Top category and revenue for each top country.

```sql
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
```

- **Actual Execution Result:** Executed successfully — returned **10** row(s):


| country | top_category | top_category_rev_gbp | country_total_rev_gbp | top_cat_share_pct |
| --- | --- | --- | --- | --- |
| United Kingdom | Kitchen & Dining | 2058104.9 | 8725129.48 | 23.59 |
| Netherlands | Bags & Accessories | 69425.96 | 283889.34 | 24.46 |
| EIRE | Kitchen & Dining | 82625.74 | 270850.86 | 30.51 |
| Germany | Kitchen & Dining | 58550.91 | 205381.15 | 28.51 |
| France | Kitchen & Dining | 46797.51 | 184493.0 | 25.37 |
| Australia | Kitchen & Dining | 44745.76 | 138103.81 | 32.4 |
| Spain | Kitchen & Dining | 22703.04 | 55706.56 | 40.75 |
| Switzerland | Kitchen & Dining | 18353.52 | 53065.6 | 34.59 |
| Japan | Kitchen & Dining | 8900.96 | 37416.37 | 23.79 |
| Belgium | Kitchen & Dining | 11505.65 | 36927.34 | 31.16 |


- **Business Interpretation:** Reveals regional merchandising preferences for localized homepage banners.

---

### Query 31 (Advanced): Inter-Purchase Gap Analysis for Repeat Customers (LAG on Order Dates)

- **Business Question:** On average, how many days pass between consecutive orders for repeat customers?

- **Expected Output:** Average and max inter-order days across consecutive registered customer orders.

```sql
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
```

- **Actual Execution Result:** Executed successfully — returned **1** row(s):


| repeat_order_intervals | avg_days_between_orders | min_days | max_days |
| --- | --- | --- | --- |
| 12344 | 45.9 | 1.0 | 366.0 |


- **Business Interpretation:** Defines the exact timing window for automated email re-order reminders.

---

### Query 32 (Advanced): Monthly New vs. Returning Customer Revenue Split

- **Business Question:** In each month, how much registered revenue came from first-time buyers vs. returning buyers?

- **Expected Output:** Monthly split showing returning buyers overtaking new buyers rapidly after Q1 2011.

```sql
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
```

- **Actual Execution Result:** Executed successfully — returned **13** row(s):


| year_month | new_customer_rev_gbp | returning_customer_rev_gbp |
| --- | --- | --- |
| 2010-12 | 565199.56 | 0.0 |
| 2011-01 | 289033.29 | 273649.62 |
| 2011-02 | 157250.05 | 285043.54 |
| 2011-03 | 196766.83 | 386377.02 |
| 2011-04 | 119956.15 | 334484.73 |
| 2011-05 | 118577.9 | 540664.59 |
| 2011-06 | 133588.03 | 519676.89 |
| 2011-07 | 72399.78 | 519204.01 |
| 2011-08 | 78467.02 | 557047.36 |
| 2011-09 | 151709.77 | 787042.86 |
| 2011-10 | 162056.38 | 840270.18 |
| 2011-11 | 133595.54 | 1002938.46 |
| 2011-12 | 26658.46 | 485569.62 |


- **Business Interpretation:** Demonstrates compounding value of customer retention as the business matures.

---
