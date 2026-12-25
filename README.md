# Zippto – Night Owl Analytics

**India AI Open – Round 2 | Data Analytics & Business Intelligence**  
**Prepared by:** Pujitha Chittiboyina  

An end-to-end, reproducible analytics project evaluating the **profitability, unit economics, customer impact, and A/B test effectiveness** of Zippto's midnight-to-4 AM grocery delivery service across four Indian cities: **Bengaluru, Mumbai, Gurugram, and Hyderabad**.

---

## Live Dashboard & Submission Links

- **Live Streamlit Dashboard (Streamlit Community Cloud):** https://chpujitha-zippto-night-owl-analytics-dashboardapp-wiorua.streamlit.app/
- **Public GitHub Repository:** https://github.com/Chpujitha/Zippto-Night-Owl-Analytics
- **Final Competition Report (PDF):** [`reports/final_submission/Zippto_Final_Competition_Report.pdf`](reports/final_submission/Zippto_Final_Competition_Report.pdf) *(Source: [Markdown](reports/final_submission/Zippto_Final_Competition_Report.md))*
- **One-Page CFO Memo (PDF):** [`reports/final_submission/Zippto_CFO_Memo.pdf`](reports/final_submission/Zippto_CFO_Memo.pdf) *(Source: [Markdown](reports/final_submission/Zippto_CFO_Memo.md))*
- **AI Judgment Report:** [`reports/final_submission/Zippto_AI_Judgment_Report.md`](reports/final_submission/Zippto_AI_Judgment_Report.md)
- **Final SQL Answer Table:** [`reports/final_submission/Zippto_SQL_Answers.csv`](reports/final_submission/Zippto_SQL_Answers.csv)

---

## Business Problem & Objectives

Zippto launched midnight-to-4 AM (`00:00–03:59 IST`) grocery delivery on **28 September 2026** alongside a randomized **free night delivery** experiment across **42,000** customers. The business needs evidence-based answers to:

1. Is night-time delivery profitable after direct and fixed night-store operating costs?
2. Does waiving the `₹25` night delivery fee profitably increase orders?
3. Do night-time customers also order during the daytime?
4. Should Zippto **continue, modify, or stop** the night delivery service?

---

## Dataset Overview

The original competition archive (`v1.1`, 16 weeks: **3 August – 22 November 2026 IST**) is stored in `data/raw/Zippto-Dataset.zip` (never modified by this project) and contains:

- `orders.csv` (`340,249` raw rows — deliveries, cancellations, QA test orders, and negative-GMV refunds)
- `customers.csv` (`42,000` registered customers)
- `stores.csv` (`28` stores — `7` per city: `4` night-enabled, `3` day-only)
- `riders.csv` (`240` riders — `60` per city)
- `experiment_assignment.csv` (`42,000` randomized users: `21,098` `free_delivery` vs `20,902` `control`)
- `cost_rider_by_hour.csv` (`₹58` night / `₹42` shoulder / `₹34` day)
- `cost_sheet.json` (`22%` gross margin on goods, `₹7` packaging/order, `₹2,300` fixed night store cost/store-night)
- `questions.md` & `README.md` (competition definitions)

*Privacy note:* Do not commit personal/customer-level raw extracts publicly unless permitted by competition terms.

---

## Tech Stack & Architecture

- **Language & Analytics:** Python 3.10+, Pandas, NumPy, SciPy, SQLite (independent cross-validation)
- **Visualization & App:** Streamlit, Plotly
- **Reporting:** Markdown (+ print-ready PDF exports)

```text
data/raw/Zippto-Dataset.zip  (read-only, SHA-256 verified)
        │
        ▼
notebooks/phase1_inspection.py   ──▶ docs/ (Phase 1 inventory, dictionary, audit)
        │
        ▼
notebooks/phase2_clean_data.py   ──▶ data/processed/ (cleaned tables + 27 assertions)
        │
        ▼
notebooks/phase3_analysis.py     ──▶ data/processed/phase3_*.csv & summary JSON
        │
        ▼
dashboard/app.py                 ──▶ 8-page interactive Streamlit dashboard
        │
        ▼
reports/final_submission/        ──▶ Final report, CFO memo, AI judgment, checklist
```

---

## Folder Structure

```text
Zippto-Night-Owl-Analytics/
├── dashboard/                  # 8-page Streamlit app (app.py, charts.py, data_loader.py)
│   └── data/                   # 10 safe, aggregated CSV/JSON summary files (~101 KB)
├── data/
│   ├── raw/                    # Untouched Zippto-Dataset.zip (ignored by Git)
│   └── processed/              # Cleaned tables & KPI outputs (only summary JSONs tracked)
├── docs/                       # Phase 1–6 audit, methodology, validation & SQL docs
├── notebooks/                  # Reproducible Python scripts (Phases 1, 2, 3, and 6)
├── reports/
│   └── final_submission/       # Final report (MD/PDF), CFO memo (MD/PDF), AI report, SQL CSV, checklist
├── sql/                        # 5 verified SQLite SQL scripts:
│   ├── 01_create_tables.sql        # Relational schema (11 tables, PKs, FKs, CHECKs, indexes)
│   ├── 02_data_validation.sql      # Row counts, key uniqueness & integrity checks
│   ├── 03_business_questions.sql   # Official SQL answers for Q1–Q12
│   ├── 04_experiment_analysis.sql  # 12-metric A/B readout, balance, A/A & weekly lift
│   └── 05_additional_analysis.sql  # Store-level P&L, hourly demand, promos & customer overlap
└── README.md                   # Project overview (this file)
```

---

## Workflow Summary

1. **Data Cleaning (`notebooks/phase2_clean_data.py`):**
   - Verified raw archive integrity via SHA-256.
   - Converted `102,224` `legacy_pos` UTC rows to IST (`app`'s `238,025` rows kept in IST).
   - Standardized `13` raw city variants → `4` canonical names using `stores.csv` (`102,359` rows corrected).
   - Excluded `917` QA test rows (`is_test == True`, 100% matching `C_TEST_QA`).
   - Removed `3,685` non-test duplicate rows (`1,127` exact + `2,558` near-equivalent; raw total incl. `17` test dup groups = `3,702`).
   - Linked `10,005` refund rows (stripped `-R` suffix; inherited parent IST/night-day/launch flags to fix the `+6.0 hr` refund lag).
   - Built complete `store_night_calendar.csv` (`896` store-nights: `16 × 56`) and passed **27 / 27** automated assertions.
2. **Business Analysis & Experimentation (`notebooks/phase3_analysis.py`):**
   - Calculated all 12 competition questions, independently cross-validated in SQLite.
   - Evaluated the A/B test using **intention-to-treat** (`42,000` assigned users), city balance (`p = 0.492`), pre-launch A/A check (`p = 0.826`), customer-level AOV, Welch/Mann-Whitney/z-tests, 95% CIs, exploratory weekly trends, and causal ITT daytime cannibalization analysis.
3. **Interactive Dashboard (`dashboard/app.py` — Deployed on Streamlit Community Cloud):**
   - **8 pages:** Executive Overview, Business Performance, Night vs Day Analysis, City Profitability, Experiment Analysis, Customer Behaviour, Data Quality, Business Recommendations.
   - High-contrast Plotly charts, Indian currency (`₹`) formatting, consistent `ZIPPTO – NIGHT OWL ANALYTICS` branding, and explicit SLA caveats.
   - Loads **10 safe, aggregated summary files** from `dashboard/data/` (no raw or customer-level data).

---

## Key Business Findings

| Metric | Result |
|---|---|
| Cleaned delivered orders (16 weeks) | **316,981** |
| Post-launch orders (since 28 Sep 2026 IST) | **173,726** (**29,343** night = **16.89%**) |
| Night repeat rate (`≥2` / `≥1` night orders) | **85.72%** (`7,687 / 8,968`) |
| Night vs Day AOV (gross GMV) | **₹475.08** vs **₹575.30** |
| Night vs Day On-Time % *(different SLAs!)* | **80.31%** (15m SLA) vs **66.58%** (10m SLA) |
| Night vs Day Refund Rate *(parent-attributed)* | **2.72%** vs **1.81%** |
| **Night Variable CM / Order** *(before fixed store cost)* | **+₹48.71** |
| **Night Fully Allocated CM / Order** | **−₹21.52** *(Day: **+₹97.17**)* |
| Worst City (Night CM / Order) | **Hyderabad (−₹52.14)** *(Gurugram −₹50.65, Mumbai −₹9.41, Bengaluru −₹1.77)* |
| A/B Experiment Lift (Night Orders / User) | **+14.85%** (`0.7467` vs `0.6501`, `p = 1.66e-10`) |
| A/B Variable CM / Assigned User | **₹27.82** (`free_delivery`) vs **₹40.30** (`control`) — **−₹12.48** |
| Exploratory Weekly Lift (Wk 1 → Wk 8) | **+36.57%** → **−0.03%** (`p = 0.994` in Wk 8) |
| Daytime Cannibalization (ITT) | No statistically significant evidence (`p = 0.275`, 95% CI `[-0.0260, +0.0912]`) |

**Recommendation:** **MODIFY** — Stop permanent `₹0` free night delivery, focus night operations on higher-density cities (Bengaluru and Mumbai), review store footprint/hours in Gurugram and Hyderabad, and investigate night refund rates and daytime 10-min SLA performance.

---

## Important Metric Definitions

- **Night:** `00:00–03:59 IST` | **Day:** `04:00–23:59 IST` | **Since Launch:** `>= 2026-09-28 00:00:00 IST`
- **Net Revenue:** `0.22 × (GMV − discount) + delivery_fee`
- **Variable CM:** `Net Revenue − Rider Cost − Packaging Cost (₹7)`
- **Fully Allocated Night CM:** `Variable CM − Fixed Night Store Cost (₹2,300 × store-nights)`

---

## How to Install & Run

```bash
# 1. Install dependencies
pip install -r dashboard/requirements.txt

# 2. (Optional) Re-run analysis & SQL pipelines (requires data/raw/Zippto-Dataset.zip)
python notebooks/phase2_clean_data.py
python notebooks/phase3_analysis.py
python notebooks/phase6_sql_analysis.py

# 3. Launch the interactive dashboard locally
streamlit run dashboard/app.py
```

---

## Limitations & Future Improvements

- Only `₹0` vs `₹25` delivery fees were tested; intermediate fees and minimum-order-value thresholds remain untested.
- Post-launch data spans 8 weeks; longer observation is needed to verify long-run steady-state demand.
- Corporate overhead, marketing, support, and payment gateway fees are outside `cost_sheet.json`.
- Future work: city/store-level P&L optimization modeling and multi-tier fee/minimum-order-value A/B testing.
