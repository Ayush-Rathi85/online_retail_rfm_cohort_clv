"""Customer retention, RFM segmentation, cohort matrix, Gini, Kaplan-Meier, and churn profit utilities."""

from __future__ import annotations

import numpy as np
import pandas as pd


def clean_retail_transactions(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Separate valid positive retail sales from C* cancellations and drop invalid rows."""
    work = df.copy()
    work["Invoice"] = work["Invoice"].astype(str)
    work["InvoiceDate"] = pd.to_datetime(work["InvoiceDate"])

    is_cancel = work["Invoice"].str.startswith("C") | (work["Quantity"] < 0)
    has_cust = work["Customer ID"].notna()
    valid_price = work["Price"] > 0

    clean_sales = work.loc[(~is_cancel) & has_cust & valid_price].copy()
    clean_sales["CustomerID"] = clean_sales["Customer ID"].astype(int)
    clean_sales["LineRevenue"] = clean_sales["Quantity"] * clean_sales["Price"]

    cancellations = work.loc[is_cancel & has_cust].copy()
    if not cancellations.empty:
        cancellations["CustomerID"] = cancellations["Customer ID"].astype(int)
        cancellations["LineRevenue"] = cancellations["Quantity"] * cancellations["Price"]

    return clean_sales, cancellations


def compute_gini(values: np.ndarray | pd.Series) -> float:
    """Compute the Gini concentration coefficient for non-negative customer revenues."""
    arr = np.sort(np.asarray(values, dtype=float))
    arr = arr[arr >= 0]
    n = len(arr)
    if n == 0 or arr.sum() == 0:
        return 0.0
    index = np.arange(1, n + 1)
    return float((2.0 * np.sum(index * arr)) / (n * np.sum(arr)) - (n + 1.0) / n)


def assign_rfm_segments(
    sales: pd.DataFrame,
    snapshot_date: pd.Timestamp | None = None,
) -> pd.DataFrame:
    """Score customers into R/F/M quintiles and assign retention segments."""
    if snapshot_date is None:
        snapshot_date = sales["InvoiceDate"].max() + pd.Timedelta(days=1)

    rfm = (
        sales.groupby("CustomerID")
        .agg(
            recency=("InvoiceDate", lambda s: (snapshot_date - s.max()).days),
            frequency=("Invoice", "nunique"),
            monetary=("LineRevenue", "sum"),
        )
        .reset_index()
    )

    rfm["r_score"] = pd.qcut(rfm["recency"].rank(method="first"), 5, labels=[5, 4, 3, 2, 1]).astype(int)
    rfm["f_score"] = pd.qcut(rfm["frequency"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)
    rfm["m_score"] = pd.qcut(rfm["monetary"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)

    def _label(row: pd.Series) -> str:
        r, f, m = row["r_score"], row["f_score"], row["m_score"]
        if r >= 4 and f >= 4 and m >= 4:
            return "Champions"
        if f >= 3 and r >= 3:
            return "Loyal Customers"
        if r <= 2 and f >= 4:
            return "Can't Lose Them"
        if r <= 2 and f >= 2:
            return "At Risk"
        if r >= 4 and f == 1:
            return "New Customers"
        if r >= 3 and f <= 2:
            return "Potential Loyalists"
        if r == 2 and f <= 2:
            return "Need Attention"
        if r == 1 and f == 1 and m <= 2:
            return "Lost"
        return "Hibernating"

    rfm["segment"] = rfm.apply(_label, axis=1)
    return rfm


def build_cohort_retention_matrix(sales: pd.DataFrame) -> pd.DataFrame:
    """Compute monthly acquisition cohort retention percentages (period 0 = 100%)."""
    df = sales[["CustomerID", "InvoiceDate"]].copy()
    df["order_month"] = df["InvoiceDate"].dt.to_period("M")
    df["cohort_month"] = df.groupby("CustomerID")["order_month"].transform("min")
    df["cohort_index"] = (df["order_month"] - df["cohort_month"]).apply(lambda p: p.n)

    counts = (
        df.groupby(["cohort_month", "cohort_index"])["CustomerID"]
        .nunique()
        .unstack(fill_value=0)
    )
    cohort_sizes = counts[0].replace(0, np.nan)
    retention = counts.div(cohort_sizes, axis=0).mul(100.0).round(1)
    retention.index = retention.index.astype(str)
    return retention


def kaplan_meier_curve(
    durations: np.ndarray | pd.Series,
    events: np.ndarray | pd.Series,
) -> pd.DataFrame:
    """Compute nonparametric Kaplan-Meier survival probabilities over discrete durations."""
    t = np.asarray(durations, dtype=float)
    e = np.asarray(events, dtype=int)
    order = np.argsort(t)
    t, e = t[order], e[order]

    unique_times = np.unique(t)
    surv = 1.0
    rows = [{"time": 0.0, "at_risk": int(len(t)), "events": 0, "survival": 1.0}]
    for ut in unique_times:
        at_risk = int(np.sum(t >= ut))
        d_i = int(np.sum((t == ut) & (e == 1)))
        if at_risk > 0 and d_i > 0:
            surv *= (1.0 - d_i / at_risk)
        rows.append({"time": float(ut), "at_risk": at_risk, "events": d_i, "survival": round(surv, 6)})
    return pd.DataFrame(rows)


def optimize_retention_profit(
    churn_probs: np.ndarray | pd.Series,
    six_month_value: np.ndarray | pd.Series,
    offer_cost: float = 25.0,
    save_rate: float = 0.30,
) -> dict[str, float]:
    """Find the probability cutoff that maximizes expected net retention campaign profit."""
    p = np.asarray(churn_probs, dtype=float)
    v = np.asarray(six_month_value, dtype=float)
    if len(p) == 0:
        raise ValueError("Empty probability array.")

    order = np.argsort(-p)
    p_sorted = p[order]
    v_sorted = v[order]

    expected_gain = p_sorted * save_rate * v_sorted - offer_cost
    cum_profit = np.cumsum(expected_gain)
    best_idx = int(np.argmax(cum_profit))
    best_profit = float(cum_profit[best_idx])

    if best_profit <= 0:
        return {"optimal_contact_pct": 0.0, "prob_threshold": 1.0, "max_net_profit_usd": 0.0}

    return {
        "optimal_contact_pct": round(100.0 * (best_idx + 1) / len(p_sorted), 1),
        "prob_threshold": round(float(p_sorted[best_idx]), 4),
        "max_net_profit_usd": round(best_profit, 2),
    }
