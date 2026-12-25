"""
Read-only data loader and formatting helpers for Zippto Night Owl Analytics dashboard.

Strict rule:
    Only reads safe, aggregated, read-only dashboard files from dashboard/data/.
    Never modifies data/raw/, Phase 2 cleaned tables, or Phase 3 output files.
    Never fabricates missing data — raises clear errors if required files are absent.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Tuple

import pandas as pd
import streamlit as st

# Portable data path relative to dashboard/data_loader.py (works on Windows & Linux)
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = Path(__file__).resolve().parent / "data"

REQUIRED_FILES = {
    "summary_json": DATA_DIR / "phase3_results_summary.json",
    "city_metrics": DATA_DIR / "phase3_city_metrics.csv",
    "day_night_metrics": DATA_DIR / "phase3_day_night_metrics.csv",
    "experiment_results": DATA_DIR / "phase3_experiment_results.csv",
    "weekly_experiment": DATA_DIR / "phase3_weekly_experiment_metrics.csv",
    "customer_aov": DATA_DIR / "phase3_customer_level_aov.csv",
    "daytime_experiment": DATA_DIR / "phase3_daytime_experiment_metrics.csv",
    "customer_behavior": DATA_DIR / "phase3_customer_behavior.csv",
    "store_night_calendar": DATA_DIR / "store_night_calendar.csv",
    "cleaning_summary": DATA_DIR / "cleaning_summary.json",
}


def check_required_files() -> List[str]:
    """Return list of any missing required dashboard data files."""
    return [str(p.relative_to(PROJECT_ROOT)) for p in REQUIRED_FILES.values() if not p.exists()]


@st.cache_data(show_spinner=False)
def load_dashboard_data() -> Tuple[Dict[str, pd.DataFrame], dict]:
    """Load all safe, aggregated Phase 2/3 summary files from dashboard/data/ (read-only)."""
    missing = check_required_files()
    if missing:
        raise FileNotFoundError(
            "Missing required dashboard data file(s): " + ", ".join(missing)
        )

    dfs = {
        "city_metrics": pd.read_csv(REQUIRED_FILES["city_metrics"]),
        "day_night_metrics": pd.read_csv(REQUIRED_FILES["day_night_metrics"]),
        "experiment_results": pd.read_csv(REQUIRED_FILES["experiment_results"]),
        "weekly_experiment": pd.read_csv(REQUIRED_FILES["weekly_experiment"]),
        "customer_aov": pd.read_csv(REQUIRED_FILES["customer_aov"]),
        "daytime_experiment": pd.read_csv(REQUIRED_FILES["daytime_experiment"]),
        "customer_behavior": pd.read_csv(REQUIRED_FILES["customer_behavior"]),
        "store_night_calendar": pd.read_csv(REQUIRED_FILES["store_night_calendar"]),
    }
    with open(REQUIRED_FILES["summary_json"], "r", encoding="utf-8") as f:
        summary = json.load(f)
    with open(REQUIRED_FILES["cleaning_summary"], "r", encoding="utf-8") as f:
        summary["_cleaning_summary"] = json.load(f)

    # Derive exact Night GMV and total Variable CM per city from existing Phase 3 columns
    cm = dfs["city_metrics"].copy()
    cm["night_gross_gmv_inr"] = cm["night_orders"] * cm["night_aov_inr"]
    cm["night_variable_cm_total_inr"] = (
        cm["night_net_revenue_inr"] - cm["night_rider_cost_inr"] - cm["night_packaging_cost_inr"]
    )
    dfs["city_metrics"] = cm

    return dfs, summary


def format_indian_number(value: float, decimals: int = 0) -> str:
    """Format a number using the Indian numbering system (e.g., 3,21,23,771.74)."""
    if pd.isna(value):
        return "—"
    neg = value < 0
    abs_val = abs(float(value))
    formatted = f"{abs_val:.{decimals}f}"
    if "." in formatted:
        int_part, dec_part = formatted.split(".")
        dec_suffix = "." + dec_part
    else:
        int_part, dec_suffix = formatted, ""

    if len(int_part) > 3:
        last3 = int_part[-3:]
        rest = int_part[:-3]
        groups = []
        while len(rest) > 2:
            groups.insert(0, rest[-2:])
            rest = rest[:-2]
        if rest:
            groups.insert(0, rest)
        int_part = ",".join(groups) + "," + last3

    sign = "-" if neg else ""
    return f"{sign}{int_part}{dec_suffix}"


def fmt_inr(value: float, decimals: int = 2, signed: bool = False) -> str:
    """Format value as Indian Rupees (₹), optionally with explicit + sign."""
    if pd.isna(value):
        return "—"
    if value < 0:
        return f"-₹{format_indian_number(abs(value), decimals)}"
    prefix = "+₹" if (signed and value > 0) else "₹"
    return f"{prefix}{format_indian_number(value, decimals)}"


def fmt_inr_compact(value: float) -> str:
    """Format large INR values compactly in Cr / L for chart labels."""
    if pd.isna(value):
        return "—"
    neg = value < 0
    abs_val = abs(float(value))
    sign = "-" if neg else ""
    if abs_val >= 1e7:
        return f"{sign}₹{abs_val / 1e7:.2f} Cr"
    if abs_val >= 1e5:
        return f"{sign}₹{abs_val / 1e5:.2f} L"
    return f"{sign}₹{format_indian_number(abs_val, 0)}"


def fmt_int(value: float) -> str:
    """Format integer count with standard comma separator."""
    if pd.isna(value):
        return "—"
    return f"{int(round(value)):,}"


def fmt_pct(value: float, decimals: int = 2, signed: bool = False) -> str:
    """Format percentage value cleanly."""
    if pd.isna(value):
        return "—"
    if signed:
        return f"{value:+.{decimals}f}%"
    return f"{value:.{decimals}f}%"
