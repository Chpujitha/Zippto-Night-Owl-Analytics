"""
ZIPPTO – NIGHT OWL ANALYTICS | Interactive Streamlit Dashboard (8 Pages)

Run from project root:
    streamlit run dashboard/app.py

Data integrity:
    Reads ONLY existing validated Phase 2/3 outputs in data/processed/.
    Never modifies data/raw/, Phase 2 cleaned data, or Phase 3 outputs.
"""

from __future__ import annotations

import sys
from pathlib import Path

# Ensure project root is on sys.path regardless of working directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd
import streamlit as st

from dashboard.charts import (
    AMBER,
    BLUE_MID,
    CRIMSON,
    NAVY,
    TEAL,
    bar_city_metric,
    bar_night_vs_day,
    data_cleaning_waterfall,
    donut_night_day_orders,
    experiment_bar,
    grouped_city_profitability,
    grouped_customer_orders_chart,
    horizontal_bar_labels,
    weekly_lift_line,
)
from dashboard.data_loader import (
    fmt_inr,
    fmt_inr_compact,
    fmt_int,
    fmt_pct,
    load_dashboard_data,
)

BRAND_NAME = "ZIPPTO – NIGHT OWL ANALYTICS"

# ---------------------------------------------------------------------------
# PAGE CONFIG & HIGH-CONTRAST PROFESSIONAL STYLING
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title=BRAND_NAME,
    page_icon="🦉",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .block-container { padding-top: 1.4rem; padding-bottom: 2.5rem; max-width: 1420px; }
    .hero-banner {
        background: linear-gradient(120deg, #0F172A 0%, #1B2A4A 65%, #243A67 100%);
        border-radius: 14px;
        padding: 1.45rem 1.9rem;
        margin-bottom: 1.35rem;
        border-left: 6px solid #D97706;
        color: #FFFFFF;
    }
    .hero-kicker {
        font-size: 0.8rem;
        font-weight: 700;
        letter-spacing: 1.2px;
        text-transform: uppercase;
        color: #FCD34D;
        margin-bottom: 0.25rem;
    }
    .hero-title { font-size: 1.9rem; font-weight: 800; letter-spacing: 0.3px; margin: 0; color: #FFFFFF; line-height: 1.2; }
    .hero-subtitle { font-size: 1.02rem; color: #E2E8F0; margin-top: 0.4rem; margin-bottom: 0; line-height: 1.45; }
    .kpi-card {
        background: #FFFFFF;
        border: 1px solid #CBD5E1;
        border-top: 4px solid #1B2A4A;
        border-radius: 10px;
        padding: 1.0rem 1.1rem;
        box-shadow: 0 1px 4px rgba(15, 23, 42, 0.06);
        margin-bottom: 0.7rem;
        min-height: 118px;
    }
    .kpi-card.pos { border-top-color: #0F766E; }
    .kpi-card.neg { border-top-color: #B91C1C; }
    .kpi-card.amber { border-top-color: #D97706; }
    .kpi-label { font-size: 0.82rem; font-weight: 700; color: #334155; text-transform: uppercase; letter-spacing: 0.35px; }
    .kpi-value { font-size: 1.62rem; font-weight: 800; color: #0F172A; margin: 0.3rem 0 0.2rem 0; line-height: 1.15; }
    .kpi-value.pos { color: #0F766E; }
    .kpi-value.neg { color: #B91C1C; }
    .kpi-sub { font-size: 0.84rem; color: #475569; line-height: 1.3; }
    .insight-box {
        background: #F8FAFC;
        border: 1px solid #CBD5E1;
        border-left: 5px solid #1B2A4A;
        border-radius: 8px;
        padding: 1.0rem 1.25rem;
        margin-top: 0.65rem;
        margin-bottom: 0.95rem;
        font-size: 0.96rem;
        line-height: 1.6;
        color: #0F172A;
    }
    .insight-box.warn { border-left-color: #B91C1C; background: #FEF2F2; }
    .insight-box.amber { border-left-color: #D97706; background: #FFFBEB; }
    .insight-box.good { border-left-color: #0F766E; background: #F0FDFA; }
    .sla-caveat {
        background: #FFFBEB;
        border: 1px solid #F59E0B;
        border-left: 4px solid #D97706;
        border-radius: 6px;
        padding: 0.65rem 0.9rem;
        font-size: 0.88rem;
        color: #0F172A;
        margin-top: 0.25rem;
        margin-bottom: 0.75rem;
        line-height: 1.45;
    }
    .rec-card {
        background: #FFFFFF;
        border: 1px solid #CBD5E1;
        border-left: 5px solid #1B2A4A;
        border-radius: 10px;
        padding: 1.05rem 1.25rem;
        margin-bottom: 0.85rem;
        color: #0F172A;
        font-size: 0.95rem;
        line-height: 1.55;
    }
    .rec-card.high { border-left-color: #B91C1C; }
    .rec-card.med { border-left-color: #D97706; }
    .rec-card.good { border-left-color: #0F766E; }
    .rec-title { font-size: 1.05rem; font-weight: 800; color: #0F172A; margin-bottom: 0.3rem; }
    .sidebar-brand {
        font-size: 1.02rem;
        font-weight: 800;
        color: #0F172A;
        letter-spacing: 0.3px;
        margin-bottom: 0.15rem;
    }
    .sidebar-badge {
        background: #F1F5F9;
        border: 1px solid #CBD5E1;
        border-radius: 8px;
        padding: 0.75rem 0.85rem;
        font-size: 0.84rem;
        color: #1E293B;
        line-height: 1.5;
        margin-top: 0.85rem;
    }
    div[data-testid="stCaptionContainer"] p {
        font-size: 0.88rem !important;
        color: #334155 !important;
    }
    div[data-testid="stDataFrame"] { border-radius: 8px; border: 1px solid #CBD5E1; }
    </style>
    """,
    unsafe_allow_html=True,
)


def render_hero(title: str, subtitle: str, show_kicker: bool = True) -> None:
    kicker_html = f'<div class="hero-kicker">{BRAND_NAME}</div>' if show_kicker else ""
    st.markdown(
        f"""
        <div class="hero-banner">
            {kicker_html}
            <div class="hero-title">{title}</div>
            <div class="hero-subtitle">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def kpi_card(label: str, value: str, sub: str = "", variant: str = "") -> None:
    val_cls = f"kpi-value {variant}" if variant in ("pos", "neg") else "kpi-value"
    card_cls = f"kpi-card {variant}" if variant else "kpi-card"
    st.markdown(
        f"""
        <div class="{card_cls}">
            <div class="kpi-label">{label}</div>
            <div class="{val_cls}">{value}</div>
            <div class="kpi-sub">{sub}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def sla_caveat_box() -> None:
    st.markdown(
        """
        <div class="sla-caveat">
            <strong>SLA Caveat:</strong> Night and day orders have <strong>different promised delivery times</strong> —
            <strong>Night: 15-minute SLA</strong> (avg delivered: 12.51 min) vs
            <strong>Day: 10-minute SLA</strong> (avg delivered: 9.12 min).
            Raw on-time percentages (80.31% vs 66.58%) are <strong>not directly comparable</strong> without accounting for these different SLAs.
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_chart(fig) -> None:
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})


def get_nd_row(df_nd: pd.DataFrame, prefix: str) -> pd.Series:
    return df_nd.loc[df_nd["segment"].str.startswith(prefix)].iloc[0]


# ---------------------------------------------------------------------------
# PAGE 1: EXECUTIVE OVERVIEW
# ---------------------------------------------------------------------------
def page_executive_overview(dfs: dict, summary: dict) -> None:
    render_hero(
        BRAND_NAME,
        "Understanding the profitability and customer impact of midnight-to-4 AM grocery delivery.",
        show_kicker=False,
    )

    df_nd = dfs["day_night_metrics"]
    df_city = dfs["city_metrics"]
    night_r = get_nd_row(df_nd, "Night")
    day_r = get_nd_row(df_nd, "Day")
    tot_r = get_nd_row(df_nd, "Total")

    total_16w = int(summary["q1_cleaned_delivered_orders_16w"])
    repeat_rate = float(summary["q8_night_repeat_rate"]["repeat_rate_pct"])

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        kpi_card("Total Cleaned Delivered Orders", fmt_int(total_16w), "All 16 weeks (Aug 3 – Nov 22, 2026)")
    with c2:
        kpi_card("Post-Launch Orders", fmt_int(tot_r["delivered_orders"]), "Since Sep 28, 2026 (00:00 IST)")
    with c3:
        kpi_card("Night Orders", fmt_int(night_r["delivered_orders"]), "00:00–03:59 IST since launch", variant="amber")
    with c4:
        kpi_card("Night Order Share", fmt_pct(night_r["share_of_orders_pct"]), "Share of post-launch orders", variant="amber")

    c5, c6, c7, c8 = st.columns(4)
    with c5:
        kpi_card("Night Repeat Rate", fmt_pct(repeat_rate), "7,687 of 8,968 night buyers ≥2 orders", variant="pos")
    with c6:
        kpi_card("Night CM / Order", fmt_inr(night_r["contribution_margin_per_order_inr"], 2, signed=True), "Incl. ₹2,300/store-night fixed cost", variant="neg")
    with c7:
        kpi_card("Day CM / Order", fmt_inr(day_r["contribution_margin_per_order_inr"], 2, signed=True), "04:00–23:59 IST since launch", variant="pos")
    with c8:
        kpi_card("Night On-Time Delivery", fmt_pct(night_r["on_time_pct"]), "15-min SLA (vs 66.58% on 10-min day SLA)", variant="pos")

    st.markdown("### Key Visual Highlights")
    r1a, r1b = st.columns(2)
    with r1a:
        render_chart(donut_night_day_orders(int(night_r["delivered_orders"]), int(day_r["delivered_orders"])))
    with r1b:
        render_chart(
            bar_night_vs_day(
                "Contribution Margin per Order: Night vs Day",
                float(night_r["contribution_margin_per_order_inr"]),
                float(day_r["contribution_margin_per_order_inr"]),
                fmt_inr(night_r["contribution_margin_per_order_inr"], 2, signed=True),
                fmt_inr(day_r["contribution_margin_per_order_inr"], 2, signed=True),
                y_title="₹ per Order",
                color_by_sign=True,
            )
        )

    r2a, r2b = st.columns(2)
    with r2a:
        render_chart(
            bar_city_metric(
                df_city, "total_orders", "Post-Launch Delivered Orders by City",
                y_title="Orders", fmt_type="int", default_color=NAVY,
            )
        )
    with r2b:
        render_chart(
            bar_city_metric(
                df_city, "net_gmv_total_inr", "Net GMV by City (Since Launch)",
                y_title="Net GMV (₹)", fmt_type="inr_compact", default_color=TEAL,
            )
        )

    r3a, r3b = st.columns(2)
    with r3a:
        render_chart(
            bar_night_vs_day(
                "Refund Rate (% of Gross GMV): Night vs Day",
                float(night_r["refund_rate_pct"]),
                float(day_r["refund_rate_pct"]),
                fmt_pct(night_r["refund_rate_pct"]),
                fmt_pct(day_r["refund_rate_pct"]),
                y_title="Refund Rate (%)",
            )
        )
    with r3b:
        render_chart(
            bar_night_vs_day(
                "On-Time Delivery (%): Night (15m SLA) vs Day (10m SLA)",
                float(night_r["on_time_pct"]),
                float(day_r["on_time_pct"]),
                fmt_pct(night_r["on_time_pct"]),
                fmt_pct(day_r["on_time_pct"]),
                y_title="On-Time (%)",
            )
        )
        sla_caveat_box()

    st.markdown("### Executive Insights")
    st.markdown(
        """
        <div class="insight-box">
            <strong>1. Strong Demand & Repeat Loyalty:</strong> Night orders represent <strong>16.89%</strong> of all post-launch deliveries (29,343 orders), and <strong>85.72%</strong> of night buyers placed 2 or more night orders.<br>
            <strong>2. Fixed Store Costs Drive the Night Loss:</strong> Every night order earns <strong>+₹48.71</strong> in variable contribution margin <em>before</em> fixed store expenses. After allocating ₹20.61 lakh across 896 eligible store-nights (₹2,300 each), night delivery posts <strong>−₹21.52 per order</strong> overall (vs <strong>+₹97.17</strong> during the day).<br>
            <strong>3. Sharp City Divergence:</strong> Bengaluru (<strong>−₹1.77/order</strong>) and Mumbai (<strong>−₹9.41/order</strong>) are much closer to break-even than Gurugram (<strong>−₹50.65/order</strong>) and Hyderabad (<strong>−₹52.14/order</strong>), which spread the same ₹5.15 lakh fixed store cost across roughly half the night volume.<br>
            <strong>4. Free Night Delivery Undermines Margin:</strong> In the 42,000-user experiment, free delivery lifted night orders per assigned user by <strong>+14.85%</strong> overall, but the weekly lift faded from <strong>+36.57%</strong> in Week 1 to <strong>−0.03%</strong> in Week 8 while lowering variable contribution margin by <strong>₹12.48 per assigned user</strong>.<br>
            <strong>5. Service Reliability Caveat:</strong> Night delivery hit <strong>80.31%</strong> on-time (15-min SLA), while daytime hit <strong>66.58%</strong> (10-min SLA). Night refund rate is higher at <strong>2.72%</strong> vs <strong>1.81%</strong> daytime.
        </div>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# PAGE 2: BUSINESS PERFORMANCE
# ---------------------------------------------------------------------------
def page_business_performance(dfs: dict, summary: dict) -> None:
    render_hero(
        "Business Performance by City",
        "Detailed order volume, net GMV, and night contribution margin across Zippto's four operating cities (Sep 28 – Nov 22, 2026).",
    )

    df_city = dfs["city_metrics"].copy()
    all_cities = df_city["city"].tolist()
    selected = st.multiselect("Filter cities:", options=all_cities, default=all_cities)
    if not selected:
        st.warning("Select at least one city to display performance metrics.")
        return

    filtered = df_city.loc[df_city["city"].isin(selected)].copy()
    worst_city_row = df_city.sort_values("night_cm_per_order_inr", ascending=True).iloc[0]
    worst_total_row = df_city.sort_values("night_cm_total_inr", ascending=True).iloc[0]

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        kpi_card("Selected Cities", f"{len(filtered)} / {len(df_city)}", "Cities shown below")
    with k2:
        kpi_card("Total Orders (Filtered)", fmt_int(filtered["total_orders"].sum()), "Post-launch delivered orders")
    with k3:
        kpi_card("Night Orders (Filtered)", fmt_int(filtered["night_orders"].sum()), "00:00–03:59 IST", variant="amber")
    with k4:
        kpi_card("Net GMV (Filtered)", fmt_inr_compact(filtered["net_gmv_total_inr"].sum()), "Gross GMV minus linked refunds", variant="pos")

    st.markdown("### City Performance Table")
    tbl = pd.DataFrame(
        {
            "City": filtered["city"],
            "Total Ord.": filtered["total_orders"].map(fmt_int),
            "Night Ord.": filtered["night_orders"].map(fmt_int),
            "Day Ord.": filtered["day_orders"].map(fmt_int),
            "Net GMV": filtered["net_gmv_total_inr"].map(lambda v: fmt_inr(v, 0)),
            "Var. CM/Ord": filtered["night_variable_cm_per_order_inr"].map(lambda v: fmt_inr(v, 2, signed=True)),
            "Fixed/Ord": filtered["night_fixed_cost_per_order_inr"].map(lambda v: fmt_inr(v, 2)),
            "Night CM/Ord": filtered["night_cm_per_order_inr"].map(lambda v: fmt_inr(v, 2, signed=True)),
            "Total Night CM": filtered["night_cm_total_inr"].map(lambda v: fmt_inr(v, 0, signed=True)),
        }
    )
    st.dataframe(tbl, hide_index=True, width="stretch")

    c1, c2 = st.columns(2)
    with c1:
        render_chart(bar_city_metric(filtered, "net_gmv_total_inr", "1. Net GMV by City (Since Launch)", "Net GMV (₹)", "inr_compact", default_color=TEAL))
    with c2:
        render_chart(bar_city_metric(filtered, "night_orders", "2. Night Orders by City", "Night Orders", "int", default_color=NAVY))

    c3, c4 = st.columns(2)
    with c3:
        render_chart(
            bar_city_metric(
                filtered, "night_cm_per_order_inr",
                "3. Night CM / Order by City (Worst Highlighted)",
                "₹ per Night Order", "inr_signed", highlight_worst=True, highlight_color=CRIMSON,
            )
        )
    with c4:
        render_chart(
            bar_city_metric(
                filtered.sort_values("night_fixed_cost_per_order_inr", ascending=False),
                "night_fixed_cost_per_order_inr",
                "4. Night Fixed Store Cost / Order by City",
                "₹ Fixed Cost / Order", "inr", default_color=AMBER,
            )
        )

    render_chart(grouped_city_profitability(filtered, height=410))

    st.markdown(
        f"""
        <div class="insight-box warn">
            <strong>Worst Per-Order City — {worst_city_row['city']} ({fmt_inr(worst_city_row['night_cm_per_order_inr'], 2, signed=True)} / order):</strong><br>
            It is important to distinguish <strong>per-order loss</strong> from <strong>total loss</strong>:<br>
            • <strong>Hyderabad</strong> has the <strong>most negative night contribution margin per order</strong> at <strong>{fmt_inr(worst_city_row['night_cm_per_order_inr'], 2, signed=True)}</strong> (total night loss: <strong>{fmt_inr(worst_city_row['night_cm_total_inr'], 2, signed=True)}</strong> across 5,061 night orders).<br>
            • <strong>Gurugram</strong> has a slightly larger <strong>total night contribution loss</strong> at <strong>{fmt_inr(worst_total_row['night_cm_total_inr'], 2, signed=True)}</strong> (across 5,239 night orders), because its variable margin per order (₹47.68) is ₹1.97 lower than Hyderabad's (₹49.65). Spreading fixed cost over slightly more orders makes Gurugram's per-order loss (<strong>−₹50.65</strong>) less severe than Hyderabad's (<strong>−₹52.14</strong>).
        </div>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# PAGE 3: NIGHT VS DAY ANALYSIS
# ---------------------------------------------------------------------------
def page_night_vs_day(dfs: dict, summary: dict) -> None:
    render_hero(
        "Night vs Day Analysis",
        "Unit economics and service quality since launch (Sep 28 – Nov 22, 2026). Night = 00:00–03:59 IST | Day = 04:00–23:59 IST.",
    )

    df_nd = dfs["day_night_metrics"]
    night_r = get_nd_row(df_nd, "Night")
    day_r = get_nd_row(df_nd, "Day")
    tot_r = get_nd_row(df_nd, "Total")

    st.markdown("### Complete Unit Economics & Performance Comparison")
    metrics_table = pd.DataFrame(
        [
            ("Delivered Orders", fmt_int(night_r["delivered_orders"]), fmt_int(day_r["delivered_orders"]), fmt_int(tot_r["delivered_orders"])),
            ("Order Share (%)", fmt_pct(night_r["share_of_orders_pct"]), fmt_pct(day_r["share_of_orders_pct"]), "100.00%"),
            ("Gross GMV", fmt_inr(night_r["gross_gmv_inr"]), fmt_inr(day_r["gross_gmv_inr"]), fmt_inr(tot_r["gross_gmv_inr"])),
            ("Linked Refunds (Parent-Attributed)", fmt_inr(-night_r["refund_gmv_abs_inr"], 2, signed=True), fmt_inr(-day_r["refund_gmv_abs_inr"], 2, signed=True), fmt_inr(-tot_r["refund_gmv_abs_inr"], 2, signed=True)),
            ("Net GMV", fmt_inr(night_r["net_gmv_inr"]), fmt_inr(day_r["net_gmv_inr"]), fmt_inr(tot_r["net_gmv_inr"])),
            ("Average Order Value (Gross GMV)", fmt_inr(night_r["aov_gross_gmv_inr"]), fmt_inr(day_r["aov_gross_gmv_inr"]), fmt_inr(tot_r["aov_gross_gmv_inr"])),
            ("Avg Discount / Order", fmt_inr(night_r["avg_discount_inr"]), fmt_inr(day_r["avg_discount_inr"]), fmt_inr(tot_r["avg_discount_inr"])),
            ("Avg Delivery Fee / Order", fmt_inr(night_r["avg_delivery_fee_inr"]), fmt_inr(day_r["avg_delivery_fee_inr"]), fmt_inr(tot_r["avg_delivery_fee_inr"])),
            ("On-Time % (Different SLAs!)", f"{fmt_pct(night_r['on_time_pct'])} (15m SLA)", f"{fmt_pct(day_r['on_time_pct'])} (10m SLA)", fmt_pct(tot_r["on_time_pct"])),
            ("Avg Delivered / Promised (min)", f"{night_r['avg_delivered_minutes']:.2f} / {night_r['avg_promised_minutes']:.0f}", f"{day_r['avg_delivered_minutes']:.2f} / {day_r['avg_promised_minutes']:.0f}", f"{tot_r['avg_delivered_minutes']:.2f} / {tot_r['avg_promised_minutes']:.1f}"),
            ("Refund Rate (% of Gross GMV)", fmt_pct(night_r["refund_rate_pct"]), fmt_pct(day_r["refund_rate_pct"]), fmt_pct(tot_r["refund_rate_pct"])),
            ("Net Revenue [0.22×(GMV−Disc)+Fee]", fmt_inr(night_r["net_revenue_inr"]), fmt_inr(day_r["net_revenue_inr"]), fmt_inr(tot_r["net_revenue_inr"])),
            ("Rider Cost (by IST Hour)", fmt_inr(-night_r["rider_cost_inr"], 2, signed=True), fmt_inr(-day_r["rider_cost_inr"], 2, signed=True), fmt_inr(-tot_r["rider_cost_inr"], 2, signed=True)),
            ("Packaging Cost (₹7/order)", fmt_inr(-night_r["packaging_cost_inr"], 2, signed=True), fmt_inr(-day_r["packaging_cost_inr"], 2, signed=True), fmt_inr(-tot_r["packaging_cost_inr"], 2, signed=True)),
            ("Variable Contribution Margin", fmt_inr(night_r["variable_cm_total_inr"], 2, signed=True), fmt_inr(day_r["variable_cm_total_inr"], 2, signed=True), fmt_inr(tot_r["variable_cm_total_inr"], 2, signed=True)),
            ("Variable CM / Order", fmt_inr(night_r["variable_cm_per_order_inr"], 2, signed=True), fmt_inr(day_r["variable_cm_per_order_inr"], 2, signed=True), fmt_inr(tot_r["variable_cm_per_order_inr"], 2, signed=True)),
            ("Fixed Night Store Cost (896 × ₹2,300)", fmt_inr(-night_r["night_store_cost_inr"], 2, signed=True), "₹0.00", fmt_inr(-tot_r["night_store_cost_inr"], 2, signed=True)),
            ("Fully Allocated CM (Total)", fmt_inr(night_r["contribution_margin_total_inr"], 2, signed=True), fmt_inr(day_r["contribution_margin_total_inr"], 2, signed=True), fmt_inr(tot_r["contribution_margin_total_inr"], 2, signed=True)),
            ("Fully Allocated CM / Order", fmt_inr(night_r["contribution_margin_per_order_inr"], 2, signed=True), fmt_inr(day_r["contribution_margin_per_order_inr"], 2, signed=True), fmt_inr(tot_r["contribution_margin_per_order_inr"], 2, signed=True)),
        ],
        columns=["Metric", "Night (00:00–03:59 IST)", "Day (04:00–23:59 IST)", "Total Since Launch"],
    )
    st.dataframe(metrics_table, hide_index=True, width="stretch", height=600)

    st.markdown("### Visual Comparisons")
    r1a, r1b = st.columns(2)
    with r1a:
        render_chart(bar_night_vs_day("Average Order Value (Gross GMV)", float(night_r["aov_gross_gmv_inr"]), float(day_r["aov_gross_gmv_inr"]), fmt_inr(night_r["aov_gross_gmv_inr"]), fmt_inr(day_r["aov_gross_gmv_inr"]), "₹ / Order"))
    with r1b:
        render_chart(bar_night_vs_day("On-Time Delivery (%): Night (15m SLA) vs Day (10m SLA)", float(night_r["on_time_pct"]), float(day_r["on_time_pct"]), fmt_pct(night_r["on_time_pct"]), fmt_pct(day_r["on_time_pct"]), "On-Time (%)"))
        sla_caveat_box()

    r2a, r2b = st.columns(2)
    with r2a:
        render_chart(bar_night_vs_day("Refund Rate (% of Gross GMV)", float(night_r["refund_rate_pct"]), float(day_r["refund_rate_pct"]), fmt_pct(night_r["refund_rate_pct"]), fmt_pct(day_r["refund_rate_pct"]), "Refund Rate (%)"))
    with r2b:
        render_chart(bar_night_vs_day("Fully Allocated CM / Order", float(night_r["contribution_margin_per_order_inr"]), float(day_r["contribution_margin_per_order_inr"]), fmt_inr(night_r["contribution_margin_per_order_inr"], 2, signed=True), fmt_inr(day_r["contribution_margin_per_order_inr"], 2, signed=True), "₹ / Order", color_by_sign=True))

    render_chart(bar_night_vs_day("Order Volume Since Launch", float(night_r["delivered_orders"]), float(day_r["delivered_orders"]), fmt_int(night_r["delivered_orders"]), fmt_int(day_r["delivered_orders"]), "Delivered Orders", height=330))

    st.markdown("### Margin Definitions (Exact Phase 3 Methodology)")
    f1, f2 = st.columns(2)
    with f1:
        st.markdown(
            """
            <div class="insight-box good">
                <strong>Variable Contribution Margin</strong><br>
                <code>Net Revenue − Rider Cost − Packaging Cost</code><br><br>
                Where <code>Net Revenue = 0.22 × (GMV − discount) + delivery_fee</code>.<br>
                Measures whether each individual order covers its direct fulfillment costs (₹58 rider + ₹7 packaging at night).<br>
                <strong>Night result: +₹48.71 / order</strong> (positive).
            </div>
            """,
            unsafe_allow_html=True,
        )
    with f2:
        st.markdown(
            """
            <div class="insight-box warn">
                <strong>Fully Allocated Night Contribution Margin</strong><br>
                <code>Variable CM − Fixed Night Store Cost</code><br><br>
                Adds the fixed cost of keeping 16 night-enabled stores open: <strong>₹2,300 × 896 store-nights = ₹20,60,800</strong> (zero-order store-nights included in the calendar logic; 0 observed).<br>
                <strong>Night result: −₹21.52 / order</strong> (negative).
            </div>
            """,
            unsafe_allow_html=True,
        )


# ---------------------------------------------------------------------------
# PAGE 4: CITY PROFITABILITY
# ---------------------------------------------------------------------------
def page_city_profitability(dfs: dict, summary: dict) -> None:
    render_hero(
        "City-Wise Night Profitability",
        "Complete night-time P&L breakdown by city, showing how fixed store operating costs affect per-order profitability.",
    )

    df_city = dfs["city_metrics"].sort_values("night_cm_per_order_inr", ascending=False).copy()
    df_cal = dfs["store_night_calendar"].copy()

    st.markdown("### City-Wise Night Profitability Table")
    pl_disp = pd.DataFrame(
        {
            "City": df_city["city"],
            "Night Ord.": df_city["night_orders"].map(fmt_int),
            "Night GMV": df_city["night_gross_gmv_inr"].map(lambda v: fmt_inr(v, 0)),
            "Net Rev.": df_city["night_net_revenue_inr"].map(lambda v: fmt_inr(v, 0)),
            "Rider": df_city["night_rider_cost_inr"].map(lambda v: fmt_inr(v, 0)),
            "Pkg.": df_city["night_packaging_cost_inr"].map(lambda v: fmt_inr(v, 0)),
            "Fixed Cost": df_city["night_store_cost_inr"].map(lambda v: fmt_inr(v, 0)),
            "Var. CM": df_city["night_variable_cm_total_inr"].map(lambda v: fmt_inr(v, 0, signed=True)),
            "Net CM": df_city["night_cm_total_inr"].map(lambda v: fmt_inr(v, 0, signed=True)),
            "CM / Ord.": df_city["night_cm_per_order_inr"].map(lambda v: fmt_inr(v, 2, signed=True)),
        }
    )
    st.dataframe(pl_disp, hide_index=True, width="stretch")

    st.markdown("### Fully Allocated Night Contribution Margin per Order")
    render_chart(
        bar_city_metric(
            df_city, "night_cm_per_order_inr",
            "Fully Allocated Night Contribution Margin per Order by City",
            y_title="₹ per Night Order",
            fmt_type="inr_signed",
            highlight_worst=True,
            highlight_color=CRIMSON,
            height=410,
        )
    )

    st.markdown("### Business Interpretation")
    st.markdown(
        """
        <div class="insight-box amber">
            <strong>• Bengaluru and Mumbai are closer to break-even:</strong> With 10,070 and 8,973 night orders respectively, Bengaluru loses <strong>−₹1.77/order</strong> and Mumbai loses <strong>−₹9.41/order</strong>. Each city carries ₹5,15,200 in fixed night store costs (4 night-enabled stores × 56 nights).<br><br>
            <strong>• Gurugram and Hyderabad carry a much heavier fixed cost per order:</strong> Both cities pay the exact same ₹5,15,200 fixed store cost, but generate only 5,239 (Gurugram) and 5,061 (Hyderabad) night orders — pushing fixed store cost per order up to <strong>₹98.34</strong> in Gurugram and <strong>₹101.80</strong> in Hyderabad (compared with ₹51.16 in Bengaluru and ₹57.42 in Mumbai).<br><br>
            <strong>• Core takeaway:</strong> Variable contribution margin per night order is similar and positive across all four cities (+₹47.68 to +₹49.65). Low night order volume in Gurugram and Hyderabad makes fixed operating costs difficult to recover.<br><br>
            <em>Scope note:</em> This page reflects validated historical Phase 3 outcomes only. No city-specific fee-change scenario simulation exists in the source data, so profitability under alternative delivery fees would require a separate validated model before claiming any city becomes profitable.
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.expander("Inspect Store-Night Calendar Coverage (896 Eligible Store-Nights)"):
        cal_summary = (
            df_cal.groupby("city", as_index=False)
            .agg(
                Stores=("store_id", "nunique"),
                Store_Nights=("night_date_ist", "count"),
                Min_Ord=("night_order_count", "min"),
                Median_Ord=("night_order_count", "median"),
                Max_Ord=("night_order_count", "max"),
                Zero_Ord_Nights=("has_zero_orders", "sum"),
                Fixed_Cost=("night_store_cost_inr", "sum"),
            )
        )
        cal_summary["Fixed_Cost"] = cal_summary["Fixed_Cost"].map(lambda v: fmt_inr(v, 0))
        st.dataframe(cal_summary, hide_index=True, width="stretch")


# ---------------------------------------------------------------------------
# PAGE 5: EXPERIMENT ANALYSIS
# ---------------------------------------------------------------------------
def page_experiment_analysis(dfs: dict, summary: dict) -> None:
    render_hero(
        "Free Night Delivery – A/B Experiment",
        "Randomized controlled trial across all 42,000 assigned users (Sep 28 – Nov 22, 2026) measuring the impact of waiving the ₹25 night delivery fee.",
    )

    df_exp = dfs["experiment_results"]
    df_wk = dfs["weekly_experiment"]
    df_aov = dfs["customer_aov"]

    free_r = df_exp.loc[df_exp["experiment_group"] == "free_delivery"].iloc[0]
    ctrl_r = df_exp.loc[df_exp["experiment_group"] == "control"].iloc[0]
    aov_cust_r = df_aov.loc[df_aov["metric"] == "customer_level_avg_night_gmv_inr"].iloc[0]
    gmv_user_r = df_aov.loc[df_aov["metric"] == "unconditional_night_gmv_per_assigned_user_inr"].iloc[0]

    q12 = summary["q12_experiment"]
    opu_test = q12["orders_per_user_test"]
    conv_test = q12["conversion_rate_test"]
    freq_test = q12["frequency_among_converters_test"]
    cm_test = q12["variable_cm_per_user_test"]
    aa_test = q12["pre_launch_aa_orders_per_user"]

    d1, d2, d3, d4 = st.columns(4)
    with d1:
        kpi_card("Total Assigned Users", "42,000", "Mutually exclusive; 0 duplicates")
    with d2:
        kpi_card("Free Delivery (Treatment)", fmt_int(free_r["assigned_users"]), "100% paid ₹0 night delivery fee", variant="amber")
    with d3:
        kpi_card("Control Group", fmt_int(ctrl_r["assigned_users"]), "100% paid ₹25 night delivery fee")
    with d4:
        kpi_card("Night Order Lift", fmt_pct(opu_test["lift_pct"], 2, signed=True), f"95% CI [{opu_test['lift_ci95_low_pct']:+.2f}%, {opu_test['lift_ci95_high_pct']:+.2f}%]", variant="pos")

    st.markdown("### Core Experiment Results Table (All 42,000 Assigned Users)")
    exp_tbl = pd.DataFrame(
        [
            ("Night orders", fmt_int(free_r["night_orders"]), fmt_int(ctrl_r["night_orders"]), f"+{fmt_int(free_r['night_orders'] - ctrl_r['night_orders'])}"),
            ("Night conversion (≥1 night order)", fmt_pct(free_r["conversion_rate_pct"]), fmt_pct(ctrl_r["conversion_rate_pct"]), f"{conv_test['diff_pp']:+.2f} pp (p={conv_test['p_value']:.3f}, n.s.)"),
            ("Night orders / assigned user (ITT)", f"{free_r['night_orders_per_assigned_user']:.4f}", f"{ctrl_r['night_orders_per_assigned_user']:.4f}", f"{opu_test['diff']:+.4f} ({opu_test['lift_pct']:+.2f}%, p={opu_test['p_value']:.3g})"),
            ("Night orders / converter (cond.)", f"{free_r['night_orders_per_converter']:.4f}", f"{ctrl_r['night_orders_per_converter']:.4f}", f"{freq_test['diff']:+.4f} ({freq_test['lift_pct']:+.2f}%, p={freq_test['p_value']:.3g})"),
            ("Night GMV / assigned user (ITT)", fmt_inr(gmv_user_r["free_delivery_mean"]), fmt_inr(gmv_user_r["control_mean"]), f"{fmt_inr(gmv_user_r['abs_diff'], 2, signed=True)} ({gmv_user_r['pct_lift']:+.2f}%, p={gmv_user_r['p_value']:.3g})"),
            ("Customer-level night AOV (cond.)", fmt_inr(aov_cust_r["free_delivery_mean"]), fmt_inr(aov_cust_r["control_mean"]), f"{fmt_inr(aov_cust_r['abs_diff'], 2, signed=True)} (p={aov_cust_r['p_value']:.3f}, n.s.)"),
            ("Variable CM / assigned user (ITT)", fmt_inr(free_r["variable_cm_per_user_inr"]), fmt_inr(ctrl_r["variable_cm_per_user_inr"]), f"{fmt_inr(cm_test['diff'], 2, signed=True)} ({cm_test['lift_pct']:+.2f}%, p={cm_test['p_value']:.3g})"),
        ],
        columns=["Metric", "Free Delivery (n=21,098)", "Control (n=20,902)", "Diff / Statistical Result"],
    )
    st.dataframe(exp_tbl, hide_index=True, width="stretch")

    st.caption(
        f"Randomization checks — City balance chi-square: p = {q12['city_balance_p_value']:.3f} | "
        f"Pre-launch A/A (all pre-launch delivered orders/user before Sep 28): "
        f"{aa_test['mean_treatment']:.4f} vs {aa_test['mean_control']:.4f} (p = {aa_test['p_value']:.3f}) | "
        f"Delivery fee compliance: 100%."
    )

    st.markdown("### Experiment Comparison Charts")
    c1, c2 = st.columns(2)
    with c1:
        render_chart(experiment_bar("1. Night Orders per Assigned User", float(free_r["night_orders_per_assigned_user"]), float(ctrl_r["night_orders_per_assigned_user"]), f"{free_r['night_orders_per_assigned_user']:.4f}", f"{ctrl_r['night_orders_per_assigned_user']:.4f}", "Orders / Assigned User", free_color=BLUE_MID))
    with c2:
        render_chart(experiment_bar("2. Night Conversion Rate (%)", float(free_r["conversion_rate_pct"]), float(ctrl_r["conversion_rate_pct"]), fmt_pct(free_r["conversion_rate_pct"]), fmt_pct(ctrl_r["conversion_rate_pct"]), "Conversion (%)", free_color=AMBER))

    c3, c4 = st.columns(2)
    with c3:
        render_chart(experiment_bar("3. Night GMV per Assigned User (ITT)", float(gmv_user_r["free_delivery_mean"]), float(gmv_user_r["control_mean"]), fmt_inr(gmv_user_r["free_delivery_mean"]), fmt_inr(gmv_user_r["control_mean"]), "₹ GMV / Assigned User", free_color=TEAL))
    with c4:
        render_chart(experiment_bar("4. Variable CM per Assigned User (ITT)", float(free_r["variable_cm_per_user_inr"]), float(ctrl_r["variable_cm_per_user_inr"]), fmt_inr(free_r["variable_cm_per_user_inr"]), fmt_inr(ctrl_r["variable_cm_per_user_inr"]), "₹ Variable CM / User", free_color=CRIMSON))

    render_chart(weekly_lift_line(df_wk, height=420))

    st.markdown("### Statistical Findings & Business Interpretation")
    st.markdown(
        f"""
        <div class="insight-box warn">
            <strong>Higher Order Volume Did NOT Mean Higher Profit:</strong><br>
            • <strong>Night order lift:</strong> <strong>{opu_test['lift_pct']:+.2f}%</strong> overall (95% CI: <strong>{opu_test['lift_ci95_low_pct']:+.2f}% to {opu_test['lift_ci95_high_pct']:+.2f}%</strong>; Welch p = {opu_test['p_value']:.3g}, Mann-Whitney p = {q12['mann_whitney_p_value']:.4f}).<br>
            • <strong>What actually moved:</strong> Order <strong>frequency</strong> among converters rose significantly (+12.97%, p = {freq_test['p_value']:.3g}), while <strong>conversion rate</strong> ({conv_test['diff_pp']:+.2f} pp, p = {conv_test['p_value']:.3f}) and <strong>customer-level night AOV</strong> (₹473.89 vs ₹474.34, p = {aov_cust_r['p_value']:.3f}) were <strong>not statistically significant</strong>.<br>
            • <strong>Margin impact:</strong> Variable contribution margin per assigned user was <strong>₹12.48 lower</strong> in the free-delivery group (<strong>₹27.82 vs ₹40.30</strong>, −30.96%, p = {cm_test['p_value']:.3g}). Waiving the ₹25 delivery fee erased more margin than the extra orders generated.<br>
            • <strong>Weekly trend:</strong> Observed lift fell steadily from <strong>+36.57%</strong> (Week 1) to <strong>−0.03%</strong> (Week 8), with 95% confidence intervals crossing zero in Weeks 7 and 8 (p = 0.062 and p = 0.994). This pattern is <em>consistent with</em> a fading promotional effect, though 8 weeks of aggregated weekly points alone cannot definitively prove the underlying mechanism or long-run steady state.
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("### Weekly Night Order Lift Detail (Weeks 1–8 Post-Launch)")
    wk_tbl = pd.DataFrame(
        {
            "Week": df_wk["week_since_launch"].map(lambda w: f"Wk {int(w)}"),
            "Dates (IST)": df_wk["week_start_ist"] + " → " + df_wk["week_end_ist"],
            "Free Ord/Usr": df_wk["free_delivery_orders_per_user"].map(lambda v: f"{v:.4f}"),
            "Ctrl Ord/Usr": df_wk["control_orders_per_user"].map(lambda v: f"{v:.4f}"),
            "Abs Diff": df_wk["abs_diff_orders_per_user"].map(lambda v: f"{v:+.4f}"),
            "Lift (%)": df_wk["lift_pct"].map(lambda v: f"{v:+.2f}%"),
            "95% CI (Diff)": [f"[{lo:+.4f}, {hi:+.4f}]" for lo, hi in zip(df_wk["ci95_low_diff"], df_wk["ci95_high_diff"])],
            "Welch p": df_wk["welch_p_value"].map(lambda v: f"{v:.3g}"),
        }
    )
    st.dataframe(wk_tbl, hide_index=True, width="stretch")


# ---------------------------------------------------------------------------
# PAGE 6: CUSTOMER BEHAVIOUR
# ---------------------------------------------------------------------------
def page_customer_behaviour(dfs: dict, summary: dict) -> None:
    render_hero(
        "Customer Behaviour & Daytime Overlap",
        "Night repeat loyalty, descriptive night-vs-daytime shopping habits, and the causal ITT daytime cannibalization check.",
    )

    df_beh = dfs["customer_behavior"].copy()
    df_day_exp = dfs["daytime_experiment"].copy()
    q8 = summary["q8_night_repeat_rate"]
    all_scope = df_beh.loc[df_beh["cohort_scope"].str.startswith("All 42,000")].copy()
    night_seg_all = all_scope.loc[all_scope["customer_segment"].str.startswith("Night Customer")].iloc[0]
    non_seg_all = all_scope.loc[all_scope["customer_segment"].str.startswith("Non-Night")].iloc[0]

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        kpi_card("Night Repeat Rate", fmt_pct(q8["repeat_rate_pct"]), f"{fmt_int(q8['customers_with_ge2_night_orders'])} of {fmt_int(q8['customers_with_ge1_night_order'])} night buyers", variant="pos")
    with k2:
        kpi_card("Night Buyers Ordering Day", fmt_pct(night_seg_all["pct_who_ordered_daytime_sl"]), f"{fmt_int(night_seg_all['customers_who_ordered_daytime_sl'])} of {fmt_int(night_seg_all['customers'])} night buyers", variant="amber")
    with k3:
        kpi_card("Non-Night Buyers Ordering Day", fmt_pct(non_seg_all["pct_who_ordered_daytime_sl"]), f"{fmt_int(non_seg_all['customers_who_ordered_daytime_sl'])} of {fmt_int(non_seg_all['customers'])} users")
    with k4:
        kpi_card("Total Orders / Night Buyer", f"{night_seg_all['avg_total_orders_per_customer_sl']:.2f}", f"vs {non_seg_all['avg_total_orders_per_customer_sl']:.2f} for non-night buyers", variant="pos")

    st.markdown("### 1. Descriptive Segmentation: Night vs Non-Night Customers")
    scope_choice = st.radio(
        "Choose customer scope:",
        df_beh["cohort_scope"].unique().tolist(),
        horizontal=True,
    )
    scoped = df_beh.loc[df_beh["cohort_scope"] == scope_choice].copy()

    c1, c2 = st.columns([1.25, 1])
    with c1:
        render_chart(grouped_customer_orders_chart(scoped, height=370))
    with c2:
        seg_n = scoped.loc[scoped["customer_segment"].str.startswith("Night Customer")].iloc[0]
        seg_d = scoped.loc[scoped["customer_segment"].str.startswith("Non-Night")].iloc[0]
        render_chart(
            experiment_bar(
                "% Who Also Ordered Daytime (Since Launch)",
                float(seg_n["pct_who_ordered_daytime_sl"]),
                float(seg_d["pct_who_ordered_daytime_sl"]),
                fmt_pct(seg_n["pct_who_ordered_daytime_sl"]),
                fmt_pct(seg_d["pct_who_ordered_daytime_sl"]),
                y_title="% Ordering Daytime",
                free_color=NAVY,
                height=370,
            ).update_xaxes(
                tickvals=["Free Delivery (Treatment)", "Control (₹25 Fee)"],
                ticktext=["Night Buyers", "Non-Night Buyers"],
            )
        )

    beh_tbl = pd.DataFrame(
        {
            "Segment": scoped["customer_segment"],
            "Customers": scoped["customers"].map(fmt_int),
            "Ordered Day": scoped["customers_who_ordered_daytime_sl"].map(fmt_int),
            "% Day Buyers": scoped["pct_who_ordered_daytime_sl"].map(fmt_pct),
            "Avg Day Ord": scoped["avg_day_orders_per_customer_sl"].map(lambda v: f"{v:.2f}"),
            "Avg Night Ord": scoped["avg_night_orders_per_customer_sl"].map(lambda v: f"{v:.2f}"),
            "Avg Total Ord": scoped["avg_total_orders_per_customer_sl"].map(lambda v: f"{v:.2f}"),
            "Avg Day GMV": scoped["avg_day_gmv_per_customer_sl_inr"].map(lambda v: fmt_inr(v, 0)),
        }
    )
    st.dataframe(beh_tbl, hide_index=True, width="stretch")

    st.caption(
        "Note: Night vs Non-Night segmentation is descriptive (non-causal). Customers who choose to order at night may differ "
        "in unobserved ways from those who do not. Use the causal ITT table below to evaluate whether free night delivery caused daytime cannibalization."
    )

    st.markdown("### 2. Causal ITT Daytime Cannibalization Check (All 42,000 Assigned Users)")
    itt_labels = {
        "day_orders_per_assigned_user_sl": "Daytime orders / assigned user (ITT)",
        "day_conversion_rate_pct_sl": "Daytime conversion rate % (ITT)",
        "day_gmv_per_assigned_user_sl_inr": "Daytime GMV / assigned user (₹, ITT)",
        "day_orders_per_day_converter_sl": "Daytime orders / day converter (cond.)",
        "total_orders_night_plus_day_per_assigned_user_sl": "Total orders (night+day) / user (ITT)",
    }
    day_tbl = pd.DataFrame(
        {
            "Metric": df_day_exp["metric"].map(lambda m: itt_labels.get(m, m)),
            "Free Delivery": [f"{v:,.4f}" if i != 2 else fmt_inr(v, 2) for i, v in enumerate(df_day_exp["free_delivery_value"])],
            "Control": [f"{v:,.4f}" if i != 2 else fmt_inr(v, 2) for i, v in enumerate(df_day_exp["control_value"])],
            "Abs Diff": [f"{v:+.4f}" if i != 2 else fmt_inr(v, 2, signed=True) for i, v in enumerate(df_day_exp["abs_diff"])],
            "Lift (%)": df_day_exp["pct_lift"].map(lambda v: fmt_pct(v, 2, signed=True)),
            "95% CI (Diff)": [
                f"[{lo:+.2f}, {hi:+.2f}]" if i == 2 else f"[{lo:+.4f}, {hi:+.4f}]"
                for i, (lo, hi) in enumerate(zip(df_day_exp["ci95_low_diff"], df_day_exp["ci95_high_diff"]))
            ],
            "p-value": df_day_exp["p_value"].map(lambda v: f"{v:.4g}"),
        }
    )
    st.dataframe(day_tbl, hide_index=True, width="stretch")

    st.markdown(
        """
        <div class="insight-box good">
            <strong>Key Customer Insight:</strong> Night buyers are heavily engaged multi-occasion customers — <strong>85.72%</strong> repeat at night and <strong>86.31%</strong> also order during the day (<strong>6.71 total orders</strong> since launch vs <strong>3.44</strong> for non-night customers).<br>
            In the causal A/B test, we found <strong>no statistically significant evidence of daytime cannibalization</strong> (daytime orders/user: +0.0326, p = 0.275; daytime conversion: +0.04 pp, p = 0.905). The 95% CI rules out daytime losses larger than <strong>−0.0260 orders/user (−0.77%)</strong> or <strong>−0.61 pp</strong> in conversion, while total combined orders (night + day) increased by <strong>+3.17%</strong> (p = 0.000116).
        </div>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# PAGE 7: DATA QUALITY
# ---------------------------------------------------------------------------
def page_data_quality(dfs: dict, summary: dict) -> None:
    render_hero(
        "Data Quality & Cleaning Audit",
        "Complete transparency into raw-data issues fixed in Phase 2, refund timestamp lags, and all 27 automated validation checks.",
    )

    cs = summary["_cleaning_summary"]
    acct = cs["row_accounting"]
    ts = cs["timestamps_and_timezones"]
    cities = cs["cities_and_stores"]
    dups = cs["duplicates_non_test"]
    ref_v = cs["refund_validation"]
    cal_c = cs["cost_preparation"]
    checks = cs["validation_checks"]

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        kpi_card("Raw Order Rows", fmt_int(acct["raw_orders_rows"]), "Original untouched orders.csv")
    with k2:
        kpi_card("Raw UTC Rows (Q11)", fmt_int(ts["raw_utc_rows_legacy_pos"]), "legacy_pos (100% ending in 'Z')", variant="amber")
    with k3:
        kpi_card("Non-Test Dups Removed", fmt_int(acct["duplicate_rows_removed_non_test"]), f"Raw incl. 17 test dups: {fmt_int(acct['raw_order_id_dups_incl_test'])}", variant="amber")
    with k4:
        kpi_card("Validation Checks Passed", f"{sum(checks.values())} / {len(checks)}", "0 conflicts · 0 unmatched refunds", variant="pos")

    st.markdown("### Row-Accounting Waterfall")
    render_chart(data_cleaning_waterfall(acct, height=390))

    c1, c2 = st.columns(2)
    with c1:
        dup_labels = [
            "Exact Raw Duplicates",
            "City Spelling Only",
            "UTC/IST Format Only",
            "Both City & UTC/IST",
        ]
        dup_vals = [
            dups["exact_duplicate_rows_removed"],
            dups["near_duplicate_breakdown"]["diff_city_spelling_only"],
            dups["near_duplicate_breakdown"]["diff_tz_format_only_same_ist"],
            dups["near_duplicate_breakdown"]["diff_both_city_and_tz_same_ist"],
        ]
        render_chart(horizontal_bar_labels(dup_labels, dup_vals, "Non-Test Duplicate Rows Removed (3,685 Total)", "Rows Removed", color=NAVY, height=340))
    with c2:
        city_log = pd.DataFrame(cities["city_correction_log"])
        city_log["label"] = city_log["city_raw"].map(lambda s: f"'{s}' → ") + city_log["city_standardized"]
        render_chart(horizontal_bar_labels(city_log["label"].tolist(), city_log["row_count"].tolist(), f"City Spelling Corrections ({cities['rows_with_city_corrected']:,} Rows)", "Rows Corrected", color=TEAL, height=340))

    st.markdown("### Critical Data-Engineering Catches")
    st.markdown(
        f"""
        <div class="insight-box amber">
            <strong>• Mixed Timezones (UTC vs IST):</strong> <strong>{ts['raw_utc_rows_legacy_pos']:,}</strong> rows from <code>legacy_pos</code> were stamped in UTC (trailing <code>Z</code>) and converted to IST. <strong>{ts['raw_ist_rows_app']:,}</strong> rows from <code>app</code> were already in IST.<br>
            <strong>• Refund '-R' Suffix & 6-Hour Timestamp Lag:</strong> All <strong>{ref_v['cleaned_refund_rows']:,}</strong> cleaned refund rows appended <code>-R</code> to their parent <code>order_id</code> and were stamped <strong>+{ref_v['refund_lag_hours_median']:.1f} hours</strong> after the parent order. Linking refunds to parent orders prevented <strong>{ref_v['refund_ts_crossing_night_day_boundary']:,}</strong> night/day boundary misclassifications and <strong>{ref_v['refund_ts_crossing_launch_boundary']:,}</strong> launch-boundary misclassifications.<br>
            <strong>• QA Test Orders:</strong> <strong>{acct['test_rows_excluded']:,}</strong> test rows (<code>is_test == True</code>, 100% matching <code>C_TEST_QA</code>) were excluded before production analysis, including 17 duplicate test IDs.<br>
            <strong>• Store-Night Calendar:</strong> <strong>{cal_c['store_night_calendar_rows']:,} / {cal_c['expected_store_nights']:,}</strong> eligible store-nights verified ({cal_c['night_enabled_stores']} stores × {cal_c['nights_since_launch']} nights; <strong>{cal_c['store_nights_with_zero_orders']}</strong> zero-order nights).<br>
            <strong>• Raw Archive Integrity:</strong> <code>data/raw/Zippto-Dataset.zip</code> SHA-256 unchanged (<code>{cs['raw_archive']['sha256_after'][:16]}…</code>).
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.expander("View All 27 Automated Validation Assertions (Phase 2)"):
        chk_df = pd.DataFrame(
            [{"Assertion": k.replace("_", " ").title(), "Status": "PASS" if v else "FAIL"} for k, v in checks.items()]
        )
        st.dataframe(chk_df, hide_index=True, width="stretch", height=420)


# ---------------------------------------------------------------------------
# PAGE 8: BUSINESS RECOMMENDATIONS
# ---------------------------------------------------------------------------
def page_business_recommendations(dfs: dict, summary: dict) -> None:
    render_hero(
        "Business Recommendations",
        "Evidence-based strategic plan answering whether Zippto should continue, modify, or stop night delivery.",
    )

    st.markdown(
        """
        <div class="insight-box amber" style="font-size:1.02rem;">
            <strong>Strategic Verdict: MODIFY — Do Not Stop Night Delivery, and Do Not Subsidize It Blindly.</strong><br>
            Night delivery attracts sticky, incremental demand (<strong>16.89%</strong> order share, <strong>85.72%</strong> repeat rate, <strong>86.31%</strong> daytime overlap, positive <strong>+₹48.71/order</strong> variable margin). Losses come from <strong>fixed store operating costs in low-volume cities</strong> and an <strong>unprofitable free-delivery subsidy</strong> whose order lift faded to near zero by Week 8.
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("### Priority Action Plan")
    st.markdown(
        """
        <div class="rec-card high">
            <div class="rec-title">1. Stop Permanent Free Night Delivery (Priority: High)</div>
            In the 42,000-user randomized experiment, waiving the ₹25 night fee lowered variable contribution margin by <strong>−₹12.48 per assigned user (−30.96%, p = 5.50e-48)</strong>. The overall +14.85% lift declined steadily from <strong>+36.57% in Week 1</strong> to <strong>−0.03% in Week 8</strong>, without statistically significant lift in conversion (+0.35 pp, p = 0.377) or customer-level AOV (−₹0.45, p = 0.884). Before launching any future discount, test targeted or minimum-order-value thresholds (e.g., separate fee tiers) in a new controlled experiment.
        </div>
        <div class="rec-card high">
            <div class="rec-title">2. Right-Size Night Store Footprint in Low-Volume Cities (Priority: High)</div>
            Every city carries the exact same <strong>₹5,15,200</strong> fixed night store cost (4 stores × 56 nights). <strong>Bengaluru</strong> (−₹1.77/order) and <strong>Mumbai</strong> (−₹9.41/order) are close to break-even, whereas <strong>Gurugram</strong> (−₹50.65/order; ₹98.34 fixed/order) and <strong>Hyderabad</strong> (−₹52.14/order; ₹101.80 fixed/order) suffer from low night order density. Evaluate store consolidation, narrower peak night hours, or store-level P&amp;L optimization in Gurugram and Hyderabad.
        </div>
        <div class="rec-card good">
            <div class="rec-title">3. Retain &amp; Grow High-Value Night Customers (Priority: Medium)</div>
            Night customers place <strong>6.71 total orders</strong> since launch (vs 3.44 for non-night buyers), repeat at <strong>85.72%</strong> at night, and <strong>86.31%</strong> also buy during the day. Focus retention efforts on high-density dark-store catchments in Bengaluru and Mumbai rather than broad city-wide fee waivers.
        </div>
        <div class="rec-card med">
            <div class="rec-title">4. Address Quality, Daytime SLA &amp; Upstream Data Hygiene (Priority: Medium)</div>
            Investigate why night refund rate (<strong>2.72%</strong>) is higher than daytime (<strong>1.81%</strong>), and audit daytime staffing/capacity against its stricter 10-min SLA (<strong>66.58%</strong> on-time vs 80.31% on night's 15-min SLA). Fix upstream ingestion to standardize timestamps to UTC/IST consistently, enforce canonical city codes, and eliminate duplicate order writes.
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("### Decision Summary Matrix")
    matrix = pd.DataFrame(
        [
            ("Free night delivery (₹0 fee)", "−₹12.48 var. CM/user; lift fell +36.57% → −0.03%", "High", "Run new MOV/tier A/B test if needed"),
            ("Bengaluru & Mumbai night ops", "−₹1.77 & −₹9.41 CM/order (high order density)", "High", "Model city-level fee & cost scenarios"),
            ("Gurugram & Hyderabad night ops", "−₹50.65 & −₹52.14 CM/order (half the volume)", "High", "Audit store-level nights & consolidation"),
            ("Night refund rate", "2.72% night vs 1.81% day (parent-attributed)", "Medium", "Inspect item-level/packing root causes"),
            ("Daytime 10-min SLA", "66.58% on-time (10m) vs 80.31% night (15m)", "Medium", "Review daytime rider & store capacity"),
            ("Data pipeline hygiene", "102,224 UTC rows; 3,685 non-test dups; 13 cities", "Medium", "Standardize upstream event schema"),
        ],
        columns=["Area", "Validated Evidence (Phase 3)", "Priority", "Next Validation Step"],
    )
    st.dataframe(matrix, hide_index=True, width="stretch")

    st.markdown("### Analytical Limitations to Keep in Mind")
    st.markdown(
        """
        <div class="insight-box">
            • <strong>No intermediate fee tiers tested:</strong> The experiment tested only ₹0 vs ₹25 delivery fees; price elasticity between ₹0 and ₹25 and minimum-order-value thresholds remain untested.<br>
            • <strong>No city-specific counterfactual fee model:</strong> Historical Phase 3 outputs do not simulate how order volume would react if cities changed fees, so profitability under a ₹25 fee is not claimed here.<br>
            • <strong>Observation horizon:</strong> Post-launch data covers 8 weeks (Sep 28 – Nov 22, 2026); longer observation is required to confirm long-run steady-state demand.<br>
            • <strong>Excluded corporate costs:</strong> Marketing, customer support, payment gateway fees, and central overhead are outside <code>cost_sheet.json</code>.
        </div>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# MAIN APP ROUTER
# ---------------------------------------------------------------------------
def main() -> None:
    with st.sidebar:
        st.markdown(f'<div class="sidebar-brand">🦉 {BRAND_NAME}</div>', unsafe_allow_html=True)
        st.caption("Midnight-to-4 AM Delivery Analytics")
        page = st.radio(
            "Navigate",
            [
                "Executive Overview",
                "Business Performance",
                "Night vs Day Analysis",
                "City Profitability",
                "Experiment Analysis",
                "Customer Behaviour",
                "Data Quality",
                "Business Recommendations",
            ],
            label_visibility="collapsed",
        )
        st.markdown(
            """
            <div class="sidebar-badge">
                <strong>Data Mode:</strong> Read-Only<br>
                <strong>Source:</strong> Validated Phase 2/3 Outputs<br>
                <strong>Launch Date:</strong> 28 Sep 2026 IST<br>
                <strong>Night Window:</strong> 00:00–03:59 IST<br>
                <strong>Dataset Span:</strong> 16 Weeks (Aug–Nov 2026)
            </div>
            """,
            unsafe_allow_html=True,
        )

    try:
        dfs, summary = load_dashboard_data()
    except FileNotFoundError as exc:
        st.error(f"**Required data missing:** {exc}")
        st.stop()

    if page == "Executive Overview":
        page_executive_overview(dfs, summary)
    elif page == "Business Performance":
        page_business_performance(dfs, summary)
    elif page == "Night vs Day Analysis":
        page_night_vs_day(dfs, summary)
    elif page == "City Profitability":
        page_city_profitability(dfs, summary)
    elif page == "Experiment Analysis":
        page_experiment_analysis(dfs, summary)
    elif page == "Customer Behaviour":
        page_customer_behaviour(dfs, summary)
    elif page == "Data Quality":
        page_data_quality(dfs, summary)
    elif page == "Business Recommendations":
        page_business_recommendations(dfs, summary)


if __name__ == "__main__":
    main()
