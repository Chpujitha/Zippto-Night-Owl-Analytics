"""
Phase 2: Reproducible Data Cleaning & Validation Pipeline
Project: Zippto - Night Owl Analytics

Purpose:
    Read the untouched competition archive at data/raw/Zippto-Dataset.zip,
    apply transparent, evidence-based cleaning rules, save cleaned datasets
    and audit files to data/processed/, and run automated validation checks.

Important Rules Followed:
    - Never modifies or extracts over data/raw/Zippto-Dataset.zip.
    - Never blindly runs drop_duplicates() or blindly prefers one source system.
    - Never uses refund timestamps for night/day classification.
    - Never silently discards unresolved duplicates or unmatched refunds.
    - Does NOT compute business KPIs, contribution margins, or experiment results.

Usage:
    python notebooks/phase2_clean_data.py
"""

from __future__ import annotations

import hashlib
import json
import os
import zipfile
from typing import Dict, List, Tuple

import pandas as pd

# ---------------------------------------------------------------------------
# PATHS & CONSTANTS
# ---------------------------------------------------------------------------
RAW_ZIP_PATH = os.path.join("data", "raw", "Zippto-Dataset.zip")
PROCESSED_DIR = os.path.join("data", "processed")

# Launch date defined by business: 28 September 2026, 00:00:00 IST
LAUNCH_TS_IST = pd.Timestamp("2026-09-28 00:00:00")
NIGHT_HOURS_IST = {0, 1, 2, 3}  # 00:00 through 03:59 IST

# Explicit verified spelling/alias map for raw city normalization (audit cross-check)
CITY_ALIAS_MAP = {
    "bengaluru": "Bengaluru",
    "bangalore": "Bengaluru",
    "blr": "Bengaluru",
    "mumbai": "Mumbai",
    "bombay": "Mumbai",
    "gurugram": "Gurugram",
    "gurgaon": "Gurugram",
    "hyderabad": "Hyderabad",
    "hyd": "Hyderabad",
}

# Business columns that must agree to treat repeated order_id rows as duplicates
BUSINESS_EQUIVALENCE_COLS = [
    "customer_id",
    "store_id",
    "rider_id",
    "status",
    "gmv",
    "discount",
    "delivery_fee",
    "promo_code",
    "promised_minutes",
    "delivered_minutes",
    "is_test",
    "city",
    "created_at_ist",
]

# Raw columns used to identify exact raw duplicates (uses pre-cleaning city_raw & created_at_raw)
RAW_COMPARE_COLS = [
    "order_id",
    "customer_id",
    "store_id",
    "rider_id",
    "city_raw",
    "created_at_raw",
    "source_system",
    "status",
    "gmv",
    "discount",
    "delivery_fee",
    "promo_code",
    "promised_minutes",
    "delivered_minutes",
    "is_test",
]


def sha256_file(path: str) -> str:
    """Calculate SHA-256 hash of a file to prove it was never modified."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def load_raw_data(zip_path: str) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, dict]:
    """Read raw datasets directly from the untouched ZIP archive."""
    if not os.path.exists(zip_path):
        raise FileNotFoundError(f"Raw ZIP not found: {zip_path}")

    with zipfile.ZipFile(zip_path, "r") as zf:
        with zf.open("orders.csv") as f:
            orders = pd.read_csv(f)
        with zf.open("customers.csv") as f:
            customers = pd.read_csv(f)
        with zf.open("stores.csv") as f:
            stores = pd.read_csv(f)
        with zf.open("riders.csv") as f:
            riders = pd.read_csv(f)
        with zf.open("cost_rider_by_hour.csv") as f:
            rider_costs = pd.read_csv(f)
        with zf.open("cost_sheet.json") as f:
            cost_sheet = json.load(f)

    return orders, customers, stores, riders, rider_costs, cost_sheet


def standardize_timestamps(df: pd.DataFrame) -> Tuple[pd.DataFrame, dict]:
    """
    Convert timestamps to IST using source_system evidence from Phase 1:
      - 'legacy_pos': ISO-8601 UTC format (trailing 'Z') -> convert to IST (+05:30).
      - 'app': local IST format ('YYYY-MM-DD HH:MM:SS') -> keep in IST.
    Any unknown source_system or invalid timestamp is flagged, never silently dropped.
    """
    out = df.copy()
    out["created_at_raw"] = out["created_at"].astype(str)
    out["source_tz_detected"] = "UNKNOWN"
    out["invalid_timestamp_flag"] = False

    # Initialize tz-naive IST datetime column (represents exact wall-clock IST time)
    ist_series = pd.Series(pd.NaT, index=out.index, dtype="datetime64[ns]")

    legacy_mask = out["source_system"] == "legacy_pos"
    app_mask = out["source_system"] == "app"
    unknown_sys_mask = ~(legacy_mask | app_mask)

    # 1. legacy_pos: parse strictly as UTC, convert to Asia/Kolkata, store tz-naive IST
    if legacy_mask.any():
        parsed_utc = pd.to_datetime(
            out.loc[legacy_mask, "created_at_raw"],
            format="%Y-%m-%dT%H:%M:%SZ",
            utc=True,
            errors="coerce",
        )
        ist_legacy = parsed_utc.dt.tz_convert("Asia/Kolkata").dt.tz_localize(None)
        ist_series.loc[legacy_mask] = ist_legacy
        out.loc[legacy_mask, "source_tz_detected"] = "UTC"
        out.loc[legacy_mask, "invalid_timestamp_flag"] = parsed_utc.isna()

    # 2. app: parse strictly as local IST wall-clock time (no timezone shift!)
    if app_mask.any():
        parsed_ist = pd.to_datetime(
            out.loc[app_mask, "created_at_raw"],
            format="%Y-%m-%d %H:%M:%S",
            errors="coerce",
        )
        ist_series.loc[app_mask] = parsed_ist
        out.loc[app_mask, "source_tz_detected"] = "IST"
        out.loc[app_mask, "invalid_timestamp_flag"] = parsed_ist.isna()

    # 3. Unknown source_system rows (if any)
    if unknown_sys_mask.any():
        out.loc[unknown_sys_mask, "invalid_timestamp_flag"] = True

    # Verify legacy_pos UTC rows also explicitly end with 'Z'
    legacy_without_z = int((legacy_mask & ~out["created_at_raw"].str.endswith("Z")).sum())
    app_with_z = int((app_mask & out["created_at_raw"].str.endswith("Z")).sum())

    out["created_at_ist_dt"] = ist_series
    out["created_at_ist"] = ist_series.dt.strftime("%Y-%m-%d %H:%M:%S")
    out["order_date_ist"] = ist_series.dt.strftime("%Y-%m-%d")
    out["order_hour_ist"] = ist_series.dt.hour.astype("Int64")
    out["is_night"] = out["order_hour_ist"].isin(NIGHT_HOURS_IST)
    out["is_since_launch"] = ist_series >= LAUNCH_TS_IST

    stats = {
        "raw_utc_rows_legacy_pos": int(legacy_mask.sum()),
        "raw_ist_rows_app": int(app_mask.sum()),
        "unknown_source_system_rows": int(unknown_sys_mask.sum()),
        "legacy_pos_rows_missing_Z_suffix": legacy_without_z,
        "app_rows_unexpectedly_with_Z_suffix": app_with_z,
        "invalid_timestamp_rows": int(out["invalid_timestamp_flag"].sum()),
    }
    return out, stats


def standardize_cities(df: pd.DataFrame, stores: pd.DataFrame) -> Tuple[pd.DataFrame, dict]:
    """
    Standardize order cities using stores.csv as the authoritative reference.
    - Preserves original city in 'city_raw'.
    - Normalizes city_raw with verified alias map and compares against stores.city.
    - Flags any unresolved store_id or true city mismatch (never guesses).
    """
    out = df.copy()
    out["city_raw"] = out["city"]

    # Map store_id -> authoritative store_city & night_enabled
    store_city_map = stores.set_index("store_id")["city"].to_dict()
    store_night_map = stores.set_index("store_id")["night_enabled"].to_dict()

    out["store_city"] = out["store_id"].map(store_city_map)
    out["night_enabled"] = out["store_id"].map(store_night_map)

    # Normalize raw city spelling to verify whether mismatch is just spelling/alias
    city_key = out["city_raw"].astype(str).str.strip().str.lower()
    out["city_alias_mapped"] = city_key.map(CITY_ALIAS_MAP)

    # Flag missing store_id or genuine unresolved city conflict
    missing_store = out["store_city"].isna()
    alias_unmapped = out["city_alias_mapped"].isna()
    true_city_conflict = (~missing_store) & (~alias_unmapped) & (out["city_alias_mapped"] != out["store_city"])

    out["city_unresolved_flag"] = missing_store | alias_unmapped | true_city_conflict
    out["city_was_corrected"] = (~missing_store) & (out["city_raw"] != out["store_city"])

    # Assign authoritative city from stores.csv where available; keep raw if missing
    out["city"] = out["store_city"].where(~missing_store, out["city_raw"])

    # Log every distinct (city_raw -> city_std) correction
    corrections_df = (
        out.loc[out["city_was_corrected"]]
        .groupby(["city_raw", "city"], dropna=False)
        .size()
        .reset_index(name="row_count")
        .sort_values(["city", "row_count"], ascending=[True, False])
    )
    correction_log = [
        {
            "city_raw": str(r["city_raw"]),
            "city_standardized": str(r["city"]),
            "row_count": int(r["row_count"]),
        }
        for _, r in corrections_df.iterrows()
    ]

    stats = {
        "rows_with_city_corrected": int(out["city_was_corrected"].sum()),
        "rows_with_raw_spelling_unchanged": int((~out["city_was_corrected"]).sum()),
        "missing_store_id_rows": int(missing_store.sum()),
        "unmapped_city_alias_rows": int(alias_unmapped.sum()),
        "true_store_city_conflict_rows": int(true_city_conflict.sum()),
        "unresolved_city_rows_total": int(out["city_unresolved_flag"].sum()),
        "unique_raw_cities": int(out["city_raw"].nunique(dropna=False)),
        "unique_standardized_cities": int(out["city"].nunique(dropna=False)),
        "city_correction_log": correction_log,
    }
    return out, stats


def resolve_duplicates(df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame, dict]:
    """
    Carefully investigate repeated order_id rows WITHOUT blindly calling drop_duplicates()
    and WITHOUT automatically preferring one source_system.

    Classification for each repeated order_id:
      1. exact_raw_duplicate: All 15 original raw columns are identical.
      2. equivalent_after_standardization: Raw rows differ only in city spelling
         and/or timestamp format/timezone, AND after IST conversion + store-city
         standardization, ALL business fields (including created_at_ist and city) match.
         Tie-breaker: prefer row whose raw city already matched the clean store city;
         if still tied, keep the first raw row deterministically.
      3. unresolved_conflict: Rows differ in ANY business field, IST timestamp,
         standardized city, or contain unresolved city/timestamp flags.
         ALL rows of conflicting order_ids are sent to duplicate_review.csv.
    """
    working = df.copy()
    working["raw_city_matches_std"] = working["city_raw"] == working["store_city"]

    # Track unique vs repeated order_ids
    oid_counts = working["order_id"].value_counts(dropna=False)
    dup_oids = set(oid_counts[oid_counts > 1].index)

    unique_rows = working.loc[~working["order_id"].isin(dup_oids)].copy()
    dup_rows = working.loc[working["order_id"].isin(dup_oids)].copy()

    kept_near_frames: List[pd.DataFrame] = []
    review_frames: List[pd.DataFrame] = []

    exact_dup_pairs = 0
    exact_dup_rows_removed = 0
    near_equiv_pairs = 0
    near_equiv_rows_removed = 0
    near_diff_city_only = 0
    near_diff_ts_only = 0
    near_diff_both = 0
    conflict_pairs = 0
    conflict_rows = 0

    removed_by_status_reason: Dict[str, int] = {}

    def record_removed(status_val: str, reason: str, count: int) -> None:
        key = f"{status_val}__{reason}"
        removed_by_status_reason[key] = removed_by_status_reason.get(key, 0) + count

    # Process repeated order_id groups cleanly and deterministically
    for oid, grp in dup_rows.groupby("order_id", sort=True):
        # 1. Check if ALL raw columns are identical (exact duplicate)
        raw_nunique = grp[RAW_COMPARE_COLS].nunique(dropna=False)
        is_exact_raw = bool((raw_nunique == 1).all())

        if is_exact_raw:
            exact_dup_pairs += 1
            exact_dup_rows_removed += len(grp) - 1
            grp_sorted = grp.sort_values("raw_row_id")
            kept_near_frames.append(grp_sorted.iloc[[0]])
            record_removed(str(grp_sorted.iloc[0]["status"]), "exact_raw_duplicate", len(grp) - 1)
            continue

        # 2. Check if ALL standardized business columns agree + no invalid/unresolved flags
        biz_nunique = grp[BUSINESS_EQUIVALENCE_COLS].nunique(dropna=False)
        has_flags = bool(grp["invalid_timestamp_flag"].any() or grp["city_unresolved_flag"].any())
        is_equiv_after_std = bool((biz_nunique == 1).all()) and (not has_flags)

        if is_equiv_after_std:
            near_equiv_pairs += 1
            near_equiv_rows_removed += len(grp) - 1

            city_diff = int(grp["city_raw"].nunique(dropna=False)) > 1
            ts_diff = int(grp["created_at_raw"].nunique(dropna=False)) > 1
            if city_diff and ts_diff:
                near_diff_both += 1
                sub_reason = "near_dup_city_and_tz_equivalent_after_std"
            elif city_diff:
                near_diff_city_only += 1
                sub_reason = "near_dup_city_spelling_only"
            elif ts_diff:
                near_diff_ts_only += 1
                sub_reason = "near_dup_tz_format_equivalent_after_ist"
            else:
                sub_reason = "near_dup_other_metadata_only"

            # Evidence-based deterministic tie-breaker:
            # Prefer row whose raw city needed no correction, then earliest raw_row_id.
            # Does NOT blindly prefer 'app' or 'legacy_pos'.
            grp_sorted = grp.sort_values(
                by=["raw_city_matches_std", "raw_row_id"],
                ascending=[False, True],
            )
            kept_near_frames.append(grp_sorted.iloc[[0]])
            record_removed(str(grp_sorted.iloc[0]["status"]), sub_reason, len(grp) - 1)
            continue

        # 3. Unresolved conflict -> keep ALL rows of this order_id out of clean output for manual review
        conflict_pairs += 1
        conflict_rows += len(grp)
        differing_cols = [c for c in BUSINESS_EQUIVALENCE_COLS if int(grp[c].nunique(dropna=False)) > 1]
        review_grp = grp.copy()
        review_grp["conflict_reason"] = (
            "flagged_invalid_or_unresolved" if has_flags else f"diff_business_cols:{','.join(differing_cols)}"
        )
        review_frames.append(review_grp)

    # Combine unique rows + resolved duplicate winners
    clean_parts = [unique_rows] + kept_near_frames
    clean_df = pd.concat(clean_parts, ignore_index=True).sort_values("raw_row_id").reset_index(drop=True)
    clean_df = clean_df.drop(columns=["raw_city_matches_std"])

    # Combine unresolved conflict rows (preserve empty DataFrame with headers if 0)
    if review_frames:
        review_df = pd.concat(review_frames, ignore_index=True).sort_values(["order_id", "raw_row_id"]).reset_index(drop=True)
    else:
        cols_with_reason = list(working.columns) + ["conflict_reason"]
        review_df = pd.DataFrame(columns=cols_with_reason)
    review_df = review_df.drop(columns=["raw_city_matches_std"], errors="ignore")

    stats = {
        "duplicate_order_ids_found": len(dup_oids),
        "rows_in_duplicate_groups": int(len(dup_rows)),
        "exact_duplicate_groups": exact_dup_pairs,
        "exact_duplicate_rows_removed": exact_dup_rows_removed,
        "near_duplicate_equivalent_groups": near_equiv_pairs,
        "near_duplicate_rows_removed": near_equiv_rows_removed,
        "near_duplicate_breakdown": {
            "diff_city_spelling_only": near_diff_city_only,
            "diff_tz_format_only_same_ist": near_diff_ts_only,
            "diff_both_city_and_tz_same_ist": near_diff_both,
        },
        "total_duplicate_rows_removed": exact_dup_rows_removed + near_equiv_rows_removed,
        "unresolved_conflict_groups": conflict_pairs,
        "unresolved_conflict_rows_quarantined": conflict_rows,
        "removed_by_status_and_reason": dict(sorted(removed_by_status_reason.items())),
    }
    return clean_df, review_df, stats


def main() -> None:
    os.makedirs(PROCESSED_DIR, exist_ok=True)

    print("=" * 80)
    print("ZIPPTO NIGHT OWL ANALYTICS | PHASE 2 DATA CLEANING & VALIDATION")
    print("=" * 80)

    # ------------------------------------------------------------------
    # STEP 1: Protect raw data & compute pre-run SHA-256 hash
    # ------------------------------------------------------------------
    zip_hash_before = sha256_file(RAW_ZIP_PATH)
    zip_size_before = os.path.getsize(RAW_ZIP_PATH)
    print(f"[1/9] Reading untouched archive: {RAW_ZIP_PATH}")
    print(f"      Size: {zip_size_before:,} bytes | SHA-256: {zip_hash_before}")

    raw_orders, customers, stores, riders, rider_costs, cost_sheet = load_raw_data(RAW_ZIP_PATH)
    raw_row_count = int(len(raw_orders))
    raw_orders.insert(0, "raw_row_id", range(1, raw_row_count + 1))

    # Measure raw duplicate counts BEFORE test removal (for complete audit transparency)
    raw_orig_cols = [
        "order_id", "customer_id", "store_id", "rider_id", "city",
        "created_at", "source_system", "status", "gmv", "discount",
        "delivery_fee", "promo_code", "promised_minutes", "delivered_minutes", "is_test",
    ]
    raw_exact_dups_incl_test = int(raw_orders[raw_orig_cols].duplicated(keep="first").sum())
    raw_oid_dups_incl_test = int(raw_orders["order_id"].duplicated(keep="first").sum())

    # ------------------------------------------------------------------
    # STEP 2: Standardize timestamps (UTC -> IST for legacy_pos only)
    # ------------------------------------------------------------------
    print("[2/9] Standardizing timestamps to IST using source_system...")
    orders_ts, ts_stats = standardize_timestamps(raw_orders)

    # ------------------------------------------------------------------
    # STEP 3: Standardize cities using stores.csv as authoritative source
    # ------------------------------------------------------------------
    print("[3/9] Standardizing cities using stores.csv...")
    orders_std, city_stats = standardize_cities(orders_ts, stores)

    # Cross-check riders.city and customers.city vs stores.city (audit integrity)
    rider_city_map = riders.set_index("rider_id")["city"].to_dict()
    cust_city_map = customers.set_index("customer_id")["city"].to_dict()
    store_rider_city_mismatch = int(
        (orders_std["rider_id"].map(rider_city_map) != orders_std["store_city"]).sum()
    )
    non_test_mask_all = orders_std["is_test"] == False
    store_cust_city_mismatch_nontest = int(
        (orders_std.loc[non_test_mask_all, "customer_id"].map(cust_city_map)
         != orders_std.loc[non_test_mask_all, "store_city"]).sum()
    )

    # ------------------------------------------------------------------
    # STEP 4: Identify & exclude QA test orders
    # ------------------------------------------------------------------
    print("[4/9] Auditing and excluding QA test orders...")
    is_test_true = orders_std["is_test"] == True
    is_qa_cust = orders_std["customer_id"] == "C_TEST_QA"
    test_flag_only = int((is_test_true & ~is_qa_cust).sum())
    qa_cust_only = int((~is_test_true & is_qa_cust).sum())
    test_rows = orders_std.loc[is_test_true].copy()
    test_dup_oids = int(test_rows["order_id"].duplicated(keep="first").sum())
    test_exact_dups = int(test_rows[RAW_COMPARE_COLS].duplicated(keep="first").sum())
    test_status_counts = {str(k): int(v) for k, v in test_rows["status"].value_counts(dropna=False).items()}

    prod_orders = orders_std.loc[~is_test_true].copy().reset_index(drop=True)
    test_stats = {
        "test_rows_excluded": int(is_test_true.sum()),
        "test_rows_matching_C_TEST_QA": int((is_test_true & is_qa_cust).sum()),
        "is_test_true_but_not_C_TEST_QA": test_flag_only,
        "C_TEST_QA_but_is_test_false": qa_cust_only,
        "test_duplicate_order_ids": test_dup_oids,
        "test_exact_duplicate_rows": test_exact_dups,
        "test_status_breakdown": test_status_counts,
        "production_rows_remaining_before_dedup": int(len(prod_orders)),
    }

    # ------------------------------------------------------------------
    # STEP 5: Carefully deduplicate production orders
    # ------------------------------------------------------------------
    print("[5/9] Resolving duplicate order_id rows (exact vs equivalent vs conflict)...")
    dedup_orders, duplicate_review_df, dup_stats = resolve_duplicates(prod_orders)

    # ------------------------------------------------------------------
    # STEP 6: Separate Delivered, Cancelled, and Refund records
    # ------------------------------------------------------------------
    print("[6/9] Separating delivered orders, cancelled orders, and refunds...")
    delivered_df = dedup_orders.loc[dedup_orders["status"] == "DELIVERED"].copy().reset_index(drop=True)
    cancelled_df = dedup_orders.loc[dedup_orders["status"] == "CANCELLED"].copy().reset_index(drop=True)
    refunds_df = dedup_orders.loc[dedup_orders["status"] == "REFUNDED"].copy().reset_index(drop=True)
    other_status_df = dedup_orders.loc[~dedup_orders["status"].isin(["DELIVERED", "CANCELLED", "REFUNDED"])].copy()

    # Check other statuses (should be 0)
    other_status_count = int(len(other_status_df))

    # Prepare cost-related columns on delivered orders (NO final margin calculation!)
    print("[7/9] Joining hourly rider cost and store metadata (cost inputs only)...")
    rider_cost_map = rider_costs.set_index("hour")["rider_cost_per_order"].to_dict()
    delivered_df["rider_cost_per_order"] = delivered_df["order_hour_ist"].astype(int).map(rider_cost_map)
    delivered_df["packaging_cost_per_order"] = float(cost_sheet["packaging_cost_per_order"])
    delivered_rider_cost_missing = int(delivered_df["rider_cost_per_order"].isna().sum())

    # Process refunds: extract base_order_id by stripping '-R' suffix
    refunds_df["base_order_id"] = refunds_df["order_id"].astype(str).str.replace(r"-R$", "", regex=True)
    refunds_df["had_R_suffix"] = refunds_df["order_id"].astype(str).str.endswith("-R")
    refunds_df["refund_created_at_ist"] = refunds_df["created_at_ist"]
    refunds_df["refund_created_at_ist_dt"] = refunds_df["created_at_ist_dt"]
    refunds_df["refund_city_raw"] = refunds_df["city_raw"]
    refunds_df["refund_city_std"] = refunds_df["city"]

    # Join parent delivered order attributes onto refund records
    parent_lookup = delivered_df[
        [
            "order_id",
            "created_at_ist",
            "created_at_ist_dt",
            "order_date_ist",
            "order_hour_ist",
            "is_night",
            "is_since_launch",
            "city",
            "store_id",
            "gmv",
            "night_enabled",
        ]
    ].rename(
        columns={
            "order_id": "parent_order_id",
            "created_at_ist": "parent_created_at_ist",
            "created_at_ist_dt": "parent_created_at_ist_dt",
            "order_date_ist": "parent_order_date_ist",
            "order_hour_ist": "parent_order_hour_ist",
            "is_night": "parent_is_night",
            "is_since_launch": "parent_is_since_launch",
            "city": "parent_city",
            "store_id": "parent_store_id",
            "gmv": "parent_gmv",
            "night_enabled": "parent_night_enabled",
        }
    )

    refunds_merged = refunds_df.merge(
        parent_lookup,
        left_on="base_order_id",
        right_on="parent_order_id",
        how="left",
    )
    refunds_merged["is_unmatched_refund"] = refunds_merged["parent_order_id"].isna()
    refunds_merged["refund_lag_hours"] = (
        (refunds_merged["refund_created_at_ist_dt"] - refunds_merged["parent_created_at_ist_dt"])
        .dt.total_seconds()
        .div(3600.0)
    )

    # IMPORTANT: Overwrite classification columns on cleaned_refunds with PARENT's attributes
    # so downstream analysis never accidentally classifies refunds using the lagged refund timestamp.
    refunds_merged["created_at_ist"] = refunds_merged["parent_created_at_ist"]
    refunds_merged["order_date_ist"] = refunds_merged["parent_order_date_ist"]
    refunds_merged["order_hour_ist"] = refunds_merged["parent_order_hour_ist"]
    refunds_merged["is_night"] = refunds_merged["parent_is_night"]
    refunds_merged["is_since_launch"] = refunds_merged["parent_is_since_launch"]
    refunds_merged["city"] = refunds_merged["parent_city"].where(
        ~refunds_merged["is_unmatched_refund"], refunds_merged["refund_city_std"]
    )
    refunds_merged["night_enabled"] = refunds_merged["parent_night_enabled"].where(
        ~refunds_merged["is_unmatched_refund"], refunds_merged["night_enabled"]
    )

    # Audit boundary crossings caused by the refund timestamp lag
    matched_refs = refunds_merged.loc[~refunds_merged["is_unmatched_refund"]]
    refund_ts_night_day_crossings = int(
        (matched_refs["refund_created_at_ist_dt"].dt.hour.isin(NIGHT_HOURS_IST) != matched_refs["parent_is_night"]).sum()
    )
    refund_ts_launch_crossings = int(
        ((matched_refs["refund_created_at_ist_dt"] >= LAUNCH_TS_IST) != matched_refs["parent_is_since_launch"]).sum()
    )
    refund_exceeds_parent_gmv = int(
        (matched_refs["gmv"].abs() > matched_refs["parent_gmv"] + 1e-6).sum()
    )

    unmatched_refunds_df = refunds_merged.loc[refunds_merged["is_unmatched_refund"]].copy().reset_index(drop=True)

    # ------------------------------------------------------------------
    # STEP 7: Build complete store-night calendar (night-enabled stores)
    # ------------------------------------------------------------------
    night_stores_df = stores.loc[stores["night_enabled"] == True, ["store_id", "city", "night_enabled"]].copy()
    final_order_date = pd.Timestamp(delivered_df["order_date_ist"].max())
    calendar_dates = pd.date_range(start=LAUNCH_TS_IST.normalize(), end=final_order_date, freq="D")

    # Cross-join all night-enabled stores with every calendar date since launch
    cal_grid = night_stores_df.assign(_key=1).merge(
        pd.DataFrame({"night_date_ist": calendar_dates.strftime("%Y-%m-%d"), "_key": 1}),
        on="_key",
        how="inner",
    ).drop(columns=["_key"])

    # Count delivered night orders per (store_id, order_date_ist) since launch
    delivered_night_since_launch = delivered_df.loc[
        (delivered_df["is_since_launch"] == True) & (delivered_df["is_night"] == True)
    ]
    night_counts = (
        delivered_night_since_launch
        .groupby(["store_id", "order_date_ist"])
        .size()
        .reset_index(name="night_order_count")
        .rename(columns={"order_date_ist": "night_date_ist"})
    )

    store_night_cal = cal_grid.merge(night_counts, on=["store_id", "night_date_ist"], how="left")
    store_night_cal["night_order_count"] = store_night_cal["night_order_count"].fillna(0).astype(int)
    store_night_cal["has_zero_orders"] = store_night_cal["night_order_count"] == 0
    store_night_cal["night_store_cost_inr"] = float(cost_sheet["night_store_cost_per_store_per_night_inr"])
    store_night_cal = store_night_cal.sort_values(["night_date_ist", "store_id"]).reset_index(drop=True)

    non_night_store_night_orders = int((delivered_night_since_launch["night_enabled"] == False).sum())

    # ------------------------------------------------------------------
    # STEP 8: Select clean column orders and save processed CSV outputs
    # ------------------------------------------------------------------
    print("[8/9] Saving processed outputs to data/processed/...")
    delivered_out_cols = [
        "order_id",
        "customer_id",
        "store_id",
        "rider_id",
        "city",
        "city_raw",
        "city_was_corrected",
        "night_enabled",
        "created_at_ist",
        "order_date_ist",
        "order_hour_ist",
        "is_night",
        "is_since_launch",
        "created_at_raw",
        "source_system",
        "source_tz_detected",
        "status",
        "gmv",
        "discount",
        "delivery_fee",
        "promo_code",
        "promised_minutes",
        "delivered_minutes",
        "rider_cost_per_order",
        "packaging_cost_per_order",
        "is_test",
    ]
    cancelled_out_cols = [
        "order_id",
        "customer_id",
        "store_id",
        "rider_id",
        "city",
        "city_raw",
        "city_was_corrected",
        "night_enabled",
        "created_at_ist",
        "order_date_ist",
        "order_hour_ist",
        "is_night",
        "is_since_launch",
        "created_at_raw",
        "source_system",
        "source_tz_detected",
        "status",
        "gmv",
        "discount",
        "delivery_fee",
        "promo_code",
        "promised_minutes",
        "delivered_minutes",
        "is_test",
    ]
    refund_out_cols = [
        "order_id",
        "base_order_id",
        "parent_order_id",
        "customer_id",
        "store_id",
        "rider_id",
        "city",
        "refund_city_raw",
        "night_enabled",
        "created_at_ist",
        "order_date_ist",
        "order_hour_ist",
        "is_night",
        "is_since_launch",
        "parent_created_at_ist",
        "refund_created_at_ist",
        "refund_lag_hours",
        "created_at_raw",
        "source_system",
        "source_tz_detected",
        "status",
        "gmv",
        "parent_gmv",
        "discount",
        "delivery_fee",
        "promo_code",
        "promised_minutes",
        "delivered_minutes",
        "is_unmatched_refund",
        "is_test",
    ]

    delivered_df[delivered_out_cols].to_csv(os.path.join(PROCESSED_DIR, "cleaned_delivered_orders.csv"), index=False)
    cancelled_df[cancelled_out_cols].to_csv(os.path.join(PROCESSED_DIR, "cleaned_cancelled_orders.csv"), index=False)
    refunds_merged[refund_out_cols].to_csv(os.path.join(PROCESSED_DIR, "cleaned_refunds.csv"), index=False)
    duplicate_review_df.drop(columns=["created_at_ist_dt"], errors="ignore").to_csv(
        os.path.join(PROCESSED_DIR, "duplicate_review.csv"), index=False
    )
    unmatched_refunds_df[refund_out_cols].to_csv(os.path.join(PROCESSED_DIR, "unmatched_refunds.csv"), index=False)
    store_night_cal.to_csv(os.path.join(PROCESSED_DIR, "store_night_calendar.csv"), index=False)

    # ------------------------------------------------------------------
    # STEP 9: Automated validation assertions & summary JSON
    # ------------------------------------------------------------------
    print("[9/9] Running automated validation assertions...")

    # Accounting identity check: raw rows == test + removed dups + review + delivered + cancelled + refunds + other
    reconciled_total = (
        test_stats["test_rows_excluded"]
        + dup_stats["total_duplicate_rows_removed"]
        + dup_stats["unresolved_conflict_rows_quarantined"]
        + len(delivered_df)
        + len(cancelled_df)
        + len(refunds_merged)
        + other_status_count
    )

    important_delivered_cols = [
        "order_id", "customer_id", "store_id", "rider_id", "city",
        "created_at_ist", "order_date_ist", "order_hour_ist", "is_night",
        "is_since_launch", "gmv", "discount", "delivery_fee",
        "promised_minutes", "delivered_minutes", "rider_cost_per_order",
        "night_enabled",
    ]
    delivered_nulls = {c: int(delivered_df[c].isna().sum()) for c in important_delivered_cols}

    expected_store_nights = int(len(night_stores_df) * len(calendar_dates))

    checks = {
        "row_count_reconciliation_exact": reconciled_total == raw_row_count,
        "zero_invalid_timestamps": ts_stats["invalid_timestamp_rows"] == 0,
        "zero_unknown_source_systems": ts_stats["unknown_source_system_rows"] == 0,
        "zero_legacy_pos_missing_Z": ts_stats["legacy_pos_rows_missing_Z_suffix"] == 0,
        "zero_app_with_Z": ts_stats["app_rows_unexpectedly_with_Z_suffix"] == 0,
        "zero_unresolved_city_rows": city_stats["unresolved_city_rows_total"] == 0,
        "zero_store_rider_city_mismatches": store_rider_city_mismatch == 0,
        "zero_store_customer_city_mismatches_nontest": store_cust_city_mismatch_nontest == 0,
        "test_flag_matches_C_TEST_QA_100pct": (test_flag_only == 0 and qa_cust_only == 0),
        "zero_test_rows_in_cleaned_delivered": int((delivered_df["is_test"] == True).sum()) == 0,
        "zero_duplicate_order_ids_in_cleaned_delivered": int(delivered_df["order_id"].duplicated().sum()) == 0,
        "zero_duplicate_order_ids_in_cleaned_cancelled": int(cancelled_df["order_id"].duplicated().sum()) == 0,
        "zero_duplicate_order_ids_in_cleaned_refunds": int(refunds_merged["order_id"].duplicated().sum()) == 0,
        "zero_unresolved_duplicate_conflicts": dup_stats["unresolved_conflict_rows_quarantined"] == 0,
        "zero_unexpected_statuses": other_status_count == 0,
        "zero_nulls_in_important_delivered_cols": all(v == 0 for v in delivered_nulls.values()),
        "zero_negative_gmv_in_cleaned_delivered": int((delivered_df["gmv"] < 0).sum()) == 0,
        "zero_discount_gt_gmv_in_cleaned_delivered": int((delivered_df["discount"] > delivered_df["gmv"]).sum()) == 0,
        "all_refunds_negative_gmv": int((refunds_merged["gmv"] >= 0).sum()) == 0,
        "all_refunds_had_R_suffix": bool(refunds_merged["had_R_suffix"].all()),
        "zero_unmatched_refunds": int(len(unmatched_refunds_df)) == 0,
        "zero_refunds_exceeding_parent_gmv": refund_exceeds_parent_gmv == 0,
        "all_rider_cost_joins_succeeded": delivered_rider_cost_missing == 0,
        "zero_non_night_store_night_orders": non_night_store_night_orders == 0,
        "store_night_calendar_complete": int(len(store_night_cal)) == expected_store_nights,
        "store_night_calendar_unique_keys": int(store_night_cal.duplicated(subset=["store_id", "night_date_ist"]).sum()) == 0,
    }

    # Verify raw ZIP archive was NOT modified
    zip_hash_after = sha256_file(RAW_ZIP_PATH)
    checks["raw_zip_sha256_unchanged"] = (zip_hash_before == zip_hash_after)

    for check_name, passed in checks.items():
        if not passed:
            raise AssertionError(f"VALIDATION FAILED: {check_name}")

    summary = {
        "pipeline_script": "notebooks/phase2_clean_data.py",
        "raw_archive": {
            "path": RAW_ZIP_PATH,
            "size_bytes": zip_size_before,
            "sha256_before": zip_hash_before,
            "sha256_after": zip_hash_after,
            "unchanged": zip_hash_before == zip_hash_after,
        },
        "row_accounting": {
            "raw_orders_rows": raw_row_count,
            "raw_exact_dups_incl_test": raw_exact_dups_incl_test,
            "raw_order_id_dups_incl_test": raw_oid_dups_incl_test,
            "test_rows_excluded": test_stats["test_rows_excluded"],
            "production_rows_before_dedup": test_stats["production_rows_remaining_before_dedup"],
            "duplicate_rows_removed_non_test": dup_stats["total_duplicate_rows_removed"],
            "exact_duplicate_rows_removed_non_test": dup_stats["exact_duplicate_rows_removed"],
            "near_duplicate_rows_removed_non_test": dup_stats["near_duplicate_rows_removed"],
            "unresolved_conflict_rows_quarantined": dup_stats["unresolved_conflict_rows_quarantined"],
            "cleaned_delivered_orders": int(len(delivered_df)),
            "cleaned_cancelled_orders": int(len(cancelled_df)),
            "cleaned_refunds": int(len(refunds_merged)),
            "unexpected_status_rows": other_status_count,
            "reconciled_total_check": reconciled_total,
        },
        "timestamps_and_timezones": ts_stats,
        "cities_and_stores": {
            **city_stats,
            "store_rider_city_mismatches": store_rider_city_mismatch,
            "store_customer_city_mismatches_non_test": store_cust_city_mismatch_nontest,
        },
        "test_orders": test_stats,
        "duplicates_non_test": dup_stats,
        "refund_validation": {
            "cleaned_refund_rows": int(len(refunds_merged)),
            "unmatched_refund_rows": int(len(unmatched_refunds_df)),
            "refund_lag_hours_min": float(matched_refs["refund_lag_hours"].min()),
            "refund_lag_hours_median": float(matched_refs["refund_lag_hours"].median()),
            "refund_lag_hours_max": float(matched_refs["refund_lag_hours"].max()),
            "refund_ts_crossing_night_day_boundary": refund_ts_night_day_crossings,
            "refund_ts_crossing_launch_boundary": refund_ts_launch_crossings,
            "refunds_exceeding_parent_gmv": refund_exceeds_parent_gmv,
        },
        "cost_preparation": {
            "delivered_rider_cost_missing_rows": delivered_rider_cost_missing,
            "packaging_cost_per_order_inr": float(cost_sheet["packaging_cost_per_order"]),
            "night_store_cost_per_store_per_night_inr": float(cost_sheet["night_store_cost_per_store_per_night_inr"]),
            "night_enabled_stores": int(len(night_stores_df)),
            "launch_date_ist": LAUNCH_TS_IST.strftime("%Y-%m-%d"),
            "final_delivered_order_date_ist": final_order_date.strftime("%Y-%m-%d"),
            "nights_since_launch": int(len(calendar_dates)),
            "expected_store_nights": expected_store_nights,
            "store_night_calendar_rows": int(len(store_night_cal)),
            "store_nights_with_zero_orders": int(store_night_cal["has_zero_orders"].sum()),
            "non_night_store_night_orders_since_launch": non_night_store_night_orders,
        },
        "date_ranges_ist": {
            "delivered_min": str(delivered_df["created_at_ist"].min()),
            "delivered_max": str(delivered_df["created_at_ist"].max()),
            "cancelled_min": str(cancelled_df["created_at_ist"].min()),
            "cancelled_max": str(cancelled_df["created_at_ist"].max()),
            "refund_own_ts_min": str(refunds_merged["refund_created_at_ist"].min()),
            "refund_own_ts_max": str(refunds_merged["refund_created_at_ist"].max()),
        },
        "important_delivered_col_nulls": delivered_nulls,
        "validation_checks": checks,
        "all_checks_passed": all(checks.values()),
    }

    summary_path = os.path.join(PROCESSED_DIR, "cleaning_summary.json")
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print("\nALL VALIDATION CHECKS PASSED!")
    print(f"  Raw orders rows                  : {raw_row_count:,}")
    print(f"  Raw UTC rows (legacy_pos)        : {ts_stats['raw_utc_rows_legacy_pos']:,}")
    print(f"  Test rows excluded               : {test_stats['test_rows_excluded']:,} (incl. {test_dup_oids} dup IDs)")
    print(f"  Duplicate rows removed (non-test): {dup_stats['total_duplicate_rows_removed']:,} "
          f"(exact={dup_stats['exact_duplicate_rows_removed']:,}, near-equiv={dup_stats['near_duplicate_rows_removed']:,})")
    print(f"  Unresolved duplicate conflicts   : {dup_stats['unresolved_conflict_rows_quarantined']:,}")
    print(f"  Cleaned DELIVERED orders         : {len(delivered_df):,}")
    print(f"  Cleaned CANCELLED orders         : {len(cancelled_df):,}")
    print(f"  Cleaned REFUNDS                  : {len(refunds_merged):,} (unmatched={len(unmatched_refunds_df):,})")
    print(f"  Store-night calendar rows        : {len(store_night_cal):,} "
          f"(zero-order store-nights={int(store_night_cal['has_zero_orders'].sum()):,})")
    print(f"  Raw ZIP SHA-256 unchanged?       : {zip_hash_before == zip_hash_after}")
    print(f"  Summary written to               : {summary_path}")


if __name__ == "__main__":
    main()
