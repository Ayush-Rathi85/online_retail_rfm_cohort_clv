# Tableau Public Dashboard Blueprint & FIXED LOD Expressions

## Data Sources (in `data/exports/`)
1. `02_rfm_customers.csv` — Customer-level RFM scores, segments, AOV, tenure, and country (5,853 rows).
2. `03_cohort_retention_matrix.csv` — Monthly acquisition cohort retention percentages (M0–M12).
3. `02_segment_clv_summary.csv` — Segment-level customer share, revenue share, and estimated 35%-margin CLV.
4. `04_market_basket_rules.csv` — Top 20 UK cross-sell product pairs with Support, Confidence, and Lift.

## Core Tableau Calculated Fields (FIXED LODs)
```tableau
// 1. Customer First Purchase Month (Cohort Anchor)
{ FIXED [Customer ID] : MIN(DATETRUNC('month', [InvoiceDate])) }

// 2. Months Since First Purchase (Cohort Index)
DATEDIFF('month', [First Purchase Month], DATETRUNC('month', [InvoiceDate]))

// 3. Segment Revenue Share %
SUM([Monetary Gbp]) / SUM({ FIXED : SUM([Monetary Gbp]) })

// 4. At-Risk Revenue Exposure
SUM(IF [Segment] IN ("At Risk", "Can't Lose Them") THEN [Monetary Gbp] ELSE 0 END)

// 5. Customer Estimated CLV (35% Gross Margin)
[Aov Gbp] * ([Frequency] / 2.0) * 0.35 *
(CASE [Segment]
    WHEN "Champions" THEN 3.0
    WHEN "Loyal Customers" THEN 2.5
    WHEN "Potential Loyalists" THEN 2.0
    WHEN "Can't Lose Them" THEN 1.2
    WHEN "At Risk" THEN 1.0
    ELSE 0.6
END)
```

## Dashboard Layout (1366 × 820)
- **Top Filter Bar**: Segment multi-select filter + Country filter + Recency slider.
- **Row 1 (KPI Tiles)**: Clean Revenue (`£17.08M`), Unique Buyers (`5,853`), Champions Revenue Share (`68.5%`), Win-Back Revenue Pool (`£1.84M`).
- **Row 2**: RFM Segment Revenue vs. Customer Share bar (left) + Segment CLV bar (right).
- **Row 3**: Monthly Cohort Retention Heatmap (left) + Top Cross-Sell Bundle Pairs table (right).
