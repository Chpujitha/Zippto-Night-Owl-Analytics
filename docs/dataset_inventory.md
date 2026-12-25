# Dataset Inventory — Zippto Night Owl Analytics (Phase 1)

This document lists every file found inside the raw competition archive and records its structure, size, data types, missing values, duplicate counts, and key initial observations.

> **Important Note on Raw Files:** All original files are stored inside [`data/raw/Zippto-Dataset.zip`](../data/raw/Zippto-Dataset.zip) (9,098,609 bytes on disk). No files inside `data/raw/` were extracted, modified, or deleted. All profiling was performed in read-only mode using [`notebooks/phase1_inspection.py`](../notebooks/phase1_inspection.py).

---

## 1. Summary of All Files Inside `data/raw/Zippto-Dataset.zip`

| # | Filename | File Type | Uncompressed Size | Compressed Size | Role / Contents | Rows | Columns |
|---|---|---|---|---|---|---|---|
| 1 | `orders.csv` | CSV | 36,922,116 bytes (~35.2 MB) | 8,760,355 bytes | Order transactions, deliveries, cancellations, test orders, and refund rows (negative GMV) | 340,249 | 15 |
| 2 | `customers.csv` | CSV | 1,172,579 bytes (~1.1 MB) | 214,968 bytes | Customer dimension table (ID, home city, signup date) | 42,000 | 3 |
| 3 | `experiment_assignment.csv` | CSV | 1,260,629 bytes (~1.2 MB) | 119,961 bytes | A/B experiment group assignment per customer (`free_delivery` vs `control`) | 42,000 | 3 |
| 4 | `riders.csv` | CSV | 4,094 bytes | 548 bytes | Delivery rider dimension table (ID, city) | 240 | 2 |
| 5 | `stores.csv` | CSV | 628 bytes | 169 bytes | Dark-store dimension table (ID, city, night-delivery flag) | 28 | 3 |
| 6 | `cost_rider_by_hour.csv` | CSV | 208 bytes | 90 bytes | Rider payout cost per order by hour of day (0–23) | 24 | 2 |
| 7 | `cost_sheet.json` | JSON | 324 bytes | 223 bytes | Business unit economics & fixed/variable cost parameters | 4 keys | — |
| 8 | `questions.md` | Markdown | 1,811 bytes | 854 bytes | The 12 competition business questions and official definitions | — | — |
| 9 | `README.md` | Markdown | 810 bytes | 483 bytes | Competition dataset overview (v1.1, India AI Open Round 2) | — | — |

No Excel (`.xlsx`), PDF (`.pdf`), or plain TXT (`.txt`) files were found in `data/raw/`. Every file inside the zip archive was readable without errors.

---

## 2. Detailed Dataset Profiles

### 2.1 `orders.csv`
- **Rows:** 340,249
- **Columns:** 15
- **Exact duplicate rows (all 15 columns identical):** 1,133
- **Duplicate `order_id` values:** 3,702 `order_id`s appear twice (7,404 total rows involved; 3,702 extra rows beyond unique IDs)

| Column Name | Pandas Dtype (inferred) | Missing (Null) Count | Empty String Count | Unique Non-Null Values |
|---|---|---|---|---|
| `order_id` | `object` (string) | 0 | 0 | 336,547 |
| `customer_id` | `object` (string) | 0 | 0 | 40,403 |
| `store_id` | `object` (string) | 0 | 0 | 28 |
| `rider_id` | `object` (string) | 0 | 0 | 240 |
| `city` | `object` (string) | 0 | 0 | 13 |
| `created_at` | `object` (string) | 0 | 0 | 333,070 |
| `source_system` | `object` (string) | 0 | 0 | 2 |
| `status` | `object` (string) | 0 | 0 | 3 |
| `gmv` | `float64` | 0 | 0 | 105,242 |
| `discount` | `float64` | 0 | 0 | 5,120 |
| `delivery_fee` | `float64` | 0 | 0 | 3 |
| `promo_code` | `object` (string) | 280,899 | 0 | 2 |
| `promised_minutes` | `int64` | 0 | 0 | 2 |
| `delivered_minutes` | `float64` | 18,921 | 0 | 24 |
| `is_test` | `bool` | 0 | 0 | 2 |

**First 5 Sample Records:**

| order_id | customer_id | store_id | rider_id | city | created_at | source_system | status | gmv | discount | delivery_fee | promo_code | promised_minutes | delivered_minutes | is_test |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| O0070731 | C035633 | SGUR06 | RGUR039 | Gurugram | 2026-08-24T13:17:47Z | legacy_pos | DELIVERED | 675.72 | 0.0 | 15.0 | NaN | 10 | 13.0 | False |
| O0281663 | C000552 | SMUM04 | RMUM037 | mumbai | 2026-11-10 18:02:19 | app | DELIVERED | 491.49 | 0.0 | 15.0 | NaN | 10 | 9.0 | False |
| O0129039 | C001505 | SBEN04 | RBEN045 | Bengaluru | 2026-09-22 07:25:16 | app | DELIVERED | 953.03 | 0.0 | 15.0 | NaN | 10 | 10.0 | False |
| O0012332 | C028320 | SBEN02 | RBEN015 | bengaluru  | 2026-08-04 12:01:43 | app | DELIVERED | 881.92 | 0.0 | 15.0 | NaN | 10 | 9.0 | False |
| O0007271 | C016718 | SBEN04 | RBEN038 | Bengaluru | 2026-08-09 14:55:58 | app | DELIVERED | 668.43 | 0.0 | 15.0 | NaN | 10 | 7.0 | False |

**Important Observations:**
- Contains three record types in `status`: `DELIVERED` (321,328), `REFUNDED` (10,128), and `CANCELLED` (8,793).
- Refund rows are separate negative-`gmv` rows with a `-R` suffix on `order_id` (for example `O0306630-R` corresponds to `O0306630`).
- `promo_code` is missing on exactly 280,899 rows — the exact same count as `discount == 0.0`.
- `delivered_minutes` is missing on exactly 18,921 rows — the exact sum of `CANCELLED` (8,793) + `REFUNDED` (10,128). All `DELIVERED` rows have a valid `delivered_minutes` value.
- Mixes two timestamp formats and timezones (`app` vs `legacy_pos`).
- Contains 917 QA test rows (`is_test == True`, `customer_id == 'C_TEST_QA'`, `order_id` starting with `'T'`).

---

### 2.2 `customers.csv`
- **Rows:** 42,000
- **Columns:** 3
- **Exact duplicate rows:** 0
- **Duplicate `customer_id` values:** 0

| Column Name | Pandas Dtype (inferred) | Missing (Null) Count | Empty String Count | Unique Non-Null Values |
|---|---|---|---|---|
| `customer_id` | `object` (string) | 0 | 0 | 42,000 |
| `city` | `object` (string) | 0 | 0 | 4 |
| `signup_date` | `object` (string) | 0 | 0 | 400 |

**First 5 Sample Records:**

| customer_id | city | signup_date |
|---|---|---|
| C000000 | Bengaluru | 2026-04-28 |
| C000001 | Mumbai | 2026-02-14 |
| C000002 | Mumbai | 2026-07-30 |
| C000003 | Mumbai | 2026-06-20 |
| C000004 | Mumbai | 2025-09-30 |

**Important Observations:**
- Clean city names (exactly 4): `Bengaluru` (14,374), `Mumbai` (12,641), `Gurugram` (7,527), `Hyderabad` (7,458).
- `signup_date` spans `2025-06-30` to `2026-08-03`.
- 1,598 customers do not appear in any raw row of `orders.csv`.

---

### 2.3 `stores.csv`
- **Rows:** 28
- **Columns:** 3
- **Exact duplicate rows:** 0
- **Duplicate `store_id` values:** 0

| Column Name | Pandas Dtype (inferred) | Missing (Null) Count | Empty String Count | Unique Non-Null Values |
|---|---|---|---|---|
| `store_id` | `object` (string) | 0 | 0 | 28 |
| `city` | `object` (string) | 0 | 0 | 4 |
| `night_enabled` | `bool` | 0 | 0 | 2 |

**First 5 Sample Records:**

| store_id | city | night_enabled |
|---|---|---|
| SBEN00 | Bengaluru | True |
| SBEN01 | Bengaluru | True |
| SBEN02 | Bengaluru | True |
| SBEN03 | Bengaluru | True |
| SBEN04 | Bengaluru | False |

**Important Observations:**
- Exactly 7 stores per city (4 cities × 7 = 28 stores).
- In every city, 4 stores have `night_enabled == True` (16 total) and 3 stores have `night_enabled == False` (12 total).
- Clean, standardized city spellings.

---

### 2.4 `riders.csv`
- **Rows:** 240
- **Columns:** 2
- **Exact duplicate rows:** 0
- **Duplicate `rider_id` values:** 0

| Column Name | Pandas Dtype (inferred) | Missing (Null) Count | Empty String Count | Unique Non-Null Values |
|---|---|---|---|---|
| `rider_id` | `object` (string) | 0 | 0 | 240 |
| `city` | `object` (string) | 0 | 0 | 4 |

**First 5 Sample Records:**

| rider_id | city |
|---|---|
| RBEN000 | Bengaluru |
| RBEN001 | Bengaluru |
| RBEN002 | Bengaluru |
| RBEN003 | Bengaluru |
| RBEN004 | Bengaluru |

**Important Observations:**
- Exactly 60 riders per city (4 cities × 60 = 240 riders).
- Clean, standardized city spellings.
- Every single rider appears in `orders.csv`.

---

### 2.5 `experiment_assignment.csv`
- **Rows:** 42,000
- **Columns:** 3
- **Exact duplicate rows:** 0
- **Duplicate `customer_id` values:** 0

| Column Name | Pandas Dtype (inferred) | Missing (Null) Count | Empty String Count | Unique Non-Null Values |
|---|---|---|---|---|
| `customer_id` | `object` (string) | 0 | 0 | 42,000 |
| `experiment_group` | `object` (string) | 0 | 0 | 2 |
| `assigned_at` | `object` (string) | 0 | 0 | 1 |

**First 5 Sample Records:**

| customer_id | experiment_group | assigned_at |
|---|---|---|
| C000000 | control | 2026-09-28 |
| C000001 | free_delivery | 2026-09-28 |
| C000002 | free_delivery | 2026-09-28 |
| C000003 | free_delivery | 2026-09-28 |
| C000004 | control | 2026-09-28 |

**Important Observations:**
- Exact 1-to-1 match with `customers.csv` (all 42,000 customers assigned exactly once).
- Groups: `free_delivery` (21,098 users) and `control` (20,902 users).
- Balanced across all four cities:
  - Bengaluru: `control` 7,119 / `free_delivery` 7,255
  - Mumbai: `control` 6,254 / `free_delivery` 6,387
  - Gurugram: `control` 3,798 / `free_delivery` 3,729
  - Hyderabad: `control` 3,731 / `free_delivery` 3,727
- Every user has the same `assigned_at` value: `2026-09-28` (the night-delivery launch date).
- 1,598 assigned users do not appear in raw `orders.csv` (important to keep in the denominator for intent-to-treat experiment analysis!).

---

### 2.6 `cost_rider_by_hour.csv`
- **Rows:** 24
- **Columns:** 2
- **Exact duplicate rows:** 0
- **Duplicate `hour` values:** 0

| Column Name | Pandas Dtype (inferred) | Missing (Null) Count | Empty String Count | Unique Non-Null Values |
|---|---|---|---|---|
| `hour` | `int64` | 0 | 0 | 24 |
| `rider_cost_per_order` | `float64` | 0 | 0 | 3 |

**First 5 Sample Records:**

| hour | rider_cost_per_order |
|---|---|
| 0 | 58.0 |
| 1 | 58.0 |
| 2 | 58.0 |
| 3 | 58.0 |
| 4 | 42.0 |

**Full Cost Tiers (Hours 0–23):**
- **Hours 0, 1, 2, 3 (Night window):** `58.0` INR per order
- **Hours 4, 5, 22, 23 (Early morning / late night):** `42.0` INR per order
- **Hours 6–21 (Daytime):** `34.0` INR per order

---

### 2.7 `cost_sheet.json`
```json
{
  "gross_margin_on_goods": 0.22,
  "packaging_cost_per_order": 7.0,
  "night_store_cost_per_store_per_night_inr": 2300.0,
  "notes": "Net revenue = 22% of (GMV - discount) + delivery fee. Night store cost applies to night-enabled stores for every night (00:00-04:00 IST) since launch, spread over that store-night's orders."
}
```

**Important Observations:**
- **Gross margin on goods:** 22% (`0.22`) applied to `(GMV - discount)`.
- **Packaging cost:** `7.0` INR per order.
- **Night store fixed cost:** `2300.0` INR per night-enabled store per night (00:00–04:00 IST) since launch (`2026-09-28`).
- No other operating cost files or fields exist in the archive.

---

## 3. Dataset Relationships (Primary Keys & Foreign Keys)

| Relationship | Join Columns | Cardinality | Evidence from Data |
|---|---|---|---|
| `orders` → `customers` | `orders.customer_id` = `customers.customer_id` | Many-to-One | 40,402 distinct order customers match `customers.csv`. **1 unmatched key:** `C_TEST_QA` (917 test rows). 1,598 customers have no raw orders. |
| `orders` → `stores` | `orders.store_id` = `stores.store_id` | Many-to-One | **Exact match:** all 28 stores appear in `orders.csv`; 0 unmatched rows, 0 unused stores. |
| `orders` → `riders` | `orders.rider_id` = `riders.rider_id` | Many-to-One | **Exact match:** all 240 riders appear in `orders.csv`; 0 unmatched rows, 0 unused riders. |
| `orders` → `experiment_assignment` | `orders.customer_id` = `experiment_assignment.customer_id` | Many-to-One | 40,402 distinct order customers match. **1 unmatched key:** `C_TEST_QA` (917 test rows). 1,598 assigned users have no raw orders. |
| `customers` ↔ `experiment_assignment` | `customers.customer_id` = `experiment_assignment.customer_id` | One-to-One | **Exact match:** all 42,000 IDs match with 0 duplicates and 0 nulls. |
| `orders` (refunds) → `orders` (parent orders) | `strip_suffix(refund.order_id, '-R')` = `parent.order_id` | Many-to-One (self-join) | **Important discovery:** `REFUNDED` rows do NOT share the exact same `order_id` string — they append `-R` (e.g., `O0306630-R` → `O0306630`). Stripping `-R` matches **10,005 / 10,005** distinct refunded orders to a `DELIVERED`, non-test parent order. |
| `orders` → `cost_rider_by_hour` | `HOUR(ist_created_at)` = `cost_rider_by_hour.hour` | Many-to-One | Derived join after converting `created_at` to IST. `cost_rider_by_hour` covers every hour `0` through `23`. |
| `stores` → `cost_sheet.json` | Applies where `stores.night_enabled == True` | Fixed per store-night | Night store cost (`2300.0` INR) applies to the 16 night-enabled stores for each night (`00:00–04:00 IST`) since launch (`2026-09-28`). |

**Cross-table City Consistency:**
- `stores.city == riders.city` on **100%** of orders (0 mismatches).
- `stores.city == customers.city` on **100%** of non-test orders (0 mismatches).
- Because `orders.city` has spelling variants and trailing spaces, `stores.city` (or `customers.city`) is a clean reference for standardization.

**Uncertain / Careful Relationships:**
- **`orders.csv` README vs actual refund key:** `README.md` and `questions.md` say refunds are "linked by `order_id`", which is true conceptually, but physically you **must strip the `-R` suffix** to join a refund row directly to its parent order row.
- **Cost sheet `night_store_cost_per_store_per_night_inr`:** Confirmed 16 night-enabled stores × 56 calendar dates (`2026-09-28` to `2026-11-22`) = **896 store-nights**. In our presence check of non-test `DELIVERED` orders, **0** night-enabled store-nights had zero delivered orders, and **0** night orders since launch came from non-night-enabled stores. Still, in Phase 2 the cost allocation should use a complete calendar × night-enabled-store grid so zero-order store-nights are never accidentally dropped if a slice or filter creates one.
