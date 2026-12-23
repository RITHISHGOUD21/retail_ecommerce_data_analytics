# Module 12: Sales Forecasting Methodology, Results & Limitations

**Script:** [build_rfm_and_forecasting.py](build_rfm_and_forecasting.py)  
**Validation Output:** [weekly_forecast_evaluation.csv](weekly_forecast_evaluation.csv) | [weekly_forecast_test_predictions.csv](weekly_forecast_test_predictions.csv)  
**Chart:** [03_weekly_sales_forecast_validation.png](charts/03_weekly_sales_forecast_validation.png)

---

## 1. Time-Series Suitability Assessment (Honest Evaluation)
- **English:** Before fitting any forecasting model, we audited whether our dataset supports reliable future predictions:
  1. **Monthly Granularity Check:** Only **12 full months** (`2010-12` to `2011-11`) exist (`2011-12` has only 9 days). Because seasonal models like SARIMA require at least **24–36 months** to observe repeating yearly cycles, **multi-year monthly forecasting is NOT statistically reliable** on this dataset.
  2. **Weekly Granularity Evaluation:** Aggregating to **complete 7-day weeks** (excluding the partial trailing week starting `2011-12-05`) gives **`52` full weeks** (`2010-11-29` through `2011-11-28`), enabling an honest short-term **train/test baseline evaluation**.
- **Telugu (తెలుగులో):** ఫోర్‌కాస్టింగ్ చేసే ముందు డేటా సరిపోతుందా లేదా అని చెక్ చేయడం చాలా ముఖ్యం. మన దగ్గర కేవలం **12 పూర్తి నెలల** డేటా మాత్రమే ఉంది—కాబట్టి సంవత్సరాల వారీగా ఉండే సీజనాలిటీని (multi-year seasonality) అంచనా వేయడం కష్టం. అందుకే మనం వారం వారీ (52 full weeks) డేటాపై **Baseline & Trend Forecasting** చేసి, నిజమైన error metrics (MAE, RMSE, MAPE) తో పరీక్షించాము.

---

## 2. Train / Test Split & Baseline Models
- **Training Window (`42` weeks):** `2010-11-29` to `2011-09-19`
- **Holdout Test Window (`10` weeks):** `2011-09-26` to `2011-11-28` (captures the Q4 ramp-up)
- **Models Evaluated:**
  1. **Naive Baseline:** Repeats the last observed training week's revenue.
  2. **4-Week Moving Average:** Averages the final 4 training weeks.
  3. **Simple Exponential Smoothing (SES):** Weighted average giving higher weight to recent weeks.
  4. **Holt's Linear Trend:** Captures both level and upward trend (`statsmodels.tsa.holtwinters.Holt`).

---

## 3. Verified Holdout Error Metrics

| Model | MAE (£) | RMSE (£) | MAPE (%) | Rank |
| :--- | ---: | ---: | ---: | :---: |
| **Holt Linear Trend** | **£35,690.08** | **£45,954.30** | **11.79%** | **#1 (Best)** |
| Naive (Last Train Week) | £55,285.88 | £65,964.36 | 22.05% | #2 |
| 4-Week Moving Average | £69,607.69 | £84,434.33 | 21.91% | #3 |
| Simple Exponential Smoothing | £73,485.34 | £88,369.47 | 23.18% | #4 |

### Interpreting Error Metrics (English & Telugu)
- **MAE (`£35,690.08`):** On average, Holt's Linear Trend missed weekly actual revenue by ~£35.7k across the 10-week test period.
- **RMSE (`£45,954.30`):** Penalizes larger misses (such as peak November weeks); substantially lower than flat baselines (~£66k–£88k).
- **MAPE (`11.79%`):** Mean absolute percentage error of 11.79% vs ~22–23% for flat baselines—demonstrating that capturing trend cuts forecast error nearly in half.

---

## 4. Explicit Model Limitations (Must Be Disclosed)
1. **Single-Year History:** Without 2+ years of data, no model can separate structural growth from recurring November–December holiday seasonality.
2. **No Exogenous Features:** Marketing spend, bulk wholesale contract timing, price changes, and inventory stockouts are absent.
3. **Wholesale Volatility:** A single £168k bulk invoice can swing an entire week's error significantly.
4. **Conclusion:** This model serves as an **educational baseline for short-term trend direction**, not a production-grade multi-quarter financial budget forecast.
