# Phase 3: Methodology & Formulas — Zippto Night Owl Analytics

This document explains every formula, denominator, statistical test, and design choice used in [`notebooks/phase3_analysis.py`](../notebooks/phase3_analysis.py) so a beginner can follow and reproduce every number.

---

## 1. Data Sources Used (All Read-Only)

| File | Purpose in Phase 3 |
|---|---|
| `data/processed/cleaned_delivered_orders.csv` | Primary fact table (316,981 unique delivered orders, IST timestamps, clean cities, cost inputs) |
| `data/processed/cleaned_refunds.csv` | Linked negative-GMV refund records (10,005 rows, parent-attributed IST/night-day/launch) |
| `data/processed/store_night_calendar.csv` | Complete 16-store × 56-night grid (896 store-nights) for fixed night-store cost |
| `data/processed/cleaning_summary.json` | Audited Phase 2 duplicate counts for Q10 |
| `data/raw/Zippto-Dataset.zip` (`experiment_assignment.csv`, `customers.csv`, `cost_sheet.json`, `orders.csv` UTC check) | A/B assignment, customer home cities, cost parameters, and raw Q11 UTC row count |

---

## 2. Preventing Double Counting in Joins

- **Refunds → Delivered orders:** `cleaned_refunds.csv` was **first aggregated** by `parent_order_id` (summing signed `gmv` and `ABS(gmv)`), creating a strictly 1-to-1 lookup table before `LEFT JOIN`ing onto `cleaned_delivered_orders.csv`. Automated assertion verified `len(joined) == 316,981` and `sum(refund_row_count) == 10,005`.
- **Order counts:** Every order count uses distinct `order_id` (`nunique`).

---

## 3. Metric Formulas & Denominators

| Metric | Exact Formula | Period / Scope |
|---|---|---|
| **Q1 Delivered Orders** | `COUNT(DISTINCT order_id)` | All 16 weeks (`2026-08-03` – `2026-11-22` IST) |
| **Q2 Net GMV by City** | `SUM(delivered.gmv) - SUM(ABS(refund.gmv))` | Since launch (`>= 2026-09-28 00:00 IST`), grouped by clean `city` |
| **Q3 Night Share (%)** | `(Night Delivered Orders ÷ Total Delivered Orders SL) × 100` | Since launch |
| **Q4 AOV (Gross GMV)** | `SUM(delivered.gmv) ÷ COUNT(DISTINCT order_id)` | Since launch, Night vs Day |
| **Q5 On-Time %** | `(COUNT(delivered_minutes <= promised_minutes) ÷ Orders) × 100` | Since launch, Night vs Day |
| **Net Revenue (official)** | `0.22 × (gmv - discount) + delivery_fee` | Per delivered order (`cost_sheet.json`) |
| **Variable CM** | `Net Revenue - rider_cost_per_order - packaging_cost_per_order` | Rider: `₹58`/`₹42`/`₹34` by IST hour; Packaging: `₹7` |
| **Fixed Night Store Cost** | `SUM(store_night_calendar.night_store_cost_inr)` | `₹2,300 × 896 = ₹2,060,800` overall; `₹2,300 × 224 = ₹515,200` per city |
| **Q6 & Q7 CM / Order** | `(SUM(Variable CM) - Fixed Night Store Cost) ÷ Orders` | Night carries store-night fixed cost; Day has ₹0 fixed cost |
| **Q8 Night Repeat Rate** | `(Customers with >=2 night orders ÷ Customers with >=1 night order) × 100` | Since launch |
| **Q9 Refund Rate (%)** | `(SUM(ABS(refund.gmv)) ÷ SUM(delivered.gmv)) × 100` | Since launch, attributed to **parent order** Night/Day |
| **Q10 Duplicates Removed** | Audited directly from `cleaning_summary.json` | Reports both `3,685` non-test & `3,702` raw incl. test |
| **Q11 Raw UTC Rows** | `COUNT(source_system == 'legacy_pos')` in raw `orders.csv` | Untouched raw data (verified 100% end with `'Z'`) |
| **Q12 Orders / Assigned User** | `Total Night Orders in Group ÷ Total Assigned Users in Group` | **Intent-to-treat:** all 42,000 assigned users in denominator |
| **Q12 % Lift** | `((Treatment_Mean - Control_Mean) ÷ Control_Mean) × 100` | `free_delivery` vs `control` |

*Sensitivity check (Q6/Q7):* In addition to the official formula verbatim from `cost_sheet.json`, we also calculated a **refund-adjusted sensitivity** subtracting `0.22 × ABS(refund.gmv)` from net revenue (`-₹24.36/ord` night vs `+₹94.88/ord` day) to confirm refunds do not change the business conclusion.

---

## 4. Statistical Tests Used (Q12 & Bonus Analysis)

- **Welch's two-sample t-test (unequal variance):** Used for continuous / count-per-user outcomes (`night orders per assigned user`, `orders per converter`, `AOV`, `variable CM per user`, pre-launch `A/A` check, and bonus `day orders per customer`). Includes Welch-Satterthwaite 95% confidence intervals and delta-method 95% CIs for `% lift`.
- **Mann-Whitney U test (non-parametric):** Added as a robustness check for `night orders per assigned user` because the distribution has many zeros (78.6% of users placed 0 night orders). Confirmed statistical significance (`p = 0.0160`).
- **Two-proportion z-test (Wald 95% CI):** Used for binary rates (`night conversion rate` and `daytime ordering rate`).
- **Chi-square test of independence:** Used to verify randomization balance of `experiment_group` across the 4 cities (`p = 0.492`).

---

## 5. Reconciliation Checks Passed

1. `store_night_calendar.csv` independently rebuilt and matched `896/896` rows (`0` mismatches, `0` zero-order store-nights).
2. `len(Night) + len(Day) == Total Since Launch` (`29,343 + 144,383 == 173,726`).
3. Sum of all 4 city totals equals overall totals for orders, net GMV, night CM, and day CM.
4. `refund_row_count` summed across joined delivered orders equals `10,005` (`0` double counting).
5. `free_delivery + control == 42,000` assigned users, mutually exclusive; weekly order sums equal `29,343`.
6. Raw `legacy_pos` UTC row count matches trailing `'Z'` count (`102,224 == 102,224`).

---

## 6. Output Files Generated in `data/processed/`

- [`phase3_city_metrics.csv`](../data/processed/phase3_city_metrics.csv)
- [`phase3_night_day_metrics.csv`](../data/processed/phase3_night_day_metrics.csv)
- [`phase3_experiment_metrics.csv`](../data/processed/phase3_experiment_metrics.csv)
- [`phase3_weekly_experiment_metrics.csv`](../data/processed/phase3_weekly_experiment_metrics.csv)
- [`phase3_customer_behavior.csv`](../data/processed/phase3_customer_behavior.csv)
- [`phase3_results_summary.json`](../data/processed/phase3_results_summary.json)
