# Phase 3: Metric Definitions & Formulas — Zippto Night Owl Analytics

This guide lists every data source, business rule, exact formula, denominator, and statistical test used in [`notebooks/phase3_analysis.py`](../notebooks/phase3_analysis.py) — written in simple English so every number can be reproduced and defended.

---

## 1. Verified Data Sources

| File Location | Status | Purpose |
|---|---|---|
| `data/processed/cleaned_delivered_orders.csv` | Phase 2 output (read-only) | 316,981 unique delivered production orders with IST timestamps, clean city names, and hourly rider/packaging cost inputs |
| `data/processed/cleaned_refunds.csv` | Phase 2 output (read-only) | 10,005 unique negative-GMV refund records linked to parent delivered orders (inheriting parent IST time, night/day flag, and launch flag) |
| `data/processed/store_night_calendar.csv` | Phase 2 output (read-only) | 896 eligible store-nights (`16` night-enabled stores × `56` nights from `2026-09-28` to `2026-11-22` IST), `₹2,300` each |
| `data/processed/cleaning_summary.json` | Phase 2 audit (read-only) | Audited duplicate and test-order removal counts, plus pre-cleaning SHA-256 hash |
| `data/raw/Zippto-Dataset.zip` | Untouched raw ZIP (`SHA-256: 51695f...42946e`) | Contains `experiment_assignment.csv`, `customers.csv`, `orders.csv` (raw UTC check for Q11), **`cost_sheet.json`**, and **`cost_rider_by_hour.csv`** |

> **Important file-location note:** `cost_sheet.json` and `cost_rider_by_hour.csv` are stored **inside** `data/raw/Zippto-Dataset.zip`, not as standalone files directly under `data/raw/`. They were read directly from the ZIP archive without modifying or extracting anything into `data/raw/`.

---

## 2. Official Competition Definitions

- **Night order:** Delivered production order placed between **`00:00:00` and `03:59:59` IST** (`order_hour_ist IN (0, 1, 2, 3)`).
- **Day order:** Delivered production order placed between **`04:00:00` and `23:59:59` IST** (`order_hour_ist IN (4..23)`).
- **Since launch:** Orders placed on or after **`2026-09-28 00:00:00 IST`** (Weeks 9–16; `2026-09-28` through `2026-11-22`).
- **Refund attribution:** Every refund row is aggregated by `parent_order_id` (`SUM(ABS(gmv))`) *before* joining onto `cleaned_delivered_orders.csv` (1-to-1 join prevents double counting) and inherits its **parent order's** IST timestamp and Night/Day flag.

---

## 3. Exact Formula for Each of the 12 Questions

| Q# | Metric | Exact Formula | Unit / Period | Denominator |
|---|---|---|---|---|
| **Q1** | Cleaned delivered orders | `COUNT(DISTINCT order_id)` | Orders (All 16 weeks) | — |
| **Q2** | Net GMV by city (ranked) | `SUM(delivered.gmv) - SUM(ABS(refund.gmv))` grouped by `city` | INR (Since launch) | — |
| **Q3** | Night order share | `(Night Orders ÷ Total Delivered Orders SL) × 100` | % (Since launch) | `173,726` orders |
| **Q4** | Average order value (AOV) | `SUM(delivered.gmv) ÷ COUNT(DISTINCT order_id)` | INR / order (Since launch) | `29,343` night / `144,383` day |
| **Q5** | On-time delivery % | `(COUNT(delivered_minutes <= promised_minutes) ÷ Orders) × 100` | % (Since launch) | `29,343` night / `144,383` day |
| **Q6** | Contribution margin / order | `(Net Revenue − Rider Cost − Packaging Cost − Night Store Cost) ÷ Orders` | INR / order (Since launch) | `29,343` night / `144,383` day |
| **Q7** | Most negative city (night CM/ord) | Same Q6 formula per city using each city's `224` store-nights (`₹515,200`) | INR / night order (Since launch) | City's night orders |
| **Q8** | Night repeat rate | `(Customers with ≥2 night orders ÷ Customers with ≥1 night order) × 100` | % of night buyers (Since launch) | `8,968` night customers |
| **Q9** | Refund rate | `(SUM(ABS(refund.gmv)) ÷ SUM(delivered.gmv)) × 100` | % of gross GMV (Since launch) | Gross GMV (Night / Day) |
| **Q10** | Duplicate rows removed | Logged non-test duplicate rows removed in Phase 2 dedup step (also report raw total incl. 17 test dup IDs) | Rows | — |
| **Q11** | Raw UTC timestamp rows | `COUNT(source_system == 'legacy_pos')` in untouched raw `orders.csv` (verified 100% end with `'Z'`) | Raw rows | — |
| **Q12** | Experiment lift | `free_delivery_opu = Orders ÷ 21,098`; `control_opu = Orders ÷ 20,902`; `Lift % = ((T − C) ÷ C) × 100` | Orders / assigned user & % (Since launch) | **All `42,000` assigned users** (incl. zero-order users!) |

### Cost-Sheet Formula Details (`cost_sheet.json` & `cost_rider_by_hour.csv`)
- **Net revenue per order** = `0.22 × (gmv - discount) + delivery_fee`
- **Rider cost per order** (matched on `order_hour_ist`):
  - `00:00–03:59 IST`: **₹58.00**
  - `04:00–05:59` & `22:00–23:59 IST`: **₹42.00**
  - `06:00–21:59 IST`: **₹34.00**
- **Packaging cost per order:** **₹7.00**
- **Fixed night store cost:** **₹2,300.00** × every eligible store-night in `store_night_calendar.csv` (`896` total = **₹2,060,800.00**; `224` per city = **₹515,200.00**). Zero-order store-nights are included in the calendar logic (observed count: **0** zero-order store-nights).
- **Refund-adjusted sensitivity (non-official supplemental check):** Official Q6/Q7 CM minus `0.22 × ABS(refund.gmv)` per order, reported separately so we never alter the official formula.

---

## 4. Statistical Methods Used for Experiment (Q12 & Daytime Cannibalization)

- **Unit of randomization:** All causal tests operate at the **`customer_id`** level (`free_delivery`: `21,098`, `control`: `20,902`; total `42,000` assigned users).
- **Pre-launch A/A check:** Uses **all pre-launch delivered orders before `2026-09-28 00:00 IST`** (`143,255` total; `0` night, `143,255` day).
- **Customer-level night AOV (conditional):** Each customer's `mean(gmv)` across their delivered night orders since launch (`n = 4,542` `free_delivery`, `n = 4,426` `control`). Zero-night-order customers (`16,556` `free_delivery`, `16,476` `control`) are excluded because `0 / 0` is undefined. For unconditional ITT night GMV per assigned user (`0`-order users scored as `₹0`), see `unconditional_night_gmv_per_assigned_user_inr` in `phase3_customer_level_aov.csv`. Existing order-level AOV is retained **strictly as a descriptive metric** because it ignores within-customer clustering.
- **Causal ITT daytime cannibalization analysis (`phase3_daytime_experiment_metrics.csv`):** Compares `free_delivery` vs `control` across **all 42,000 assigned users** (including zero-order users as `0`) on daytime orders/user, daytime conversion %, daytime GMV/user, total orders (night + day)/user, and conditional daytime orders per daytime converter. Clearly separated from descriptive night-vs-non-night customer segmentation.
- **Weekly experiment comparisons (`phase3_weekly_experiment_metrics.csv`):** Customer-level order-count vectors built across all `42,000` assigned users in every week (Weeks 9–16), reporting absolute diff, `% lift`, Welch `95% CI` for the diff, and `p-value`.
- **Welch's two-sample t-test & 95% CI:** Used for continuous / count-per-user outcomes without assuming equal variance; delta-method approximation used for `% lift` 95% CIs.
- **Mann-Whitney U test:** Non-parametric robustness check for skewed/zero-inflated count outcomes (`night orders/user` and `daytime orders/user`).
- **Two-proportion z-test (Wald 95% CI):** Used for binary conversion rates (`night conversion %` and `daytime conversion %`).
- **Chi-square test of independence:** Verifies randomization balance of `experiment_group` across the 4 cities.
- **Independent cross-validation:** Every single Q1–Q12 value was independently recalculated in memory using Python's built-in `sqlite3` engine and pure `csv` module, matching [`notebooks/phase3_analysis.py`](../notebooks/phase3_analysis.py) **100%**.
