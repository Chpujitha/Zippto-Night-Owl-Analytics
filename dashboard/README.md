# ZIPPTO – NIGHT OWL ANALYTICS Dashboard

Interactive 8-page Streamlit dashboard built strictly from **read-only, aggregated, non-sensitive Phase 2/3 outputs** stored in `dashboard/data/`.

## How to Run Locally

From the project root (`Zippto-Night-Owl-Analytics/`):

```bash
pip install -r dashboard/requirements.txt
streamlit run dashboard/app.py
```

## Deployment Data Folder (`dashboard/data/`)

To keep raw competition data and large order/customer-level tables out of GitHub (ignored via `.gitignore`), this app loads only **10 small, aggregated summary files (~101 KB total)** from `dashboard/data/` using portable `pathlib.Path` paths that work on both Windows and Linux:

- `phase3_results_summary.json` & `cleaning_summary.json`
- `phase3_city_metrics.csv`, `phase3_day_night_metrics.csv`
- `phase3_experiment_results.csv`, `phase3_weekly_experiment_metrics.csv`
- `phase3_customer_level_aov.csv`, `phase3_daytime_experiment_metrics.csv`
- `phase3_customer_behavior.csv`, `store_night_calendar.csv`

No raw orders, `customer_id` records, `order_id` records, or personal information are stored in `dashboard/data/`.

## All 8 Pages

1. **Executive Overview** — 8 KPI cards, core Night vs Day and City charts, SLA caveat, and executive insights.
2. **Business Performance** — Interactive city filter, summary table, 5 charts, and Hyderabad vs Gurugram distinction.
3. **Night vs Day Analysis** — Full unit economics table, 5 comparison charts, SLA caveat, and variable vs fully allocated CM definitions.
4. **City Profitability** — City-wise night P&L table, CM/order chart, business interpretation, and store-night calendar explorer.
5. **Experiment Analysis** — Free Night Delivery A/B test (`42,000` assigned users), core comparison table, 5 charts including weekly lift with 95% CI ribbon, and statistical findings.
6. **Customer Behaviour** — Night repeat rate, descriptive night-vs-non-night segmentation with cohort toggle, and causal ITT daytime cannibalization check.
7. **Data Quality** — Row-accounting waterfall, duplicate and city-correction charts, timezone/refund lag notes, and all 27 automated validation assertions.
8. **Business Recommendations** — Strategic decision plan, decision matrix, and analytical limitations.

## Data Integrity

- Does **not** modify `data/raw/`, Phase 2 cleaned files, Phase 3 scripts, or Phase 3 CSV/JSON outputs.
- Raises a clear error if any required file is missing (never invents data).
