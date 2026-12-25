# Project Status — Zippto Night Owl Analytics

**Current Phase:** Phase 3 — Business Analysis (**COMPLETE — All Reconciliation Checks Passed; Ready for Phase 4**)  
**Date:** 2026-12-24  

---

## 1. Completed Phases

### Phase 1 — Dataset Inspection and Project Setup (Complete)
- Inspected all 9 files in `data/raw/Zippto-Dataset.zip` read-only.
- Created inventory, data dictionary, initial data-quality audit, and 12-question breakdown in `docs/`.

### Phase 2 — Data Cleaning & Validation (Complete)
- Built [`notebooks/phase2_clean_data.py`](../notebooks/phase2_clean_data.py); raw ZIP SHA-256 unchanged.
- Created cleaned tables in `data/processed/` and passed **27 / 27** validation assertions.
- Reports: [`docs/phase2_cleaning_report.md`](phase2_cleaning_report.md), [`docs/phase2_validation_report.md`](phase2_validation_report.md).

### Phase 3 — Business Analysis (Complete)
- [x] **Part A:** Independently audited `store_night_calendar.csv` (`896/896` unique store-dates, `0` mismatches, `0` zero-order store-nights, sum = `29,343` orders) — [`docs/phase3_store_night_audit.md`](phase3_store_night_audit.md).
- [x] **Part B:** Calculated all 12 competition questions (Q1–Q12), including statistical tests, city balance, pre-launch A/A check, and weekly novelty curve for Q12.
- [x] **Part C:** Completed bonus analysis comparing daytime ordering between night customers (`86.31%`) and non-night customers (`86.62%`, `p = 0.442`).
- [x] **Part D:** Created [`notebooks/phase3_analysis.py`](../notebooks/phase3_analysis.py), [`docs/phase3_results.md`](phase3_results.md), [`docs/phase3_methodology.md`](phase3_methodology.md), and all 5 output CSVs (+ JSON bundle) in `data/processed/`.
- [x] **Part E:** All reconciliation checks passed (distinct IDs, city sums = overall totals, no refund double counting, 42,000 mutually exclusive experiment users, margins reconciled).

---

## 2. Phase 3 Outputs Created

- Script: `notebooks/phase3_analysis.py`
- Docs: `docs/phase3_store_night_audit.md`, `docs/phase3_results.md`, `docs/phase3_methodology.md`, `docs/phase3_analysis_report.md`, `docs/phase3_metric_definitions.md`
- Data: `phase3_city_metrics.csv`, `phase3_night_day_metrics.csv`, `phase3_day_night_metrics.csv`, `phase3_experiment_metrics.csv`, `phase3_experiment_results.csv`, `phase3_weekly_experiment_metrics.csv`, `phase3_customer_behavior.csv`, `phase3_daytime_experiment_metrics.csv`, `phase3_customer_level_aov.csv`, `phase3_results_summary.json`
- Independent verification & statistical review: Cross-validated Q1–Q12 with in-memory SQLite + pure `csv` (100% exact match); added causal ITT daytime cannibalization analysis (all 42,000 users), customer-level night AOV test, corrected pre-launch A/A label, and weekly per-user 95% CIs with cautious trend wording.

---

## 3. Rules Compliance Check

- Original raw ZIP untouched? **Yes.**
- No dashboard built yet? **Yes.**
- All 12 answers reconciled with official formulas? **Yes.**
- Bonus daytime analysis included? **Yes.**

---

## 4. Recommended Next Phase

**Phase 4 — SQL Queries, Visualizations / Dashboard, & Executive Recommendations:**
1. Write reproducible SQL queries in `sql/` answering Q1–Q12 for competition submission.
2. Build an interactive dashboard (inside `dashboards/`) showing unit economics, city comparison, weekly experiment novelty decay, and daytime-vs-night customer overlap.
3. Draft the final executive recommendation memo (continue & scale Bengaluru/Mumbai without free delivery; consolidate/reduce night-enabled stores in Gurugram/Hyderabad; stop permanent free night delivery; investigate daytime 10-min SLA miss rate).
