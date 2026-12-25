# Phase 2: Validation Report — Zippto Night Owl Analytics

All **27 automated validation assertions** inside [`notebooks/phase2_clean_data.py`](../notebooks/phase2_clean_data.py) **PASSED**. Full machine-readable output is stored in [`data/processed/cleaning_summary.json`](../data/processed/cleaning_summary.json).

---

## 1. Required Validation Checklist Summary

| Validation Item | Result | Status |
|---|---|---|
| Raw rows before cleaning | **340,249** | PASS |
| Test rows excluded (`is_test == True`) | **917** (100% match `C_TEST_QA`; includes 17 dup IDs) | PASS |
| Duplicate rows removed (non-test) | **3,685** (**1,127** exact + **2,558** near-equivalent) | PASS |
| Remaining unresolved duplicate conflicts | **0** (`duplicate_review.csv` empty with headers) | PASS |
| UTC rows in original raw dataset (`legacy_pos`) | **102,224** (100% end with `Z`) | PASS |
| Cleaned delivered orders | **316,981** | PASS |
| Cleaned cancelled orders | **8,661** | PASS |
| Cleaned refund records | **10,005** | PASS |
| Unmatched refund count | **0** (`unmatched_refunds.csv` empty with headers) | PASS |
| Missing values in important delivered columns | **0** across all 17 checked columns | PASS |
| Duplicate `order_id`s remaining in cleaned delivered | **0** | PASS |
| Invalid timestamps | **0** | PASS |
| Store and city mismatches | **0** unresolved (`0` store↔rider, `0` store↔customer) | PASS |
| Rider-cost joins succeeded | **316,981 / 316,981** (`0` missing) | PASS |
| Night-enabled store-nights in calendar | **896 / 896** (16 stores × 56 nights; `0` zero-order store-nights) | PASS |
| Raw ZIP SHA-256 unchanged | `51695f...42946e` before == after | PASS |

---

## 2. All 27 Automated Assertions

| # | Assertion Name | Passed? |
|---|---|---|
| 1 | `row_count_reconciliation_exact` | `true` |
| 2 | `zero_invalid_timestamps` | `true` |
| 3 | `zero_unknown_source_systems` | `true` |
| 4 | `zero_legacy_pos_missing_Z` | `true` |
| 5 | `zero_app_with_Z` | `true` |
| 6 | `zero_unresolved_city_rows` | `true` |
| 7 | `zero_store_rider_city_mismatches` | `true` |
| 8 | `zero_store_customer_city_mismatches_nontest` | `true` |
| 9 | `test_flag_matches_C_TEST_QA_100pct` | `true` |
| 10 | `zero_test_rows_in_cleaned_delivered` | `true` |
| 11 | `zero_duplicate_order_ids_in_cleaned_delivered` | `true` |
| 12 | `zero_duplicate_order_ids_in_cleaned_cancelled` | `true` |
| 13 | `zero_duplicate_order_ids_in_cleaned_refunds` | `true` |
| 14 | `zero_unresolved_duplicate_conflicts` | `true` |
| 15 | `zero_unexpected_statuses` | `true` |
| 16 | `zero_nulls_in_important_delivered_cols` | `true` |
| 17 | `zero_negative_gmv_in_cleaned_delivered` | `true` |
| 18 | `zero_discount_gt_gmv_in_cleaned_delivered` | `true` |
| 19 | `all_refunds_negative_gmv` | `true` |
| 20 | `all_refunds_had_R_suffix` | `true` |
| 21 | `zero_unmatched_refunds` | `true` |
| 22 | `zero_refunds_exceeding_parent_gmv` | `true` |
| 23 | `all_rider_cost_joins_succeeded` | `true` |
| 24 | `zero_non_night_store_night_orders` | `true` |
| 25 | `store_night_calendar_complete` | `true` |
| 26 | `store_night_calendar_unique_keys` | `true` |
| 27 | `raw_zip_sha256_unchanged` | `true` |

---

## 3. Missing-Value Audit on `cleaned_delivered_orders.csv`

All **17** critical columns have **0** missing values:
`order_id`, `customer_id`, `store_id`, `rider_id`, `city`, `created_at_ist`, `order_date_ist`, `order_hour_ist`, `is_night`, `is_since_launch`, `gmv`, `discount`, `delivery_fee`, `promised_minutes`, `delivered_minutes`, `rider_cost_per_order`, `night_enabled`.

*(Only `promo_code` contains expected nulls where `discount == 0.0`.)*

---

## 4. IST Date Range Verification

| Table | Min IST Timestamp | Max IST Timestamp | Notes |
|---|---|---|---|
| `cleaned_delivered_orders.csv` | `2026-08-03 06:00:31` | `2026-11-22 23:59:33` | Exact 16-week span (Mon 3 Aug – Sun 22 Nov 2026) |
| `cleaned_cancelled_orders.csv` | `2026-08-03 07:24:45` | `2026-11-22 23:48:35` | Same 16-week span |
| `cleaned_refunds.csv` (refund's own timestamp) | `2026-08-03 13:11:41` | `2026-11-23 05:03:47` | Exactly `+6.0` hours after parent delivered order |

**Refund Boundary Crossings Prevented by Parent Attribution:**
- **4,303** cleaned refunds would have flipped between Night and Day if classified using the refund's own timestamp instead of the parent order's timestamp.
- **33** cleaned refunds would have flipped from pre-launch to post-launch if classified using the refund's own timestamp.

---

## 5. Unresolved Issues / Items to Note for Phase 3

- **Unresolved data conflicts:** **None** (`0` rows in `duplicate_review.csv`, `0` rows in `unmatched_refunds.csv`, `0` unresolved city mismatches, `0` invalid timestamps).
- **Methodological note for Q10 (duplicate count):** Clearly state in the competition submission whether the pipeline reports **3,685** (non-test duplicate rows removed after excluding the 917 test rows) or **3,702** (total duplicate pairs across raw `orders.csv` including the 17 test duplicate IDs). Both figures are recorded in `cleaning_summary.json`.
- **Methodological note for Q6/Q7 (refunds in contribution margin):** `cost_sheet.json` specifies `Net revenue = 22% of (GMV - discount) + delivery fee`. In Phase 3, follow that exact formula for the competition answer, and optionally note a refund-adjusted sensitivity figure for business recommendations.
- **Note on `dashboards/` folder name:** Still plural (`dashboards/`), untouched.
