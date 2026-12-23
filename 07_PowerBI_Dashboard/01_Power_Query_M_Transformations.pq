// ============================================================================
// Module 11: Power Query (M) Transformation Scripts for Power BI Desktop
// Update FolderPath parameter to match your local repo path before refreshing.
// ============================================================================

// 1. Fact_Sales Query (loads pre-cleaned Star Schema Fact table)
let
    Source = Csv.Document(
        File.Contents("C:\Users\B RITISH GOUD\.gemini\antigravity\scratch\Retail_Ecommerce_Data_Analytics\07_PowerBI_Dashboard\powerbi_star_schema\Fact_Sales.csv"),
        [Delimiter=",", Columns=13, Encoding=65001, QuoteStyle=QuoteStyle.Csv]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    ChangedTypes = Table.TransformColumnTypes(PromotedHeaders, {
        {"InvoiceNo", type text},
        {"StockCode", type text},
        {"CustomerID", type text},
        {"DateKey", type date},
        {"InvoiceDate", type datetime},
        {"YearMonth", type text},
        {"HourOfDay", Int64.Type},
        {"Country", type text},
        {"Region", type text},
        {"Quantity", Int64.Type},
        {"UnitPrice", Currency.Type},
        {"TotalRevenue", Currency.Type},
        {"IsRevenueOutlier_IQR", Int64.Type}
    })
in
    ChangedTypes;

// 2. Dim_Date Query
let
    Source = Csv.Document(
        File.Contents("C:\Users\B RITISH GOUD\.gemini\antigravity\scratch\Retail_Ecommerce_Data_Analytics\07_PowerBI_Dashboard\powerbi_star_schema\Dim_Date.csv"),
        [Delimiter=",", Columns=11, Encoding=65001, QuoteStyle=QuoteStyle.Csv]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    ChangedTypes = Table.TransformColumnTypes(PromotedHeaders, {
        {"DateKey", type date},
        {"Date", type date},
        {"Year", Int64.Type},
        {"Quarter", type text},
        {"MonthNum", Int64.Type},
        {"MonthName", type text},
        {"YearMonth", type text},
        {"DayOfWeekNum", Int64.Type},
        {"DayName", type text},
        {"IsWeekend", Int64.Type},
        {"IsPartialMonth", Int64.Type}
    })
in
    ChangedTypes;

// 3. Dim_Product Query
let
    Source = Csv.Document(
        File.Contents("C:\Users\B RITISH GOUD\.gemini\antigravity\scratch\Retail_Ecommerce_Data_Analytics\07_PowerBI_Dashboard\powerbi_star_schema\Dim_Product.csv"),
        [Delimiter=",", Columns=3, Encoding=65001, QuoteStyle=QuoteStyle.Csv]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    ChangedTypes = Table.TransformColumnTypes(PromotedHeaders, {
        {"StockCode", type text},
        {"Description", type text},
        {"ProductCategory", type text}
    })
in
    ChangedTypes;

// 4. Dim_Customer Query
let
    Source = Csv.Document(
        File.Contents("C:\Users\B RITISH GOUD\.gemini\antigravity\scratch\Retail_Ecommerce_Data_Analytics\07_PowerBI_Dashboard\powerbi_star_schema\Dim_Customer.csv"),
        [Delimiter=",", Columns=9, Encoding=65001, QuoteStyle=QuoteStyle.Csv]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    ChangedTypes = Table.TransformColumnTypes(PromotedHeaders, {
        {"CustomerID", type text},
        {"CustomerType", type text},
        {"IsRegisteredCustomer", Int64.Type},
        {"Country", type text},
        {"Region", type text},
        {"RecencyDays", Int64.Type},
        {"Frequency", Int64.Type},
        {"Monetary", Currency.Type},
        {"Segment", type text}
    })
in
    ChangedTypes;
