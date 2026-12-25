# Phase 3: Business Analysis Report — Zippto Night Owl Analytics

**Status:** Complete & independently cross-validated (Pandas vs SQLite — **100% exact match**).  
**Important:** Raw files (`data/raw/Zippto-Dataset.zip`, SHA-256 verified unchanged) and Phase 2 processed tables were **never modified**. No dashboard or CFO memo has been created yet.

---

## 1. Executive Summary (In Simple English)

Zippto's midnight-to-4 AM service generates real demand (**16.89%** of all post-launch orders, **85.72%** repeat night buyers, and **zero cannibalization** of daytime orders). Every night order actually earns **+₹48.71** *before* store rent/staffing. However, the **₹2,300/store-night** fixed cost of keeping 16 stores open pushes night delivery into an overall loss of **−₹21.52 per order** (**−₹631,513** total).

Two insights stand out:
1. **The problem is uneven city volume, not the night business model:** Bengaluru (`−₹1.77/ord`) and Mumbai (`−₹9.41/ord`) are nearly breakeven — and would be **profitable** at the full ₹25 delivery fee — while **Hyderabad (`−₹52.14/ord`)** and **Gurugram (`−₹50.65/ord`)** lose heavily because they carry the same 4 stores on half the order volume.
2. **Free night delivery is NOT economically attractive:** Overall it gave `+14.85%` more night orders per assigned user, but the observed weekly difference **declined from `+36.57%` in Week 9 to `−0.03%` (`p = 0.994`) in Week 16** (statistically indistinguishable from zero in Weeks 15–16 — consistent with a fading effect, though 8 weeks alone cannot prove the exact mechanism), while reducing variable margin by **₹12.48 per assigned user (−30.96%, `p = 5.50e-48`)**.

---

## 2. All 12 Required Answers

| # | Competition Question | Verified Answer | Simple Explanation / Key Context |
|---|---|---|---|
| **Q1** | Cleaned delivered orders (all 16 weeks) | **316,981** | Unique non-test delivered orders (`2026-08-03` to `2026-11-22` IST) |
| **Q2** | Net GMV by city since launch (ranked) | **#1 Bengaluru:** ₹32,123,771.74<br>**#2 Mumbai:** ₹29,164,027.49<br>**#3 Gurugram:** ₹17,017,372.66<br>**#4 Hyderabad:** ₹16,815,852.52 | Total net GMV = **₹95,121,024.41** (`₹97,003,805.44` gross − `₹1,882,781.03` refunds) |
| **Q3** | Night order share since launch (%) | **16.89%** | `29,343` night ÷ `173,726` total delivered (`83.11%` day = `144,383`) |
| **Q4** | Night vs Day AOV (gross GMV) | **Night: ₹475.08** \| **Day: ₹575.30** | Night baskets average **₹100.22 (−17.4%) smaller** than day baskets |
| **Q5** | Night vs Day on-time delivery % | **Night: 80.31%** \| **Day: 66.58%** | Night uses a 15-min SLA (avg 12.51 min); Day uses a 10-min SLA (avg 9.12 min) |
| **Q6** | Night vs Day contribution margin / order | **Night: −₹21.52** \| **Day: +₹97.17** | Night total: **−₹631,513.43** (incl. `₹2,060,800` fixed store cost); Day total: **+₹14,030,313.76** |
| **Q7** | Most negative city (night CM / order) | **Hyderabad (−₹52.14 / order)** | Gurugram: `−₹50.65`; Mumbai: `−₹9.41`; Bengaluru: `−₹1.77` |
| **Q8** | Night repeat rate | **85.72%** | `7,687` customers with ≥2 night orders ÷ `8,968` with ≥1 night order since launch |
| **Q9** | Night vs Day refund rate | **Night: 2.72%** \| **Day: 1.81%** | Parent-order attributed (`₹378,998 / ₹13.94M` vs `₹1.50M / ₹83.06M`) |
| **Q10** | Duplicate order rows removed | **3,685** non-test removed<br>*(Raw total incl. test = **3,702**)* | `1,127` exact + `2,558` near-equivalent removed in dedup; `17` test dup IDs excluded earlier with the 917 test rows |
| **Q11** | Raw rows with UTC timestamps | **102,224** | `source_system == 'legacy_pos'`; 100% end with `'Z'` in raw `orders.csv` |
| **Q12** | Experiment: night orders/user & % lift | **free_delivery: 0.7467** \| **control: 0.6501**<br>**Lift: +14.85%** | `15,754 / 21,098` vs `13,589 / 20,902`; 95% CI `[+0.0670, +0.1262]`, Welch `p = 1.66e-10` |

---

## 3. City Performance Breakdown Since Launch (`data/processed/phase3_city_metrics.csv`)

| Net GMV Rank | City | Total Orders | Night Orders | Day Orders | Gross GMV (INR) | Linked Refunds (INR) | Net GMV (INR) | Night Store Cost (224 nights) | Night Variable CM / Ord | Night Fixed Cost / Ord | Night CM / Ord | Worst CM Rank |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | Bengaluru | 58,749 | 10,070 | 48,679 | ₹32,768,928.70 | ₹645,156.96 | **₹32,123,771.74** | ₹515,200 | +₹49.39 | ₹51.16 | **−₹1.77** | 4 (Best) |
| 2 | Mumbai | 53,326 | 8,973 | 44,353 | ₹29,750,190.00 | ₹586,162.51 | **₹29,164,027.49** | ₹515,200 | +₹48.01 | ₹57.42 | **−₹9.41** | 3 |
| 3 | Gurugram | 31,009 | 5,239 | 25,770 | ₹17,351,666.92 | ₹334,294.26 | **₹17,017,372.66** | ₹515,200 | +₹47.68 | ₹98.34 | **−₹50.65** | 2 |
| 4 | Hyderabad | 30,642 | 5,061 | 25,581 | ₹17,133,019.82 | ₹317,167.30 | **₹16,815,852.52** | ₹515,200 | +₹49.65 | ₹101.80 | **−₹52.14** | **1 (Worst)** |
| — | **Total** | **173,726** | **29,343** | **144,383** | **₹97,003,805.44** | **₹1,882,781.03** | **₹95,121,024.41** | **₹2,060,800** | **+₹48.71** | **₹70.23** | **−₹21.52** | — |

---

## 4. Night vs Day Unit Economics (`data/processed/phase3_day_night_metrics.csv`)

| Line Item | Night (`00:00–03:59 IST`) | Day (`04:00–23:59 IST`) | Total Since Launch |
|---|---:|---:|---:|
| Delivered orders | 29,343 | 144,383 | 173,726 |
| Gross GMV | ₹13,940,154.26 | ₹83,063,651.18 | ₹97,003,805.44 |
| Discounts | ₹318,078.94 | ₹1,693,106.82 | ₹2,011,185.76 |
| Delivery fees collected | ₹339,725.00 | ₹2,165,745.00 | ₹2,505,470.00 |
| **Net revenue (`0.22 × (GMV − disc) + fee`)** | **₹3,336,581.57** | **₹20,067,264.76** | **₹23,403,846.33** |
| − Rider cost (`cost_rider_by_hour.csv`) | ₹1,701,894.00 (₹58.00/ord) | ₹5,026,270.00 (₹34.81/ord) | ₹6,728,164.00 |
| − Packaging cost (`₹7.00/ord`) | ₹205,401.00 | ₹1,010,681.00 | ₹1,216,082.00 |
| **= Variable CM (before fixed store cost)** | **+₹1,429,286.57 (+₹48.71/ord)** | **+₹14,030,313.76 (+₹97.17/ord)** | **+₹15,459,600.33 (+₹88.99/ord)** |
| − Fixed night store cost (`896 × ₹2,300`) | ₹2,060,800.00 (₹70.23/ord) | ₹0.00 | ₹2,060,800.00 |
| **= Official Contribution Margin** | **−₹631,513.43 (−₹21.52/ord)** | **+₹14,030,313.76 (+₹97.17/ord)** | **+₹13,398,800.33 (+₹77.13/ord)** |
| *Refund-adj. sensitivity (`−0.22 × refunds`)* | *−₹714,893.05 (−₹24.36/ord)* | *+₹13,699,481.55 (+₹94.88/ord)* | *+₹12,984,588.50 (+₹74.74/ord)* |

**Breakeven check:** At actual blended night margins (`+₹48.71`), each store needs **47.2 orders/night** to break even. At control `₹25`-fee margins (`+₹61.99`), each store needs **37.1 orders/night** — which **Bengaluru (`44.96/night`) and Mumbai (`40.06/night`) already clear**.

---

## 5. Free-Delivery A/B Experiment Results (`data/processed/phase3_experiment_results.csv`)

### Randomization & Fidelity Checks
- **Assigned users:** `42,000` total (`free_delivery`: **21,098**, `control`: **20,902**), mutually exclusive, `0` duplicates, all assigned `2026-09-28`.
- **City balance:** Chi-square = `2.406`, `df = 3`, `p = 0.492` (well balanced).
- **Pre-launch A/A check (ALL pre-launch delivered orders before `2026-09-28 00:00 IST`):** `3.4076` vs `3.4141` orders/user (`total = 143,255`; `night = 0`, `day = 143,255`; `diff = −0.0065`, 95% CI `[-0.0648, +0.0517]`, `p = 0.826` — no pre-existing imbalance).
- **Delivery-fee compliance:** `100%` of `free_delivery` night orders paid `₹0.00`; `100%` of `control` night orders paid `₹25.00`.

### Night Experiment Comparison (All 42,000 Assigned Users in Denominator)

| Metric | `free_delivery` | `control` | Diff / Lift | 95% CI | p-value |
|---|---:|---:|---:|---|---|
| Night orders (descriptive count) | 15,754 | 13,589 | +2,165 | — | — |
| **Night orders / assigned user (ITT, n=42,000)** | **0.7467** | **0.6501** | **+0.0966 (+14.85%)** | `[+0.0670, +0.1262]` (Lift `[+9.99%, +19.72%]`) | Welch `1.66e-10`<br>MW `0.0160` |
| Conversion (`≥1` night order, ITT) | 21.53% (4,542) | 21.18% (4,426) | +0.35 pp | `[-0.43 pp, +1.14 pp]` | `0.377` *(n.s.)* |
| Frequency (orders / converter, conditional) | 3.4685 | 3.0703 | +0.3982 (+12.97%) | `[+0.3291, +0.4674]` | `2.17e-29` |
| **Customer-level night AOV (conditional `≥1` night ord)** | **₹473.89** (`n=4,542`) | **₹474.34** (`n=4,426`) | **−₹0.45 (−0.09%)** | `[-₹6.45, +₹5.56]` | **`0.884` *(n.s.)*** |
| Unconditional night GMV / assigned user (ITT, n=42,000) | ₹355.09 | ₹308.51 | +₹46.57 (+15.10%) | `[+₹32.03, +₹61.11]` | `3.47e-10` |
| *Order-level AOV (descriptive only — ignores clustering)* | *₹475.54 (`15,754` ord)* | *₹474.54 (`13,589` ord)* | *+₹0.99 (+0.21%)* | *`[-₹4.19, +₹6.18]`* | *`0.707`* |
| Variable CM / order (descriptive) | ₹37.26 | ₹61.99 | −₹24.73 | — | — |
| **Variable CM / assigned user (ITT, n=42,000)** | **₹27.82** | **₹40.30** | **−₹12.48 (−30.96%)** | `[-₹14.16, -₹10.80]` | **`5.50e-48`** |
| CM / user (incl. user-share store cost) | −₹21.25 | −₹8.77 | −₹12.48 | — | — |

*(Zero-order handling for customer-level AOV: the `16,556` `free_delivery` and `16,476` `control` customers with zero night orders are excluded because `GMV / 0` is undefined. For unconditional ITT spending across all 42,000 users with zero-order users scored as ₹0, see `unconditional_night_gmv_per_assigned_user` above. Saved in [`data/processed/phase3_customer_level_aov.csv`](../data/processed/phase3_customer_level_aov.csv).)*

### Causal ITT Daytime Cannibalization Check (`data/processed/phase3_daytime_experiment_metrics.csv`)

This compares `free_delivery` (`n = 21,098`) vs `control` (`n = 20,902`) — **all 42,000 assigned users including zero-order users** — strictly by random assignment (intention-to-treat), separate from descriptive night-vs-non-night segmentation:

| Metric | `free_delivery` | `control` | Abs Diff | % Lift | 95% CI (Diff) | Test & p-value |
|---|---:|---:|---:|---:|---|---|
| **Daytime orders / assigned user (ITT)** | **3.4539** | **3.4213** | **+0.0326** | **+0.95%** | `[-0.0260, +0.0912]` | Welch `p = 0.275` (MW `p = 0.919`) |
| **Daytime conversion rate (ITT, `≥1` day ord)** | **86.57%** (`18,265`) | **86.53%** (`18,087`) | **+0.04 pp** | +0.05% | `[-0.61 pp, +0.69 pp]` | 2-prop z `p = 0.905` |
| Daytime GMV / assigned user (ITT) | ₹1,991.34 | ₹1,963.94 | +₹27.40 | +1.39% | `[-₹7.69, +₹62.48]` | Welch `p = 0.126` |
| Daytime orders / day converter *(conditional)* | 3.9897 (`18,265`) | 3.9538 (`18,087`) | +0.0359 | +0.91% | `[-0.0249, +0.0966]` | Welch `p = 0.247` |
| **Total orders (night + day) / user (ITT)** | **4.2006** (`88,625`) | **4.0714** (`85,101`) | **+0.1292** | **+3.17%** | `[+0.0635, +0.1949]` | **Welch `p = 0.000116`** |

**Careful interpretation:** We find **no statistically significant evidence that free night delivery cannibalized daytime orders** during Weeks 9–16. However, a non-significant test does *not* prove literally zero cannibalization — the 95% CI rules out daytime losses larger than **`−0.0260` orders/user (`−0.77%`)** or **`−0.61 pp`** in daytime conversion rate (while also remaining consistent with small positive spillover). Total combined orders (night + day) rose significantly by **`+3.17%`** (`p = 0.000116`).

### Weekly Experiment Trend (`data/processed/phase3_weekly_experiment_metrics.csv`)

All assigned users (`21,098` `free_delivery`, `20,902` `control`) are included in the denominator **every week**:

| Week | Date Range (IST) | `free_delivery` Ord/User | `control` Ord/User | Abs Diff | 95% CI (Diff) | Weekly Lift % | Welch p |
|---:|---|---:|---:|---:|---|---:|---:|
| W9 (Launch W1) | `2026-09-28` – `2026-10-04` | 0.1084 | 0.0794 | **+0.0290** | `[+0.0222, +0.0358]` | **+36.57%** | `5.61e-17` |
| W10 (W2) | `2026-10-05` – `2026-10-11` | 0.1003 | 0.0789 | **+0.0214** | `[+0.0149, +0.0280]` | **+27.19%** | `1.31e-10` |
| W11 (W3) | `2026-10-12` – `2026-10-18` | 0.0954 | 0.0851 | **+0.0103** | `[+0.0037, +0.0169]` | **+12.05%** | `0.0023` |
| W12 (W4) | `2026-10-19` – `2026-10-25` | 0.0904 | 0.0790 | **+0.0114** | `[+0.0051, +0.0177]` | **+14.42%** | `0.00038` |
| W13 (W5) | `2026-10-26` – `2026-11-01` | 0.0883 | 0.0801 | **+0.0082** | `[+0.0019, +0.0145]` | **+10.19%** | `0.0112` |
| W14 (W6) | `2026-11-02` – `2026-11-08` | 0.0917 | 0.0815 | **+0.0102** | `[+0.0038, +0.0166]` | **+12.51%** | `0.0017` |
| W15 (W7) | `2026-11-09` – `2026-11-15` | 0.0880 | 0.0819 | **+0.0061** | `[-0.0003, +0.0125]` | +7.47% | `0.0620` |
| W16 (W8) | `2026-11-16` – `2026-11-22` | 0.0842 | 0.0843 | **−0.0000** | `[-0.0063, +0.0063]` | −0.03% | `0.994` |

**Observed trend note:** The estimated weekly difference decreases steadily over the 8 post-launch weeks (indicative linear slope on the 8 aggregated weekly points: `−0.0034` orders/user/week, `r = −0.908`, `p = 0.0018`), with 95% CIs crossing zero in Weeks 15 and 16. While this declining trajectory is **consistent with a fading effect** (such as novelty decay), **8 weeks of aggregated weekly points alone cannot definitively prove the exact underlying mechanism or long-run steady state**. *(Notice `free_delivery` orders/user fell from `0.1084` to `0.0842`, while `control` drifted slightly upward from `0.0794` to `0.0843`.)*

---

## 6. Independent Validation & Unresolved Data Issues

- **Independent SQLite cross-validation:** Every single Q1–Q12 value, city total, fixed-cost sum (`896 × ₹2,300 = ₹2,060,800`), rider-cost join, refund sum (`₹1,882,781.03`), and raw UTC count (`102,224`) matched between Pandas (`phase3_analysis.py`) and an independent in-memory SQLite + pure-Python `csv` run.
- **Typo caught & fixed:** A manual transcription typo in the `Total Orders` / `Day Orders` columns of `docs/phase3_results.md` Q2 table was caught by the SQLite cross-check and fixed to match `phase3_city_metrics.csv` exactly (`Bengaluru 58,749`, `Mumbai 53,326`, `Gurugram 31,009`, `Hyderabad 30,642`).
- **Unresolved data issues / file notes:**
  - Zero unresolved duplicates, zero unmatched refunds, zero invalid timestamps, zero zero-order store-nights.
  - `cost_sheet.json` and `cost_rider_by_hour.csv` live **inside** `data/raw/Zippto-Dataset.zip` rather than directly in `data/raw/`.
  - For **Q10**, always report both **3,685** (non-test duplicate rows removed) and **3,702** (raw total incl. 17 test duplicate IDs).
  - Experiment only tested `₹0` vs `₹25` (no threshold/MOV tier), and observation stops at Week 16 just as lift hit `−0.03%`.
  - Overhead, marketing, support, and payment-gateway costs are outside `cost_sheet.json`.
