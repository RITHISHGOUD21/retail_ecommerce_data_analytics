# Retail & E-Commerce Business Intelligence and Sales Analytics

## 1. Project Overview
This project analyses retail and e-commerce sales data to understand sales performance, revenue trends, product performance and country-wise business performance.

The main objective is to convert raw sales data into meaningful business insights using data analytics and business intelligence techniques.

## 2. Business Objectives
- Calculate total revenue, quantity and orders.
- Identify the highest-revenue country.
- Identify the highest-revenue product.
- Analyse monthly revenue trends.
- Build an interactive Power BI dashboard.

## 3. Tools and Technologies
- Microsoft Power BI
- Power Query
- DAX
- Microsoft Excel
- SQL – Planned
- Python – Planned

## 4. Data Model
The project follows a Star Schema.

### Fact Table
- Fact_Sales

### Dimension Tables
- Dim_Customer
- Dim_Product
- Dim_Date

## 5. DAX Measures

### Total Revenue
```dax
Total Revenue = SUM(Fact_Sales[totalrevenue])
```

### Total Quantity
```dax
Total Quantity = SUM(Fact_Sales[Quantity])
```

### Total Orders
```dax
Total Orders = DISTINCTCOUNT(Fact_Sales[InvoiceNo])
```

## 6. Dashboard KPIs
- Total Revenue: 10.25M
- Total Quantity: Approximately 6M
- Total Orders: Approximately 20K

## 7. Key Business Insights
- Highest-revenue country: United Kingdom — 8,725,129.48
- Highest-revenue product: Regency Cake Stand 3 Tier — 174,156.54
- Highest-revenue month: November 2011 — 1,452,115.98

## 8. Dashboard Features
- KPI Cards
- Monthly Revenue Trend
- Revenue by Country
- Top 10 Products by Revenue
- Country slicer
- YearMonth slicer
- Interactive cross-filtering

## 9. Conclusion
The project demonstrates the use of Power BI to analyse retail sales data, identify business trends and present actionable insights through an interactive dashboard.

## 10. Future Enhancements
- Advanced SQL analysis
- Python exploratory data analysis
- Customer segmentation
- Sales forecasting
- Additional business performance metrics