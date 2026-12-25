# AI Judgment Report — Zippto – Night Owl Analytics

**Project:** Zippto – Night Owl Analytics (India AI Open – Round 2)  
**Prepared By:** Pujitha Chittiboyina  
**Date:** 25 December 2026  

---

## 1. AI Tools Used

Only **two** AI tools were used for the Zippto – Night Owl Analytics project:

1. **ChatGPT:** Used for project planning, prompt preparation, analytical review, statistical interpretation review, and documentation assistance.
2. **Google Antigravity:** Used for coding assistance, data pipeline development, analysis implementation, dashboard development, and report generation.

*No other AI tools (such as Gemini, Claude, or GitHub Copilot) were used for this project.*

---

## 2. Tasks Supported by AI

Based strictly on the artifacts present in this project folder:

| Phase | AI-Supported Artifacts / Tasks |
|---|---|
| **Phase 1 — Inspection** | Drafted read-only profiling script (`notebooks/phase1_inspection.py`) and 5 discovery documents in `docs/` (`dataset_inventory.md`, `data_dictionary.md`, `data_quality_initial_audit.md`, `business_questions.md`, `project_status.md`). |
| **Phase 2 — Cleaning & Validation** | Built reproducible pipeline (`notebooks/phase2_clean_data.py`), 27 automated validation assertions, SHA-256 raw archive check, and Phase 2 cleaning/validation reports. |
| **Phase 3 — Business Analysis** | Implemented Q1–Q12 calculations, store-night audit, SQLite cross-validation, statistical hypothesis tests (Welch t-test, Mann-Whitney U, two-proportion z-test, chi-square), ITT daytime cannibalization check, customer-level AOV test, and Phase 3 reports. |
| **Phase 4 — Dashboard** | Built the 8-page Streamlit/Plotly application (`dashboard/app.py`, `dashboard/charts.py`, `dashboard/data_loader.py`) and headless `AppTest` verification suite. |
| **Final Submission Package** | Structured and drafted this report package (`reports/final_submission/` and root `README.md`) from verified project outputs. |

---

## 3. Work Independently Verified & Checks Run

- **Cryptographic raw-data protection:** Verified `data/raw/Zippto-Dataset.zip` SHA-256 hash (`51695f151f550dbf3268389acac242c2fae7973002977125c353b34df342946e`) remained identical before and after Phase 2, Phase 3, and Phase 4.
- **27 automated Phase 2 assertions:** Exact row reconciliation (`340,249 == 340,249`), zero invalid timestamps, zero unresolved city conflicts, zero duplicate IDs in cleaned tables, zero unmatched refunds, 100% rider-cost join, and complete 896-row store-night calendar (`data/processed/cleaning_summary.json`).
- **Independent calculation engine cross-check:** Re-calculated Q1–Q12, city totals, rider-cost joins, store-night fixed costs, refund sums, and raw UTC counts using Python's built-in `sqlite3` SQL engine and pure `csv` reader — matching Pandas **100%**.
- **Dashboard verification:** Tested all 8 pages, interactive filters (Page 2 city filter, Page 6 cohort toggle), branding, SLA caveats, and numeric reconciliations via `streamlit.testing.v1.AppTest`.

---

## 4. Data & Statistical Validation Methods

- **Timestamp verification:** Proven via 3 independent signals (`Z` suffix, hourly traffic dips, and **1,547 / 1,547** duplicate `app` vs `legacy_pos` pairs separated by exactly `+05:30:00`), never blindly shifted.
- **Refund attribution:** Checked `-R` suffix matching (**10,005 / 10,005**) and discovered the exact **+6.0 hr** refund timestamp lag that would have misclassified **4,303** refunds across night/day and **33** across launch.
- **Unit-of-randomization discipline:** Checked city balance (chi-square `p = 0.492`), pre-launch A/A balance (all pre-launch orders before `2026-09-28`, `p = 0.826`), treatment compliance (`100%` paid `₹0` vs `₹25`), ITT denominators (all `42,000` assigned users), and both parametric (Welch t-test) and non-parametric (Mann-Whitney U) tests.

---

## 5. Real AI Mistakes / Limitations Caught and Corrected

All three examples below are **real, documented issues** caught and fixed during this project workflow:

1. **Duplicate Classification Bug (Phase 2 — Coding Error):**
   - *What went wrong:* The first run of `notebooks/phase2_clean_data.py` compared `RAW_ORDER_COLS` containing `city` (which had **already been overwritten** with standardized city names) instead of `city_raw`. As a result, it misclassified `1,015` city-spelling near-duplicates as exact raw duplicates (`2,142` exact / `1,543` near-equiv. instead of the true `1,127` exact / `2,558` near-equiv.).
   - *How it was caught:* Cross-checking Phase 2 output counts against Phase 1's raw profile (`1,133` raw exact duplicates incl. `6` test exact duplicates).
   - *Fix:* Replaced `RAW_ORDER_COLS` with `RAW_COMPARE_COLS` using `city_raw` and `created_at_raw`, re-ran the full pipeline, and confirmed `1,127 + 6 = 1,133` exact match.

2. **Manual Table Transcription Typo (Phase 3 — Reporting Error):**
   - *What went wrong:* In the first draft of `docs/phase3_results.md`, the handwritten city `Total Orders` and `Day Orders` columns in the Q2 table had small transcription errors (e.g., Bengaluru typed as `58,979` instead of `58,749`), even though the underlying CSV and GMV/CM figures were exact.
   - *How it was caught:* Independent in-memory SQLite cross-validation printed exact city order counts from `cleaned_delivered_orders.csv`.
   - *Fix:* Corrected `docs/phase3_results.md` immediately against `phase3_city_metrics.csv` (`Bengaluru 58,749`, `Mumbai 53,326`, `Gurugram 31,009`, `Hyderabad 30,642`).

3. **Statistical Framing & Methodology Overreach (Phase 3 Review):**
   - *What went wrong:* Initial drafts compared night vs non-night buyers to discuss daytime cannibalization (observational, not causal), ran an order-level AOV t-test (ignoring within-customer clustering), mislabeled the pre-launch A/A comment as "daytime orders" rather than "all pre-launch delivered orders", and described the declining weekly curve too strongly as a proven "novelty effect" without weekly 95% CIs.
   - *How it was caught:* Methodological review against A/B experimentation standards.
   - *Fix:* Added a proper **causal ITT daytime cannibalization analysis** (all `42,000` users), switched AOV testing to **customer level** (clearly documenting zero-order handling), corrected the A/A label, added **weekly 95% CIs**, and replaced overclaiming language with evidence-bounded wording (*"no statistically significant evidence"*, *"exploratory"*, *"consistent with a fading effect"*).

---

## 6. Decisions Retained Under Human Judgment

- Approving each phase gate before proceeding (Phase 1 → Phase 2 → Phase 3 → Phase 4 → Final Submission).
- Deciding refund attribution rules (parent order timestamp vs refund timestamp) and duplicate reporting convention (`3,685` non-test vs `3,702` raw incl. test).
- Rejecting unsupported claims (e.g., not claiming Bengaluru or Mumbai automatically turn profitable under a `₹25` delivery fee without a validated counterfactual demand model; not claiming zero cannibalization).
- Selecting the strategic recommendation (**MODIFY** — stop permanent free night delivery, optimize city store footprint) and owning final submission details (author name, date, deployment, GitHub publishing).

---

## 7. Lessons Learned About Responsible AI Use in Data Analytics

1. **Always verify code logic against baseline counts** — subtle column-overwrite bugs look completely plausible until reconciled against raw profiling.
2. **Never trust summarized numbers without an independent engine** — running SQLite alongside Pandas caught a transcription typo that reading prose alone would miss.
3. **Human statistical judgment matters most** — AI can compute p-values quickly, but choosing the right unit of randomization (`customer_id`), ITT denominator (`42,000`), and cautious causal wording requires active analytical scrutiny.
4. **Separate facts from assumptions** — clearly document what the data proves, what it rules out via confidence intervals, and what remains untested (e.g., non-zero fee tiers, corporate overhead).
