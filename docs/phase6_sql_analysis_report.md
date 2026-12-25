# Phase 6: SQL Analysis Report — Zippto – Night Owl Analytics

**Engine:** SQLite 3 (in-memory relational database orchestrated by [`notebooks/phase6_sql_analysis.py`](../notebooks/phase6_sql_analysis.py))  
**Final Answer Table:** [`reports/final_submission/Zippto_SQL_Answers.csv`](../reports/final_submission/Zippto_SQL_Answers.csv)  
**Date:** 25 December 2026  

All **SQL validation checks** and **every Q1–Q12 reconciliation assertion against `phase3_results_summary.json`** **PASSED 100%**. Zero raw files, Phase 2 CSVs, or Phase 3 outputs were modified.

---

## 1. SQL Workflow & Files Created

| File | Purpose |
|---|---|
| [`sql/01_create_tables.sql`](../sql/01_create_tables.sql) | Relational schema (11 tables) with PKs, FKs, CHECK constraints, and 7 query indexes |
| [`sql/02_data_validation.sql`](../sql/02_data_validation.sql) | Row counts, PK uniqueness, FK/integrity checks, and store-night calendar audit |
| [`sql/03_business_questions.sql`](../sql/03_business_questions.sql) | Official SQL answers for Q1–Q12 (headline Q12) |
| [`sql/04_experiment_analysis.sql`](../sql/04_experiment_analysis.sql) | Full 12-metric Q12 A/B test, city balance, pre-launch A/A, fee compliance, weekly lift |
| [`sql/05_additional_analysis.sql`](../sql/05_additional_analysis.sql) | Store-level night P&L (16 stores), hourly demand profile, promo usage, cancellations, descriptive customer overlap |
| [`notebooks/phase6_sql_analysis.py`](../notebooks/phase6_sql_analysis.py) | Reproducible runner executing all 5 SQL scripts, asserting Phase 3 matches, exporting CSV |

---

## 2. SQL Data Validation Summary (`sql/02_data_validation.sql`)

- **Tables loaded:** `customers` (`42,000`), `stores` (`28`), `riders` (`240`), `experiment_assignment` (`42,000`), `cost_rider_by_hour` (`24`), `cost_sheet` (`3` params), `cleaning_audit_metrics` (`6` audited metrics), `cleaned_delivered_orders` (`316,981`), `cleaned_cancelled_orders` (`8,661`), `cleaned_refunds` (`10,005`), `store_night_calendar` (`896`).
- **Duplicate primary key checks:** **0** duplicates across all 5 checked tables.
- **Referential & business integrity checks:** **0** issues across all 9 checks (missing stores, store-city mismatches, missing/mismatched rider costs, `discount > gmv`, unmatched refunds, refunds > parent GMV, non-night stores serving night orders, assigned users missing from customers).
- **Store-night calendar audit:** `896` rows (`16` night-enabled stores × `56` nights), calendar sum = recalculated sum = **`29,343`**, **`0`** mismatches, **`0`** zero-order store-nights, total fixed night store cost = **`₹2,060,800.00`**.

---

## 3. Official SQL Answers (Q1–Q12) & Phase 3 Reconciliation

| Q# | Question | Verified SQL Result | Matches Phase 3? |
|---|---|---|---|
| **Q1** | Total cleaned delivered orders (16w) | **316,981** (`2026-08-03 06:00:31` → `2026-11-22 23:59:33` IST) | Exact |
| **Q2** | Net GMV by city since launch (ranked) | #1 **Bengaluru:** ₹32,123,771.74 (`58,749`)<br>#2 **Mumbai:** ₹29,164,027.49 (`53,326`)<br>#3 **Gurugram:** ₹17,017,372.66 (`31,009`)<br>#4 **Hyderabad:** ₹16,815,852.52 (`30,642`) | Exact |
| **Q3** | Night order share since launch | **16.8904%** (`29,343` night / `173,726` total; `144,383` day) | Exact |
| **Q4** | AOV (gross GMV): Night vs Day | **Night:** ₹475.08 \| **Day:** ₹575.30 | Exact |
| **Q5** | On-time delivery % *(different SLAs!)* | **Night:** 80.31% (`23,566 / 29,343`, **15-min SLA**)<br>**Day:** 66.58% (`96,136 / 144,383`, **10-min SLA**) | Exact *(see caveat)* |
| **Q6** | Contribution margin: Night vs Day | **Night:** Var CM **₹1,429,286.57** (**₹48.71/ord**) − Fixed **₹2,060,800.00** = **−₹631,513.43** (**−₹21.52/ord**)<br>**Day:** **₹14,030,313.76** (**₹97.17/ord**) | Exact |
| **Q7** | Most negative city (night CM/ord) | **Hyderabad: −₹52.14/ord** (total −₹263,896.17)<br>Gurugram: −₹50.65 (total −₹265,379.95); Mumbai: −₹9.41; Bengaluru: −₹1.77 | Exact |
| **Q8** | Night repeat customer rate | **85.7159%** (`7,687` with ≥2 / `8,968` with ≥1 night order SL) | Exact |
| **Q9** | Refund rate % *(parent-attributed)* | **Night:** 2.7188% (`₹378,998.28 / ₹13,940,154.26`)<br>**Day:** 1.8104% (`₹1,503,782.75 / ₹83,063,651.18`) | Exact |
| **Q10** | Duplicate order rows removed | **3,685** non-test removed (**1,127** exact + **2,558** near-equiv.)<br>Raw duplicate `order_id` groups incl. **17** test groups = **3,702** | Exact *(audited)* |
| **Q11** | Raw order rows stamped in UTC | **102,224** (`source_system = 'legacy_pos'`, 100% ending in `'Z'`) | Exact *(audited)* |
| **Q12** | Free delivery vs Control (42,000 users) | **Free:** `0.746706` ord/usr (`15,754` ord; `21.5281%` conv)<br>**Control:** `0.650129` ord/usr (`13,589` ord; `21.1750%` conv)<br>**Lift:** **`+14.8550%`** | Exact |

**Q5 SLA Caveat:** Night orders have a **15-minute promised SLA** (avg delivered `12.51 min`), whereas Day orders have a **10-minute promised SLA** (avg delivered `9.12 min`). The raw on-time percentages (`80.31%` vs `66.58%`) are **not directly comparable** without accounting for the different SLAs.

**Q10 Distinction:** Duplicate *rows removed* (`3,685` non-test rows after excluding the 917 QA test rows) is distinct from raw duplicate `order_id` *groups* (`3,702`, which includes `17` duplicate groups inside QA test orders).

---

## 4. Full 12-Metric SQL Experiment Readout (`sql/04_experiment_analysis.sql`)

| Metric | `free_delivery` | `control` |
|---|---:|---:|
| 1. Assigned users | 21,098 | 20,902 |
| 2. Night orders | 15,754 | 13,589 |
| 3. Night-converting users | 4,542 | 4,426 |
| 4. Night conversion rate | 21.5281% | 21.1750% |
| 5. Night orders per assigned user | **0.746706** | **0.650129** |
| 6. Night orders per converting user | 3.4685 | 3.0703 |
| 7. Night GMV per assigned user | ₹355.09 | ₹308.51 |
| 8. Customer-level night AOV (converters) | ₹473.89 | ₹474.34 |
| 9. Variable CM per assigned user | **₹27.82** | **₹40.30** |
| 10. Variable CM per night order | ₹37.26 | ₹61.99 |
| 11. Daytime orders per assigned user | 3.4539 | 3.4213 |
| 12. Total orders (night + day) per assigned user | 4.2006 | 4.0714 |

- **City balance:** Bengaluru `50.47%`, Mumbai `50.53%`, Gurugram `49.54%`, Hyderabad `49.97%` free-delivery share.
- **Pre-launch A/A (all pre-launch orders):** `3.4076` vs `3.4141` orders/user (`71,893` vs `71,362`).
- **Delivery-fee compliance:** `100%` paid `₹0.0` (`free_delivery`) and `100%` paid `₹25.0` (`control`).
- **Exploratory weekly lift (Wk 1 → Wk 8):** `+36.57%` → `+27.19%` → `+12.05%` → `+14.42%` → `+10.19%` → `+12.51%` → `+7.47%` → `−0.03%`.

---

## 5. Additional SQL Insights (`sql/05_additional_analysis.sql`)

- **Store-level night P&L (`ADD_STORE_NIGHT_PNL`):** Across all 16 night-enabled stores (`56` nights each, `₹128,800` fixed cost/store), **only 1 store (`SBEN01`, Bengaluru)** is slightly profitable at night under blended fees (`2,588` orders, `46.21/night`, **`+₹636.62` net CM**, **`+₹0.25/order`**). The worst store is `SHYD02` (Hyderabad: `1,240` orders, `22.14/night`, **`−₹54.05/order`**).
- **Hourly demand taper (`ADD_HOURLY_PROFILE`):** Night orders fall steeply after midnight (`00:00`: `12,281`, `01:00`: `8,796`, `02:00`: `5,303`, `03:00`: `2,963`). Zero orders occurred during `04:00–05:59 IST`.
- **Promo breakdown (`ADD_PROMO_BREAKDOWN`):** Night `NIGHT15` used on `5,317` orders (avg discount `₹59.82`); Day `SAVE15` used on `25,832` orders (avg discount `₹65.54`).
- **Descriptive overlap (`ADD_CUSTOMER_OVERLAP_DESCRIPTIVE`):** `86.31%` of night buyers (`7,740 / 8,968`) vs `86.62%` of non-night buyers (`28,612 / 33,032`) ordered during the daytime *(observational only)*.
