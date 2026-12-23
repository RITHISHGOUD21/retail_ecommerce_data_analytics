# Evidence-Based Business Insights & Strategic Recommendations (Module 13)

**Baseline Scope:** `522,568` cleaned merchandise transactions | `19,773` orders | `£10,247,905.13` total revenue | `4,334` registered customers (`£8,737,227.64`).

---

## Executive Summary (English & Telugu)
- **English:** Analysis across Excel, Python, Statistics, and SQL reveals a classic **high-concentration B2B/B2C hybrid retail business**: 40.7% of registered customers generate 83.6% of registered revenue, 21.1% of SKUs drive 80% of sales, Q4 seasonal surge peaks in November (`£1.45M`), and cancellations represent `-£893,979.73` in lost gross value.
- **Telugu (తెలుగులో):** ఈ డేటాను పరిశీలించగా తెలిసిన ముఖ్య విషయం ఏమిటంటే—బిజినెస్ ఆదాయంలో ఎక్కువ భాగం కొద్దిమంది లాయల్ కస్టమర్లు (40.7% కస్టమర్లు → 83.6% ఆదాయం), మరియు 21% టాప్ ప్రొడక్ట్‌ల నుండే వస్తోంది. నవంబర్ నెలలో సేల్స్ గరిష్టంగా (£1.45M) ఉన్నాయి. అదే సమయంలో క్యాన్సిల్ అయిన ఆర్డర్ల వల్ల £893k నష్టం కనిపిస్తోంది. వీటిని దృష్టిలో ఉంచుకుని 12 కీలక బిజినెస్ సూచనలు తయారు చేశాము.

---

## 12 Evidence-Based Business Insights

### Insight 1: Extreme Pareto Revenue Concentration Across Products (SKUs)
- **What Was Discovered:** A small core of the catalog drives the overwhelming majority of merchandise revenue.
- **Supporting Data:** Out of **`3,912`** active SKUs, just **`825` SKUs (`21.09%`)** generate **80% of total revenue** (SQL Q27 & Python Pareto analysis). Top hero SKUs include `22423 - REGENCY CAKESTAND 3 TIER` (`£174,156.54`, `13,851` units) and `23843 - PAPER CRAFT , LITTLE BIRDIE` (`£168,469.60`, `80,995` units).
- **Why It Matters:** Treating all 3,912 SKUs with identical safety stock wastes working capital on slow movers while risking stockouts on the top 21%.
- **Recommended Action:** Implement **ABC Inventory Classification**—assign automated reorder alerts and 30-day safety buffers to the top 825 "Class A" SKUs, while bundling or liquidating bottom "Class C" long-tail SKUs.
- **Potential Impact:** Reduces stockout-driven lost sales during peak Q4 months and lowers warehouse holding cost on slow-moving stock.

### Insight 2: Repeat Buyers Drive 92.8% of Registered Customer Revenue
- **What Was Discovered:** Customer retention—not one-off acquisition—is the true financial engine of the business.
- **Supporting Data:** Among `4,334` registered customers, **`2,829` Repeat Buyers (`65.27%`)** generated **`£8,110,621.74` (`92.83%`** of registered revenue, avg LTV **`£2,866.96`**), whereas `1,505` One-Time Buyers (`34.73%`) contributed only **`£626,605.90` (`7.17%`**, avg LTV **`£416.35`**) (SQL Q20).
- **Why It Matters:** A repeat buyer delivers nearly **6.9× higher lifetime value** than a one-time buyer.
- **Recommended Action:** Launch an automated **post-purchase onboarding & second-order incentive flow** triggered around day 30–40 (aligned with the **45.9-day** average inter-purchase interval from SQL Q31).
- **Potential Impact:** Converting even 10–15% of one-time buyers (`~150–225` customers) into repeat buyers adds meaningful recurring revenue without new ad-spend.

### Insight 3: RFM Champions & Loyal Segments Account for 83.6% of Registered Revenue
- **What Was Discovered:** Nearly 84% of identifiable customer revenue is concentrated in two upper RFM tiers, while 197 formerly frequent buyers have gone quiet.
- **Supporting Data:** RFM segmentation (snapshot `2011-12-10`) shows **`774` Champions (`17.86%`)** generate **`£4,773,064.31` (`54.63%`)** (avg `11.4` orders, recency `7.7` days) and **`991` Loyal High-Value (`22.87%`)** generate **`£2,531,658.28` (`28.98%`)**. Meanwhile, **`197` At-Risk customers** (avg `2.98` orders) have not purchased in **`144.7` days** (`£81,246.02` historical spend).
- **Why It Matters:** Losing even a small fraction of Champions/Loyal buyers creates severe revenue volatility.
- **Recommended Action:** Assign dedicated account management / VIP early-access perks to the `774` Champions, and deploy a targeted **Win-Back email campaign** (tiered discount or catalog refresh) to the `197` At-Risk accounts.
- **Potential Impact:** Protects the `£7.30M` Champions + Loyal revenue base and recovers dormant multi-order buyers.

### Insight 4: Strong Q4 Holiday Seasonality Driven by Sep–Nov Acceleration
- **What Was Discovered:** Revenue surges sharply from September through November before the partial December cutoff.
- **Supporting Data:** Full-month revenue rose from **`£724,308.16`** in Aug 2011 to **`£1,028,345.38`** (+41.98% MoM) in Sep, **`£1,103,330.92`** in Oct, and peaked at **`£1,452,115.98`** in Nov 2011 (`2,751` orders). Those three months alone generated **`£3,583,792.28` (`34.97%`** of full-period sales).
- **Why It Matters:** Flat year-round inventory and staffing plans fail under a 2× volume surge in Q4 (Feb `1,093` orders vs Nov `2,751` orders).
- **Recommended Action:** Front-load inventory procurement and temporary fulfillment capacity by **late August**, ahead of the September B2B wholesale restocking wave.
- **Potential Impact:** Prevents Q4 fulfillment bottlenecks and captures full peak-season gift demand.

### Insight 5: Heavy Domestic UK Reliance vs. High-AOV International Wholesale Hubs
- **What Was Discovered:** While the UK dominates total volume, international markets like the Netherlands and Australia exhibit 5×–6× higher Average Order Value.
- **Supporting Data:** The **United Kingdom** drives **`£8,725,129.48` (`85.14%` of revenue)** across `17,901` orders (AOV **`£487.41`**). By contrast, **Netherlands** (`£283,889.34`, `93` orders, AOV **`£3,052.57`**), **Australia** (`£138,103.81`, `56` orders, AOV **`£2,466.14`**), and **Japan** (`£37,416.37`, `19` orders, AOV **`£1,969.28`**) operate as large-basket wholesale importers.
- **Why It Matters:** High reliance on a single domestic market creates macro exposure, while high-AOV European/APAC accounts represent efficient bulk growth.
- **Recommended Action:** Create dedicated **B2B wholesale export tiers** (pallet shipping discounts & localized currency invoicing) targeting Germany (`443` orders, AOV `£463.61`) and France (`382` orders, AOV `£482.97`) to lift their basket sizes toward Netherlands/EIRE benchmarks.
- **Potential Impact:** Diversifies geographic risk and raises European AOV without proportionally increasing order-handling overhead.

### Insight 6: Cancellation Losses Represent ~8.7% of Valid Merchandise Revenue
- **What Was Discovered:** Cancelled invoices (`'C...'`) represent a major leakage channel that requires proactive tracking.
- **Supporting Data:** `9,251` cancelled transaction rows total **`-£893,979.73`**, equivalent to **`8.72%`** of valid merchandise revenue (`£10,247,905.13`).
- **Why It Matters:** High cancellation rates waste pick-pack labor, reverse-logistics cost, and temporarily lock inventory.
- **Recommended Action:** Audit the top 20 most-cancelled SKUs and customers in `01_Dataset/processed/cancelled_transactions.csv` to separate **B2B order-entry mistakes** (e.g., cancelled & immediately re-ordered huge bulk invoices) from **product quality/damage issues**.
- **Potential Impact:** Even a 15–20% reduction in avoidable cancellations improves operational efficiency and net realized revenue.

### Insight 7: Guest / Unregistered Checkouts Account for £1.51M in Untracked Revenue
- **What Was Discovered:** Nearly 15% of valid merchandise revenue cannot be tied to a `CustomerID` for CRM or retention marketing.
- **Supporting Data:** `131,418` guest line items across `1,371` orders generated **`£1,510,677.49` (`14.74%`** of total revenue), with an unusually high UK Guest AOV of **`£1,121.24`** vs Registered UK AOV of **`£436.87`** (SQL Q12).
- **Why It Matters:** These high-value guest buyers cannot receive win-back emails, loyalty perks, or personalized re-order nudges.
- **Recommended Action:** Add a friction-free **"Save Order & Unlock Trade Discount" account creation prompt** at post-checkout confirmation, and audit POS/system integration gaps that leave wholesale orders untagged.
- **Potential Impact:** Recovers visibility into `£1.51M` of high-AOV sales and expands the addressable CRM database.

### Insight 8: B2B Bulk Outliers Drive Half of Total Revenue Despite Being <8% of Rows
- **What Was Discovered:** Order and line-item distributions are heavily right-skewed (`Skewness = 52.88` for Order Revenue; Mean AOV `£518.28` vs Median `£302.20`).
- **Supporting Data:** The **`41,124` IQR-flagged line items (`>£38.40`, only `7.87%` of rows)** generate **`£5,179,673.12` (`50.54%` of total revenue)**, while the remaining `92.13%` of rows generate `49.46%` (SQL Q21).
- **Why It Matters:** Reporting only the arithmetic mean (`£518.28`) misleads teams designing B2C retail promos when the *typical* order is `£302.20`.
- **Recommended Action:** Segment internal reporting and pricing workflows into **Retail B2C (`<=£300` median-focused)** and **Wholesale B2B (`>£1,000` volume-tiered)**.
- **Potential Impact:** Prevents B2C promo margins from being misapplied to wholesale orders and improves KPI target accuracy.

### Insight 9: Top Two Derived Categories Generate 43.4% of Revenue
- **What Was Discovered:** Revenue concentrates heavily in everyday home/kitchen gifts rather than niche toys or garden goods.
- **Supporting Data:** **`Kitchen & Dining`** leads with **`£2,499,925.39` (`24.39%`)**, followed by **`Home & Decor`** at **`£1,951,804.15` (`19.05%`)** and **`Bags & Accessories`** at **`£1,318,093.60` (`12.86%`)** (SQL Q13). Together, the top 3 categories represent **`56.30%`** of all sales.
- **Why It Matters:** Merchandising and homepage placement should mirror actual demand density.
- **Recommended Action:** Feature Kitchen & Dining + Home & Decor bundles prominently across global storefronts (Kitchen & Dining is the #1 category in 9 of the top 10 countries, SQL Q30), and cross-sell high-margin Lighting & Candles (`10.09%`) at checkout.
- **Potential Impact:** Increases units per order and category cross-penetration.

### Insight 10: Weekday & Midday Demand Concentration (Zero Saturday Orders)
- **What Was Discovered:** Ordering follows a pronounced weekday business-hours curve with zero Saturday activity.
- **Supporting Data:** **Thursday (`£2,131,755.60`, `4,209` orders)** and **Tuesday (`£2,085,115.32`, `3,509` orders)** are top revenue days; **10:00–15:00** captures peak hourly demand (peaking at **12:00 PM with `3,204` orders**); **Saturday has `0` orders** and Sunday generates only `£798,311.50` (`7.79%`) (SQL Q10 & Q16).
- **Why It Matters:** Peak server load, customer service inquiries, and warehouse picking occur mid-week between 10 AM and 3 PM.
- **Recommended Action:** Schedule promotional email blasts for **Tuesday and Thursday mornings (08:30–09:30)**, align support shifts with the **10:00–15:00** peak window, and test weekend B2C flash promotions to unlock idle Saturday/Sunday capacity.
- **Potential Impact:** Maximizes campaign open-to-order conversion and balances warehouse throughput.

### Insight 11: Dec 2010 & Q1 2011 Cohorts Drive Over Half of Registered Revenue
- **What Was Discovered:** Early-acquired customers continued ordering repeatedly throughout 2011, compounding cohort value.
- **Supporting Data:** The `884` customers acquired in **`2010-12`** generated **`£4,448,777.49`** across `8,267` orders; combined with **`2011-01` (`£1,097,079.80`)** and **`2011-02` (`£585,212.18`)**, the first 3 cohorts contributed **`£6,131,069.47` (`70.17%`** of registered revenue) (SQL Q29). By Nov 2011, returning customers drove `£1,002,938.46` vs `£133,595.54` from new buyers (SQL Q32).
- **Why It Matters:** Early onboarding quality permanently lifts 12-month LTV, whereas late-2011 cohorts need nurturing to match early retention curves.
- **Recommended Action:** Track **90-day cohort retention KPIs** for every newly acquired monthly cohort (especially the `357` Oct 2011 and `323` Nov 2011 seasonal buyers) to convert Q4 holiday shoppers into year-round 2012 repeat customers.
- **Potential Impact:** Prevents the typical post-holiday January–February churn cliff (`-13.6%` and `-24.3%` MoM drops observed in Jan–Feb 2011).

### Insight 12: Order Volume (Units) Is the Dominant Statistical Driver of Order Revenue
- **What Was Discovered:** Order size in units strongly predicts invoice value, whereas unit price shows near-zero linear correlation with order value.
- **Supporting Data:** Order-level Pearson correlation between `TotalUnits` and `OrderRevenue` is **`r = +0.8920`** (Spearman `0.78`), while `AvgItemPrice` vs `OrderRevenue` is **`r = +0.0805`** (`ItemLines` vs `OrderRevenue` `r = +0.2371`).
- **Why It Matters:** Customers spend more by buying **more units per order** (multi-packs, bundles, wholesale cartons) rather than buying higher-priced single luxury items.
- **Recommended Action:** Introduce **quantity-break pricing** (e.g., *"Buy 6+ units, save 5%; Buy 24+ units, save 10%"*) and curated multi-item gift bundles to raise average units per order (`281.26` mean / `152` median).
- **Potential Impact:** Directly lifts Average Order Value (`£518.28`) across both UK and European retail accounts.
