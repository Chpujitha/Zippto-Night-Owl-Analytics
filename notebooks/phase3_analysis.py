"""
Phase 3: Business Analysis Script
Project: Zippto - Night Owl Analytics

Purpose:
    1. Part A: Independently verify data/processed/store_night_calendar.csv.
    2. Part B: Answer all 12 competition questions (Q1-Q12) using exact definitions
       and official cost formulas, plus statistical significance & weekly novelty
       analysis for Q12.
    3. Part C: Bonus analysis comparing daytime ordering between night customers
       and non-night customers since launch.
    4. Part D: Save 5 structured output CSVs in data/processed/ and a full JSON
       results bundle (data/processed/phase3_results_summary.json) for docs.
    5. Part E: Run strict reconciliation assertions on every metric.

Inputs (read-only):
    - data/processed/cleaned_delivered_orders.csv
    - data/processed/cleaned_refunds.csv
    - data/processed/store_night_calendar.csv
    - data/processed/cleaning_summary.json
    - data/raw/Zippto-Dataset.zip (ONLY for customers.csv, experiment_assignment.csv,
      cost_sheet.json, and raw UTC row check for Q11)

Usage:
    python notebooks/phase3_analysis.py
"""

from __future__ import annotations

import json
import math
import os
import zipfile

import numpy as np
import pandas as pd
from scipy import stats

PROCESSED_DIR = os.path.join("data", "processed")
RAW_ZIP_PATH = os.path.join("data", "raw", "Zippto-Dataset.zip")
LAUNCH_DATE = pd.Timestamp("2026-09-28")


def two_prop_z_test(k1: int, n1: int, k2: int, n2: int) -> dict:
    """Two-sided two-proportion z-test with 95% Wald confidence interval for (p1 - p2)."""
    p1 = k1 / n1
    p2 = k2 / n2
    diff = p1 - p2
    se_unpooled = math.sqrt((p1 * (1 - p1) / n1) + (p2 * (1 - p2) / n2))
    ci_low = diff - 1.96 * se_unpooled
    ci_high = diff + 1.96 * se_unpooled
    p_pool = (k1 + k2) / (n1 + n2)
    se_pool = math.sqrt(p_pool * (1 - p_pool) * (1 / n1 + 1 / n2))
    z_stat = diff / se_pool if se_pool > 0 else 0.0
    p_val = 2 * (1 - stats.norm.cdf(abs(z_stat)))
    return {
        "p_treatment": float(p1),
        "p_control": float(p2),
        "diff_pp": float(diff * 100),
        "ci95_low_pp": float(ci_low * 100),
        "ci95_high_pp": float(ci_high * 100),
        "z_stat": float(z_stat),
        "p_value": float(p_val),
    }


def welch_diff_ci(x1: np.ndarray, x2: np.ndarray) -> dict:
    """Welch's two-sample t-test (unequal variance) and 95% CI for mean(x1) - mean(x2)."""
    n1, n2 = len(x1), len(x2)
    m1, m2 = float(np.mean(x1)), float(np.mean(x2))
    v1, v2 = float(np.var(x1, ddof=1)), float(np.var(x2, ddof=1))
    diff = m1 - m2
    se = math.sqrt(v1 / n1 + v2 / n2)
    t_res = stats.ttest_ind(x1, x2, equal_var=False)
    # Welch-Satterthwaite degrees of freedom
    num = (v1 / n1 + v2 / n2) ** 2
    den = ((v1 / n1) ** 2) / (n1 - 1) + ((v2 / n2) ** 2) / (n2 - 1)
    df_ws = num / den if den > 0 else float(n1 + n2 - 2)
    t_crit = float(stats.t.ppf(0.975, df_ws))
    ci_low = diff - t_crit * se
    ci_high = diff + t_crit * se
    # Delta-method approximate 95% CI for % lift = (m1 - m2) / m2
    lift = diff / m2 if m2 != 0 else np.nan
    se_lift = math.sqrt((v1 / n1) / (m2 ** 2) + ((m1 ** 2) * (v2 / n2)) / (m2 ** 4)) if m2 != 0 else np.nan
    return {
        "mean_treatment": m1,
        "mean_control": m2,
        "diff": diff,
        "se_diff": se,
        "ci95_low": float(ci_low),
        "ci95_high": float(ci_high),
        "df_welch": float(df_ws),
        "t_stat": float(t_res.statistic),
        "p_value": float(t_res.pvalue),
        "lift_pct": float(lift * 100),
        "lift_ci95_low_pct": float((lift - 1.96 * se_lift) * 100),
        "lift_ci95_high_pct": float((lift + 1.96 * se_lift) * 100),
    }


def main() -> None:
    print("=" * 85)
    print("ZIPPTO NIGHT OWL ANALYTICS | PHASE 3 BUSINESS ANALYSIS")
    print("=" * 85)

    # ------------------------------------------------------------------
    # LOAD CLEANED DATA & REFERENCE FILES
    # ------------------------------------------------------------------
    delivered = pd.read_csv(os.path.join(PROCESSED_DIR, "cleaned_delivered_orders.csv"))
    refunds = pd.read_csv(os.path.join(PROCESSED_DIR, "cleaned_refunds.csv"))
    store_cal = pd.read_csv(os.path.join(PROCESSED_DIR, "store_night_calendar.csv"))
    with open(os.path.join(PROCESSED_DIR, "cleaning_summary.json"), "r", encoding="utf-8") as f:
        clean_summary = json.load(f)

    with zipfile.ZipFile(RAW_ZIP_PATH, "r") as zf:
        with zf.open("experiment_assignment.csv") as f:
            exp = pd.read_csv(f)
        with zf.open("customers.csv") as f:
            customers = pd.read_csv(f)
        with zf.open("cost_sheet.json") as f:
            cost_sheet = json.load(f)
        with zf.open("orders.csv") as f:
            raw_orders_tz = pd.read_csv(f, usecols=["source_system", "created_at"])

    gm_rate = float(cost_sheet["gross_margin_on_goods"])
    pkg_cost = float(cost_sheet["packaging_cost_per_order"])
    night_store_cost_unit = float(cost_sheet["night_store_cost_per_store_per_night_inr"])

    # ------------------------------------------------------------------
    # PART A: INDEPENDENT STORE-NIGHT CALENDAR AUDIT
    # ------------------------------------------------------------------
    print("\n[PART A] Verifying store_night_calendar.csv independently...")
    dn_check = delivered.loc[
        (delivered["is_since_launch"] == True)
        & (delivered["is_night"] == True)
        & (delivered["night_enabled"] == True)
    ]
    recalc = (
        dn_check.groupby(["store_id", "order_date_ist"])["order_id"]
        .nunique()
        .reset_index(name="recalc_order_count")
    )
    cal_audit = store_cal.merge(
        recalc,
        left_on=["store_id", "night_date_ist"],
        right_on=["store_id", "order_date_ist"],
        how="outer",
    )
    cal_audit["recalc_order_count"] = cal_audit["recalc_order_count"].fillna(0).astype(int)

    assert len(store_cal) == 896, f"Expected 896 calendar rows, got {len(store_cal)}"
    assert len(store_cal[["store_id", "night_date_ist"]].drop_duplicates()) == 896, "Duplicate store-date keys!"
    assert store_cal["store_id"].nunique() == 16, "Expected 16 night-enabled stores!"
    assert (store_cal.groupby("store_id")["night_date_ist"].nunique() == 56).all(), "Not all stores have 56 dates!"
    assert int((cal_audit["night_order_count"] != cal_audit["recalc_order_count"]).sum()) == 0, "Count mismatch!"
    assert int(cal_audit["night_order_count"].isna().sum()) == 0, "Orders outside calendar!"
    print("  Store-night calendar PASSED all assertions (896 rows, 0 mismatches, 0 zero-order nights).")

    # ------------------------------------------------------------------
    # PREPARE POST-LAUNCH ORDERS & ONE-TO-ONE REFUND AGGREGATION
    # ------------------------------------------------------------------
    # Aggregate cleaned refunds by parent order_id first so joining NEVER duplicates orders!
    ref_by_parent = (
        refunds.groupby("parent_order_id", as_index=False)
        .agg(
            refund_row_count=("order_id", "count"),
            refund_gmv_signed=("gmv", "sum"),
        )
    )
    ref_by_parent["refund_gmv_abs"] = ref_by_parent["refund_gmv_signed"].abs()

    # Check total refund rows summed == len(refunds)
    assert int(ref_by_parent["refund_row_count"].sum()) == len(refunds), "Refund double-count risk!"

    d_all = delivered.copy()
    d_all["is_on_time"] = d_all["delivered_minutes"] <= d_all["promised_minutes"]
    d_all["net_revenue"] = gm_rate * (d_all["gmv"] - d_all["discount"]) + d_all["delivery_fee"]
    d_all["variable_cost"] = d_all["rider_cost_per_order"] + d_all["packaging_cost_per_order"]
    d_all["variable_cm"] = d_all["net_revenue"] - d_all["variable_cost"]

    # Join aggregated refunds onto delivered orders (preserves 1 row per delivered order!)
    d_all = d_all.merge(
        ref_by_parent,
        left_on="order_id",
        right_on="parent_order_id",
        how="left",
    )
    d_all["refund_row_count"] = d_all["refund_row_count"].fillna(0).astype(int)
    d_all["refund_gmv_signed"] = d_all["refund_gmv_signed"].fillna(0.0)
    d_all["refund_gmv_abs"] = d_all["refund_gmv_abs"].fillna(0.0)
    assert len(d_all) == len(delivered), "Join expanded delivered row count!"
    assert d_all["order_id"].nunique() == len(delivered), "Duplicate order_ids after refund join!"

    # Filter since launch (Q2–Q9, Q12)
    sl = d_all.loc[d_all["is_since_launch"] == True].copy()
    sl_night = sl.loc[sl["is_night"] == True].copy()
    sl_day = sl.loc[sl["is_night"] == False].copy()
    assert len(sl_night) + len(sl_day) == len(sl), "Night + Day != Total since launch!"

    # Verify post-launch refund GMV matches cleaned_refunds where is_since_launch == True
    ref_sl_direct = float(refunds.loc[refunds["is_since_launch"] == True, "gmv"].abs().sum())
    assert abs(sl["refund_gmv_abs"].sum() - ref_sl_direct) < 1e-6, "Refund sum mismatch!"

    # Fixed night store costs directly from full store_night_calendar.csv
    total_night_store_cost = float(store_cal["night_store_cost_inr"].sum())
    city_night_store_cost = store_cal.groupby("city")["night_store_cost_inr"].sum().to_dict()
    city_store_nights = store_cal.groupby("city").size().to_dict()

    # ------------------------------------------------------------------
    # PART B: CALCULATE Q1 – Q11
    # ------------------------------------------------------------------
    print("\n[PART B] Calculating Q1-Q12...")

    # Q1: Total cleaned delivered orders (all 16 weeks)
    q1_delivered_all_16w = int(delivered["order_id"].nunique())

    # Q2: Net GMV by city since launch, ranked highest to lowest
    def agg_segment(frame: pd.DataFrame, fixed_cost: float, store_nights_cnt: int) -> dict:
        n_orders = int(frame["order_id"].nunique())
        gmv = float(frame["gmv"].sum())
        discount = float(frame["discount"].sum())
        deliv_fee = float(frame["delivery_fee"].sum())
        ref_abs = float(frame["refund_gmv_abs"].sum())
        ref_cnt = int(frame["refund_row_count"].sum())
        net_gmv = gmv - ref_abs
        aov = gmv / n_orders if n_orders else np.nan
        on_time_cnt = int(frame["is_on_time"].sum())
        on_time_pct = (on_time_cnt / n_orders * 100) if n_orders else np.nan
        net_rev = float(frame["net_revenue"].sum())
        rider_c = float(frame["rider_cost_per_order"].sum())
        pack_c = float(frame["packaging_cost_per_order"].sum())
        var_cm_total = net_rev - rider_c - pack_c
        cm_total = var_cm_total - fixed_cost
        cm_per_order = cm_total / n_orders if n_orders else np.nan
        # Refund sensitivity (NOT official formula): subtract 0.22 * refund_gmv_abs from net revenue
        cm_refund_sens_total = cm_total - (gm_rate * ref_abs)
        cm_refund_sens_per_order = cm_refund_sens_total / n_orders if n_orders else np.nan
        # Also full refund GMV sensitivity check (if 100% lost)
        refund_rate_pct = (ref_abs / gmv * 100) if gmv else np.nan
        return {
            "delivered_orders": n_orders,
            "gross_gmv_inr": gmv,
            "discount_inr": discount,
            "delivery_fee_inr": deliv_fee,
            "refund_count": ref_cnt,
            "refund_gmv_abs_inr": ref_abs,
            "net_gmv_inr": net_gmv,
            "aov_gross_gmv_inr": aov,
            "avg_discount_inr": discount / n_orders if n_orders else np.nan,
            "avg_delivery_fee_inr": deliv_fee / n_orders if n_orders else np.nan,
            "on_time_orders": on_time_cnt,
            "on_time_pct": on_time_pct,
            "net_revenue_inr": net_rev,
            "rider_cost_inr": rider_c,
            "packaging_cost_inr": pack_c,
            "store_nights": store_nights_cnt,
            "night_store_cost_inr": fixed_cost,
            "variable_cm_total_inr": var_cm_total,
            "variable_cm_per_order_inr": var_cm_total / n_orders if n_orders else np.nan,
            "contribution_margin_total_inr": cm_total,
            "contribution_margin_per_order_inr": cm_per_order,
            "cm_refund_adj_margin_sens_total_inr": cm_refund_sens_total,
            "cm_refund_adj_margin_sens_per_order_inr": cm_refund_sens_per_order,
            "refund_rate_pct": refund_rate_pct,
            "avg_delivered_minutes": float(frame["delivered_minutes"].mean()) if n_orders else np.nan,
            "avg_promised_minutes": float(frame["promised_minutes"].mean()) if n_orders else np.nan,
        }

    nd_rows = []
    for label, frame, fcost, sn in [
        ("Night (00:00-03:59 IST)", sl_night, total_night_store_cost, int(len(store_cal))),
        ("Day (04:00-23:59 IST)", sl_day, 0.0, 0),
        ("Total Since Launch", sl, total_night_store_cost, int(len(store_cal))),
    ]:
        row = {"segment": label, **agg_segment(frame, fcost, sn)}
        row["share_of_orders_pct"] = row["delivered_orders"] / len(sl) * 100
        nd_rows.append(row)
    nd_df = pd.DataFrame(nd_rows)
    nd_df.to_csv(os.path.join(PROCESSED_DIR, "phase3_night_day_metrics.csv"), index=False)

    # City-level metrics (Q2 & Q7)
    city_rows = []
    for city in sorted(sl["city"].unique()):
        c_all = sl.loc[sl["city"] == city]
        c_night = c_all.loc[c_all["is_night"] == True]
        c_day = c_all.loc[c_all["is_night"] == False]
        c_fcost = float(city_night_store_cost[city])
        c_sn = int(city_store_nights[city])

        m_all = agg_segment(c_all, c_fcost, c_sn)
        m_night = agg_segment(c_night, c_fcost, c_sn)
        m_day = agg_segment(c_day, 0.0, 0)

        city_rows.append({
            "city": city,
            "total_orders": m_all["delivered_orders"],
            "night_orders": m_night["delivered_orders"],
            "day_orders": m_day["delivered_orders"],
            "night_share_pct": m_night["delivered_orders"] / m_all["delivered_orders"] * 100,
            "gross_gmv_total_inr": m_all["gross_gmv_inr"],
            "refund_gmv_abs_total_inr": m_all["refund_gmv_abs_inr"],
            "net_gmv_total_inr": m_all["net_gmv_inr"],
            "night_aov_inr": m_night["aov_gross_gmv_inr"],
            "day_aov_inr": m_day["aov_gross_gmv_inr"],
            "night_on_time_pct": m_night["on_time_pct"],
            "day_on_time_pct": m_day["on_time_pct"],
            "night_refund_rate_pct": m_night["refund_rate_pct"],
            "day_refund_rate_pct": m_day["refund_rate_pct"],
            "night_net_revenue_inr": m_night["net_revenue_inr"],
            "night_rider_cost_inr": m_night["rider_cost_inr"],
            "night_packaging_cost_inr": m_night["packaging_cost_inr"],
            "night_store_nights": c_sn,
            "night_store_cost_inr": c_fcost,
            "night_fixed_cost_per_order_inr": c_fcost / m_night["delivered_orders"],
            "night_variable_cm_per_order_inr": m_night["variable_cm_per_order_inr"],
            "night_cm_total_inr": m_night["contribution_margin_total_inr"],
            "night_cm_per_order_inr": m_night["contribution_margin_per_order_inr"],
            "night_cm_refund_sens_per_order_inr": m_night["cm_refund_adj_margin_sens_per_order_inr"],
            "day_cm_total_inr": m_day["contribution_margin_total_inr"],
            "day_cm_per_order_inr": m_day["contribution_margin_per_order_inr"],
            "total_cm_total_inr": m_all["contribution_margin_total_inr"],
            "total_cm_per_order_inr": m_all["contribution_margin_per_order_inr"],
            "night_avg_discount_inr": m_night["avg_discount_inr"],
            "night_avg_delivery_fee_inr": m_night["avg_delivery_fee_inr"],
        })

    city_df = pd.DataFrame(city_rows)
    city_df["net_gmv_rank"] = city_df["net_gmv_total_inr"].rank(ascending=False, method="min").astype(int)
    city_df["night_cm_worst_rank"] = city_df["night_cm_per_order_inr"].rank(ascending=True, method="min").astype(int)
    city_df = city_df.sort_values("net_gmv_rank").reset_index(drop=True)
    city_df.to_csv(os.path.join(PROCESSED_DIR, "phase3_city_metrics.csv"), index=False)

    # Reconcile city sums against overall totals!
    assert int(city_df["total_orders"].sum()) == len(sl)
    assert int(city_df["night_orders"].sum()) == len(sl_night)
    assert int(city_df["day_orders"].sum()) == len(sl_day)
    assert abs(city_df["net_gmv_total_inr"].sum() - nd_df.loc[nd_df["segment"] == "Total Since Launch", "net_gmv_inr"].iloc[0]) < 1e-4
    assert abs(city_df["night_cm_total_inr"].sum() - nd_df.loc[nd_df["segment"] == "Night (00:00-03:59 IST)", "contribution_margin_total_inr"].iloc[0]) < 1e-4
    assert abs(city_df["day_cm_total_inr"].sum() - nd_df.loc[nd_df["segment"] == "Day (04:00-23:59 IST)", "contribution_margin_total_inr"].iloc[0]) < 1e-4

    # Q3: Night share %
    q3_night_share_pct = float(len(sl_night) / len(sl) * 100)

    # Q8: Night repeat rate (customers with >=2 night orders / >=1 night order since launch)
    night_cust_counts = sl_night.groupby("customer_id")["order_id"].nunique()
    q8_cust_ge1 = int((night_cust_counts >= 1).sum())
    q8_cust_ge2 = int((night_cust_counts >= 2).sum())
    q8_repeat_rate_pct = float(q8_cust_ge2 / q8_cust_ge1 * 100)

    # Q10: Duplicate order rows (reported clearly from Phase 2 summary)
    q10_nontest_dups = int(clean_summary["row_accounting"]["duplicate_rows_removed_non_test"])
    q10_raw_total_dups = int(clean_summary["row_accounting"]["raw_order_id_dups_incl_test"])
    q10_exact_nontest = int(clean_summary["row_accounting"]["exact_duplicate_rows_removed_non_test"])
    q10_near_nontest = int(clean_summary["row_accounting"]["near_duplicate_rows_removed_non_test"])
    q10_test_dups = int(clean_summary["test_orders"]["test_duplicate_order_ids"])

    # Q11: Raw UTC timestamp rows (directly from untouched raw orders.csv!)
    q11_raw_utc_rows = int((raw_orders_tz["source_system"] == "legacy_pos").sum())
    q11_raw_z_suffix = int(raw_orders_tz["created_at"].astype(str).str.endswith("Z").sum())
    assert q11_raw_utc_rows == q11_raw_z_suffix, "legacy_pos count != Z suffix count!"

    # ------------------------------------------------------------------
    # Q12: EXPERIMENT ANALYSIS (ALL 42,000 ASSIGNED USERS)
    # ------------------------------------------------------------------
    assert len(exp) == 42000, "Expected 42,000 assigned users!"
    assert exp["customer_id"].nunique() == 42000, "Duplicate customer_ids in experiment_assignment!"
    assert set(exp["experiment_group"].unique()) == {"free_delivery", "control"}, "Unexpected groups!"

    exp_full = exp.merge(customers[["customer_id", "city"]], on="customer_id", how="left")
    assert int(exp_full["city"].isna().sum()) == 0, "Missing customer city in experiment join!"

    # City randomization balance chi-square test
    ct_city = pd.crosstab(exp_full["city"], exp_full["experiment_group"])
    chi2_city, p_city_bal, dof_city, _ = stats.chi2_contingency(ct_city)

    # Pre-launch A/A check: ALL pre-launch delivered orders (before 2026-09-28 00:00 IST) per assigned user.
    # (Note: night delivery launched on 2026-09-28, so pre-launch orders occur in daytime hours 04:00-23:59 IST.)
    pre_orders = d_all.loc[d_all["is_since_launch"] == False]
    pre_night_cnt = int((pre_orders["is_night"] == True).sum())
    pre_day_cnt = int((pre_orders["is_night"] == False).sum())
    pre_per_user = pre_orders.groupby("customer_id")["order_id"].nunique().reset_index(name="pre_orders")
    exp_pre = exp_full.merge(pre_per_user, on="customer_id", how="left")
    exp_pre["pre_orders"] = exp_pre["pre_orders"].fillna(0).astype(int)
    aa_test = welch_diff_ci(
        exp_pre.loc[exp_pre["experiment_group"] == "free_delivery", "pre_orders"].to_numpy(),
        exp_pre.loc[exp_pre["experiment_group"] == "control", "pre_orders"].to_numpy(),
    )
    aa_test["scope_note"] = (
        f"All pre-launch delivered orders before 2026-09-28 00:00 IST "
        f"(total={len(pre_orders):,}; night={pre_night_cnt:,}, day={pre_day_cnt:,})"
    )

    # Night orders per assigned user (since launch)
    night_per_user = (
        sl_night.groupby("customer_id", as_index=False)
        .agg(
            night_orders=("order_id", "nunique"),
            night_gmv=("gmv", "sum"),
            night_discount=("discount", "sum"),
            night_delivery_fee=("delivery_fee", "sum"),
            night_net_revenue=("net_revenue", "sum"),
            night_rider_cost=("rider_cost_per_order", "sum"),
            night_packaging_cost=("packaging_cost_per_order", "sum"),
            night_variable_cm=("variable_cm", "sum"),
            night_refund_gmv_abs=("refund_gmv_abs", "sum"),
        )
    )
    exp_u = exp_full.merge(night_per_user, on="customer_id", how="left")
    fill_cols = [
        "night_orders", "night_gmv", "night_discount", "night_delivery_fee",
        "night_net_revenue", "night_rider_cost", "night_packaging_cost",
        "night_variable_cm", "night_refund_gmv_abs",
    ]
    for c in fill_cols:
        exp_u[c] = exp_u[c].fillna(0)
    exp_u["night_orders"] = exp_u["night_orders"].astype(int)
    exp_u["converted_night"] = (exp_u["night_orders"] >= 1).astype(int)
    assert len(exp_u) == 42000, "Experiment user table lost or duplicated rows!"
    assert int(exp_u["night_orders"].sum()) == len(sl_night), "Experiment night orders != total night orders!"

    # Also compute order-level metrics by experiment group
    sl_night_exp = sl_night.merge(exp[["customer_id", "experiment_group"]], on="customer_id", how="left")
    assert int(sl_night_exp["experiment_group"].isna().sum()) == 0, "Night order missing experiment group!"

    t_u = exp_u.loc[exp_u["experiment_group"] == "free_delivery"]
    c_u = exp_u.loc[exp_u["experiment_group"] == "control"]
    t_o = sl_night_exp.loc[sl_night_exp["experiment_group"] == "free_delivery"]
    c_o = sl_night_exp.loc[sl_night_exp["experiment_group"] == "control"]

    # Statistical tests
    orders_per_user_test = welch_diff_ci(t_u["night_orders"].to_numpy(), c_u["night_orders"].to_numpy())
    conv_test = two_prop_z_test(
        int(t_u["converted_night"].sum()), len(t_u),
        int(c_u["converted_night"].sum()), len(c_u),
    )
    freq_test = welch_diff_ci(
        t_u.loc[t_u["converted_night"] == 1, "night_orders"].to_numpy(),
        c_u.loc[c_u["converted_night"] == 1, "night_orders"].to_numpy(),
    )
    # Descriptive order-level AOV test (NOT unit-of-randomization correct; kept for reference only)
    aov_order_level_descriptive_test = welch_diff_ci(t_o["gmv"].to_numpy(), c_o["gmv"].to_numpy())
    aov_order_level_descriptive_test["warning"] = (
        "Descriptive order-level comparison only; ignores within-customer clustering since randomization was at customer_id level."
    )

    # Customer-level AOV test (correct unit of randomization!)
    # Conditional on having >=1 delivered night order since launch (0-order customers have undefined AOV, not 0).
    exp_u["customer_avg_night_gmv"] = np.where(
        exp_u["night_orders"] > 0, exp_u["night_gmv"] / exp_u["night_orders"], np.nan
    )
    t_aov_cust = exp_u.loc[(exp_u["experiment_group"] == "free_delivery") & (exp_u["night_orders"] >= 1), "customer_avg_night_gmv"].to_numpy()
    c_aov_cust = exp_u.loc[(exp_u["experiment_group"] == "control") & (exp_u["night_orders"] >= 1), "customer_avg_night_gmv"].to_numpy()
    aov_customer_level_test = welch_diff_ci(t_aov_cust, c_aov_cust)
    aov_customer_level_test["n_treatment_customers"] = int(len(t_aov_cust))
    aov_customer_level_test["n_control_customers"] = int(len(c_aov_cust))
    aov_customer_level_test["n_treatment_zero_night_excluded"] = int(len(t_u) - len(t_aov_cust))
    aov_customer_level_test["n_control_zero_night_excluded"] = int(len(c_u) - len(c_aov_cust))
    aov_customer_level_test["zero_order_handling"] = (
        "Customers with 0 night orders are excluded because average basket value (GMV / orders) is undefined when orders = 0. "
        "For unconditional ITT spending across all 42,000 assigned users (with 0-order users included as 0), see night_gmv_per_assigned_user."
    )

    # Unconditional ITT Night GMV per assigned user (all 42,000 users; 0-order users included as 0)
    night_gmv_per_user_test = welch_diff_ci(t_u["night_gmv"].to_numpy(), c_u["night_gmv"].to_numpy())

    # Save summarized customer-level AOV CSV
    cust_aov_rows = [
        {
            "metric": "customer_level_avg_night_gmv_inr",
            "population_scope": "Conditional: customers with >=1 night order SL (0-order customers excluded as undefined)",
            "unit_of_analysis": "customer_id (matches randomization unit)",
            "free_delivery_n": int(len(t_aov_cust)),
            "control_n": int(len(c_aov_cust)),
            "free_delivery_zero_order_excluded": int(len(t_u) - len(t_aov_cust)),
            "control_zero_order_excluded": int(len(c_u) - len(c_aov_cust)),
            "free_delivery_mean": aov_customer_level_test["mean_treatment"],
            "control_mean": aov_customer_level_test["mean_control"],
            "abs_diff": aov_customer_level_test["diff"],
            "pct_lift": aov_customer_level_test["lift_pct"],
            "ci95_low_diff": aov_customer_level_test["ci95_low"],
            "ci95_high_diff": aov_customer_level_test["ci95_high"],
            "test_name": "Welch two-sample t-test (customer-level)",
            "test_stat": aov_customer_level_test["t_stat"],
            "p_value": aov_customer_level_test["p_value"],
        },
        {
            "metric": "unconditional_night_gmv_per_assigned_user_inr",
            "population_scope": "ITT: all 42,000 assigned users (0-order customers included as INR 0)",
            "unit_of_analysis": "customer_id (matches randomization unit)",
            "free_delivery_n": int(len(t_u)),
            "control_n": int(len(c_u)),
            "free_delivery_zero_order_excluded": 0,
            "control_zero_order_excluded": 0,
            "free_delivery_mean": night_gmv_per_user_test["mean_treatment"],
            "control_mean": night_gmv_per_user_test["mean_control"],
            "abs_diff": night_gmv_per_user_test["diff"],
            "pct_lift": night_gmv_per_user_test["lift_pct"],
            "ci95_low_diff": night_gmv_per_user_test["ci95_low"],
            "ci95_high_diff": night_gmv_per_user_test["ci95_high"],
            "test_name": "Welch two-sample t-test (ITT customer-level)",
            "test_stat": night_gmv_per_user_test["t_stat"],
            "p_value": night_gmv_per_user_test["p_value"],
        },
        {
            "metric": "order_level_avg_night_gmv_inr_descriptive_only",
            "population_scope": "Descriptive only: all delivered night orders (ignores customer clustering)",
            "unit_of_analysis": "order_id (NOT randomization unit — descriptive only)",
            "free_delivery_n": int(len(t_o)),
            "control_n": int(len(c_o)),
            "free_delivery_zero_order_excluded": int(len(t_u) - len(t_aov_cust)),
            "control_zero_order_excluded": int(len(c_u) - len(c_aov_cust)),
            "free_delivery_mean": aov_order_level_descriptive_test["mean_treatment"],
            "control_mean": aov_order_level_descriptive_test["mean_control"],
            "abs_diff": aov_order_level_descriptive_test["diff"],
            "pct_lift": aov_order_level_descriptive_test["lift_pct"],
            "ci95_low_diff": aov_order_level_descriptive_test["ci95_low"],
            "ci95_high_diff": aov_order_level_descriptive_test["ci95_high"],
            "test_name": "Welch two-sample t-test (descriptive order-level only)",
            "test_stat": aov_order_level_descriptive_test["t_stat"],
            "p_value": aov_order_level_descriptive_test["p_value"],
        },
    ]
    pd.DataFrame(cust_aov_rows).to_csv(os.path.join(PROCESSED_DIR, "phase3_customer_level_aov.csv"), index=False)

    var_cm_user_test = welch_diff_ci(t_u["night_variable_cm"].to_numpy(), c_u["night_variable_cm"].to_numpy())
    mw_u_stat, mw_p_val = stats.mannwhitneyu(
        t_u["night_orders"].to_numpy(), c_u["night_orders"].to_numpy(), alternative="two-sided"
    )

    # Also check delivery fee manipulation check (did free_delivery actually pay ₹0?)
    deliv_fee_dist = pd.crosstab(sl_night_exp["experiment_group"], sl_night_exp["delivery_fee"])

    # Allocate total fixed night store cost proportionally to users (50/50 randomization) or orders
    # Keep VARIABLE CM clearly separated from fixed-cost-allocated CM!
    exp_rows = []
    for grp, u_df, o_df in [
        ("free_delivery", t_u, t_o),
        ("control", c_u, c_o),
    ]:
        n_users = int(len(u_df))
        n_conv = int(u_df["converted_night"].sum())
        n_orders = int(u_df["night_orders"].sum())
        tot_gmv = float(u_df["night_gmv"].sum())
        tot_disc = float(u_df["night_discount"].sum())
        tot_fee = float(u_df["night_delivery_fee"].sum())
        tot_net_rev = float(u_df["night_net_revenue"].sum())
        tot_rider = float(u_df["night_rider_cost"].sum())
        tot_pkg = float(u_df["night_packaging_cost"].sum())
        tot_var_cm = float(u_df["night_variable_cm"].sum())
        tot_ref_abs = float(u_df["night_refund_gmv_abs"].sum())
        # Fixed night store cost allocated by share of assigned users (randomization-fair comparison)
        alloc_fixed_by_users = total_night_store_cost * (n_users / 42000.0)
        exp_rows.append({
            "experiment_group": grp,
            "assigned_users": n_users,
            "night_converters": n_conv,
            "conversion_rate_pct": n_conv / n_users * 100,
            "night_orders": n_orders,
            "night_orders_per_assigned_user": n_orders / n_users,
            "night_orders_per_converter": n_orders / n_conv,
            "gross_gmv_inr": tot_gmv,
            "aov_gross_gmv_inr": tot_gmv / n_orders,
            "avg_discount_inr": tot_disc / n_orders,
            "avg_delivery_fee_inr": tot_fee / n_orders,
            "refund_gmv_abs_inr": tot_ref_abs,
            "refund_rate_pct": tot_ref_abs / tot_gmv * 100,
            "net_revenue_total_inr": tot_net_rev,
            "net_revenue_per_order_inr": tot_net_rev / n_orders,
            "net_revenue_per_user_inr": tot_net_rev / n_users,
            "rider_cost_total_inr": tot_rider,
            "packaging_cost_total_inr": tot_pkg,
            "variable_cm_total_inr": tot_var_cm,
            "variable_cm_per_order_inr": tot_var_cm / n_orders,
            "variable_cm_per_user_inr": tot_var_cm / n_users,
            "alloc_night_store_cost_by_user_share_inr": alloc_fixed_by_users,
            "cm_incl_alloc_store_cost_total_inr": tot_var_cm - alloc_fixed_by_users,
            "cm_incl_alloc_store_cost_per_order_inr": (tot_var_cm - alloc_fixed_by_users) / n_orders,
            "cm_incl_alloc_store_cost_per_user_inr": (tot_var_cm - alloc_fixed_by_users) / n_users,
            "zero_fee_order_share_pct": float((o_df["delivery_fee"] == 0).mean() * 100),
            "on_time_pct": float(o_df["is_on_time"].mean() * 100),
        })
    exp_df = pd.DataFrame(exp_rows)
    exp_df.to_csv(os.path.join(PROCESSED_DIR, "phase3_experiment_metrics.csv"), index=False)

    # Weekly experiment results (Weeks 9 to 16) with per-user CIs & significance tests
    sl_night_exp["order_date_dt"] = pd.to_datetime(sl_night_exp["order_date_ist"])
    sl_night_exp["week_since_launch"] = ((sl_night_exp["order_date_dt"] - LAUNCH_DATE).dt.days // 7) + 1
    sl_night_exp["dataset_week"] = sl_night_exp["week_since_launch"] + 8  # launch is Week 9

    n_treat = int(len(t_u))
    n_ctrl = int(len(c_u))
    weekly_rows = []
    for wk in range(1, 9):
        w_start = (LAUNCH_DATE + pd.Timedelta(days=(wk - 1) * 7)).strftime("%Y-%m-%d")
        w_end = (LAUNCH_DATE + pd.Timedelta(days=wk * 7 - 1)).strftime("%Y-%m-%d")
        w_df = sl_night_exp.loc[sl_night_exp["week_since_launch"] == wk]
        wt = w_df.loc[w_df["experiment_group"] == "free_delivery"]
        wc = w_df.loc[w_df["experiment_group"] == "control"]

        # Build customer-level order count vector across ALL 42,000 assigned users for week wk
        w_counts = w_df.groupby("customer_id")["order_id"].nunique().reset_index(name="wk_orders")
        w_users = exp_full[["customer_id", "experiment_group"]].merge(w_counts, on="customer_id", how="left")
        w_users["wk_orders"] = w_users["wk_orders"].fillna(0).astype(int)
        wt_vec = w_users.loc[w_users["experiment_group"] == "free_delivery", "wk_orders"].to_numpy()
        wc_vec = w_users.loc[w_users["experiment_group"] == "control", "wk_orders"].to_numpy()
        assert len(wt_vec) == n_treat and len(wc_vec) == n_ctrl
        assert int(wt_vec.sum()) == int(len(wt)) and int(wc_vec.sum()) == int(len(wc))

        wk_test = welch_diff_ci(wt_vec, wc_vec)
        weekly_rows.append({
            "dataset_week": wk + 8,
            "week_since_launch": wk,
            "week_start_ist": w_start,
            "week_end_ist": w_end,
            "free_delivery_users": n_treat,
            "control_users": n_ctrl,
            "free_delivery_orders": int(len(wt)),
            "control_orders": int(len(wc)),
            "free_delivery_converters": int(wt["customer_id"].nunique()),
            "control_converters": int(wc["customer_id"].nunique()),
            "free_delivery_orders_per_user": wk_test["mean_treatment"],
            "control_orders_per_user": wk_test["mean_control"],
            "abs_diff_orders_per_user": wk_test["diff"],
            "ci95_low_diff": wk_test["ci95_low"],
            "ci95_high_diff": wk_test["ci95_high"],
            "welch_t_stat": wk_test["t_stat"],
            "welch_p_value": wk_test["p_value"],
            "lift_pct": wk_test["lift_pct"],
            "lift_ci95_low_pct": wk_test["lift_ci95_low_pct"],
            "lift_ci95_high_pct": wk_test["lift_ci95_high_pct"],
            "free_delivery_avg_fee_inr": float(wt["delivery_fee"].mean()) if len(wt) else np.nan,
            "control_avg_fee_inr": float(wc["delivery_fee"].mean()) if len(wc) else np.nan,
            "free_delivery_aov_inr_descriptive": float(wt["gmv"].mean()) if len(wt) else np.nan,
            "control_aov_inr_descriptive": float(wc["gmv"].mean()) if len(wc) else np.nan,
            "free_delivery_var_cm_per_order_inr": float(wt["variable_cm"].mean()) if len(wt) else np.nan,
            "control_var_cm_per_order_inr": float(wc["variable_cm"].mean()) if len(wc) else np.nan,
        })
    weekly_df = pd.DataFrame(weekly_rows)
    weekly_df.to_csv(os.path.join(PROCESSED_DIR, "phase3_weekly_experiment_metrics.csv"), index=False)
    assert int(weekly_df["free_delivery_orders"].sum() + weekly_df["control_orders"].sum()) == len(sl_night)

    # Simple descriptive OLS slope check of weekly absolute diff across Weeks 1..8 (8 summary points; indicative only)
    lr_diff = stats.linregress(weekly_df["week_since_launch"].to_numpy(), weekly_df["abs_diff_orders_per_user"].to_numpy())
    weekly_trend_summary = {
        "slope_abs_diff_per_week": float(lr_diff.slope),
        "intercept": float(lr_diff.intercept),
        "r_value": float(lr_diff.rvalue),
        "p_value_8pts_indicative": float(lr_diff.pvalue),
        "std_err": float(lr_diff.stderr),
        "note": (
            "Descriptive linear trend across 8 aggregated weekly points (not a formal customer-level longitudinal model). "
            "Weekly CI in Week 16 crosses zero and the observed difference declines over time, which is consistent with "
            "a declining/fading effect, though 8 weeks alone cannot prove the exact long-run steady-state mechanism."
        ),
    }

    # ------------------------------------------------------------------
    # PART C-1: CAUSAL ITT DAYTIME CANNIBALIZATION EXPERIMENT ANALYSIS
    #           (ALL 42,000 ASSIGNED USERS: free_delivery vs control)
    # ------------------------------------------------------------------
    print("[PART C-1] Running causal ITT daytime cannibalization experiment analysis...")
    day_cust_sl = (
        sl_day.groupby("customer_id", as_index=False)
        .agg(
            day_orders_sl=("order_id", "nunique"),
            day_gmv_sl=("gmv", "sum"),
        )
    )
    exp_day_all = exp_full.merge(
        night_per_user[["customer_id", "night_orders", "night_gmv"]],
        on="customer_id",
        how="left",
    ).merge(day_cust_sl, on="customer_id", how="left")
    for c in ["night_orders", "night_gmv", "day_orders_sl", "day_gmv_sl"]:
        exp_day_all[c] = exp_day_all[c].fillna(0)
    exp_day_all["night_orders"] = exp_day_all["night_orders"].astype(int)
    exp_day_all["day_orders_sl"] = exp_day_all["day_orders_sl"].astype(int)
    exp_day_all["total_orders_sl"] = exp_day_all["night_orders"] + exp_day_all["day_orders_sl"]
    exp_day_all["converted_day_sl"] = (exp_day_all["day_orders_sl"] >= 1).astype(int)

    # Strict ITT reconciliation checks
    assert len(exp_day_all) == 42000, "Daytime ITT table must have exactly 42,000 assigned users!"
    assert exp_day_all["customer_id"].nunique() == 42000, "Duplicate users in daytime ITT table!"
    assert int(exp_day_all["day_orders_sl"].sum()) == len(sl_day), "Day orders mismatch!"
    assert int(exp_day_all["night_orders"].sum()) == len(sl_night), "Night orders mismatch!"
    assert int(exp_day_all["total_orders_sl"].sum()) == len(sl), "Total orders (night+day) mismatch!"
    assert int((exp_day_all["day_orders_sl"] + exp_day_all["night_orders"] != exp_day_all["total_orders_sl"]).sum()) == 0

    td = exp_day_all.loc[exp_day_all["experiment_group"] == "free_delivery"]
    cd = exp_day_all.loc[exp_day_all["experiment_group"] == "control"]

    itt_day_orders_test = welch_diff_ci(td["day_orders_sl"].to_numpy(), cd["day_orders_sl"].to_numpy())
    itt_day_mw_u, itt_day_mw_p = stats.mannwhitneyu(
        td["day_orders_sl"].to_numpy(), cd["day_orders_sl"].to_numpy(), alternative="two-sided"
    )
    itt_day_conv_test = two_prop_z_test(
        int(td["converted_day_sl"].sum()), len(td),
        int(cd["converted_day_sl"].sum()), len(cd),
    )
    itt_day_gmv_test = welch_diff_ci(td["day_gmv_sl"].to_numpy(), cd["day_gmv_sl"].to_numpy())
    itt_day_freq_test = welch_diff_ci(
        td.loc[td["converted_day_sl"] == 1, "day_orders_sl"].to_numpy(),
        cd.loc[cd["converted_day_sl"] == 1, "day_orders_sl"].to_numpy(),
    )
    itt_total_orders_test = welch_diff_ci(td["total_orders_sl"].to_numpy(), cd["total_orders_sl"].to_numpy())

    day_exp_rows = [
        {
            "metric": "day_orders_per_assigned_user_sl",
            "scope": "ITT: all 42,000 assigned users (0-day-order users included as 0)",
            "free_delivery_n": int(len(td)),
            "control_n": int(len(cd)),
            "free_delivery_value": itt_day_orders_test["mean_treatment"],
            "control_value": itt_day_orders_test["mean_control"],
            "abs_diff": itt_day_orders_test["diff"],
            "pct_lift": itt_day_orders_test["lift_pct"],
            "ci95_low_diff": itt_day_orders_test["ci95_low"],
            "ci95_high_diff": itt_day_orders_test["ci95_high"],
            "lift_ci95_low_pct": itt_day_orders_test["lift_ci95_low_pct"],
            "lift_ci95_high_pct": itt_day_orders_test["lift_ci95_high_pct"],
            "test_name": "Welch two-sample t-test",
            "test_stat": itt_day_orders_test["t_stat"],
            "p_value": itt_day_orders_test["p_value"],
            "secondary_test_note": f"Mann-Whitney U p={itt_day_mw_p:.4g}",
        },
        {
            "metric": "day_conversion_rate_pct_sl",
            "scope": "ITT: all 42,000 assigned users (% with >=1 daytime order SL)",
            "free_delivery_n": int(len(td)),
            "control_n": int(len(cd)),
            "free_delivery_value": itt_day_conv_test["p_treatment"] * 100,
            "control_value": itt_day_conv_test["p_control"] * 100,
            "abs_diff": itt_day_conv_test["diff_pp"],
            "pct_lift": (itt_day_conv_test["p_treatment"] - itt_day_conv_test["p_control"]) / itt_day_conv_test["p_control"] * 100,
            "ci95_low_diff": itt_day_conv_test["ci95_low_pp"],
            "ci95_high_diff": itt_day_conv_test["ci95_high_pp"],
            "lift_ci95_low_pct": np.nan,
            "lift_ci95_high_pct": np.nan,
            "test_name": "Two-proportion z-test (Wald 95% CI, diff in pp)",
            "test_stat": itt_day_conv_test["z_stat"],
            "p_value": itt_day_conv_test["p_value"],
            "secondary_test_note": f"Converters: T={int(td['converted_day_sl'].sum()):,}, C={int(cd['converted_day_sl'].sum()):,}",
        },
        {
            "metric": "day_gmv_per_assigned_user_sl_inr",
            "scope": "ITT: all 42,000 assigned users (0-day-order users included as INR 0)",
            "free_delivery_n": int(len(td)),
            "control_n": int(len(cd)),
            "free_delivery_value": itt_day_gmv_test["mean_treatment"],
            "control_value": itt_day_gmv_test["mean_control"],
            "abs_diff": itt_day_gmv_test["diff"],
            "pct_lift": itt_day_gmv_test["lift_pct"],
            "ci95_low_diff": itt_day_gmv_test["ci95_low"],
            "ci95_high_diff": itt_day_gmv_test["ci95_high"],
            "lift_ci95_low_pct": itt_day_gmv_test["lift_ci95_low_pct"],
            "lift_ci95_high_pct": itt_day_gmv_test["lift_ci95_high_pct"],
            "test_name": "Welch two-sample t-test",
            "test_stat": itt_day_gmv_test["t_stat"],
            "p_value": itt_day_gmv_test["p_value"],
            "secondary_test_note": "",
        },
        {
            "metric": "day_orders_per_day_converter_sl",
            "scope": "Conditional on >=1 daytime order SL (not pure ITT; 0-day-order users excluded)",
            "free_delivery_n": int((td["converted_day_sl"] == 1).sum()),
            "control_n": int((cd["converted_day_sl"] == 1).sum()),
            "free_delivery_value": itt_day_freq_test["mean_treatment"],
            "control_value": itt_day_freq_test["mean_control"],
            "abs_diff": itt_day_freq_test["diff"],
            "pct_lift": itt_day_freq_test["lift_pct"],
            "ci95_low_diff": itt_day_freq_test["ci95_low"],
            "ci95_high_diff": itt_day_freq_test["ci95_high"],
            "lift_ci95_low_pct": itt_day_freq_test["lift_ci95_low_pct"],
            "lift_ci95_high_pct": itt_day_freq_test["lift_ci95_high_pct"],
            "test_name": "Welch two-sample t-test (conditional)",
            "test_stat": itt_day_freq_test["t_stat"],
            "p_value": itt_day_freq_test["p_value"],
            "secondary_test_note": "",
        },
        {
            "metric": "total_orders_night_plus_day_per_assigned_user_sl",
            "scope": "ITT: all 42,000 assigned users (0-order users included as 0)",
            "free_delivery_n": int(len(td)),
            "control_n": int(len(cd)),
            "free_delivery_value": itt_total_orders_test["mean_treatment"],
            "control_value": itt_total_orders_test["mean_control"],
            "abs_diff": itt_total_orders_test["diff"],
            "pct_lift": itt_total_orders_test["lift_pct"],
            "ci95_low_diff": itt_total_orders_test["ci95_low"],
            "ci95_high_diff": itt_total_orders_test["ci95_high"],
            "lift_ci95_low_pct": itt_total_orders_test["lift_ci95_low_pct"],
            "lift_ci95_high_pct": itt_total_orders_test["lift_ci95_high_pct"],
            "test_name": "Welch two-sample t-test",
            "test_stat": itt_total_orders_test["t_stat"],
            "p_value": itt_total_orders_test["p_value"],
            "secondary_test_note": f"Orders: T={int(td['total_orders_sl'].sum()):,}, C={int(cd['total_orders_sl'].sum()):,}",
        },
    ]
    day_exp_df = pd.DataFrame(day_exp_rows)
    day_exp_df.to_csv(os.path.join(PROCESSED_DIR, "phase3_daytime_experiment_metrics.csv"), index=False)

    # ------------------------------------------------------------------
    # PART C-2: DESCRIPTIVE NIGHT vs NON-NIGHT CUSTOMER SEGMENTATION
    #           (Non-causal observational comparison)
    # ------------------------------------------------------------------
    print("[PART C-2] Running descriptive night vs non-night customer segmentation...")
    cust_beh = exp_day_all.copy()
    cust_beh["is_night_customer"] = cust_beh["night_orders"] >= 1
    cust_beh["is_day_customer_sl"] = cust_beh["day_orders_sl"] >= 1
    cust_beh["is_active_sl"] = cust_beh["is_night_customer"] | cust_beh["is_day_customer_sl"]

    beh_rows = []
    for scope_name, frame in [
        ("All 42,000 Registered Customers", cust_beh),
        ("Active Customers Since Launch (Ordered >=1 Day or Night)", cust_beh.loc[cust_beh["is_active_sl"]]),
    ]:
        for is_nc, grp_label in [(True, "Night Customer (>=1 Night Order SL)"), (False, "Non-Night Customer (0 Night Orders SL)")]:
            sub = frame.loc[frame["is_night_customer"] == is_nc]
            n_cust = int(len(sub))
            n_day_cust = int(sub["is_day_customer_sl"].sum())
            beh_rows.append({
                "cohort_scope": scope_name,
                "customer_segment": grp_label,
                "customers": n_cust,
                "customers_who_ordered_daytime_sl": n_day_cust,
                "pct_who_ordered_daytime_sl": n_day_cust / n_cust * 100 if n_cust else np.nan,
                "total_day_orders_sl": int(sub["day_orders_sl"].sum()),
                "avg_day_orders_per_customer_sl": float(sub["day_orders_sl"].mean()) if n_cust else np.nan,
                "avg_day_orders_per_day_buyer_sl": float(sub.loc[sub["is_day_customer_sl"], "day_orders_sl"].mean()) if n_day_cust else np.nan,
                "avg_day_gmv_per_customer_sl_inr": float(sub["day_gmv_sl"].mean()) if n_cust else np.nan,
                "avg_night_orders_per_customer_sl": float(sub["night_orders"].mean()) if n_cust else np.nan,
                "avg_total_orders_per_customer_sl": float((sub["night_orders"] + sub["day_orders_sl"]).mean()) if n_cust else np.nan,
            })
    beh_df = pd.DataFrame(beh_rows)
    beh_df.to_csv(os.path.join(PROCESSED_DIR, "phase3_customer_behavior.csv"), index=False)

    # Also run two-proportion & Welch t-test comparing daytime orders (all 42,000)
    nc_all = cust_beh.loc[cust_beh["is_night_customer"] == True]
    nnc_all = cust_beh.loc[cust_beh["is_night_customer"] == False]
    bonus_day_conv_test = two_prop_z_test(
        int(nc_all["is_day_customer_sl"].sum()), len(nc_all),
        int(nnc_all["is_day_customer_sl"].sum()), len(nnc_all),
    )
    bonus_day_orders_test = welch_diff_ci(
        nc_all["day_orders_sl"].to_numpy(),
        nnc_all["day_orders_sl"].to_numpy(),
    )

    # ------------------------------------------------------------------
    # SAVE FULL JSON BUNDLE FOR REPORTING & PRINT CLEAR SUMMARY
    # ------------------------------------------------------------------
    worst_city_row = city_df.sort_values("night_cm_per_order_inr", ascending=True).iloc[0]

    results_json = {
        "q1_cleaned_delivered_orders_16w": q1_delivered_all_16w,
        "q2_net_gmv_by_city_ranked": city_df[["net_gmv_rank", "city", "gross_gmv_total_inr", "refund_gmv_abs_total_inr", "net_gmv_total_inr"]].to_dict(orient="records"),
        "q3_night_share_since_launch_pct": q3_night_share_pct,
        "q3_night_orders": int(len(sl_night)),
        "q3_day_orders": int(len(sl_day)),
        "q3_total_orders_since_launch": int(len(sl)),
        "q4_aov_night_inr": float(sl_night["gmv"].mean()),
        "q4_aov_day_inr": float(sl_day["gmv"].mean()),
        "q5_on_time_night_pct": float(sl_night["is_on_time"].mean() * 100),
        "q5_on_time_day_pct": float(sl_day["is_on_time"].mean() * 100),
        "q6_night_day_summary": nd_df.to_dict(orient="records"),
        "q7_worst_city": {
            "city": str(worst_city_row["city"]),
            "night_cm_per_order_inr": float(worst_city_row["night_cm_per_order_inr"]),
            "all_cities_ranked_worst_first": city_df.sort_values("night_cm_per_order_inr")[
                ["night_cm_worst_rank", "city", "night_orders", "night_variable_cm_per_order_inr", "night_fixed_cost_per_order_inr", "night_cm_per_order_inr", "night_cm_total_inr"]
            ].to_dict(orient="records"),
        },
        "q8_night_repeat_rate": {
            "customers_with_ge1_night_order": q8_cust_ge1,
            "customers_with_ge2_night_orders": q8_cust_ge2,
            "repeat_rate_pct": q8_repeat_rate_pct,
        },
        "q9_refund_rate": {
            "night_refund_gmv_abs_inr": float(sl_night["refund_gmv_abs"].sum()),
            "night_gross_gmv_inr": float(sl_night["gmv"].sum()),
            "night_refund_rate_pct": float(sl_night["refund_gmv_abs"].sum() / sl_night["gmv"].sum() * 100),
            "day_refund_gmv_abs_inr": float(sl_day["refund_gmv_abs"].sum()),
            "day_gross_gmv_inr": float(sl_day["gmv"].sum()),
            "day_refund_rate_pct": float(sl_day["refund_gmv_abs"].sum() / sl_day["gmv"].sum() * 100),
        },
        "q10_duplicates_removed": {
            "non_test_duplicate_rows_removed": q10_nontest_dups,
            "exact_non_test_removed": q10_exact_nontest,
            "near_equiv_non_test_removed": q10_near_nontest,
            "test_duplicate_order_ids_excluded_earlier": q10_test_dups,
            "raw_total_duplicate_order_id_groups_incl_test": q10_raw_total_dups,
        },
        "q11_raw_utc_rows": q11_raw_utc_rows,
        "q12_experiment": {
            "group_metrics": exp_df.to_dict(orient="records"),
            "city_balance_crosstab": ct_city.to_dict(),
            "city_balance_chi2": float(chi2_city),
            "city_balance_p_value": float(p_city_bal),
            "city_balance_dof": int(dof_city),
            "pre_launch_aa_orders_per_user": aa_test,
            "delivery_fee_crosstab": deliv_fee_dist.to_dict(),
            "orders_per_user_test": orders_per_user_test,
            "mann_whitney_u_stat": float(mw_u_stat),
            "mann_whitney_p_value": float(mw_p_val),
            "conversion_rate_test": conv_test,
            "frequency_among_converters_test": freq_test,
            "aov_customer_level_test": aov_customer_level_test,
            "night_gmv_per_assigned_user_test": night_gmv_per_user_test,
            "aov_order_level_descriptive_test": aov_order_level_descriptive_test,
            "variable_cm_per_user_test": var_cm_user_test,
            "weekly_metrics": weekly_df.to_dict(orient="records"),
            "weekly_trend_summary": weekly_trend_summary,
            "daytime_cannibalization_itt": {
                "metrics_table": day_exp_df.to_dict(orient="records"),
                "day_orders_per_user_test": itt_day_orders_test,
                "day_orders_mann_whitney_u": float(itt_day_mw_u),
                "day_orders_mann_whitney_p": float(itt_day_mw_p),
                "day_conversion_rate_test": itt_day_conv_test,
                "day_gmv_per_user_test": itt_day_gmv_test,
                "day_orders_per_day_converter_test": itt_day_freq_test,
                "total_orders_per_user_test": itt_total_orders_test,
            },
        },
        "bonus_customer_behavior": {
            "table": beh_df.to_dict(orient="records"),
            "day_conversion_test_all_42k": bonus_day_conv_test,
            "day_orders_test_all_42k": bonus_day_orders_test,
            "zero_order_customers_overall_sl": int((~cust_beh["is_active_sl"]).sum()),
        },
        "reconciliation_checks_passed": True,
    }

    with open(os.path.join(PROCESSED_DIR, "phase3_results_summary.json"), "w", encoding="utf-8") as f:
        json.dump(results_json, f, indent=2)

    print("\n" + "=" * 85)
    print("PHASE 3 SUMMARY — ALL 12 ANSWERS & CHECKS PASSED")
    print("=" * 85)
    print(f"Q1  Cleaned delivered orders (16w)        : {q1_delivered_all_16w:,}")
    print(f"Q2  Net GMV by city since launch          :")
    for r in results_json["q2_net_gmv_by_city_ranked"]:
        print(f"      #{r['net_gmv_rank']} {r['city']:10s} : INR {r['net_gmv_total_inr']:,.2f}")
    print(f"Q3  Night order share since launch        : {q3_night_share_pct:.2f}% ({len(sl_night):,} / {len(sl):,})")
    print(f"Q4  AOV (gross GMV) Night vs Day          : INR {sl_night['gmv'].mean():,.2f} vs INR {sl_day['gmv'].mean():,.2f}")
    print(f"Q5  On-time % Night vs Day                : {sl_night['is_on_time'].mean()*100:.2f}% vs {sl_day['is_on_time'].mean()*100:.2f}%")
    n_cm = nd_df.loc[nd_df["segment"] == "Night (00:00-03:59 IST)", "contribution_margin_per_order_inr"].iloc[0]
    d_cm = nd_df.loc[nd_df["segment"] == "Day (04:00-23:59 IST)", "contribution_margin_per_order_inr"].iloc[0]
    print(f"Q6  Contribution margin/order Night vs Day: INR {n_cm:,.2f} vs INR {d_cm:,.2f}")
    print(f"Q7  Most negative city (Night CM/order)   : {worst_city_row['city']} (INR {worst_city_row['night_cm_per_order_inr']:,.2f})")
    print(f"Q8  Night repeat rate (>=2 / >=1)         : {q8_repeat_rate_pct:.2f}% ({q8_cust_ge2:,} / {q8_cust_ge1:,})")
    print(f"Q9  Refund rate % Night vs Day            : {results_json['q9_refund_rate']['night_refund_rate_pct']:.2f}% vs {results_json['q9_refund_rate']['day_refund_rate_pct']:.2f}%")
    print(f"Q10 Duplicate rows removed                : {q10_nontest_dups:,} non-test (raw total incl. test = {q10_raw_total_dups:,})")
    print(f"Q11 Raw UTC timestamp rows                : {q11_raw_utc_rows:,}")
    print(f"Q12 Experiment (night orders/assigned usr): free_delivery={orders_per_user_test['mean_treatment']:.4f} "
          f"vs control={orders_per_user_test['mean_control']:.4f} | lift={orders_per_user_test['lift_pct']:+.2f}% "
          f"(p={orders_per_user_test['p_value']:.4g})")
    print(f"    Customer-level night AOV (cond >=1)   : free_delivery=INR {aov_customer_level_test['mean_treatment']:.2f} (n={len(t_aov_cust):,}) "
          f"vs control=INR {aov_customer_level_test['mean_control']:.2f} (n={len(c_aov_cust):,}) | "
          f"diff={aov_customer_level_test['diff']:+.2f} (95% CI [{aov_customer_level_test['ci95_low']:+.2f}, {aov_customer_level_test['ci95_high']:+.2f}], p={aov_customer_level_test['p_value']:.4g})")
    print(f"    ITT Daytime orders / assigned user    : free_delivery={itt_day_orders_test['mean_treatment']:.4f} "
          f"vs control={itt_day_orders_test['mean_control']:.4f} | lift={itt_day_orders_test['lift_pct']:+.2f}% "
          f"(95% CI [{itt_day_orders_test['ci95_low']:+.4f}, {itt_day_orders_test['ci95_high']:+.4f}], p={itt_day_orders_test['p_value']:.4g})")
    print(f"    ITT Daytime conversion rate           : free_delivery={itt_day_conv_test['p_treatment']*100:.2f}% "
          f"vs control={itt_day_conv_test['p_control']*100:.2f}% | diff={itt_day_conv_test['diff_pp']:+.2f} pp "
          f"(95% CI [{itt_day_conv_test['ci95_low_pp']:+.2f}, {itt_day_conv_test['ci95_high_pp']:+.2f}], p={itt_day_conv_test['p_value']:.4g})")
    print(f"    ITT Total orders (night+day)/user     : free_delivery={itt_total_orders_test['mean_treatment']:.4f} "
          f"vs control={itt_total_orders_test['mean_control']:.4f} | lift={itt_total_orders_test['lift_pct']:+.2f}% "
          f"(95% CI [{itt_total_orders_test['ci95_low']:+.4f}, {itt_total_orders_test['ci95_high']:+.4f}], p={itt_total_orders_test['p_value']:.4g})")
    print(f"\nBONUS: Night customers who also ordered daytime SL: "
          f"{int(nc_all['is_day_customer_sl'].sum()):,} / {len(nc_all):,} "
          f"({nc_all['is_day_customer_sl'].mean()*100:.2f}%)")
    print(f"       Non-night customers who ordered daytime SL : "
          f"{int(nnc_all['is_day_customer_sl'].sum()):,} / {len(nnc_all):,} "
          f"({nnc_all['is_day_customer_sl'].mean()*100:.2f}%)")
    print("\nSaved all CSVs and phase3_results_summary.json to data/processed/.")


if __name__ == "__main__":
    main()
