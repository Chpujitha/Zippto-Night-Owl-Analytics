# Phase 2: Data Cleaning Report — Zippto Night Owl Analytics

This report explains, in simple English, every cleaning step applied by [`notebooks/phase2_clean_data.py`](../notebooks/phase2_clean_data.py) to transform raw competition data into analysis-ready tables inside `data/processed/`.

---

## 1. Raw Data Protection

- **Source archive:** [`data/raw/Zippto-Dataset.zip`](../data/raw/Zippto-Dataset.zip) (9,098,609 bytes)
- **SHA-256 before run:** `51695f151f550dbf3268389acac242c2fae7973002977125c353b34df342946e`
- **SHA-256 after run:**  `51695f151f550dbf3268389acac242c2fae7973002977125c353b34df342946e`
- **Status:** **100% unchanged** — the ZIP archive was read directly in memory and never overwritten or extracted into `data/raw/`.

---

## 2. Step-by-Step Cleaning Pipeline

### Step 1: Load Raw Tables
Loaded `orders.csv` (340,249 rows), `customers.csv` (42,000), `stores.csv` (28), `riders.csv` (240), `cost_rider_by_hour.csv` (24), and `cost_sheet.json` directly from the archive. Added a temporary `raw_row_id` (`1..340,249`) so tie-breaking is completely deterministic and reproducible.

### Step 2: Standardize Timestamps to IST
Instead of blindly shifting every timestamp by `+05:30`, we used `source_system`:
- **`legacy_pos` (102,224 raw rows):** Parsed strictly as UTC (`YYYY-MM-DDTHH:MM:SSZ`), verified trailing `Z` on 100% of rows, and converted to `Asia/Kolkata` (IST).
- **`app` (238,025 raw rows):** Parsed strictly as local IST wall-clock time (`YYYY-MM-DD HH:MM:SS`), verified zero `Z` markers, and kept in IST without shifting.
- **Invalid timestamps / unknown source systems:** **0** rows.

Created derived time columns:
- `created_at_ist` (`YYYY-MM-DD HH:MM:SS`, IST wall-clock time)
- `order_date_ist` (`YYYY-MM-DD`, IST calendar date)
- `order_hour_ist` (`0`–`23`, IST hour)
- `is_night` (`True` when `order_hour_ist` is `0`, `1`, `2`, or `3` — i.e., 00:00–03:59 IST)
- `is_since_launch` (`True` when `created_at_ist >= 2026-09-28 00:00:00`)

### Step 3: Standardize Cities Using `stores.csv`
Used `stores.csv` as the authoritative reference for store city names (after confirming 100% agreement with `riders.city` and non-test `customers.city`). Preserved the original spelling in `city_raw` and logged every correction:

| Raw City (`city_raw`) | Standardized City (`city`) | Rows Corrected |
|---|---|---:|
| `'bengaluru '` | `Bengaluru` | 11,624 |
| `'Bangalore'` | `Bengaluru` | 11,578 |
| `'BLR'` | `Bengaluru` | 11,501 |
| `'Gurgaon'` | `Gurugram` | 9,228 |
| `'gurugram'` | `Gurugram` | 9,088 |
| `'hyderabad '` | `Hyderabad` | 9,041 |
| `'Hyd'` | `Hyderabad` | 9,035 |
| `'Bombay'` | `Mumbai` | 15,687 |
| `'mumbai'` | `Mumbai` | 15,577 |
| **Total Corrected** | — | **102,359** |

- **Already clean raw rows:** 237,890
- **Missing `store_id` / unmapped aliases / true city conflicts:** **0**
- **Unique city names:** reduced from **13** raw variants to **4** canonical names (`Bengaluru`, `Gurugram`, `Hyderabad`, `Mumbai`).

### Step 4: Exclude QA Test Orders
Cross-checked `is_test == True` against `customer_id == 'C_TEST_QA'`:
- `is_test == True`: **917 rows** (`886` `DELIVERED`, `31` `CANCELLED`, `0` `REFUNDED`)
- Overlap with `customer_id == 'C_TEST_QA'`: **917 / 917 (100%)** (`0` mismatches in either direction)
- Test duplicate `order_id`s inside those 917 rows: **17** (`6` exact raw duplicates, `11` near-duplicates)
- Production rows remaining before deduplication: **339,332**

### Step 5: Careful Deduplication (No Blind `drop_duplicates()`)
Inspected all **3,685** repeated non-test `order_id` groups (7,370 rows total; every group has size 2) after timestamp and city standardization:

| Duplicate Category | Groups (Rows Removed) | Explanation |
|---|---:|---|
| Exact raw duplicates | **1,127** | All 15 raw columns (including `city_raw` and `created_at_raw`) are identical. |
| Near-dup: city spelling only | **1,015** | Differed only in raw city spelling/spacing; identical business fields and IST time. |
| Near-dup: timezone/format only | **774** | One `app` (IST) and one `legacy_pos` (UTC) row converting to the exact same `created_at_ist`; identical business fields. |
| Near-dup: both city & timezone | **769** | Differed in city spelling and raw timezone format, but identical after standardization. |
| **Total non-test duplicates removed** | **3,685** | **1,127 exact + 2,558 equivalent after standardization** |
| Unresolved conflicts (`duplicate_review.csv`) | **0** | Zero pairs conflicted on GMV, discount, delivery fee, status, or standardized IST time. |

*Note on Q10 transparency:* Including the 17 test-order duplicate `order_id`s removed in Step 4, the raw dataset had **3,702** total duplicate `order_id` pairs (`1,133` exact raw + `2,569` near-duplicates). In our clean production pipeline (test orders excluded first, then deduplicated), **3,685** non-test duplicate rows were removed.

*Tie-breaker rule:* Never blindly preferred `app` or `legacy_pos`. When two rows were equivalent after standardization, we kept the row whose `city_raw` already matched the authoritative `stores.city`, breaking any remaining tie by earliest `raw_row_id`.

**Removal Breakdown by Status & Reason:**

| Status | Reason | Rows Removed |
|---|---|---:|
| `DELIVERED` | `exact_raw_duplicate` | 1,048 |
| `DELIVERED` | `near_dup_city_spelling_only` | 958 |
| `DELIVERED` | `near_dup_tz_format_equivalent_after_ist` | 729 |
| `DELIVERED` | `near_dup_city_and_tz_equivalent_after_std` | 726 |
| `CANCELLED` | `exact_raw_duplicate` | 37 |
| `CANCELLED` | `near_dup_city_spelling_only` | 26 |
| `CANCELLED` | `near_dup_city_and_tz_equivalent_after_std` | 19 |
| `CANCELLED` | `near_dup_tz_format_equivalent_after_ist` | 19 |
| `REFUNDED` | `exact_raw_duplicate` | 42 |
| `REFUNDED` | `near_dup_city_spelling_only` | 31 |
| `REFUNDED` | `near_dup_tz_format_equivalent_after_ist` | 26 |
| `REFUNDED` | `near_dup_city_and_tz_equivalent_after_std` | 24 |
| **Total** | | **3,685** |

### Step 6: Separate Order Types & Link Refunds to Parents
Split deduplicated production rows (`335,647`) into three clean tables:
- **`cleaned_delivered_orders.csv`:** **316,981** rows
- **`cleaned_cancelled_orders.csv`:** **8,661** rows
- **`cleaned_refunds.csv`:** **10,005** rows (`unmatched_refunds.csv`: **0** rows)

**Refund Linkage Details:**
- Extracted `base_order_id` by stripping the `-R` suffix (`10,005 / 10,005` rows had `-R`).
- Matched **100%** (`10,005 / 10,005`) to a parent order in `cleaned_delivered_orders.csv`.
- Preserved original negative `gmv` (`gmv`) and kept parent's `parent_gmv` for reference.
- Kept refund's own timestamp in `refund_created_at_ist` and computed `refund_lag_hours` (**exactly `6.0` hours** on all 10,005 cleaned refund rows).
- **Attached parent order attributes** (`created_at_ist`, `order_date_ist`, `order_hour_ist`, `is_night`, `is_since_launch`, `city`, `night_enabled`) to the refund classification columns so Phase 3 cannot accidentally misclassify the **4,303** refunds that cross the night/day boundary or the **33** refunds that cross the launch boundary (`2026-09-28 00:00 IST`).

### Step 7: Prepare Cost Inputs & Store-Night Calendar
- Joined `rider_cost_per_order` from `cost_rider_by_hour.csv` using `order_hour_ist` (`0` missing).
- Joined `night_enabled` from `stores.csv` (`0` missing).
- Added `packaging_cost_per_order` (`7.0` INR from `cost_sheet.json`) as a prepared input column.
- Built **`store_night_calendar.csv`**: complete cross-join of **16** `night_enabled == True` stores × **56** calendar nights (`2026-09-28` through `2026-11-22`) = **896** rows, with `night_order_count`, `has_zero_orders` (**0** zero-order store-nights found), and `night_store_cost_inr` (`2300.0`).
- **No final contribution margins or business KPIs were calculated in Phase 2.**

---

## 3. Row-Accounting Waterfall (Exact Reconciliation)

| Stage | Row Count |
|---|---:|
| Raw `orders.csv` rows | **340,249** |
| − QA test rows excluded (`is_test == True`) | −917 |
| = Production rows before deduplication | 339,332 |
| − Exact raw duplicate rows removed (non-test) | −1,127 |
| − Near-equivalent duplicate rows removed (non-test) | −2,558 |
| − Unresolved duplicate conflicts (`duplicate_review.csv`) | −0 |
| = Unique clean production rows | **335,647** |
| → `cleaned_delivered_orders.csv` | 316,981 |
| → `cleaned_cancelled_orders.csv` | 8,661 |
| → `cleaned_refunds.csv` | 10,005 |
| **Reconciliation Check (`917 + 3,685 + 0 + 316,981 + 8,661 + 10,005`)** | **340,249 (Exact Match)** |

---

## 4. Processed Files Generated

| File Path | Rows | Columns | Size (bytes) | Description |
|---|---:|---:|---:|---|
| `data/processed/cleaned_delivered_orders.csv` | 316,981 | 26 | 59,560,723 | Deduplicated, non-test delivered orders with IST time, clean city, cost inputs |
| `data/processed/cleaned_cancelled_orders.csv` | 8,661 | 24 | 1,518,378 | Deduplicated, non-test cancelled orders with IST time and clean city |
| `data/processed/cleaned_refunds.csv` | 10,005 | 30 | 2,442,831 | Deduplicated refund rows linked to parent delivered order attributes |
| `data/processed/duplicate_review.csv` | 0 | 31 | 403 | Quarantine file (headers only — zero unresolved conflicts) |
| `data/processed/unmatched_refunds.csv` | 0 | 30 | 402 | Quarantine file (headers only — zero unmatched refunds) |
| `data/processed/store_night_calendar.csv` | 896 | 7 | 44,003 | Complete 16-store × 56-night grid since launch with order counts and fixed cost |
| `data/processed/cleaning_summary.json` | — | — | 7,402 | Machine-readable audit log and validation results |
