# Final Submission Checklist — Zippto – Night Owl Analytics

**Competition:** India AI Open – Round 2  
**Prepared By:** Pujitha Chittiboyina  
**Last Reviewed:** 25 December 2026  

---

| # | Requirement | Evidence / File Location | Status | Notes / Action Needed |
|---|---|---|---|---|
| 1 | **M1 – Data quality report** | `docs/phase2_cleaning_report.md`, `docs/phase2_validation_report.md`, Section C of `Zippto_Final_Competition_Report.md` | **Completed** | 27/27 automated checks passed; SHA-256 raw archive verified; `3,685` non-test vs `3,702` raw duplicates distinguished. |
| 2 | **M2 – Unit economics** | `data/processed/phase3_day_night_metrics.csv`, `data/processed/phase3_city_metrics.csv`, Section D of `Zippto_Final_Competition_Report.md` | **Completed** | Exact `cost_sheet.json` formula, variable vs fully allocated CM, 4-city P&L, and `47.22` break-even orders/store-night documented. |
| 3 | **M3 – All 12 business questions** | `docs/phase3_analysis_report.md`, Section E of `Zippto_Final_Competition_Report.md`, `notebooks/phase3_analysis.py` | **Completed** | All 12 answers verified in both Pandas and SQLite. *(Optional: add standalone `.sql` scripts in `sql/` if judges prefer separate SQL files.)* |
| 4 | **M4 – Experiment readout** | `data/processed/phase3_experiment_results.csv`, `phase3_weekly_experiment_metrics.csv`, `phase3_customer_level_aov.csv`, `phase3_daytime_experiment_metrics.csv`, Section F of final report | **Completed** | ITT `42,000` users, city balance, A/A check, customer-level AOV, weekly CIs (exploratory), and ITT daytime cannibalization check included. |
| 5 | **M5 – Interactive dashboard** | `dashboard/app.py`, `dashboard/charts.py`, `dashboard/data_loader.py` | **Completed** | All 8 pages tested with `streamlit.testing.v1.AppTest`. *Optional:* add actual UI screenshots into `reports/final_submission/`. |
| 6 | **M6 – CFO memo (one page)** | `reports/final_submission/Zippto_CFO_Memo.md` (+ PDF export) | **Needs review** | Content complete and verified; review tone and confirm report date before sending/submitting. |
| 7 | **M7 – AI judgment report** | `reports/final_submission/Zippto_AI_Judgment_Report.md` | **Needs review** | Real AI mistakes & corrections documented from this project; confirm any external AI tools used outside this workspace. |
| 8 | **Final competition report (PDF / doc)** | `reports/final_submission/Zippto_Final_Competition_Report.md` (+ PDF export) | **Needs review** | Review cover page date (`25 Dec 2026` vs `27 Dec 2026`) and optionally insert actual dashboard screenshots. |
| 9 | **Public GitHub repository** | Root `README.md` ready locally | **Not completed** | Not pushed or published yet (per strict user rule). Confirm data-sharing rules before pushing `data/raw/` or large CSVs. |
| 10 | **Live deployed dashboard URL** | Placeholder in root `README.md` | **Not completed** | Needs deployment (e.g., Streamlit Community Cloud) and replacing the placeholder URL in `README.md`. |
| 11 | **Final link verification** | GitHub repo URL, live dashboard URL, PDF links | **Not completed** | Verify all public URLs open cleanly in an incognito browser before final competition submission. |

---

## Pre-Submission Quick Checks

- [x] Raw dataset (`data/raw/Zippto-Dataset.zip`) untouched (SHA-256 verified)
- [x] Phase 2 cleaned outputs untouched
- [x] Phase 3 analysis scripts & outputs untouched
- [x] Zero fake screenshots, fabricated citations, or invented AI mistakes
- [ ] Optional: capture actual screenshots of key dashboard pages and embed in final report
- [ ] Optional: export standalone SQL queries into `sql/`
- [ ] Confirm final submission date (`25 December 2026` vs `27 December 2026`)
- [ ] Push to public GitHub repository (exclude private paths / check raw data licensing)
- [ ] Deploy Streamlit dashboard and verify live URL in incognito mode
