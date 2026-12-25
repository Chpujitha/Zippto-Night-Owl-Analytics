# Initial Data Quality Audit — Zippto Night Owl Analytics (Phase 1)

This document lists **only evidence-backed** data-quality issues found during the read-only inspection of [`data/raw/Zippto-Dataset.zip`](../data/raw/Zippto-Dataset.zip). **No data cleaning has been performed yet.**

---

## Summary Table of Confirmed Issues

| # | Issue | Dataset / Column(s) | Measured Scope (Raw Rows) | Severity | Recommended Fix (for Phase 2) |
|---|---|---|---|---|---|
| 1 | Duplicate `order_id` rows (exact + near-duplicates) | `orders.csv` (`order_id`, `city`, `created_at`, `source_system`) | **3,702** duplicate `order_id` pairs (7,404 rows involved; **3,702 extra rows**). Of these, **1,133** are exact identical copies and **2,569** differ in `city`, `created_at`/`source_system`, or both. | High | Standardize timestamps to IST and city names first, then deduplicate on `order_id` (and verify whether test-order duplicates are removed before or during dedup — see note below). |
| 2 | Mixed timestamp formats and timezones (UTC vs IST) | `orders.csv` (`created_at`, `source_system`) | **102,224** rows from `legacy_pos` (`YYYY-MM-DDTHH:MM:SSZ`, UTC) vs **238,025** rows from `app` (`YYYY-MM-DD HH:MM:SS`, IST). | High | Parse `legacy_pos` rows as UTC and convert to IST (+05:30). Keep `app` rows in IST. Never blindly shift all rows by +05:30. |
| 3 | Inconsistent city names, casing, and trailing spaces | `orders.csv` (`city`) | **13** distinct values instead of 4. **20,665** rows have trailing whitespace (`'bengaluru '`, `'hyderabad '`). **102,359** rows do not match `stores.city` verbatim. | High | Map all variants to canonical 4 names (`Bengaluru`, `Mumbai`, `Gurugram`, `Hyderabad`) — or join to `stores.city` (confirmed 100% consistent with `riders.city` and non-test `customers.city`). |
| 4 | QA test orders mixed into production data | `orders.csv` (`is_test`, `customer_id`, `order_id`, `gmv`, `discount`) | **917** rows (`is_test == True`, `customer_id == 'C_TEST_QA'`, `order_id` prefix `'T'`). Statuses: 886 `DELIVERED`, 31 `CANCELLED`. Includes **17** duplicate `order_id`s and **171** rows where `discount > gmv` (`gmv == 1.0`). | High | Filter out `is_test == True` (and verify impact on Q10 duplicate count). Do not include `C_TEST_QA` in customer or experiment metrics. |
| 5 | Refund rows use `-R` suffix on `order_id` | `orders.csv` (`order_id`, `status`) | **10,128** `REFUNDED` rows (**10,005** distinct IDs). All 10,005 end in `-R` (length 10 vs 8 for orders). Direct string join on `order_id` yields **0 matches**. | High | Create a derived `base_order_id` by stripping `-R` from `order_id` to link refunds to parent `DELIVERED` orders. |
| 6 | Refund timestamps lag parent order by exactly 6 hours | `orders.csv` (`created_at`, `status`) | All **10,128** `REFUNDED` rows are stamped **+6.0 hours** after their parent order. **4,357** cross the night/day boundary, **34** cross the launch boundary (`2026-09-28`), and **36** spill into `2026-11-23`. | High | Join each refund row to its parent `DELIVERED` order (via `base_order_id`) and inherit the parent order's IST timestamp / day-night flag / launch status when computing Q2 and Q9. Confirm assumption in Phase 2. |
| 7 | `CANCELLED` orders mixed in `orders.csv` | `orders.csv` (`status`, `delivered_minutes`) | **8,793** rows (`8,762` non-test, `31` test). All have `delivered_minutes = NULL`. | Medium | Exclude `CANCELLED` rows from delivered-order KPIs per `questions.md`, after deduplication. |
| 8 | Expected missing values (`promo_code`, `delivered_minutes`) | `orders.csv` (`promo_code`, `delivered_minutes`) | `promo_code`: **280,899** nulls (= rows with `discount == 0`). `delivered_minutes`: **18,921** nulls (= 8,793 `CANCELLED` + 10,128 `REFUNDED`). | Low (expected) | Leave `promo_code` as null or fill `'NONE'` for readability only; leave `delivered_minutes` null for non-delivered rows. |
| 9 | Unmatched foreign key (`C_TEST_QA`) | `orders.csv` (`customer_id`) → `customers.csv` / `experiment_assignment.csv` | **1** key (`C_TEST_QA`), **917** rows. | Medium | Automatically resolved once `is_test == True` rows are removed. |
| 10 | Negative `gmv` values (valid refund entries) | `orders.csv` (`gmv`, `status`) | **10,128** rows have negative `gmv` (`-3166.67` to `-24.55`). **100%** of them are `status == 'REFUNDED'`. Zero non-refund rows have negative `gmv`, `discount`, `delivery_fee`, `promised_minutes`, or `delivered_minutes`. | Low (by design) | Keep as separate refund table/rows (do not drop or flip signs blindly). Use `ABS(gmv)` carefully when reporting refund rate %. |

---

## Detailed Evidence Notes

### Issue 1: Duplicate `order_id` Breakdown
Every duplicated `order_id` appears **exactly twice** (`332,845` IDs appear once; `3,702` IDs appear twice).
- **By row differences:**
  - Exact full-row duplicates (all 15 columns identical): **1,133 pairs** (`DELIVERED`: 1,053; `REFUNDED`: 42; `CANCELLED`: 38).
  - Differ in `city` spelling only: **1,022 pairs**.
  - Differ in `created_at` & `source_system` only: **775 pairs**.
  - Differ in both `city` and `created_at`/`source_system`: **772 pairs**.
- **By status & test flag (distinct `order_id`s):**
  - Non-test `DELIVERED`: **3,461**
  - Non-test `REFUNDED`: **123**
  - Non-test `CANCELLED`: **101**
  - Test `DELIVERED`: **16**
  - Test `CANCELLED`: **1**
- **Impact on Q10 ("How many duplicate order rows did you remove?"):** Notice the exact phrasing matters. Depending on whether test rows are removed *before* deduplication (`3,685` non-test dup pairs, or `3,461` if delivered-only) or *after* deduplication (`3,702` total dup pairs), the number differs slightly. We should document the exact order of operations clearly in Phase 2.

### Issue 2: Mixed Timezones (`source_system` Evidence)
We do **not** have to guess which system uses UTC vs IST. Three independent pieces of evidence prove it:
1. **Explicit `Z` suffix:** All **102,224** `legacy_pos` rows end with `Z` (ISO-8601 UTC format, e.g., `2026-08-24T13:17:47Z`). All **238,025** `app` rows have no timezone indicator (e.g., `2026-11-10 18:02:19`).
2. **Duplicate pair proof:** Among the **1,547** duplicated `order_id` pairs where one row is from `app` and the other is from `legacy_pos`, **1,547 out of 1,547 (100%)** have `app_timestamp - legacy_pos_timestamp = +05:30:00` exactly.
3. **Hourly traffic alignment:** `app` raw hours dip sharply at hours `04` (396 rows) and `05` (239 rows), right after the 00:00–04:00 IST night window ends. `legacy_pos` raw hours dip sharply at hours `22` (650 rows) and `23` (136 rows) — which correspond to `03:30–05:30 IST`.

*(Note: `README.md` also mentions UTC/IST mixing by `source_system`.)*

### Issue 3: Inconsistent City Spellings (`orders.csv.city`)
Exact mapping observed when compared against `stores.city`:

| Standard City (`stores.city`) | Raw Variants in `orders.csv` | Raw Row Count | Notes |
|---|---|---|---|
| `Bengaluru` | `'Bengaluru'` | 80,300 | Clean |
| `Bengaluru` | `'bengaluru '` | 11,624 | Lowercase + trailing space |
| `Bengaluru` | `'Bangalore'` | 11,578 | Old city name |
| `Bengaluru` | `'BLR'` | 11,501 | Abbreviation |
| `Mumbai` | `'Mumbai'` | 72,839 | Clean |
| `Mumbai` | `'Bombay'` | 15,687 | Old city name |
| `Mumbai` | `'mumbai'` | 15,577 | Lowercase |
| `Gurugram` | `'Gurugram'` | 42,640 | Clean |
| `Gurugram` | `'Gurgaon'` | 9,228 | Old city name |
| `Gurugram` | `'gurugram'` | 9,088 | Lowercase |
| `Hyderabad` | `'Hyderabad'` | 42,111 | Clean |
| `Hyderabad` | `'hyderabad '` | 9,041 | Lowercase + trailing space |
| `Hyderabad` | `'Hyd'` | 9,035 | Abbreviation |

Total mismatching rows vs `stores.city`: **102,359** (all 102,359 are spelling/casing/whitespace variants; **0** true cross-city mismatches).

### Issue 4: Test Orders (`is_test == True`)
- `is_test == True` (917 rows) and `customer_id == 'C_TEST_QA'` (917 rows) overlap **100%** (0 mismatches).
- All 917 `order_id`s begin with `'T'` (e.g., `T0255645`).
- `gmv` is identically `1.0` on all 917 test rows (while `discount` can be up to `75.0`, causing 171 rows with `discount > gmv`). On **non-test, non-refund** rows, `discount > gmv` occurs **0 times**.
- Status breakdown: `DELIVERED` = 886, `CANCELLED` = 31, `REFUNDED` = 0.
- Source system breakdown: `app` = 663, `legacy_pos` = 254.

### Issues 5 & 6: Refund Row Structure and 6-Hour Timestamp Lag
- All **10,128** `REFUNDED` rows have `order_id` formatted as `<parent_order_id>-R` (10 characters).
- Stripping `-R` matches **10,005 / 10,005** distinct refunded orders to a `DELIVERED`, non-test parent order (`0` linked to `CANCELLED` or `is_test == True`).
- Refund amounts are partial or full: `abs(refund_gmv) / parent_gmv` ranges from **0.20** to **1.00** (median **0.60**). **66** are full refunds (`ratio == 1.0`), **10,062** are partial refunds (`ratio < 1.0`), and **0** exceed parent GMV.
- **Timestamp lag:** For all **10,128** refund rows, `refund_ist_ts - parent_ist_ts == 6.0 hours` exactly.
  - **4,357** refunds cross the **night/day boundary** (e.g., a night order at 01:00 IST has a refund stamped at 07:00 IST).
  - **34** refunds cross the **launch boundary** (parent placed before `2026-09-28 00:00 IST`, refund stamped after).
  - **36** refunds fall on `2026-11-23` (between `00:00` and `05:03:47 IST`), after the last delivered order (`2026-11-22 23:59:33 IST`).

### Checks That Came Back Clean (No Issue Found)
- **Invalid order statuses:** Only 3 valid statuses exist (`DELIVERED`, `CANCELLED`, `REFUNDED`).
- **Missing identifiers:** `order_id`, `customer_id`, `store_id`, `rider_id` have **0 nulls** and **0 empty strings**.
- **Orphaned stores/riders:** **0** unmatched `store_id`s or `rider_id`s.
- **Negative numeric values on non-refund rows:** **0** negative values in `gmv`, `discount`, `delivery_fee`, `promised_minutes`, or `delivered_minutes` outside `REFUNDED`.
- **Extreme delivery times:** `delivered_minutes` ranges from `4.0` to `27.0` minutes (no `<= 0` or extreme outliers `> 120`). `promised_minutes` is only `10` or `15`.
- **Duplicate dimension/assignment keys:** `customers.csv`, `stores.csv`, `riders.csv`, `experiment_assignment.csv`, and `cost_rider_by_hour.csv` all have **0 nulls** and **0 duplicates**.
- **Cross-table city mismatches:** `stores.city` matches `riders.city` on 100% of orders and matches `customers.city` on 100% of non-test orders.
- **Non-night-enabled stores fulfilling night orders:** **0** post-launch night orders (00:00–04:00 IST) came from `night_enabled == False` stores.
