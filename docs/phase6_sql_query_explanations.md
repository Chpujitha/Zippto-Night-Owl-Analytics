# Phase 6: SQL Query Explanations (Beginner-Friendly Guide)

This guide explains **how and why** each SQL script in `sql/` is written, in simple English.

---

## 1. `sql/01_create_tables.sql` — Schema Design

Creates **11 relational tables** inside SQLite:
- **Dimension tables:** `customers` (`customer_id` PK), `stores` (`store_id` PK), `riders` (`rider_id` PK).
- **Reference tables:** `experiment_assignment` (`customer_id` PK/FK), `cost_rider_by_hour` (`hour` PK), `cost_sheet` (`param_key` PK), `cleaning_audit_metrics` (`metric_name` PK).
- **Fact & calendar tables:** `cleaned_delivered_orders`, `cleaned_cancelled_orders`, `cleaned_refunds`, and `store_night_calendar` (composite PK `(store_id, night_date_ist)`).
- **Why `CHECK` constraints?** They enforce data rules inside the database itself (e.g., `gmv < 0` for refunds, `gmv > 0` for delivered orders, `is_test = 0`, `hour BETWEEN 0 AND 23`).
- **Why indexes?** Indexes on `(is_since_launch, is_night)`, `(city, is_since_launch, is_night)`, `(customer_id, ...)`, and `parent_order_id` speed up `WHERE`, `JOIN`, and `GROUP BY` across 316,981 rows.

---

## 2. `sql/02_data_validation.sql` — Integrity Checks

Four sanity-check queries run *before* any KPI query:
1. **`VAL_ROW_COUNTS`:** Confirms every table loaded the exact expected number of rows.
2. **`VAL_DUPLICATE_KEYS`:** Uses `COUNT(*) - COUNT(DISTINCT key)` to confirm `0` duplicate IDs.
3. **`VAL_INTEGRITY_CHECKS`:** Uses `LEFT JOIN ... WHERE parent.id IS NULL` (anti-join pattern) and value comparisons to prove zero orphan records, zero city/rider-cost mismatches, and zero refunds exceeding parent GMV.
4. **`VAL_STORE_NIGHT_CALENDAR`:** Independently recalculates night orders per store-night and outer-joins against `store_night_calendar` to verify `896` rows, `0` mismatches, and `₹2,060,800` total fixed cost.

---

## 3. `sql/03_business_questions.sql` — Official Q1–Q12 Queries

- **`Q01_DELIVERED_ORDERS_16W`:** `COUNT(DISTINCT order_id)` across the whole table (`316,981`).
- **`Q02_NET_GMV_BY_CITY`:** **Key pattern — pre-aggregate refunds first!** The `refunds_by_parent` CTE groups `cleaned_refunds` by `parent_order_id` *before* `LEFT JOIN`ing to `cleaned_delivered_orders`. That prevents row multiplication (double counting!). Uses `RANK() OVER (ORDER BY net_gmv_inr DESC)` window function to rank cities.
- **`Q03_NIGHT_ORDER_SHARE`:** Conditional aggregation `SUM(CASE WHEN is_night = 1 THEN 1 ELSE 0 END)` divided by total post-launch orders.
- **`Q04_AOV_NIGHT_VS_DAY`:** `AVG(gmv)` grouped by `is_night` for post-launch delivered orders.
- **`Q05_ONTIME_PCT_NIGHT_VS_DAY`:** Counts rows where `delivered_minutes <= promised_minutes`. Also prints `avg_promised_sla_minutes` (`15.0` vs `10.0`) right next to the result so the SLA difference is unmistakable.
- **`Q06_CONTRIBUTION_MARGIN_NIGHT_VS_DAY`:** **Key pattern — keep fixed costs in a separate CTE!** `fixed_night_cost` sums `store_night_calendar.night_store_cost_inr` **once** (`₹2,060,800.00`), then subtracts it from the aggregated night variable CM **once** — never once per order!
- **`Q07_CITY_NIGHT_CM_WORST`:** Same formula as Q6, grouped by city and joined to `city_fixed` (`224` store-nights = `₹515,200` per city). Orders worst-first (`ASC`) and ranks with `RANK()`.
- **`Q08_NIGHT_REPEAT_RATE`:** First counts distinct night orders per `customer_id` in a CTE, then calculates what % have `night_order_count >= 2`.
- **`Q09_REFUND_RATE_NIGHT_VS_DAY`:** Pre-aggregates refunds by `parent_order_id`, joins to parent orders, and classifies Night/Day using the **parent order's** `is_night` flag (avoiding the 6-hour refund timestamp lag!).
- **`Q10_DUPLICATES_REMOVED` & `Q11_RAW_UTC_ROWS`:** Query the `cleaning_audit_metrics` table populated from Phase 2's verified `cleaning_summary.json` (because duplicates and raw UTC timestamps cannot be reconstructed from already-cleaned rows).
- **`Q12_EXPERIMENT_HEADLINE`:** Starts from `experiment_assignment` (`42,000` users) and **`LEFT JOIN`s** per-user night order counts, using `COALESCE(..., 0)` so zero-order users stay in the denominator (intention-to-treat).

---

## 4. `sql/04_experiment_analysis.sql` — Deep Q12 Queries

- **`EXP_FULL_METRICS`:** Computes all 12 requested metrics in a single clean query using two pre-aggregated CTEs (`user_night` and `user_day`) joined via `LEFT JOIN` to `experiment_assignment`. Notice **customer-level night AOV** uses `AVG(CASE WHEN COALESCE(n.night_orders, 0) >= 1 THEN n.night_gmv / n.night_orders END)` — SQL's `AVG()` ignores `NULL`, so zero-order customers are properly excluded from conditional AOV while remaining in every per-assigned-user denominator!
- **`EXP_CITY_BALANCE`:** Checks ~50/50 split of `free_delivery` vs `control` inside every city.
- **`EXP_PRELAUNCH_AA`:** Checks pre-launch orders per assigned user (`is_since_launch = 0`).
- **`EXP_DELIVERY_FEE_COMPLIANCE`:** Proves 100% of treatment night orders paid `₹0.0` and 100% of control night orders paid `₹25.0`.
- **`EXP_WEEKLY_LIFT`:** Uses SQLite's `julianday()` date math to bucket dates into 7-day post-launch weeks (`1..8`) and divides by total assigned users every week.

---

## 5. `sql/05_additional_analysis.sql` — Extra Business Queries

- **`ADD_STORE_NIGHT_PNL`:** Same fixed-cost CTE pattern as Q7, drilled down to all **16** night-enabled stores (revealing `SBEN01` is already slightly profitable at `+₹0.25/order`).
- **`ADD_HOURLY_PROFILE`:** Demand and delivery time by IST hour, showing night demand drops sharply from `00:00` to `03:00` and zero orders occur in `04:00–05:59`.
- **`ADD_PROMO_BREAKDOWN`:** Compares `NIGHT15`, `SAVE15`, and non-promo orders.
- **`ADD_CANCELLED_SUMMARY`:** Post-launch cancelled orders & GMV by city and window.
- **`ADD_CUSTOMER_OVERLAP_DESCRIPTIVE`:** Observational comparison of daytime ordering between night and non-night buyers across all 42,000 registered customers.
