# KPI Definitions — Customer Retention, CLV & Churn Economics

- **RFM Segments:** Recency (days since last order), Frequency (unique invoices), Monetary (total clean GBP spend) scored 1–5 into 9 actionable segments.
- **Gini Coefficient (Revenue Concentration):** Area-based inequality index of cumulative customer revenue (`0.741` across 5,853 buyers; top 10% = 63.9% of sales).
- **18M → 6M Holdout CLV Calibration:** Spearman rank correlation (`r = 0.623`) between 18-month historical CLV score and realized 6-month holdout spend.
- **Expected Net Retention Profit:** $\sum_{i \in S} [p_i \cdot s \cdot (6 \cdot \text{MonthlyCharges}_i) - c]$, where $p_i$ is calibrated churn probability, $s = 30\%$ save rate, and $c = \$25$ offer cost.
