# Phase 3: Business Analysis Results — Zippto Night Owl Analytics

All metrics below were calculated by [`notebooks/phase3_analysis.py`](../notebooks/phase3_analysis.py) using only the validated Phase 2 datasets in `data/processed/`, plus the untouched reference tables (`experiment_assignment.csv`, `customers.csv`, `cost_sheet.json`) and raw UTC check (`orders.csv` for Q11). All reconciliation checks passed.

---

## 1. Master Answer Table (All 12 Competition Questions)

| Q# | Business Question | Answer | Key Supporting Figures / Period |
|---|---|---|---|
| **Q1** | Cleaned delivered orders (all 16 weeks) | **316,981** | Distinct `order_id`s from `2026-08-03` to `2026-11-22` IST |
| **Q2** | Net GMV by city since launch (ranked) | **#1 Bengaluru:** ₹32,123,771.74<br>**#2 Mumbai:** ₹29,164,027.49<br>**#3 Gurugram:** ₹17,017,372.66<br>**#4 Hyderabad:** ₹16,815,852.52 | Total net GMV since launch = **₹95,121,024.41** (`₹97,003,805.44` gross − `₹1,882,781.03` refunds) |
| **Q3** | Night share of orders since launch (%) | **16.89%** | `29,343` night ÷ `173,726` total delivered orders since launch (`83.11%` day = `144,383`) |
| **Q4** | Average order value (gross GMV) | **Night: ₹475.08**<br>**Day: ₹575.30** | Night baskets are **₹100.22 (−17.4%) smaller** than day baskets |
| **Q5** | On-time delivery % (`delivered <= promised`) | **Night: 80.31%**<br>**Day: 66.58%** | Night: `23,566 / 29,343` (15-min SLA, avg 12.51 min)<br>Day: `96,136 / 144,383` (10-min SLA, avg 9.12 min) |
| **Q6** | Contribution margin per order (official formula) | **Night: −₹21.52**<br>**Day: +₹97.17** | Night total: **−₹631,513.43** (`29,343` orders; incl. `₹2,060,800` store cost)<br>Day total: **+₹14,030,313.76** (`144,383` orders) |
| **Q7** | Most negative city (night CM per order) | **Hyderabad (−₹52.14 / order)** | Total night loss: Hyderabad `−₹263,896`, Gurugram `−₹265,380` (`−₹50.65/order`), Mumbai `−₹84,422` (`−₹9.41/order`), Bengaluru `−₹17,816` (`−₹1.77/order`) |
| **Q8** | Night repeat rate (`>=2` / `>=1` night orders) | **85.72%** | `7,687` repeat night customers ÷ `8,968` total night customers since launch |
| **Q9** | Refund rate (abs refund GMV ÷ gross GMV) | **Night: 2.72%**<br>**Day: 1.81%** | Night: `₹378,998.28 / ₹13,940,154.26`<br>Day: `₹1,503,782.75 / ₹83,063,651.18` *(parent-attributed!)* |
| **Q10** | Duplicate order rows removed | **3,685 non-test duplicate rows removed**<br>*(Raw total incl. test = **3,702**)* | `1,127` exact + `2,558` near-equivalent non-test removed in dedup step; `17` test dup IDs (`6` exact + `11` near) excluded with the 917 QA test rows earlier |
| **Q11** | Raw rows with timestamps in UTC | **102,224** | `source_system == 'legacy_pos'`; 100% end with `'Z'` in raw `orders.csv` |
| **Q12** | Experiment: night orders / assigned user & lift | **free_delivery: 0.7467**<br>**control: 0.6501**<br>**Lift: +14.85%** | `15,754 / 21,098` vs `13,589 / 20,902`; diff `+0.0966` (95% CI `[+0.0670, +0.1262]`, Welch `p = 1.66e-10`) |

---

## 2. Detailed Supporting Breakdowns

### Q2 — Net GMV by City Since Launch (`2026-09-28` to `2026-11-22` IST)

| Rank | City | Total Orders | Night Orders | Day Orders | Gross GMV (INR) | Linked Refunds (INR) | Net GMV (INR) |
|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | Bengaluru | 58,749 | 10,070 | 48,679 | ₹32,768,928.70 | ₹645,156.96 | **₹32,123,771.74** |
| 2 | Mumbai | 53,326 | 8,973 | 44,353 | ₹29,750,190.00 | ₹586,162.51 | **₹29,164,027.49** |
| 3 | Gurugram | 31,009 | 5,239 | 25,770 | ₹17,351,666.92 | ₹334,294.26 | **₹17,017,372.66** |
| 4 | Hyderabad | 30,642 | 5,061 | 25,581 | ₹17,133,019.82 | ₹317,167.30 | **₹16,815,852.52** |
| — | **Total** | **173,726** | **29,343** | **144,383** | **₹97,003,805.44** | **₹1,882,781.03** | **₹95,121,024.41** |

### Q6 — Night vs Day Unit Economics & Contribution Margin Waterfall (Since Launch)

Official formula: `Net Revenue = 0.22 × (GMV - discount) + delivery_fee`; `CM = Net Revenue - Rider Cost - Packaging Cost - Night Store Cost`.

| Line Item | Night (`00:00–03:59 IST`) | Day (`04:00–23:59 IST`) | Total Since Launch |
|---|---:|---:|---:|
| Delivered orders | 29,343 | 144,383 | 173,726 |
| Gross GMV (INR) | ₹13,940,154.26 | ₹83,063,651.18 | ₹97,003,805.44 |
| Discounts (INR) | ₹318,078.94 | ₹1,693,106.82 | ₹2,011,185.76 |
| Delivery fees collected (INR) | ₹339,725.00 | ₹2,165,745.00 | ₹2,505,470.00 |
| **Net Revenue (INR)** | **₹3,336,581.57** | **₹20,067,264.76** | **₹23,403,846.33** |
| − Rider cost (INR) | ₹1,701,894.00 (₹58.00/ord) | ₹5,026,270.00 (₹34.81/ord) | ₹6,728,164.00 |
| − Packaging cost (INR) | ₹205,401.00 (₹7.00/ord) | ₹1,010,681.00 (₹7.00/ord) | ₹1,216,082.00 |
| **= Variable CM (before fixed store cost)** | **+₹1,429,286.57 (+₹48.71/ord)** | **+₹14,030,313.76 (+₹97.17/ord)** | **+₹15,459,600.33 (+₹88.99/ord)** |
| − Fixed night store cost (`896 × ₹2,300`) | ₹2,060,800.00 (₹70.23/ord) | ₹0.00 | ₹2,060,800.00 |
| **= Contribution Margin (Official)** | **−₹631,513.43 (−₹21.52/ord)** | **+₹14,030,313.76 (+₹97.17/ord)** | **+₹13,398,800.33 (+₹77.13/ord)** |
| *Sensitivity: Refund-adj. CM (`−0.22 × refunds`)* | *−₹714,893.05 (−₹24.36/ord)* | *+₹13,699,481.55 (+₹94.88/ord)* | *+₹12,984,588.50 (+₹74.74/ord)* |

**Key takeaway:** Every night order actually earns **+₹48.71** *before* fixed night store costs! The entire night-time loss comes from the **₹2,060,800** fixed cost of keeping 16 stores open (`₹70.23` per night order).

### Q7 — City-Level Night Contribution Margin (Worst to Best)

Each city has exactly 4 night-enabled stores × 56 nights = **224 store-nights** = **₹515,200** fixed cost.

| Worst Rank | City | Night Orders | Avg Orders / Store-Night | Variable CM / Order | Fixed Store Cost / Order | Night CM / Order (Official) | Total Night CM (INR) |
|---:|---|---:|---:|---:|---:|---:|---:|
| **1 (Worst)** | **Hyderabad** | 5,061 | 22.59 | +₹49.65 | ₹101.80 | **−₹52.14** | −₹263,896.17 |
| 2 | Gurugram | 5,239 | 23.39 | +₹47.68 | ₹98.34 | **−₹50.65** | −₹265,379.95 |
| 3 | Mumbai | 8,973 | 40.06 | +₹48.01 | ₹57.42 | **−₹9.41** | −₹84,421.58 |
| 4 (Best) | Bengaluru | 10,070 | 44.96 | +₹49.39 | ₹51.16 | **−₹1.77** | −₹17,815.72 |

**Illustrative breakeven check (simple unit economics):**
- At **actual blended night economics** (`+₹48.71` variable CM/order), each store needs **47.2 orders/night** to break even (`₹2,300 ÷ ₹48.71`).
- At **control ₹25 delivery fee economics** (no free-delivery subsidy, `+₹61.99` variable CM/order), each store needs only **37.1 orders/night**.
  - **Bengaluru** (`44.96/night`) and **Mumbai** (`40.06/night`) are *already above* that threshold!
  - **Gurugram** (`23.39/night`) and **Hyderabad** (`22.59/night`) are far below it (nearly 2× more orders or fewer open stores would be needed).
  - *(Caveat: cutting free delivery may reduce short-term demand, though Week 16 experiment results suggest the long-run lift had decayed to ~0%.)*

---

## 3. Q12 — Free-Delivery A/B Experiment Deep Dive

### Randomization & Integrity Checks (All Passed)
- **Total assigned users:** `42,000` (`free_delivery`: **21,098**; `control`: **20,902**), mutually exclusive, 0 duplicates.
- **City balance:** Chi-square = `2.406` (`df = 3`, `p = 0.492`) — no statistically significant city imbalance.
- **Pre-launch A/A check (orders/user before `2026-09-28`):** `free_delivery = 3.4076` vs `control = 3.4141` (`diff = −0.0065`, `p = 0.826`) — groups behaved identically before launch!
- **Treatment fidelity check:** `free_delivery` paid **₹0.00** on **100%** of night orders (`15,754 / 15,754`); `control` paid **₹25.00** on **100%** of night orders (`13,589 / 13,589`).

### Overall Experiment Results (Weeks 9–16 Combined, All 42,000 Users)

| Metric | `free_delivery` (n = 21,098) | `control` (n = 20,902) | Difference / Lift | 95% CI | p-value |
|---|---:|---:|---:|---|---|
| Night orders | 15,754 | 13,589 | +2,165 orders | — | — |
| **Night orders / assigned user** | **0.7467** | **0.6501** | **+0.0966 (+14.85%)** | `[+0.0670, +0.1262]`<br>*(Lift: `[+9.99%, +19.72%]`)* | Welch `1.66e-10`<br>MW `0.0160` |
| Conversion (% with ≥1 night order) | 21.53% (4,542) | 21.18% (4,426) | +0.35 pp | `[-0.43 pp, +1.14 pp]` | `0.377` *(not sig.)* |
| Orders / converting user (frequency) | 3.4685 | 3.0703 | +0.3982 (+12.97%) | `[+0.3291, +0.4674]` | `2.17e-29` |
| Average order value (gross GMV) | ₹475.54 | ₹474.54 | +₹0.99 (+0.21%) | `[-₹4.19, +₹6.18]` | `0.707` *(not sig.)* |
| Average discount / order | ₹10.73 | ₹10.97 | −₹0.25 | — | — |
| Average delivery fee / order | ₹0.00 | ₹25.00 | −₹25.00 | — | — |
| Refund rate (%) | 2.70% | 2.73% | −0.03 pp | — | — |
| Variable CM / night order | **₹37.26** | **₹61.99** | **−₹24.73** | — | — |
| **Variable CM / assigned user** | **₹27.82** | **₹40.30** | **−₹12.48 (−30.96%)** | `[-₹14.16, -₹10.80]` | **`5.50e-48`** |
| CM / user (incl. user-share fixed cost) | −₹21.25 | −₹8.77 | −₹12.48 | — | — |

### Weekly Experiment Trend — Major Novelty Effect Detected!

| Dataset Week | Launch Week | Date Range (IST) | `free_delivery` Orders/User | `control` Orders/User | Weekly % Lift |
|---:|---:|---|---:|---:|---:|
| Week 9 | 1 | `2026-09-28` to `2026-10-04` | 0.1084 (2,287) | 0.0794 (1,659) | **+36.57%** |
| Week 10 | 2 | `2026-10-05` to `2026-10-11` | 0.1003 (2,117) | 0.0789 (1,649) | **+27.19%** |
| Week 11 | 3 | `2026-10-12` to `2026-10-18` | 0.0954 (2,012) | 0.0851 (1,779) | **+12.05%** |
| Week 12 | 4 | `2026-10-19` to `2026-10-25` | 0.0904 (1,908) | 0.0790 (1,652) | **+14.42%** |
| Week 13 | 5 | `2026-10-26` to `2026-11-01` | 0.0883 (1,863) | 0.0801 (1,675) | **+10.19%** |
| Week 14 | 6 | `2026-11-02` to `2026-11-08` | 0.0917 (1,934) | 0.0815 (1,703) | **+12.51%** |
| Week 15 | 7 | `2026-11-09` to `2026-11-15` | 0.0880 (1,856) | 0.0819 (1,711) | **+7.47%** |
| Week 16 | 8 | `2026-11-16` to `2026-11-22` | 0.0842 (1,777) | 0.0843 (1,761) | **−0.03%** |

### Is Free Delivery Economically Worthwhile?
**No.** Free night delivery should be **stopped or redesigned** because:
1. **It destroys margin:** Waiving ₹25 per order drops variable contribution margin from **₹61.99** to **₹37.26** per order. Even with the overall `+14.85%` order lift, variable CM per assigned user falls by **−₹12.48 (−30.96%, p = 5.50e-48)** — roughly **₹263,248** less profit across the `free_delivery` group over 8 weeks.
2. **The lift is a fading novelty effect:** Weekly lift started at **+36.57%** in Week 9, decayed steadily every week, and vanished completely to **−0.03%** by Week 16.
3. **No new customer acquisition:** Free delivery did *not* significantly increase the share of customers trying night delivery (`21.53%` vs `21.18%`, `p = 0.377`); it only temporarily increased frequency among people who already wanted to order at night (`3.47` vs `3.07` orders/buyer).

---

## 4. Part C — Bonus Analysis: Do Night Customers Also Order During the Daytime?

**Scope 1: All 42,000 Registered Customers (Since Launch)**

| Customer Segment | Customers | Also Ordered Daytime SL | % Ordering Daytime | Avg Day Orders / Customer | Avg Night Orders / Customer | Avg Total Orders / Customer |
|---|---:|---:|---:|---:|---:|---:|
| **Night Customers (`>=1` night order SL)** | **8,968** | **7,740** | **86.31%** | 3.44 | 3.27 | **6.71** |
| Non-Night Customers (`0` night orders SL) | 33,032 | 28,612 | 86.62% | 3.44 | 0.00 | 3.44 |

- **Difference in daytime ordering rate:** `−0.31 pp` (`95% CI [-1.11 pp, +0.49 pp]`, `p = 0.442`) — *statistically indistinguishable.*
- **Difference in daytime orders/customer:** `+0.0018` (`p = 0.960`) — *virtually identical.*
- **Business meaning:** Night delivery does **not** cannibalize daytime orders! Night customers are high-value **incremental** customers who place almost twice as many total orders (`6.71` vs `3.44`) and repeat heavily at night (`85.72%`).

*(Note: Among the 37,580 customers active since launch, `4,420` registered customers placed zero orders in either window.)*

---

## 5. Key Limitations

1. **No delivery-fee threshold or elasticity curve tested:** The experiment only tested **₹0 vs ₹25**; we cannot measure how users respond to intermediate fees (e.g., ₹10–₹15) or minimum-order-value waivers (e.g., free delivery above ₹599).
2. **No post-experiment holdout / long-run churn tracking:** Data ends after Week 16 (8 weeks post-launch), right when lift hit `−0.03%`.
3. **Excluded fixed costs not in `cost_sheet.json`:** Warehouse overhead, marketing/acquisition spend, support cost, and payment gateway fees are not provided, so "contribution margin" covers only goods margin, discounts, delivery fees, rider payouts, packaging, and night store fixed cost.
4. **No daytime SLA / staffing detail:** Daytime on-time % (`66.58%` against a strict 10-min SLA) is actually lower than night (`80.31%` against a 15-min SLA), which deserves operational attention outside night-owl decisions.
5. **Q10 ambiguity:** Always report both **3,685** non-test duplicate rows removed and **3,702** raw duplicate `order_id` groups (including the 17 test duplicate IDs) for clarity.
