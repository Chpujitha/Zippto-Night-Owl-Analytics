# ZIPPTO – NIGHT OWL ANALYTICS

## Complete Competition Report

---

## A. Cover Page

| Field | Details |
|---|---|
| **Project Title** | **Zippto – Night Owl Analytics** |
| **Competition** | India AI Open – Round 2 |
| **Project Category** | Data Analytics and Business Intelligence |
| **Prepared By** | Pujitha Chittiboyina |
| **Report Date** | 25 December 2026 *(actual generation date; update only if final submission occurs on 27 December 2026)* |
| **Dataset Version** | Zippto Night Owl dataset (`v1.1`, 16 weeks: 3 August 2026 – 22 November 2026 IST) |
| **Primary Evidence Files** | `data/processed/cleaning_summary.json`, `data/processed/phase3_*.csv`, `data/processed/phase3_results_summary.json`, `docs/phase2_*.md`, `docs/phase3_*.md`, `dashboard/app.py` |

> **Scope & Integrity Statement:** Every figure in this report comes directly from the project's validated Phase 2 and Phase 3 output files. No raw datasets, cleaned tables, analysis scripts, or dashboard calculations were modified during report preparation.

---

## B. Executive Summary

Zippto is a 10-minute grocery delivery service operating across four Indian cities: **Bengaluru**, **Mumbai**, **Gurugram**, and **Hyderabad**. On **28 September 2026 (00:00 IST)**, Zippto launched a **midnight-to-4 AM (00:00–03:59 IST)** delivery service across 16 night-enabled dark stores (4 per city) alongside a randomized **free night delivery** experiment involving all **42,000** registered customers.

Across 16 weeks of raw transaction logs (**340,249** rows in `orders.csv`), rigorous data cleaning removed **917** QA test rows and **3,685** non-test duplicate rows, converted **102,224** UTC timestamps to IST, standardized **13** city spelling variants into **4** canonical cities, and linked **10,005** negative-GMV refund records back to their parent orders. The resulting clean production dataset contains **316,981** delivered orders (**173,726** post-launch: **29,343** night and **144,383** day).

### Main Business Findings

1. **Real Demand & Strong Repeat Loyalty:** Night orders account for **16.89%** of all post-launch deliveries (**29,343 / 173,726**), and **85.72%** of night buyers (**7,687 / 8,968**) placed 2 or more night orders since launch.
2. **Positive Variable Margin, Negative Fully Allocated Margin:** Night delivery generates approximately **+₹48.71** in variable contribution margin per order *before* fixed store costs (`₹14,29,286.57` total). However, after allocating **₹20,60,800.00** in fixed night-store operating costs (**896** eligible store-nights × **₹2,300**), the **official** fully allocated night contribution margin drops to **−₹631,513.43 (−₹21.52 per order)**, compared with **+₹97.17 per order** during daytime (**+₹1,40,30,313.76** total). *(Supplemental non-official refund-adjusted sensitivity subtracting `0.22 × refunds`: **−₹714,893.05** [−₹24.36 per order].)*
3. **Why Order Growth Alone Does Not Equal Profitability:** Two forces drive the loss — **low night order density in Gurugram and Hyderabad** (which spread the same **₹5,15,200** city fixed store cost across roughly half the volume of Bengaluru and Mumbai) and the **free night delivery subsidy** (which increased order volume by **+14.85%** overall but waived the ₹25 delivery fee, cutting variable contribution margin by **₹12.48 per assigned user**).
4. **Recommended Business Decision — MODIFY:** Zippto should **stop permanent free night delivery** and **avoid city-wide scaling**, while **selectively continuing and optimizing night operations** — prioritizing higher-density cities (Bengaluru and Mumbai) and reviewing store footprint, hours, and cost structure in Gurugram and Hyderabad.

---

## C. M1 – Data Quality and Cleaning

### 1. Raw Dataset Overview

All raw inputs reside untouched inside `data/raw/Zippto-Dataset.zip` (`9,098,609` bytes; SHA-256 verified identical before and after Phase 2: `51695f151f550dbf3268389acac242c2fae7973002977125c353b34df342946e`):

| File (Inside ZIP) | Rows | Columns | Role |
|---|---:|---:|---|
| `orders.csv` | 340,249 | 15 | Transactions: delivered, cancelled, QA test rows, negative-GMV refunds |
| `customers.csv` | 42,000 | 3 | Registered customer dimension (`customer_id`, `city`, `signup_date`) |
| `experiment_assignment.csv` | 42,000 | 3 | Random A/B group (`free_delivery` / `control`), assigned `2026-09-28` |
| `riders.csv` | 240 | 2 | Rider dimension (60 riders per city) |
| `stores.csv` | 28 | 3 | Dark-store dimension (7 per city: 4 `night_enabled=True`, 3 `False`) |
| `cost_rider_by_hour.csv` | 24 | 2 | Rider payout cost per order by IST hour (`₹58` / `₹42` / `₹34`) |
| `cost_sheet.json` | 4 keys | — | Gross margin (`22%`), packaging (`₹7`), night store fixed cost (`₹2,300`) |
| `questions.md`, `README.md` | — | — | Competition definitions and dataset overview (`v1.1`) |

### 2. Data Quality Issues Identified & Resolution Summary

| Issue | Raw Scope | Cleaning Rule Applied (Phase 2) | Remaining After Cleaning |
|---|---|---|---|
| **QA test orders** | **917** rows (`is_test==True`, 100% matching `C_TEST_QA`; `886` delivered, `31` cancelled) | Excluded before production deduplication | **0** |
| **Duplicate `order_id`s** | **3,702** raw duplicate `order_id` groups incl. test (`1,133` exact + `2,569` near-equiv.) | Removed **3,685** non-test duplicates (`1,127` exact + `2,558` near-equiv.); **17** test dup IDs (`6` exact + `11` near) removed earlier with QA rows | **0** (`duplicate_review.csv`: 0 rows) |
| **City spelling inconsistencies** | **13** variants (`'bengaluru '`, `'Bangalore'`, `'BLR'`, `'Bombay'`, `'mumbai'`, `'Gurgaon'`, `'gurugram'`, `'hyderabad '`, `'Hyd'`); **102,359** rows mismatched `stores.city` | Standardized using `stores.csv` (confirmed 100% consistent with `riders.city` and non-test `customers.city`); original preserved in `city_raw` | **0** unresolved (4 canonical cities) |
| **Mixed UTC / IST timestamps** | **102,224** `legacy_pos` rows (UTC, trailing `Z`) + **238,025** `app` rows (IST) | Verified on 1,547/1,547 duplicate pairs (`app − legacy_pos = +05:30:00` exactly). Converted `legacy_pos` UTC→IST; kept `app` in IST | **0** invalid timestamps |
| **Refund `-R` key & 6-hr lag** | **10,128** raw refund rows (**10,005** unique) ending in `-R`, stamped **+6.0 hrs** after parent order | Stripped `-R` to create `base_order_id`; matched **10,005/10,005** to parent delivered orders; inherited parent IST/night-day/launch flags | **0** unmatched (`unmatched_refunds.csv`: 0 rows) |
| **Expected nulls** | `promo_code`: `280,899` nulls (= `discount == 0`); `delivered_minutes`: `18,921` nulls (= cancelled + refunded) | Preserved logically; **0** nulls across all 17 critical columns in `cleaned_delivered_orders.csv` | Expected only |
| **Negative GMV values** | **10,128** rows (`−₹3,166.67` to `−₹24.55`) — 100% `REFUNDED` | Kept in separate `cleaned_refunds.csv` preserving negative GMV; **0** negative GMV in delivered orders | By design |

### 3. Duplicate Distinction (Important Transparency Note)

- **3,685 non-test duplicate rows removed** during Phase 2 deduplication (`1,127` exact raw duplicates + `2,558` near-equivalent duplicates: `1,015` differing in city spelling only, `774` in timezone/format only, and `769` in both). All business fields agreed after standardization.
- **3,702 raw duplicate `order_id` groups (extra rows)** exist in the untouched `orders.csv` when the **17** duplicate QA test `order_id` groups (`6` exact + `11` near) are included.
- Rather than blindly calling `drop_duplicates()` or trusting one source system, equivalent pairs were resolved deterministically by preferring a row whose `city_raw` already matched `stores.city`, then earliest `raw_row_id`.

### 4. Why Parent Order Timestamps Were Used for Refunds

Every cleaned refund row (**10,005 / 10,005**) carries an `order_id` ending in `-R` and is timestamped **exactly 6.0 hours after** its parent `DELIVERED` order. Classifying refunds using their own timestamp instead of their parent order's timestamp would have:

- Misclassified **4,303** refunds across the **night/day boundary** (e.g., a 01:00 IST night order refunded at 07:00 IST appearing as a day refund), and
- Misclassified **33** refunds across the **launch boundary** (`2026-09-28 00:00 IST`).

Linking refunds via `base_order_id` and inheriting the parent order's IST timestamp, city, night/day flag, and launch flag eliminates this distortion.

### 5. Cost Joins, Store-Night Calendar & Row Accounting

- **Rider cost join:** Joined `cost_rider_by_hour.csv` on `order_hour_ist` (`0–3`: ₹58, `4–5` & `22–23`: ₹42, `6–21`: ₹34) — **316,981 / 316,981** matched (`0` missing).
- **Packaging cost:** Joined constant **₹7.00/order** from `cost_sheet.json`.
- **Store-night calendar (`store_night_calendar.csv`):** Complete cross-join of **16** `night_enabled == True` stores × **56** nights (`2026-09-28` to `2026-11-22` IST) = **896** unique store-nights (**0** mismatches vs independent Phase 3 recalculation; **0** zero-order store-nights observed; min `10`, median `31.0`, max `66` orders/store-night).

| Pipeline Stage | Row Count |
|---|---:|
| Raw `orders.csv` rows | **340,249** |
| − QA test rows excluded (`is_test == True`) | −917 |
| = Production rows before deduplication | 339,332 |
| − Non-test duplicate rows removed (`1,127` exact + `2,558` near-equiv.) | −3,685 |
| − Unresolved duplicate conflicts (`duplicate_review.csv`) | −0 |
| = Clean unique production rows | **335,647** |
| → `cleaned_delivered_orders.csv` | **316,981** |
| → `cleaned_cancelled_orders.csv` | **8,661** |
| → `cleaned_refunds.csv` | **10,005** |
| **Reconciliation Check** | **340,249 (Exact Match)** |

All **27 / 27** automated Phase 2 validation assertions passed (documented in `docs/phase2_validation_report.md`).

---

## D. M2 – Unit Economics

### 1. Exact Contribution Margin Methodology (`cost_sheet.json` & Phase 3)

| Component | Definition / Formula |
|---|---|
| **1. Gross Merchandise Value (GMV)** | Total basket value of delivered goods (`delivered.gmv`, in ₹) |
| **2. Discounts** | Promotional discount applied (`delivered.discount`, in ₹) |
| **3. Delivery Fee** | Fee charged to customer (`₹0`, `₹15`, or `₹25`) |
| **4. Net Revenue (Official)** | `0.22 × (GMV − discount) + delivery_fee` |
| **5. Rider Cost** | Hourly payout matched on `order_hour_ist` (`₹58` night; `₹42` shoulder; `₹34` day) |
| **6. Packaging Cost** | `₹7.00` per delivered order |
| **7. Variable Contribution Margin** | `Net Revenue − Rider Cost − Packaging Cost` |
| **8. Fixed Night-Store Operating Cost** | `₹2,300 × eligible store-nights` (`896 × ₹2,300 = ₹20,60,800` total; `224 × ₹2,300 = ₹5,15,200` per city) |
| **9. Fully Allocated Night CM** | `Variable CM − Fixed Night-Store Operating Cost` *(divided by delivered orders for CM/order)* |

### 2. Night vs Day Unit Economics (Since Launch: 28 Sep – 22 Nov 2026 IST)

| Line Item | Night (`00:00–03:59 IST`) | Day (`04:00–23:59 IST`) | Total Since Launch |
|---|---:|---:|---:|
| Delivered orders | 29,343 | 144,383 | 173,726 |
| Gross GMV | ₹1,39,40,154.26 | ₹8,30,63,651.18 | ₹9,70,03,805.44 |
| Linked refunds (parent-attributed) | −₹3,78,998.28 | −₹15,03,782.75 | −₹18,82,781.03 |
| Net GMV | ₹1,35,61,155.98 | ₹8,15,59,868.43 | ₹9,51,21,024.41 |
| Discounts | ₹3,18,078.94 | ₹16,93,106.82 | ₹20,11,185.76 |
| Delivery fees collected | ₹3,39,725.00 | ₹21,65,745.00 | ₹25,05,470.00 |
| **Net revenue** | **₹33,36,581.57** | **₹2,00,67,264.76** | **₹2,34,03,846.33** |
| − Rider cost | ₹17,01,894.00 (`₹58.00/ord`) | ₹50,26,270.00 (`₹34.81/ord`) | ₹67,28,164.00 |
| − Packaging cost (`₹7.00/ord`) | ₹2,05,401.00 | ₹10,10,681.00 | ₹12,16,082.00 |
| **= Variable CM (before fixed store cost)** | **+₹14,29,286.57 (+₹48.71/ord)** | **+₹1,40,30,313.76 (+₹97.17/ord)** | **+₹1,54,59,600.33 (+₹88.99/ord)** |
| − Fixed night store cost (`896 × ₹2,300`) | ₹20,60,800.00 (`₹70.23/ord`) | ₹0.00 | ₹20,60,800.00 |
| **= Fully allocated CM (Official)** | **−₹6,31,513.43 (−₹21.52/ord)** | **+₹1,40,30,313.76 (+₹97.17/ord)** | **+₹1,33,98,800.33 (+₹77.13/ord)** |
| *Sensitivity: Refund-adj. CM (`−0.22 × refunds`)* | *−₹7,14,893.05 (−₹24.36/ord)* | *+₹1,36,99,481.55 (+₹94.88/ord)* | *+₹1,29,84,588.50 (+₹74.74/ord)* |

### 3. Four-City Night Profitability Comparison

Each city operates **4 night-enabled stores × 56 nights = 224 store-nights** (**₹5,15,200.00** fixed store cost per city):

| City | Night Orders | Avg Ord / Store-Night | Night Gross GMV | Net Revenue | Rider Cost | Pkg. Cost | Fixed Store Cost | Variable CM | Fixed Cost / Ord | Fully Alloc. CM | CM / Order |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Bengaluru** | 10,070 | 44.96 | ₹48,06,626.25 | ₹11,51,934.28 | ₹5,84,060 | ₹70,490 | ₹5,15,200 | +₹4,97,384.28 | ₹51.16 | −₹17,815.72 | **−₹1.77** |
| **Mumbai** | 8,973 | 40.06 | ₹42,43,680.65 | ₹10,14,023.42 | ₹5,20,434 | ₹62,811 | ₹5,15,200 | +₹4,30,778.42 | ₹57.42 | −₹84,421.58 | **−₹9.41** |
| **Gurugram** | 5,239 | 23.39 | ₹24,69,618.56 | ₹5,90,355.05 | ₹3,03,862 | ₹36,673 | ₹5,15,200 | +₹2,49,820.05 | ₹98.34 | −₹2,65,379.95 | **−₹50.65** |
| **Hyderabad** | 5,061 | 22.59 | ₹24,20,228.80 | ₹5,80,268.83 | ₹2,93,538 | ₹35,427 | ₹5,15,200 | +₹2,51,303.83 | ₹101.80 | −₹2,63,896.17 | **−₹52.14** |
| **Total** | **29,343** | **32.75** | **₹1,39,40,154.26** | **₹33,36,581.57** | **₹17,01,894** | **₹2,05,401** | **₹20,60,800** | **+₹14,29,286.57** | **₹70.23** | **−₹6,31,513.43** | **−₹21.52** |

**Total Loss vs Per-Order Loss:**
- **Hyderabad** has the **worst per-order night contribution margin (−₹52.14 / order)** because its **5,061** night orders carry the highest fixed cost per order (**₹101.80**).
- **Gurugram** has a slightly larger **total night contribution loss (−₹2,65,379.95 vs −₹2,63,896.17)** because its variable CM per order (**+₹47.68**) is **₹1.97 lower** than Hyderabad's (**+₹49.65**), even though spreading fixed costs across **5,239** orders leaves Gurugram slightly better per order (**−₹50.65**).

### 4. Store-Night Break-Even Calculation & Assumptions

$$\text{Break-even orders per store-night} = \frac{\text{Fixed Night Store Cost}}{\text{Blended Variable CM per Night Order}} = \frac{₹2,300.00}{₹48.71} \approx \mathbf{47.22\text{ orders / store-night}}$$

- **Observed blended average:** **32.75** orders/store-night (`29,343 / 896`) — about **14.5 orders/store-night short** of overall break-even under current blended order mix (which includes 53.7% free-delivery orders).
- **Key assumptions:** Assumes constant variable CM per order (`+₹48.71`), fixed cost of `₹2,300` per store-night independent of order volume, and excludes corporate overhead, marketing, customer support, and payment gateway fees not present in `cost_sheet.json`.
- **Important scope boundary:** No validated city-specific fee-change demand model exists in the project outputs; therefore, this report does **not** claim that any specific city would automatically become profitable under a `₹25` delivery fee.

---

## E. M3 – Answers to All 12 Business Questions

All answers were calculated in `notebooks/phase3_analysis.py` (Pandas) and independently cross-validated in memory with SQLite SQL and pure Python `csv` (`100%` exact match). *(No standalone `.sql` files are currently committed inside `sql/`.)*

| Q# | Business Question | Final Answer | Definition / Calculation | Business Interpretation |
|---|---|---|---|---|
| **Q1** | Cleaned delivered orders (all 16 weeks) | **316,981** | `COUNT(DISTINCT order_id)` on deduplicated non-test `DELIVERED` rows (`2026-08-03` – `2026-11-22` IST) | Establishes the verified baseline after removing QA test orders, duplicates, cancellations, and refunds. |
| **Q2** | Net GMV by city since launch (ranked) | **#1 Bengaluru:** ₹32,123,771.74 (`58,749` ord)<br>**#2 Mumbai:** ₹29,164,027.49 (`53,326` ord)<br>**#3 Gurugram:** ₹17,017,372.66 (`31,009` ord)<br>**#4 Hyderabad:** ₹16,815,852.52 (`30,642` ord) | `SUM(delivered.gmv) − SUM(ABS(refund.gmv))` since `2026-09-28 00:00 IST` (refunds parent-attributed) | Bengaluru & Mumbai generate **64.4%** of total post-launch net GMV (`₹9,51,21,024.41`). |
| **Q3** | Night share of orders since launch (%) | **16.89%** | `(29,343 night ÷ 173,726 total delivered SL) × 100` | Meaningful demand — nearly 1 in 6 orders arrives between midnight and 4 AM IST. |
| **Q4** | Average order value (gross GMV): night vs day | **Night: ₹475.08** \| **Day: ₹575.30** | `SUM(gmv) ÷ COUNT(DISTINCT order_id)` since launch | Night baskets are **₹100.22 (−17.4%) smaller**, reducing gross goods margin per order. |
| **Q5** | On-time delivery % (`delivered <= promised`) | **Night: 80.31%** \| **Day: 66.58%** | Night: `23,566 / 29,343` (15m SLA); Day: `96,136 / 144,383` (10m SLA) | **Caveat:** Different promised SLAs mean raw % values are **not directly comparable**. |
| **Q6** | Contribution margin / order (official) | **Night: −₹21.52** \| **Day: +₹97.17** | `(0.22×(GMV−disc)+fee − rider − ₹7 − fixed store cost) ÷ orders` | Night earns `+₹48.71` variable CM/ord but fixed store costs (`₹70.23/ord`) push net CM negative. |
| **Q7** | Most negative city (night CM / order) | **Hyderabad (−₹52.14 / order)** | Q6 formula per city using `224` store-nights (`₹5,15,200`) | Lowest night order density drives fixed cost to `₹101.80/ord` (vs `₹51.16` in Bengaluru). |
| **Q8** | Night repeat rate | **85.72%** | `(7,687 customers with ≥2 night orders ÷ 8,968 with ≥1) × 100` | Strong habit formation among night-delivery adopters. |
| **Q9** | Refund rate (% of gross GMV) | **Night: 2.72%** \| **Day: 1.81%** | `SUM(ABS(refund.gmv)) ÷ SUM(delivered.gmv) × 100` (parent-attributed) | Night refunds run **+0.91 pp (~50% relatively) higher** than day; warrants root-cause audit. |
| **Q10** | Duplicate order rows removed | **3,685 non-test duplicate rows removed** *(raw incl. test = **3,702**)* | Phase 2 audit (`1,127` exact + `2,558` near-equiv. non-test; `17` test dup IDs excluded with QA rows) | Demonstrates thorough deduplication covering both exact and UTC/city-spelling near-duplicates. |
| **Q11** | Raw rows with timestamps in UTC | **102,224** | Raw `orders.csv` rows with `source_system == 'legacy_pos'` (100% end with `'Z'`) | Confirms 30.0% of raw logs required UTC→IST conversion before defining night hours. |
| **Q12** | Experiment: night orders / assigned user & lift | **free_delivery: 0.7467** \| **control: 0.6501**<br>**Lift: +14.85%** | `15,754 / 21,098` vs `13,589 / 20,902` (all 42,000 assigned users in denominator) | Statistically significant volume lift, but unprofitable (−₹12.48 var. CM/user). |

---

## F. M4 – Experiment Readout (Free Night Delivery A/B Test)

### 1. Experiment Design & Randomization Integrity

- **Treatment (`free_delivery`):** **21,098** assigned users (`₹0.00` night delivery fee; **100%** compliance across all `15,754` night orders).
- **Control (`control`):** **20,902** assigned users (`₹25.00` night delivery fee; **100%** compliance across all `13,589` night orders).
- **Total assigned population:** **42,000** mutually exclusive customers (`0` duplicates; all assigned on `2026-09-28`).
- **City balance check:** Chi-square = `2.406`, `df = 3`, **`p = 0.492`** — balanced across all four cities.
- **Pre-launch A/A check (all pre-launch delivered orders before `2026-09-28 00:00 IST`):** `free_delivery = 3.4076` vs `control = 3.4141` orders/user (`143,255` total: `0` night, `143,255` day; diff `−0.0065`, 95% CI `[-0.0648, +0.0517]`, **`p = 0.826`**) — confirms no pre-existing bias.

### 2. Core Intention-to-Treat & Customer-Level Results

| Metric | `free_delivery` | `control` | Diff / Lift | 95% CI | Test & p-value |
|---|---:|---:|---:|---|---|
| Night orders *(descriptive)* | 15,754 | 13,589 | +2,165 | — | — |
| **Night orders / assigned user (ITT, n=42,000)** | **0.7467** | **0.6501** | **+0.0966 (+14.85%)** | Diff `[+0.0670, +0.1262]`<br>Lift `[+9.99%, +19.72%]` | Welch `p = 1.66e-10`<br>MW `p = 0.0160` |
| **Night conversion % (`≥1` night order, ITT)** | **21.53%** (`4,542`) | **21.18%** (`4,426`) | +0.35 pp | `[-0.43 pp, +1.14 pp]` | 2-prop z `p = 0.377` *(n.s.)* |
| **Night orders / converter *(conditional)*** | **3.4685** | **3.0703** | **+0.3982 (+12.97%)** | `[+0.3291, +0.4674]` | Welch `p = 2.17e-29` |
| **Night GMV / assigned user (ITT, n=42,000)** | **₹355.09** | **₹308.51** | **+₹46.57 (+15.10%)** | `[+₹32.03, +₹61.11]` | Welch `p = 3.47e-10` |
| **Customer-level night AOV *(cond. `≥1` ord)*** | **₹473.89** (`n=4,542`) | **₹474.34** (`n=4,426`) | −₹0.45 (−0.09%) | `[-₹6.45, +₹5.56]` | Welch `p = 0.884` *(n.s.)* |
| *Order-level night AOV (descriptive only)* | *₹475.54 (`15,754` ord)* | *₹474.54 (`13,589` ord)* | *+₹0.99 (+0.21%)* | *`[-₹4.19, +₹6.18]`* | *`p = 0.707` (ignores clustering)* |
| **Variable CM / assigned user (ITT, n=42,000)** | **₹27.82** | **₹40.30** | **−₹12.48 (−30.96%)** | `[-₹14.16, -₹10.80]` | Welch **`p = 5.50e-48`** |
| Variable CM / night order *(descriptive)* | ₹37.26 | ₹61.99 | −₹24.73 | — | — |

**Conversion vs Frequency:** Free night delivery did **not** significantly grow the pool of night buyers (`21.53%` vs `21.18%`, `p = 0.377`) or change customer-level basket size (`₹473.89` vs `₹474.34`, `p = 0.884`). Almost all of the **+14.85%** order lift came from higher **order frequency among existing night converters** (`3.47` vs `3.07` orders/buyer, `+12.97%`, `p = 2.17e-29`). Meanwhile, waiving `₹25` per order reduced variable CM per assigned user by **₹12.48** (**−30.96%**, `p = 5.50e-48`).

*(Zero-order handling for customer-level AOV: the `16,556` free-delivery and `16,476` control users with zero night orders are excluded from conditional AOV because `GMV / 0` is undefined; they are included as `₹0` in `Night GMV / assigned user`.)*

### 3. Weekly Promotional Lift (Exploratory, All 42,000 Users Each Week)

| Post-Launch Week | Dates (IST) | Free Ord/Usr | Ctrl Ord/Usr | Abs Diff | 95% CI (Diff) | Lift % | Welch p *(unadj.)* |
|---:|---|---:|---:|---:|---|---:|---:|
| Week 1 (W9) | `2026-09-28` – `2026-10-04` | 0.1084 | 0.0794 | **+0.0290** | `[+0.0222, +0.0358]` | **+36.57%** | `5.61e-17` |
| Week 2 (W10) | `2026-10-05` – `2026-10-11` | 0.1003 | 0.0789 | **+0.0214** | `[+0.0149, +0.0280]` | **+27.19%** | `1.31e-10` |
| Week 3 (W11) | `2026-10-12` – `2026-10-18` | 0.0954 | 0.0851 | **+0.0103** | `[+0.0037, +0.0169]` | **+12.05%** | `0.0023` |
| Week 4 (W12) | `2026-10-19` – `2026-10-25` | 0.0904 | 0.0790 | **+0.0114** | `[+0.0051, +0.0177]` | **+14.42%** | `0.00038` |
| Week 5 (W13) | `2026-10-26` – `2026-11-01` | 0.0883 | 0.0801 | **+0.0082** | `[+0.0019, +0.0145]` | **+10.19%** | `0.0112` |
| Week 6 (W14) | `2026-11-02` – `2026-11-08` | 0.0917 | 0.0815 | **+0.0102** | `[+0.0038, +0.0166]` | **+12.51%** | `0.0017` |
| Week 7 (W15) | `2026-11-09` – `2026-11-15` | 0.0880 | 0.0819 | **+0.0061** | `[-0.0003, +0.0125]` | +7.47% | `0.0620` |
| Week 8 (W16) | `2026-11-16` – `2026-11-22` | 0.0842 | 0.0843 | **−0.0000** | `[-0.0063, +0.0063]` | −0.03% | `0.994` |

*Exploratory & multiple-comparisons note:* These 8 weekly comparisons are **exploratory** and show **unadjusted** p-values; evaluating 8 separate weekly tests increases the risk of false positives (multiple comparisons). Nevertheless, the overall trajectory declines clearly from `+36.57%` to `−0.03%` (indicative OLS slope across the 8 weekly points: `−0.0034` orders/user/week, `r = −0.908`, `p = 0.0018`), crossing zero in Weeks 7–8. This pattern is *consistent with* a fading promotional effect, though 8 weeks alone cannot definitively prove the exact underlying mechanism or long-run steady state.

### 4. Causal ITT Daytime Impact Check (All 42,000 Assigned Users)

| Metric | `free_delivery` | `control` | Abs Diff | % Lift | 95% CI (Diff) | p-value |
|---|---:|---:|---:|---:|---|---:|
| Daytime orders / assigned user (ITT) | 3.4539 | 3.4213 | +0.0326 | +0.95% | `[-0.0260, +0.0912]` | `0.275` *(MW `0.919`)* |
| Daytime conversion % (`≥1` day ord, ITT) | 86.57% (`18,265`) | 86.53% (`18,087`) | +0.04 pp | +0.05% | `[-0.61 pp, +0.69 pp]` | `0.905` |
| Daytime GMV / assigned user (ITT) | ₹1,991.34 | ₹1,963.94 | +₹27.40 | +1.39% | `[-₹7.69, +₹62.48]` | `0.126` |
| Daytime orders / day converter *(cond.)* | 3.9897 | 3.9538 | +0.0359 | +0.91% | `[-0.0249, +0.0966]` | `0.247` |
| **Total orders (night + day) / user (ITT)** | **4.2006** (`88,625`) | **4.0714** (`85,101`) | **+0.1292** | **+3.17%** | `[+0.0635, +0.1949]` | **`0.000116`** |

**There was no statistically significant evidence that free night delivery reduced daytime ordering during the observed experiment period.** *(The lower 95% CI bound rules out daytime order losses worse than `−0.0260` orders/user, or `−0.77%`, and conversion losses worse than `−0.61 pp`, though small negative effects cannot be mathematically ruled out.)*

---

## G. M5 – Interactive Dashboard

An interactive 8-page Streamlit dashboard (`dashboard/app.py`) was built strictly on top of the read-only validated Phase 2/3 outputs in `data/processed/`, using Indian currency formatting (`₹`), high-contrast Plotly visuals, consistent **`ZIPPTO – NIGHT OWL ANALYTICS`** branding, and explicit SLA caveats next to every on-time comparison chart.

| Page # | Page Title | Purpose & Key Elements |
|---:|---|---|
| 1 | **Executive Overview** | 8 headline KPI cards, Night vs Day order/margin/refund/on-time charts, city orders & net GMV, SLA caveat, executive summary |
| 2 | **Business Performance** | Interactive city filter, 4-city summary table, 5 charts highlighting worst per-order city, Hyderabad vs Gurugram distinction |
| 3 | **Night vs Day Analysis** | Complete unit economics table, 5 comparison charts, SLA caveat, Variable vs Fully Allocated CM formula definitions |
| 4 | **City Profitability** | City-wise night P&L table, fully allocated CM/order bar chart, fixed-cost burden explanation, store-night calendar expander |
| 5 | **Experiment Analysis** | 42,000-user A/B test table, randomization/compliance notes, 5 charts incl. weekly lift with 95% CI ribbon, weekly table |
| 6 | **Customer Behaviour** | Night repeat rate, descriptive segmentation with cohort toggle (`42,000` vs active users), causal ITT daytime check |
| 7 | **Data Quality** | Row-accounting waterfall, duplicate & city-correction charts, timezone/refund lag notes, all 27 Phase 2 validation assertions |
| 8 | **Business Recommendations** | Strategic MODIFY verdict, 4 priority action cards, decision matrix, and explicit limitations |

**Verification:** All 8 pages, interactive filters, branding strings, SLA caveats, and numeric reconciliations passed automated headless testing via `streamlit.testing.v1.AppTest`.

> **Screenshot Note:** No screenshot image files (`.png`/`.jpg`) are currently saved in the project folder. After deploying or capturing screenshots from `streamlit run dashboard/app.py`, add actual screenshots with captions here before final portal submission.

---

## H. M6 – CFO Business Decision

**Recommended Decision: MODIFY — Stop Permanent Free Night Delivery and Optimize Night Operations Selectively.**

- **Do NOT scale night delivery city-wide right now:** Official night CM is **−₹631,513.43 (−₹21.52/order)** over 8 weeks *(non-official refund-adjusted sensitivity: **−₹714,893.05**, or **−₹24.36/order**)*.
- **Stop permanent `₹0` free night delivery:** It reduced variable CM by **−₹12.48 per assigned user** (`p = 5.50e-48`) while weekly lift faded from `+36.57%` to `−0.03%`.
- **Do NOT shut down night delivery completely:** Demand is real (`16.89%` share), sticky (`85.72%` repeat), incremental (no statistically significant daytime cannibalization), and variable-margin positive (`+₹48.71/order` across all 4 cities).
- **Differentiate by city:** Retain and optimize operations in higher-density **Bengaluru** (`−₹1.77/ord`) and **Mumbai** (`−₹9.41/ord`). Audit store count, operating hours, and local demand in **Gurugram** (`−₹50.65/ord`, `−₹2,65,380` total loss) and **Hyderabad** (`−₹52.14/ord`, `−₹2,63,896` total loss).
- **Key risks & assumptions:** Testing alternative fee structures (e.g., ₹10–₹15 or MOV thresholds) carries demand-elasticity risk and must be validated in a new controlled test; closing underperforming night stores risks customer churn among repeat night buyers.

---

## I. M7 – AI Judgment

A full standalone report is provided in `reports/final_submission/Zippto_AI_Judgment_Report.md`. Key highlights:

- **AI tools used:** **ChatGPT** (project planning, prompt preparation, analytical review, and documentation assistance) and **Google Antigravity** (agentic coding and analysis assistant inside the local workspace).
- **AI-assisted tasks:** Code scaffolding for read-only inspection (`phase1_inspection.py`), cleaning pipeline (`phase2_clean_data.py`), statistical analysis (`phase3_analysis.py`), Streamlit dashboard (`dashboard/`), and structured documentation.
- **Independent verification:** Raw ZIP SHA-256 hash checks, 27 automated Phase 2 assertions, independent in-memory SQLite cross-validation of Q1–Q12, and headless `AppTest` checks across all 8 dashboard pages.
- **Real AI mistakes caught & corrected (documented in project history):**
  1. **Duplicate classification bug (Phase 2):** The initial cleaning script checked `city` (already overwritten) instead of `city_raw`, misclassifying city-spelling near-duplicates as exact duplicates (`2,142` exact / `1,543` near instead of true `1,127` exact / `2,558` near). Caught against Phase 1 counts, fixed to compare `city_raw` and `created_at_raw`, and re-verified (`1,127 + 6 = 1,133`).
  2. **Manual table typo (Phase 3):** An initial summary table in `docs/phase3_results.md` had mistyped city `Total`/`Day` order counts (e.g., Bengaluru `58,979` vs true `58,749`), caught by independent SQLite cross-validation and corrected.
  3. **Statistical framing improvements (Phase 3 Review):** Replaced descriptive-only cannibalization reasoning with causal ITT analysis across all 42,000 users; moved AOV hypothesis testing from order-level to customer-level; corrected the pre-launch A/A label; and tempered weekly novelty wording after adding 95% CIs.
- **All 3 real AI mistakes preserved in full** inside `Zippto_AI_Judgment_Report.md`. Review any personal wording preferences before final upload.

---

## J. Limitations and Future Improvements

1. **Eight-week post-launch window:** Data ends on 22 November 2026 (Week 16), right as weekly lift crossed zero; longer-term holdout data is needed to assess steady-state retention and demand.
2. **Weekly comparison limitations:** Exploratory weekly tests carry multiple-comparison risk and examine aggregated weekly points rather than a longitudinal customer-level model.
3. **Promotion economics:** Only **₹0 vs ₹25** delivery fees were tested; intermediate fees and minimum-order-value waiver thresholds remain untested.
4. **Fixed-cost allocation assumptions:** The ₹2,300/store-night cost is applied equally to all 16 night-enabled stores without city-specific rent/staffing differences or corporate overhead, marketing, support, or payment-gateway fees.
5. **Different promised delivery SLAs:** Night (15-min SLA) and Day (10-min SLA) are not directly comparable on raw on-time %.
6. **Future improvements:** Build a city/store-level P&L optimization model, run a multi-tier fee/MOV A/B test, investigate the higher night refund rate (`2.72%` vs `1.81%`), add standalone SQL scripts in `sql/` if required by judges, and deploy the Streamlit app to a public URL.

---

## K. Conclusion

Zippto's midnight-to-4 AM service has validated customer demand (`29,343` orders, `16.89%` share, `85.72%` repeat rate) and healthy direct order economics (`+₹48.71` variable CM/order). However, permanent free night delivery destroys variable margin (`−₹12.48/user`) with a fading lift, and flat fixed store costs (`₹2,300/store-night`) turn low-volume cities (**Gurugram** and **Hyderabad**) deeply unprofitable. Zippto should **stop permanent free night delivery**, **focus night operations on high-density cities (Bengaluru and Mumbai)**, **right-size store coverage in Gurugram and Hyderabad**, and **investigate night refund rates and daytime 10-min SLA reliability** before considering further expansion.
