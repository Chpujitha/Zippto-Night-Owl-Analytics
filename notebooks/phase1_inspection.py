"""
Phase 1: Dataset Inspection Script (Read-Only)
Project: Zippto - Night Owl Analytics

Purpose:
    Inspect all files inside data/raw/Zippto-Dataset.zip without modifying
    original files, cleaning records, or calculating final business metrics.

Usage:
    python notebooks/phase1_inspection.py
"""

import json
import os
import re
import zipfile
import pandas as pd

pd.set_option("display.max_columns", 50)
pd.set_option("display.width", 180)
pd.set_option("display.max_colwidth", 60)

RAW_ZIP_PATH = os.path.join("data", "raw", "Zippto-Dataset.zip")


def classify_timestamp_format(val: str) -> str:
    """Return a simplified structural pattern for a timestamp string."""
    if pd.isna(val):
        return "<MISSING>"
    s = str(val).strip()
    if s == "":
        return "<EMPTY>"
    # Replace digits with D to group identical formats
    pattern = re.sub(r"\d", "D", s)
    return pattern


def inspect_dataframe(name: str, df: pd.DataFrame) -> None:
    print("\n" + "=" * 90)
    print(f"DATASET: {name}")
    print("=" * 90)
    print(f"Shape: {df.shape[0]:,} rows x {df.shape[1]} columns")
    print("\nColumns & Pandas dtypes:")
    for col in df.columns:
        null_cnt = int(df[col].isna().sum())
        empty_cnt = 0
        if df[col].dtype == object:
            empty_cnt = int((df[col].dropna().astype(str).str.strip() == "").sum())
        nunique = int(df[col].nunique(dropna=True))
        print(
            f"  - {col:28s} | dtype={str(df[col].dtype):10s} | "
            f"null={null_cnt:,} | empty_str={empty_cnt:,} | unique={nunique:,}"
        )

    exact_dups = int(df.duplicated().sum())
    print(f"\nExact duplicate rows (all columns identical): {exact_dups:,}")

    print("\nFirst 5 rows:")
    print(df.head(5).to_string(index=False))


def main() -> None:
    print("=" * 90)
    print("ZIPPTO - NIGHT OWL ANALYTICS | PHASE 1 READ-ONLY INSPECTION")
    print("=" * 90)
    print(f"Reading directly from archive: {RAW_ZIP_PATH}")
    print("Archive files:")

    with zipfile.ZipFile(RAW_ZIP_PATH, "r") as zf:
        for info in zf.infolist():
            print(
                f"  - {info.filename:28s} | uncompressed={info.file_size:>10,} bytes "
                f"| compressed={info.compress_size:>10,} bytes"
            )

        # Load structured datasets directly from zip (read-only)
        with zf.open("orders.csv") as f:
            orders = pd.read_csv(f, dtype=str, keep_default_na=True)
        with zf.open("customers.csv") as f:
            customers = pd.read_csv(f, dtype=str, keep_default_na=True)
        with zf.open("stores.csv") as f:
            stores = pd.read_csv(f, dtype=str, keep_default_na=True)
        with zf.open("riders.csv") as f:
            riders = pd.read_csv(f, dtype=str, keep_default_na=True)
        with zf.open("experiment_assignment.csv") as f:
            exp = pd.read_csv(f, dtype=str, keep_default_na=True)
        with zf.open("cost_rider_by_hour.csv") as f:
            rider_cost = pd.read_csv(f, dtype=str, keep_default_na=True)
        with zf.open("cost_sheet.json") as f:
            cost_sheet = json.load(f)

        # Also load with inferred types just to inspect pandas default dtypes
        with zf.open("orders.csv") as f:
            orders_typed = pd.read_csv(f)
        with zf.open("customers.csv") as f:
            customers_typed = pd.read_csv(f)
        with zf.open("stores.csv") as f:
            stores_typed = pd.read_csv(f)
        with zf.open("riders.csv") as f:
            riders_typed = pd.read_csv(f)
        with zf.open("experiment_assignment.csv") as f:
            exp_typed = pd.read_csv(f)
        with zf.open("cost_rider_by_hour.csv") as f:
            rider_cost_typed = pd.read_csv(f)

    # ------------------------------------------------------------------
    # TASK 2: DATASET OVERVIEW (inferred dtypes + nulls + duplicates)
    # ------------------------------------------------------------------
    datasets = [
        ("orders.csv", orders_typed),
        ("customers.csv", customers_typed),
        ("stores.csv", stores_typed),
        ("riders.csv", riders_typed),
        ("experiment_assignment.csv", exp_typed),
        ("cost_rider_by_hour.csv", rider_cost_typed),
    ]
    for name, df in datasets:
        inspect_dataframe(name, df)

    print("\n" + "=" * 90)
    print("DATASET: cost_sheet.json")
    print("=" * 90)
    print(json.dumps(cost_sheet, indent=2))

    # ------------------------------------------------------------------
    # TASK 3: RELATIONSHIPS & KEY INTEGRITY
    # ------------------------------------------------------------------
    print("\n" + "=" * 90)
    print("TASK 3: RELATIONSHIPS, PRIMARY KEYS & FOREIGN KEY INTEGRITY")
    print("=" * 90)

    def pk_check(df_name: str, df: pd.DataFrame, col: str) -> None:
        if col not in df.columns:
            print(f"  {df_name}.{col}: COLUMN NOT FOUND")
            return
        total = len(df)
        nulls = int(df[col].isna().sum())
        uniq = int(df[col].nunique(dropna=True))
        dups = total - nulls - uniq
        print(f"  PK check {df_name}.{col}: total={total:,}, unique={uniq:,}, nulls={nulls:,}, extra_dups={dups:,}")

    pk_check("orders.csv", orders_typed, "order_id")
    for col in ["customer_id", "user_id"]:
        if col in customers_typed.columns:
            pk_check("customers.csv", customers_typed, col)
        if col in exp_typed.columns:
            pk_check("experiment_assignment.csv", exp_typed, col)
    for col in ["store_id"]:
        if col in stores_typed.columns:
            pk_check("stores.csv", stores_typed, col)
    for col in ["rider_id"]:
        if col in riders_typed.columns:
            pk_check("riders.csv", riders_typed, col)
    if "hour" in rider_cost_typed.columns:
        pk_check("cost_rider_by_hour.csv", rider_cost_typed, "hour")

    # Foreign key overlaps
    def fk_check(child_name: str, child_df: pd.DataFrame, child_col: str,
                 parent_name: str, parent_df: pd.DataFrame, parent_col: str) -> None:
        if child_col not in child_df.columns or parent_col not in parent_df.columns:
            return
        c_vals = set(child_df[child_col].dropna().astype(str).str.strip())
        p_vals = set(parent_df[parent_col].dropna().astype(str).str.strip())
        missing_in_parent = c_vals - p_vals
        only_in_parent = p_vals - c_vals
        rows_unmatched = int(
            child_df[child_col].dropna().astype(str).str.strip().isin(missing_in_parent).sum()
        )
        null_rows = int(child_df[child_col].isna().sum())
        print(
            f"  FK {child_name}.{child_col} -> {parent_name}.{parent_col}: "
            f"child_distinct={len(c_vals):,}, parent_distinct={len(p_vals):,}, "
            f"unmatched_in_parent={len(missing_in_parent):,} ({rows_unmatched:,} rows), "
            f"child_null_rows={null_rows:,}, unused_parent_keys={len(only_in_parent):,}"
        )
        if missing_in_parent:
            sample = sorted(list(missing_in_parent))[:10]
            print(f"     sample unmatched keys: {sample}")

    fk_check("orders", orders, "customer_id", "customers", customers, "customer_id")
    fk_check("orders", orders, "user_id", "customers", customers, "user_id")
    fk_check("orders", orders, "store_id", "stores", stores, "store_id")
    fk_check("orders", orders, "rider_id", "riders", riders, "rider_id")
    fk_check("orders", orders, "customer_id", "experiment_assignment", exp, "customer_id")
    fk_check("orders", orders, "user_id", "experiment_assignment", exp, "user_id")
    fk_check("experiment_assignment", exp, "customer_id", "customers", customers, "customer_id")
    fk_check("experiment_assignment", exp, "user_id", "customers", customers, "user_id")

    # ------------------------------------------------------------------
    # TASK 4: DATA QUALITY INSPECTION (NO CLEANING!)
    # ------------------------------------------------------------------
    print("\n" + "=" * 90)
    print("TASK 4: DATA QUALITY INSPECTION")
    print("=" * 90)

    # Categorical columns value counts across all tables
    for tname, df in [
        ("orders.csv", orders_typed),
        ("customers.csv", customers_typed),
        ("stores.csv", stores_typed),
        ("riders.csv", riders_typed),
        ("experiment_assignment.csv", exp_typed),
    ]:
        print(f"\n--- Categorical distributions: {tname} ---")
        for col in df.columns:
            nunique = df[col].nunique(dropna=False)
            if nunique <= 40:
                print(f"  [{col}] (unique incl NaN = {nunique}):")
                vc = df[col].value_counts(dropna=False)
                for k, v in vc.items():
                    print(f"     {repr(k)}: {v:,}")

    # Numeric columns summary in orders.csv
    print("\n--- Numeric column diagnostics: orders.csv ---")
    for col in orders_typed.select_dtypes(include=["number"]).columns:
        s = orders_typed[col]
        neg = int((s < 0).sum())
        zero = int((s == 0).sum())
        pos = int((s > 0).sum())
        print(
            f"  [{col}] count={s.notna().sum():,}, null={s.isna().sum():,}, "
            f"min={s.min()}, p01={s.quantile(0.01):.2f}, median={s.median():.2f}, "
            f"p99={s.quantile(0.99):.2f}, max={s.max()} | neg={neg:,}, zero={zero:,}, pos={pos:,}"
        )

    # Check if any string columns contain leading/trailing whitespace
    print("\n--- Whitespace check (leading/trailing spaces) ---")
    for tname, df in [
        ("orders.csv", orders),
        ("customers.csv", customers),
        ("stores.csv", stores),
        ("riders.csv", riders),
        ("experiment_assignment.csv", exp),
    ]:
        for col in df.columns:
            non_null = df[col].dropna()
            ws_cnt = int((non_null != non_null.str.strip()).sum())
            if ws_cnt > 0:
                print(f"  {tname}.{col}: {ws_cnt:,} values with leading/trailing whitespace")

    # Duplicate order_id deep dive
    print("\n--- Duplicate order_id breakdown in orders.csv ---")
    oid_vc = orders_typed["order_id"].value_counts(dropna=False)
    print("  Distribution of rows per order_id:")
    print(oid_vc.value_counts().sort_index().to_string())

    dup_oids = oid_vc[oid_vc > 1].index
    dup_df = orders_typed[orders_typed["order_id"].isin(dup_oids)].copy()
    print(f"\n  Total order_ids appearing >1 time: {len(dup_oids):,}")
    print(f"  Total rows belonging to those order_ids: {len(dup_df):,}")

    # Check exact duplicate rows vs status combinations for shared order_ids
    exact_dup_mask = orders_typed.duplicated(keep="first")
    print(f"  Exact duplicate rows (keep='first', would drop): {int(exact_dup_mask.sum()):,}")
    if "status" in orders_typed.columns:
        print("  Exact duplicate rows by status:")
        print(orders_typed.loc[exact_dup_mask, "status"].value_counts(dropna=False).to_string())
        print("\n  Status combinations for order_ids appearing >1 time:")
        combos = dup_df.groupby("order_id")["status"].apply(lambda x: tuple(sorted(x.astype(str)))).value_counts()
        print(combos.to_string())

        # Check near-duplicates within same status (e.g. same order_id & same status)
        same_oid_status_dups = int(orders_typed.duplicated(subset=["order_id", "status"], keep="first").sum())
        print(f"\n  Duplicate (order_id, status) pairs (keep='first'): {same_oid_status_dups:,}")
        diff_within_same_oid_status = same_oid_status_dups - int(exact_dup_mask.sum())
        print(f"  Difference vs exact full-row duplicates: {diff_within_same_oid_status:,}")
        if diff_within_same_oid_status > 0:
            non_exact = orders_typed[
                orders_typed.duplicated(subset=["order_id", "status"], keep=False)
                & ~orders_typed.duplicated(keep=False)
            ]
            print(f"  Sample (order_id, status) duplicates that differ in another column (count={len(non_exact):,}):")
            print(non_exact.sort_values("order_id").head(10).to_string(index=False))

    # Check refund rows specifically
    if "status" in orders_typed.columns:
        print("\n--- Status-wise numeric profiles in orders.csv ---")
        num_cols = list(orders_typed.select_dtypes(include=["number"]).columns)
        for st, grp in orders_typed.groupby("status", dropna=False):
            print(f"\n  Status = {repr(st)} (rows = {len(grp):,}):")
            for c in num_cols:
                s = grp[c]
                print(
                    f"    {c:22s}: null={s.isna().sum():>7,} | min={s.min()} | max={s.max()} | "
                    f"neg={(s<0).sum():>6,} | zero={(s==0).sum():>7,}"
                )

    # Check test orders indicators (customer_id, order_id, status, promo_code, etc.)
    print("\n--- Potential test order indicators ---")
    for col in orders.columns:
        s = orders[col].dropna().astype(str)
        mask = s.str.contains(r"test|dummy|demo|qa|debug|internal|sandbox", case=False, regex=True)
        cnt = int(mask.sum())
        if cnt > 0:
            print(f"  orders.{col}: {cnt:,} matches. Sample values: {s[mask].value_counts().head(10).to_dict()}")
    for col in customers.columns:
        s = customers[col].dropna().astype(str)
        mask = s.str.contains(r"test|dummy|demo|qa|debug|internal|sandbox", case=False, regex=True)
        cnt = int(mask.sum())
        if cnt > 0:
            print(f"  customers.{col}: {cnt:,} matches. Sample values: {s[mask].value_counts().head(10).to_dict()}")
    for col in orders.columns:
        if "test" in col.lower() or "flag" in col.lower() or "is_" in col.lower():
            print(f"  Column named '{col}' value counts:")
            print(orders[col].value_counts(dropna=False).to_string())

    # Check delivery time anomalies
    print("\n--- Delivery time checks (promised vs delivered minutes, if present) ---")
    for c in orders_typed.columns:
        if "min" in c.lower() or "time" in c.lower() or "eta" in c.lower() or "sla" in c.lower():
            if pd.api.types.is_numeric_dtype(orders_typed[c]):
                s = orders_typed[c]
                print(
                    f"  {c}: null={s.isna().sum():,}, min={s.min()}, max={s.max()}, "
                    f"<=0: {(s<=0).sum():,}, >120: {(s>120).sum():,}"
                )

    # Check negative/invalid values in non-refund rows
    if "status" in orders_typed.columns:
        non_ref = orders_typed[orders_typed["status"] != "REFUNDED"]
        print("\n--- Non-REFUNDED rows with negative numeric values ---")
        for c in orders_typed.select_dtypes(include=["number"]).columns:
            cnt = int((non_ref[c] < 0).sum())
            if cnt > 0:
                print(f"  {c}: {cnt:,} negative rows (statuses: {non_ref.loc[non_ref[c]<0, 'status'].value_counts().to_dict()})")

    # Check store-city mismatches vs stores.csv
    if "store_id" in orders.columns and "city" in orders.columns and "store_id" in stores.columns and "city" in stores.columns:
        print("\n--- Store vs City consistency (orders.city vs stores.city) ---")
        merged_sc = orders[["order_id", "store_id", "city"]].merge(
            stores[["store_id", "city"]], on="store_id", how="left", suffixes=("_order", "_store")
        )
        mism = merged_sc[merged_sc["city_order"] != merged_sc["city_store"]]
        print(f"  Rows where orders.city != stores.city (exact string match): {len(mism):,}")
        print("  Distinct (city_store, city_order) mismatch pairs (top 30):")
        pairs = mism.groupby(["city_store", "city_order"], dropna=False).size().sort_values(ascending=False)
        print(pairs.head(30).to_string())

    # Check customer_id -> city consistency if customers has city
    if "city" in customers.columns and "customer_id" in customers.columns:
        print("\n--- Customer city values ---")
        print(customers["city"].value_counts(dropna=False).to_string())

    # ------------------------------------------------------------------
    # TASK 5: TIMESTAMP & TIMEZONE INSPECTION
    # ------------------------------------------------------------------
    print("\n" + "=" * 90)
    print("TASK 5: TIMESTAMP AND TIMEZONE INSPECTION")
    print("=" * 90)
    ts_cols = []
    for tname, df in [
        ("orders.csv", orders),
        ("customers.csv", customers),
        ("stores.csv", stores),
        ("riders.csv", riders),
        ("experiment_assignment.csv", exp),
    ]:
        for col in df.columns:
            if any(k in col.lower() for k in ["date", "time", "_at", "ts", "stamp", "created", "placed", "signup", "assigned"]):
                ts_cols.append((tname, df, col))
                print(f"\n--- {tname}.{col} ---")
                patterns = df[col].apply(classify_timestamp_format).value_counts()
                print("  Structural format patterns:")
                for pat, cnt in patterns.items():
                    ex = df.loc[df[col].apply(classify_timestamp_format) == pat, col].head(3).tolist()
                    print(f"    {pat!r:35s}: {cnt:>9,} | examples={ex}")

                parsed = pd.to_datetime(df[col], errors="coerce", utc=True)
                unparseable = int(df[col].notna().sum() - parsed.notna().sum())
                print(f"  Parsed as UTC: valid={parsed.notna().sum():,}, unparseable={unparseable:,}")
                print(f"  Raw min string: {df[col].dropna().min()} | Raw max string: {df[col].dropna().max()}")

                if tname == "orders.csv" and "source_system" in df.columns:
                    print("  Breakdown by source_system:")
                    for sys_val, grp in df.groupby("source_system", dropna=False):
                        g_pat = grp[col].apply(classify_timestamp_format).value_counts().to_dict()
                        g_ex = grp[col].dropna().head(3).tolist()
                        # Parse naive (without timezone shift) to inspect raw hour values
                        g_naive = pd.to_datetime(grp[col].astype(str).str.replace(r"(Z|[+-]\d\d:?\d\d)$", "", regex=True), errors="coerce")
                        print(f"    source_system={repr(sys_val)} | rows={len(grp):,} | formats={g_pat}")
                        print(f"      examples={g_ex}")
                        print(f"      naive min={g_naive.min()} | naive max={g_naive.max()}")
                        # Check raw hour distribution for non-null rows
                        if g_naive.notna().any():
                            hc = g_naive.dt.hour.value_counts().sort_index().to_dict()
                            print(f"      naive hour counts (0..23): {hc}")

    # ------------------------------------------------------------------
    # TASK 6: EXPERIMENT ASSIGNMENT INSPECTION
    # ------------------------------------------------------------------
    print("\n" + "=" * 90)
    print("TASK 6: EXPERIMENT ASSIGNMENT INSPECTION")
    print("=" * 90)
    print(f"Columns: {list(exp.columns)}")
    print(f"Rows: {len(exp):,}")
    for col in exp.columns:
        if exp[col].nunique(dropna=False) <= 20:
            print(f"  Value counts [{col}]:")
            print(exp[col].value_counts(dropna=False).to_string())
    # Check one row per customer
    id_col = "customer_id" if "customer_id" in exp.columns else ("user_id" if "user_id" in exp.columns else exp.columns[0])
    print(f"  Distinct {id_col}: {exp[id_col].nunique(dropna=True):,}")
    print(f"  Duplicate {id_col} rows: {len(exp) - exp[id_col].nunique(dropna=True):,}")
    if "assigned_at" in exp.columns:
        print(f"  assigned_at min={exp['assigned_at'].min()}, max={exp['assigned_at'].max()}")

    # Check if experiment users appear in orders (existence only, no lift/KPI!)
    if id_col in orders.columns:
        exp_users = set(exp[id_col].dropna().astype(str))
        ord_users = set(orders[id_col].dropna().astype(str))
        print(f"  Assigned users who appear in raw orders (any status/date): {len(exp_users & ord_users):,} / {len(exp_users):,}")
        print(f"  Raw order users NOT in experiment_assignment: {len(ord_users - exp_users):,}")

    # ------------------------------------------------------------------
    # CHECK REFUND LINKAGE
    # ------------------------------------------------------------------
    if "status" in orders.columns and "order_id" in orders.columns:
        print("\n" + "=" * 90)
        print("REFUND LINKAGE CHECK (NO FINAL RATES)")
        print("=" * 90)
        ref_rows = orders[orders["status"] == "REFUNDED"]
        non_ref_rows = orders[orders["status"] != "REFUNDED"]
        ref_oids = set(ref_rows["order_id"].dropna())
        non_ref_oids = set(non_ref_rows["order_id"].dropna())
        print(f"  Total REFUNDED rows: {len(ref_rows):,} (distinct order_ids: {len(ref_oids):,})")
        print(f"  REFUNDED order_ids ALSO having a non-REFUNDED row: {len(ref_oids & non_ref_oids):,}")
        print(f"  REFUNDED order_ids WITHOUT any non-REFUNDED row: {len(ref_oids - non_ref_oids):,}")
        if ref_rows["order_id"].notna().any():
            ref_with_parent = non_ref_rows[non_ref_rows["order_id"].isin(ref_oids)]
            print(f"  Statuses of matching parent rows: {ref_with_parent['status'].value_counts(dropna=False).to_dict()}")


if __name__ == "__main__":
    main()
