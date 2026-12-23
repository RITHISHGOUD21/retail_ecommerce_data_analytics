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
