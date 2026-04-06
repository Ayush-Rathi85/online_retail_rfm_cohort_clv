# Customer Retention, Cohort CLV & Churn Profit Optimization

**Author:** Ayush Rathi | M.Sc. Data Science, MAHE | [GitHub](https://github.com/Ayush-Rathi85) | [LinkedIn](https://linkedin.com/in/ayush-rathi04)

Customer retention and lifetime value modeling across two public datasets: multi-year UK retail transactions (UCI Online Retail II, 1,067,371 rows) for RFM segmentation, cohort decay, and market-basket lift; and subscription contracts (IBM Telco Churn, 7,043 accounts) for Kaplan-Meier survival analysis and expected-profit targeting.

## Repository Layout

- `src/retention_clv.py` — Transaction cleaning, RFM quintile scoring, cohort retention matrix builder, Gini concentration, Kaplan-Meier survival estimator, and profit-threshold optimizer.
- `notebooks/01_rfm_cohort_clv_analysis.ipynb` — Retail cleaning audit, Lorenz/Gini Pareto curve, RFM segment CLV, monthly cohort retention heatmap, and 18M-to-6M holdout validation.
- `notebooks/02_telco_survival_churn_profit.ipynb` — Telco churn driver tests, survival analysis, 5-fold CV model comparison, and offer-cost sensitivity analysis.
- `data/exports/` — Cleaned RFM tables, cohort matrices, market-basket rules, churn risk scores (`09_telco_risk_list_tableau.csv`), and `summary_metrics.json`.
- `bi_pack/tableau_lod_and_build_guide.md` — Tableau FIXED LOD expressions and dashboard layout guide.
- `docs/` — [Data dictionary](docs/data_dictionary.md), [KPI definitions](docs/kpi_definitions.md), and [marketing action plan](docs/Marketing_Action_Plan.md).
- `tests/test_retention_outputs.py` — Unit tests for `src/retention_clv.py` and exported tables.

## Key Results

### Retail Cohorts & CLV (UCI Online Retail II)
- **Data Cleaning:** 1,067,371 raw rows cleaned to 776,827 valid sales across 5,853 customers (£17.08M revenue), separating cancellations (`C*` invoices) and missing customer IDs.
- **Revenue Concentration:** Gini coefficient of **0.741**; the top 10% of customers account for **63.9%** of revenue, and *Champions* (22.3% of buyers) generate **68.5%** (£11.71M, average CLV £3,981).
- **Win-Back Pool:** 972 *Can't Lose Them* and *At Risk* buyers represent £1.84M in historical revenue.
- **Holdout Calibration:** 18-month CLV estimates correlate with realized 6-month holdout spend at Spearman $r = 0.623$.
- **Cross-Sell Bundle:** *Green + Pink Regency Teacup & Saucer* reaches **26.71x** association lift (54.8% confidence).

![RFM Lorenz and 6M Holdout CLV](assets/lorenz_and_clv_holdout.png)

### Subscription Churn & Profit Optimization (IBM Telco)
- **Data Hygiene:** Imputed 11 blank `TotalCharges` rows (all `tenure = 0`) to `0.0`; overall churn rate is 26.54%.
- **Survival Divergence:** Month-to-month vs. two-year contract survival curves separate sharply (Log-Rank $\chi^2 = 1550.5, p < 0.0001$).
- **Cross-Validated Models:** Logistic Regression (ROC-AUC 0.8449, PR-AUC 0.6538, Brier 0.1356) matches HistGradientBoosting (ROC-AUC 0.8441, PR-AUC 0.6558, Brier 0.1357) while staying directly interpretable.
- **Profit-Optimal Targeting:** At a \$25 retention offer, 30% save rate, and 6-month customer value, targeting the top **44.0%** highest-risk subscribers ($p \ge 0.241$) yields **$136,844** in expected net profit (sensitivity grid in `data/exports/08_telco_profit_sensitivity.csv`).

![Telco Churn Calibration and Profit Curve](assets/churn_calibration_profit.png)

## How to Run

```bash
pip install -r requirements.txt
make test
```

To fetch raw datasets locally into `data/raw/`:

```bash
make data
```

## Scope & Limitations

Retail transaction cohorts and contractual churn survival are modeled on separate public datasets because no public benchmark combines item-level multi-year baskets with subscription cancellation flags. Expected net profit estimates assume uniform save-rate uplift across targeted risk tiers; real campaign deployment should calibrate offer response via a randomized holdout group.
