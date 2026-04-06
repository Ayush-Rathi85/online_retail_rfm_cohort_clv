"""Unit and export integrity tests for retention_clv module and CSV outputs."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
EXPORTS = ROOT / "data" / "exports"
sys.path.insert(0, str(ROOT / "src"))

from retention_clv import (  # noqa: E402
    assign_rfm_segments,
    build_cohort_retention_matrix,
    clean_retail_transactions,
    compute_gini,
    kaplan_meier_curve,
    optimize_retention_profit,
)


def test_clean_and_rfm_pipeline():
    raw = pd.DataFrame(
        {
            "Invoice": ["1001", "C1001", "1002", "1003", "1004", "1005", "1006"],
            "StockCode": ["A", "A", "B", "C", "D", "E", "F"],
            "Quantity": [5, -5, 3, 10, 2, 8, 1],
            "Price": [10.0, 10.0, 20.0, 5.0, 15.0, 12.0, 8.0],
            "InvoiceDate": [
                "2010-12-01", "2010-12-02", "2011-01-10", "2011-02-15",
                "2011-03-01", "2011-04-12", "2011-05-20",
            ],
            "Customer ID": [101.0, 101.0, 102.0, 103.0, 104.0, 105.0, np.nan],
        }
    )
    sales, cancels = clean_retail_transactions(raw)
    assert len(sales) == 5
    assert len(cancels) == 1

    rfm = assign_rfm_segments(sales)
    assert len(rfm) == 5
    assert set(["r_score", "f_score", "m_score", "segment"]).issubset(rfm.columns)

    cohort = build_cohort_retention_matrix(sales)
    assert (cohort[0] == 100.0).all()


def test_gini_kaplan_meier_and_profit_optimizer():
    equal_gini = compute_gini([100, 100, 100, 100])
    skewed_gini = compute_gini([1, 1, 1, 1000])
    assert abs(equal_gini) < 1e-9
    assert skewed_gini > 0.7

    km = kaplan_meier_curve([1, 2, 3, 4, 5], [1, 0, 1, 0, 1])
    assert km["survival"].iloc[0] == 1.0
    assert (km["survival"].diff().dropna() <= 0).all()

    opt = optimize_retention_profit(
        churn_probs=[0.8, 0.6, 0.2, 0.05],
        six_month_value=[400, 400, 400, 400],
        offer_cost=25.0,
        save_rate=0.30,
    )
    assert opt["optimal_contact_pct"] == 50.0
    assert opt["max_net_profit_usd"] > 0


def test_exports_and_metrics_integrity():
    audit = pd.read_csv(EXPORTS / "01_cleaning_audit.csv")
    assert len(audit) >= 3
    sens = pd.read_csv(EXPORTS / "08_telco_profit_sensitivity.csv")
    assert sens["max_net_profit_usd"].max() > 100000
    drivers = pd.read_csv(EXPORTS / "06_telco_driver_tests.csv")
    assert "effect_metric" in drivers.columns
    metrics = json.loads((EXPORTS / "summary_metrics.json").read_text(encoding="utf-8"))
    assert 0.5 < metrics["retail_gini"] < 1.0
