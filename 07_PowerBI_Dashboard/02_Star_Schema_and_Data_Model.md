# Power BI Star Schema Data Model & Relationships Guide

## 1. Why Star Schema? (English & Telugu)
- **English:** In Power BI, keeping everything inside one flat 522k-row table slows down slicers and makes DAX time-intelligence error-prone. Splitting the model into one **Fact Table (`Fact_Sales`)** surrounded by three **Dimension Tables (`Dim_Date`, `Dim_Product`, `Dim_Customer`)** creates a clean **Star Schema**—faster compression, unambiguous filtering, and proper `PREVIOUSMONTH()` time-intelligence.
- **Telugu (తెలుగులో):** Power BI లో లక్షలాది వరుసలను ఒకే టేబుల్‌లో ఉంచితే రిపోర్ట్ స్లో అవుతుంది. అందుకే మధ్యలో సేల్స్ నంబర్లు ఉండే **Fact_Sales** టేబుల్, చుట్టూ తేదీ (`Dim_Date`), ప్రొడక్ట్ (`Dim_Product`), మరియు కస్టమర్ (`Dim_Customer`) టేబుల్స్ ఉంచి **Star Schema** తయారు చేస్తాము. దీనివల్ల డ్యాష్‌బోర్డ్ వేగంగా పనిచేస్తుంది మరియు DAX ఫార్ములాలు కరెక్ట్‌గా వస్తాయి.

---

## 2. Star Schema Diagram

```text
                    ┌─────────────────┐
                    │    Dim_Date     │
                    │  (PK: DateKey)  │
                    └────────┬────────┘
                             │ 1
                             │
                             │ *
┌─────────────────┐ 1     * ┌┴────────────────┐ *     1 ┌─────────────────┐
│   Dim_Product   ├─────────┤   Fact_Sales    ├─────────┤  Dim_Customer   │
│ (PK: StockCode) │         │ (522,568 rows)  │         │(PK: CustomerID) │
└─────────────────┘         └─────────────────┘         └─────────────────┘
```

---

## 3. Exact Relationships Specification

| From Table (Fact) | From Column | To Table (Dimension) | To Column | Cardinality | Cross-Filter Direction | Active |
| :--- | :--- | :--- | :--- | :--- | :--- | :---: |
| `Fact_Sales` | `DateKey` | `Dim_Date` | `DateKey` | Many-to-One (`*:1`) | Single (`Dim_Date` → `Fact_Sales`) | Yes |
| `Fact_Sales` | `StockCode` | `Dim_Product` | `StockCode` | Many-to-One (`*:1`) | Single (`Dim_Product` → `Fact_Sales`) | Yes |
| `Fact_Sales` | `CustomerID` | `Dim_Customer` | `CustomerID` | Many-to-One (`*:1`) | Single (`Dim_Customer` → `Fact_Sales`) | Yes |

### Important Power BI Modeling Rules
1. **Mark as Date Table:** Select `Dim_Date` → *Table tools* → *Mark as date table* → Choose `DateKey` column.
2. **Sort by Column:** Sort `Dim_Date[MonthName]` by `Dim_Date[MonthNum]`, and `Dim_Date[DayName]` by `Dim_Date[DayOfWeekNum]`.
3. **Hide Foreign Keys in Report View:** Hide `Fact_Sales[DateKey]`, `Fact_Sales[StockCode]`, and `Fact_Sales[CustomerID]` so report users always slice via Dimension tables.
4. **Calculated Column vs. Measure Rule:** Use **Measures** (in `_Measures`) for all aggregations (`Total Revenue`, `AOV`, `MoM Growth %`) so they respond dynamically to slicers; use **Calculated Columns** only when row-level filtering/slicing is required (such as `LineValueBucket`).
