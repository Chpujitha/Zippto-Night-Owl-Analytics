# Final Submission Checklist — Zippto – Night Owl Analytics

**Competition:** India AI Open – Round 2  
**Prepared By:** Pujitha Chittiboyina  
**Last Reviewed:** 25 December 2026  

---

| # | Requirement | Evidence / Link | Status | Notes |
|---|---|---|---|---|
| 1 | **M1 – Data quality report** | `docs/phase2_cleaning_report.md`, `docs/phase2_validation_report.md`, Section C of [`Zippto_Final_Competition_Report.pdf`](Zippto_Final_Competition_Report.pdf) | **Completed** | 27/27 automated checks passed; SHA-256 raw archive verified; `3,685` non-test vs `3,702` raw duplicate groups distinguished. |
| 2 | **M2 – Unit economics** | `dashboard/data/phase3_day_night_metrics.csv`, `dashboard/data/phase3_city_metrics.csv`, Section D of final report | **Completed** | Exact `cost_sheet.json` formula, variable vs fully allocated CM, 4-city P&L, and `47.22` break-even orders/store-night documented. |
| 3 | **M3 – All 12 business questions (incl. SQL)** | `sql/01_create_tables.sql`–`05_additional_analysis.sql`, `notebooks/phase6_sql_analysis.py`, [`Zippto_SQL_Answers.csv`](Zippto_SQL_Answers.csv) | **Completed** | All 12 answers reconciled 100% between Pandas and SQLite. |
| 4 | **M4 – Experiment readout** | `dashboard/data/phase3_experiment_results.csv`, `phase3_weekly_experiment_metrics.csv`, `phase3_customer_level_aov.csv`, `phase3_daytime_experiment_metrics.csv`, Section F of final report | **Completed** | ITT `42,000` users, city balance, A/A check, customer-level AOV, exploratory weekly CIs, and ITT daytime cannibalization check included. |
| 5 | **M5 – Interactive dashboard** | `dashboard/app.py`, `dashboard/charts.py`, `dashboard/data_loader.py` (8 pages) | **Completed** | All 8 pages tested with `streamlit.testing.v1.AppTest`; hero HTML fix pushed to `main` (`434aff7`). |
| 6 | **M6 – CFO memo (one page)** | [`Zippto_CFO_Memo.md`](Zippto_CFO_Memo.md), [`Zippto_CFO_Memo.pdf`](Zippto_CFO_Memo.pdf) | **Completed** | Verified 1-page PDF including official CM (`−₹631,513.43`), refund-adjusted sensitivity (`−₹714,893.05`), and observational caveat on `86.31%`. |
| 7 | **M7 – AI judgment report** | [`Zippto_AI_Judgment_Report.md`](Zippto_AI_Judgment_Report.md) | **Completed** | Documents both confirmed AI tools (ChatGPT & Google Antigravity) and all 3 real AI mistakes caught & corrected. |
| 8 | **Final competition report (PDF)** | [`Zippto_Final_Competition_Report.md`](Zippto_Final_Competition_Report.md), [`Zippto_Final_Competition_Report.pdf`](Zippto_Final_Competition_Report.pdf) | **Completed** | Verified 7-page print-ready PDF covering M1–M7. |
| 9 | **Public GitHub repository** | https://github.com/Chpujitha/Zippto-Night-Owl-Analytics | **Completed** | Branch `main` pushed cleanly; raw ZIP, large CSVs, `.venv/`, and secrets excluded via `.gitignore`. |
| 10 | **Live dashboard deployment** | https://chpujitha-zippto-night-owl-analytics-dashboardapp-wiorua.streamlit.app/ | **Completed** | Deployed on Streamlit Community Cloud using 10 safe aggregated files in `dashboard/data/`. |
| 11 | **Final link verification** | GitHub repo URL, live Streamlit URL, PDF links | **Pending** | Manually open and verify all public URLs in an incognito browser before submitting to the competition portal. |

---

## Pre-Submission Quick Checks

- [x] Raw dataset (`data/raw/Zippto-Dataset.zip`) untouched and excluded from GitHub
- [x] Phase 2 cleaned outputs and Phase 3 results untouched
- [x] Verified SQL scripts (`sql/`) and `Zippto_SQL_Answers.csv` included
- [x] Public GitHub repo live (`main` branch) and Streamlit Community Cloud app deployed
- [x] Zero fake screenshots, fabricated citations, or invented AI tools
- [ ] **Pending:** Manually verify GitHub URL, live Streamlit URL, and PDF links in an incognito browser
- [ ] **Optional:** Capture screenshots of key dashboard pages and embed in the final report if desired
- [ ] **Optional:** Update preparation date from `25 December 2026` if final portal submission occurs on a later date
