"""
Modules 9 & 12: Business Analytics, RFM Customer Segmentation & Time-Series Sales Forecasting
Reads:  01_Dataset/processed/online_retail_cleaned.csv
Writes: 08_Business_Insights/rfm_customer_segments.csv
        08_Business_Insights/rfm_segment_summary.csv
        08_Business_Insights/weekly_forecast_evaluation.csv
        08_Business_Insights/rfm_and_forecast_summary.json
        08_Business_Insights/charts/*.png
"""
import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import seaborn as sns
from statsmodels.tsa.holtwinters import Holt, SimpleExpSmoothing

sns.set_theme(style="whitegrid", context="notebook")
plt.rcParams["figure.dpi"] = 140

BASE_DIR = Path(__file__).resolve().parent.parent
CLEAN_CSV = BASE_DIR / "01_Dataset" / "processed" / "online_retail_cleaned.csv"
OUT_DIR = BASE_DIR / "08_Business_Insights"
CHART_DIR = OUT_DIR / "charts"
CHART_DIR.mkdir(parents=True, exist_ok=True)


def run_rfm(df: pd.DataFrame) -> dict:
    df_reg = df[df["IsRegisteredCustomer"] == 1].copy()
    snapshot_date = df_reg["InvoiceDate"].max() + pd.Timedelta(days=1)

    rfm = (
        df_reg.groupby("CustomerID", as_index=False)
        .agg(
            Country=("Country", lambda s: s.mode().iloc[0]),
            Region=("Region", lambda s: s.mode().iloc[0]),
            LastPurchaseDate=("InvoiceDate", "max"),
            RecencyDays=("InvoiceDate", lambda s: (snapshot_date - s.max()).days),
            Frequency=("InvoiceNo", "nunique"),
            TotalUnits=("Quantity", "sum"),
            Monetary=("TotalRevenue", "sum"),
        )
    )
    rfm["Monetary"] = rfm["Monetary"].round(2)

    # Rank-based quartile scoring (1-4) so ties never break qcut
    rfm["R_Score"] = pd.qcut(rfm["RecencyDays"].rank(method="first"), 4, labels=[4, 3, 2, 1]).astype(int)
    rfm["F_Score"] = pd.qcut(rfm["Frequency"].rank(method="first"), 4, labels=[1, 2, 3, 4]).astype(int)
    rfm["M_Score"] = pd.qcut(rfm["Monetary"].rank(method="first"), 4, labels=[1, 2, 3, 4]).astype(int)
    rfm["RFM_Score_Total"] = rfm["R_Score"] + rfm["F_Score"] + rfm["M_Score"]

    def label_segment(row):
        r, f, m = row["R_Score"], row["F_Score"], row["M_Score"]
        if r == 4 and f >= 3 and m >= 3:
            return "Champions"
        if f >= 3 and m >= 3:
            return "Loyal High-Value"
        if r >= 3 and f <= 2:
            return "Recent / Promising"
        if r <= 2 and f >= 3:
            return "At Risk (Win-Back)"
        return "Hibernating / Low"

    rfm["Segment"] = rfm.apply(label_segment, axis=1)
    rfm = rfm.sort_values("Monetary", ascending=False).reset_index(drop=True)
    rfm.to_csv(OUT_DIR / "rfm_customer_segments.csv", index=False)

    seg_summary = (
        rfm.groupby("Segment", as_index=False)
        .agg(
            Customers=("CustomerID", "count"),
            AvgRecencyDays=("RecencyDays", "mean"),
            AvgFrequency=("Frequency", "mean"),
            AvgMonetary=("Monetary", "mean"),
            TotalRevenue=("Monetary", "sum"),
        )
        .sort_values("TotalRevenue", ascending=False)
    )
    seg_summary["CustomerShare_Pct"] = (seg_summary["Customers"] / seg_summary["Customers"].sum() * 100).round(2)
    seg_summary["RevenueShare_Pct"] = (seg_summary["TotalRevenue"] / seg_summary["TotalRevenue"].sum() * 100).round(2)
    for col in ["AvgRecencyDays", "AvgFrequency", "AvgMonetary", "TotalRevenue"]:
        seg_summary[col] = seg_summary[col].round(2)
    seg_summary.to_csv(OUT_DIR / "rfm_segment_summary.csv", index=False)

    # Chart 1: RFM Segment Customers vs Revenue Share
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5))
    sns.barplot(data=seg_summary, y="Segment", x="CustomerShare_Pct", hue="Segment", palette="Blues_r", legend=False, ax=axes[0])
    axes[0].set_title("Customer Share by RFM Segment (%)", fontweight="bold")
    axes[0].set_xlabel("% of Registered Customers")
    axes[0].set_xlim(0, seg_summary["CustomerShare_Pct"].max() * 1.25)
    for i, r in enumerate(seg_summary.itertuples()):
        axes[0].text(r.CustomerShare_Pct + 0.8, i, f"{r.CustomerShare_Pct:.1f}% ({r.Customers:,})", va="center", fontsize=8.5)

    sns.barplot(data=seg_summary, y="Segment", x="RevenueShare_Pct", hue="Segment", palette="Greens_r", legend=False, ax=axes[1])
    axes[1].set_title("Revenue Share by RFM Segment (%)", fontweight="bold")
    axes[1].set_xlabel("% of Registered Customer Revenue")
    axes[1].set_ylabel("")
    axes[1].set_xlim(0, seg_summary["RevenueShare_Pct"].max() * 1.28)
    for i, r in enumerate(seg_summary.itertuples()):
        axes[1].text(r.RevenueShare_Pct + 0.8, i, f"{r.RevenueShare_Pct:.1f}% (£{r.TotalRevenue:,.0f})", va="center", fontsize=8.5)

    plt.suptitle("RFM Customer Segmentation: Volume vs. Value Contribution", fontsize=13, fontweight="bold")
    plt.tight_layout()
    plt.savefig(CHART_DIR / "01_rfm_segment_distribution.png", dpi=150)
    plt.close()

    # Chart 2: Recency vs Monetary colored by Segment
    fig, ax = plt.subplots(figsize=(10, 5.2))
    sns.scatterplot(data=rfm, x="RecencyDays", y="Monetary", hue="Segment", alpha=0.65, s=30, ax=ax)
    ax.set_yscale("log")
    ax.set_title("RFM Customer Map: Recency vs. Monetary Spend (Log Scale)", fontsize=12.5, fontweight="bold")
    ax.set_xlabel("Recency (Days Since Last Purchase)")
    ax.set_ylabel("Total Monetary Spend £ (Log Scale)")
    plt.tight_layout()
    plt.savefig(CHART_DIR / "02_rfm_recency_vs_monetary.png", dpi=150)
    plt.close()

    return {
        "snapshot_date": snapshot_date.strftime("%Y-%m-%d"),
        "registered_customers": int(len(rfm)),
        "segments": seg_summary.to_dict(orient="records"),
        "top5_customers": rfm.head(5)[["CustomerID", "Country", "RecencyDays", "Frequency", "Monetary", "Segment"]].to_dict(orient="records"),
    }


def eval_metrics(y_true, y_pred):
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)
    mae = float(np.mean(np.abs(y_true - y_pred)))
    rmse = float(np.sqrt(np.mean((y_true - y_pred) ** 2)))
    mape = float(np.mean(np.abs((y_true - y_pred) / np.where(y_true == 0, np.nan, y_true))) * 100)
    return {"MAE_GBP": round(mae, 2), "RMSE_GBP": round(rmse, 2), "MAPE_Pct": round(mape, 2)}


def run_forecasting(df: pd.DataFrame) -> dict:
    # Build complete weekly time series (Monday-Sunday weeks), dropping partial last week (Dec 5-9, 2011)
    df_ts = df.copy()
    df_ts["WeekStart"] = df_ts["InvoiceDate"].dt.to_period("W-SUN").apply(lambda p: p.start_time)
    weekly = (
        df_ts.groupby("WeekStart", as_index=False)
        .agg(Orders=("InvoiceNo", "nunique"), WeeklyRevenue=("TotalRevenue", "sum"))
        .sort_values("WeekStart")
        .reset_index(drop=True)
    )
    # Exclude partial trailing week (2011-12-05 only has 5 days)
    max_date = df_ts["InvoiceDate"].max()
    last_week_start = weekly["WeekStart"].iloc[-1]
    if (max_date - last_week_start).days < 6:
        partial_week_dropped = str(last_week_start.date())
        weekly_full = weekly.iloc[:-1].copy()
    else:
        partial_week_dropped = None
        weekly_full = weekly.copy()

    # Train/Test split: last 10 weeks as out-of-sample test (~19%)
    test_h = 10
    train = weekly_full.iloc[:-test_h].copy()
    test = weekly_full.iloc[-test_h:].copy()

    y_train = train["WeeklyRevenue"].values
    y_test = test["WeeklyRevenue"].values

    # Model 1: Naive Baseline (last observed training week)
    pred_naive = np.repeat(y_train[-1], test_h)

    # Model 2: 4-Week Moving Average Baseline
    pred_ma4 = np.repeat(np.mean(y_train[-4:]), test_h)

    # Model 3: Simple Exponential Smoothing
    ses_fit = SimpleExpSmoothing(y_train, initialization_method="estimated").fit()
    pred_ses = ses_fit.forecast(test_h)

    # Model 4: Holt's Linear Trend
    holt_fit = Holt(y_train, initialization_method="estimated").fit()
    pred_holt = holt_fit.forecast(test_h)

    models_eval = [
        {"Model": "Naive (Last Train Week)", **eval_metrics(y_test, pred_naive)},
        {"Model": "4-Week Moving Average", **eval_metrics(y_test, pred_ma4)},
        {"Model": "Simple Exponential Smoothing", **eval_metrics(y_test, pred_ses)},
        {"Model": "Holt Linear Trend", **eval_metrics(y_test, pred_holt)},
    ]
    eval_df = pd.DataFrame(models_eval).sort_values("RMSE_GBP")
    eval_df.to_csv(OUT_DIR / "weekly_forecast_evaluation.csv", index=False)

    # Save forecast comparison table
    test_comp = test[["WeekStart", "WeeklyRevenue"]].copy()
    test_comp["Naive_Pred"] = np.round(pred_naive, 2)
    test_comp["MA4_Pred"] = np.round(pred_ma4, 2)
    test_comp["SES_Pred"] = np.round(pred_ses, 2)
    test_comp["Holt_Pred"] = np.round(pred_holt, 2)
    test_comp.to_csv(OUT_DIR / "weekly_forecast_test_predictions.csv", index=False)

    # Chart 3: Train vs Test Forecast Plot
    fig, ax = plt.subplots(figsize=(11.5, 5.2))
    ax.plot(train["WeekStart"], train["WeeklyRevenue"] / 1e3, label="Train Actual (43 Full Weeks)", color="#1B365D", linewidth=2)
    ax.plot(test["WeekStart"], test["WeeklyRevenue"] / 1e3, label="Test Actual (10 Holdout Weeks)", color="#2F855A", marker="o", linewidth=2.2)
    ax.plot(test["WeekStart"], pred_holt / 1e3, label="Holt Linear Trend Forecast", color="#DD6B20", linestyle="--", marker="s", linewidth=2)
    ax.plot(test["WeekStart"], pred_ma4 / 1e3, label="4-Week Moving Avg Baseline", color="#805AD5", linestyle=":", linewidth=2)
    ax.axvline(test["WeekStart"].iloc[0], color="#718096", linestyle="-.", linewidth=1.2, label="Train/Test Split")
    ax.set_title("Weekly Revenue Forecasting: Holdout Validation (Excl. Partial Dec Week)", fontsize=12.5, fontweight="bold")
    ax.set_xlabel("Week Start Date")
    ax.set_ylabel("Weekly Revenue (£ Thousands)")
    ax.yaxis.set_major_formatter(mtick.StrMethodFormatter("£{x:,.0f}k"))
    ax.legend()
    plt.tight_layout()
    plt.savefig(CHART_DIR / "03_weekly_sales_forecast_validation.png", dpi=150)
    plt.close()

    return {
        "total_full_weeks": int(len(weekly_full)),
        "partial_week_excluded": partial_week_dropped,
        "train_weeks": int(len(train)),
        "test_weeks": int(len(test)),
        "train_period": f"{train['WeekStart'].iloc[0].date()} to {train['WeekStart'].iloc[-1].date()}",
        "test_period": f"{test['WeekStart'].iloc[0].date()} to {test['WeekStart'].iloc[-1].date()}",
        "model_metrics": eval_df.to_dict(orient="records"),
    }


def main():
    print("Loading cleaned dataset for RFM & Forecasting...")
    df = pd.read_csv(
        CLEAN_CSV,
        dtype={"InvoiceNo": str, "StockCode": str, "CustomerID": str},
        parse_dates=["InvoiceDate"]
    )
    rfm_res = run_rfm(df)
    fc_res = run_forecasting(df)

    summary = {"rfm": rfm_res, "forecasting": fc_res}
    with open(OUT_DIR / "rfm_and_forecast_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, default=str)
    print(json.dumps(summary, indent=2, default=str))


if __name__ == "__main__":
    main()
