"""
Reusable Plotly chart builders for ZIPPTO – NIGHT OWL ANALYTICS.

High-contrast palette on a clean light canvas for clear competition judging:
    - Night / Primary   : #1B2A4A (Midnight Navy)
    - Day / Secondary   : #D97706 (Deep Amber — strong contrast on white)
    - Positive / Teal   : #0F766E (Deep Teal)
    - Loss / Highlight  : #B91C1C (Crimson)
    - Muted Slate       : #334155 (Dark Slate)
"""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go

from dashboard.data_loader import fmt_inr, fmt_inr_compact

NAVY = "#1B2A4A"
AMBER = "#D97706"
TEAL = "#0F766E"
CRIMSON = "#B91C1C"
SLATE = "#475569"
DARK_TEXT = "#0F172A"
LIGHT_GRID = "#CBD5E1"
BLUE_MID = "#2563EB"
CONTROL_GRAY = "#334155"


def _apply_base_layout(fig: go.Figure, title: str, height: int = 365) -> go.Figure:
    fig.update_layout(
        title=dict(
            text=f"<b>{title}</b>",
            font=dict(size=15.5, color=DARK_TEXT, family="Segoe UI, Arial, sans-serif"),
            x=0.01,
            y=0.96,
        ),
        height=height,
        margin=dict(l=52, r=24, t=60, b=48),
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font=dict(color=DARK_TEXT, size=12.5, family="Segoe UI, Arial, sans-serif"),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            font=dict(size=12, color=DARK_TEXT),
        ),
        hoverlabel=dict(bgcolor="#FFFFFF", bordercolor=NAVY, font_size=12.5, font_color=DARK_TEXT),
    )
    fig.update_xaxes(
        showgrid=False,
        linecolor="#64748B",
        linewidth=1.2,
        tickfont=dict(size=12.5, color=DARK_TEXT),
        title_font=dict(size=13, color=DARK_TEXT),
        automargin=True,
    )
    fig.update_yaxes(
        showgrid=True,
        gridcolor=LIGHT_GRID,
        gridwidth=0.8,
        zeroline=True,
        zerolinecolor="#475569",
        zerolinewidth=1.2,
        tickfont=dict(size=12, color=DARK_TEXT),
        title_font=dict(size=13, color=DARK_TEXT),
        automargin=True,
    )
    return fig


def bar_night_vs_day(
    title: str,
    night_val: float,
    day_val: float,
    text_night: str,
    text_day: str,
    y_title: str = "",
    color_by_sign: bool = False,
    height: int = 350,
) -> go.Figure:
    colors = (
        [CRIMSON if night_val < 0 else TEAL, CRIMSON if day_val < 0 else TEAL]
        if color_by_sign
        else [NAVY, AMBER]
    )
    fig = go.Figure(
        go.Bar(
            x=["Night (00:00–03:59 IST)", "Day (04:00–23:59 IST)"],
            y=[night_val, day_val],
            text=[f"<b>{text_night}</b>", f"<b>{text_day}</b>"],
            textposition="outside",
            textfont=dict(size=13, color=DARK_TEXT),
            marker_color=colors,
            width=0.50,
            hovertemplate="<b>%{x}</b><br>%{text}<extra></extra>",
        )
    )
    vals = [night_val, day_val]
    y_min = min(0, min(vals) * 1.32)
    y_max = max(0, max(vals) * 1.26)
    fig.update_yaxes(title_text=y_title, range=[y_min, y_max])
    return _apply_base_layout(fig, title, height=height)


def donut_night_day_orders(night_orders: int, day_orders: int, height: int = 350) -> go.Figure:
    fig = go.Figure(
        go.Pie(
            labels=["Night (00:00–03:59 IST)", "Day (04:00–23:59 IST)"],
            values=[night_orders, day_orders],
            hole=0.56,
            marker=dict(colors=[NAVY, AMBER], line=dict(color="#FFFFFF", width=2)),
            textinfo="label+percent",
            textposition="outside",
            textfont=dict(size=12.5, color=DARK_TEXT),
            hovertemplate="<b>%{label}</b><br>Orders: %{value:,}<br>Share: %{percent}<extra></extra>",
        )
    )
    fig.update_layout(showlegend=False)
    fig.add_annotation(
        text=f"<b>{night_orders + day_orders:,}</b><br><span style='font-size:12px;color:#334155'>Orders SL</span>",
        x=0.5, y=0.5, font_size=15, showarrow=False, font_color=DARK_TEXT,
    )
    fig = _apply_base_layout(fig, "Night vs Day Order Share (Since Launch)", height=height)
    fig.update_layout(margin=dict(l=24, r=24, t=58, b=24))
    return fig


def bar_city_metric(
    df: pd.DataFrame,
    y_col: str,
    title: str,
    y_title: str = "",
    fmt_type: str = "int",
    highlight_worst: bool = False,
    highlight_color: str = CRIMSON,
    default_color: str = NAVY,
    height: int = 365,
) -> go.Figure:
    d = df.sort_values(y_col, ascending=highlight_worst).copy()
    if fmt_type == "inr":
        labels = [fmt_inr(v, 2) for v in d[y_col]]
    elif fmt_type == "inr_signed":
        labels = [fmt_inr(v, 2, signed=True) for v in d[y_col]]
    elif fmt_type == "inr_compact":
        labels = [fmt_inr_compact(v) for v in d[y_col]]
    else:
        labels = [f"{int(round(v)):,}" for v in d[y_col]]

    if highlight_worst and len(d) > 0:
        worst_val = d[y_col].min()
        colors = [highlight_color if v == worst_val else SLATE for v in d[y_col]]
    else:
        colors = [default_color] * len(d)

    fig = go.Figure(
        go.Bar(
            x=d["city"],
            y=d[y_col],
            text=[f"<b>{lbl}</b>" for lbl in labels],
            textposition="outside",
            textfont=dict(size=12.5, color=DARK_TEXT),
            marker_color=colors,
            width=0.52,
            hovertemplate="<b>%{x}</b><br>%{text}<extra></extra>",
        )
    )
    vals = d[y_col].tolist()
    y_min = min(0, min(vals) * 1.32) if vals else 0
    y_max = max(0, max(vals) * 1.24) if vals else 1
    fig.update_yaxes(title_text=y_title, range=[y_min, y_max])
    return _apply_base_layout(fig, title, height=height)


def grouped_city_profitability(df: pd.DataFrame, height: int = 400) -> go.Figure:
    d = df.sort_values("night_cm_per_order_inr", ascending=True)
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            name="Variable CM / Order",
            x=d["city"],
            y=d["night_variable_cm_per_order_inr"],
            text=[f"<b>{fmt_inr(v, 2, signed=True)}</b>" for v in d["night_variable_cm_per_order_inr"]],
            textposition="outside",
            textfont=dict(size=12, color=DARK_TEXT),
            marker_color=TEAL,
        )
    )
    fig.add_trace(
        go.Bar(
            name="Fixed Store Cost / Order",
            x=d["city"],
            y=-d["night_fixed_cost_per_order_inr"],
            text=[f"<b>{fmt_inr(-v, 2, signed=True)}</b>" for v in d["night_fixed_cost_per_order_inr"]],
            textposition="outside",
            textfont=dict(size=12, color=DARK_TEXT),
            marker_color=AMBER,
        )
    )
    fig.add_trace(
        go.Bar(
            name="Fully Allocated CM / Order",
            x=d["city"],
            y=d["night_cm_per_order_inr"],
            text=[f"<b>{fmt_inr(v, 2, signed=True)}</b>" for v in d["night_cm_per_order_inr"]],
            textposition="outside",
            textfont=dict(size=12, color=DARK_TEXT),
            marker_color=CRIMSON,
        )
    )
    fig.update_layout(barmode="group")
    y_min = min(-d["night_fixed_cost_per_order_inr"].max(), d["night_cm_per_order_inr"].min()) * 1.28
    y_max = d["night_variable_cm_per_order_inr"].max() * 1.36
    fig.update_yaxes(title_text="₹ per Night Order", range=[y_min, y_max])
    return _apply_base_layout(fig, "City Night Unit Economics: Variable vs Fixed vs Net CM / Order", height=height)


def experiment_bar(
    title: str,
    free_val: float,
    ctrl_val: float,
    free_label: str,
    ctrl_label: str,
    y_title: str = "",
    free_color: str = BLUE_MID,
    height: int = 350,
) -> go.Figure:
    fig = go.Figure(
        go.Bar(
            x=["Free Delivery (Treatment)", "Control (₹25 Fee)"],
            y=[free_val, ctrl_val],
            text=[f"<b>{free_label}</b>", f"<b>{ctrl_label}</b>"],
            textposition="outside",
            textfont=dict(size=13, color=DARK_TEXT),
            marker_color=[free_color, CONTROL_GRAY],
            width=0.48,
            hovertemplate="<b>%{x}</b><br>%{text}<extra></extra>",
        )
    )
    vals = [free_val, ctrl_val]
    fig.update_yaxes(title_text=y_title, range=[min(0, min(vals) * 1.24), max(vals) * 1.26])
    return _apply_base_layout(fig, title, height=height)


def weekly_lift_line(df_weekly: pd.DataFrame, height: int = 415) -> go.Figure:
    d = df_weekly.sort_values("week_since_launch").copy()
    x_labels = [f"Week {int(w)}" for w in d["week_since_launch"]]

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=x_labels + x_labels[::-1],
            y=d["lift_ci95_high_pct"].tolist() + d["lift_ci95_low_pct"].tolist()[::-1],
            fill="toself",
            fillcolor="rgba(37, 99, 235, 0.14)",
            line=dict(color="rgba(255,255,255,0)"),
            hoverinfo="skip",
            name="95% CI (Lift %)",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=x_labels,
            y=d["lift_pct"],
            mode="lines+markers+text",
            line=dict(color=NAVY, width=3.2),
            marker=dict(
                size=10,
                color=[TEAL if v > 0 else CRIMSON for v in d["lift_pct"]],
                line=dict(color="white", width=1.8),
            ),
            text=[f"<b>{v:+.2f}%</b>" for v in d["lift_pct"]],
            textposition="top center",
            textfont=dict(size=12, color=DARK_TEXT),
            name="Weekly Order Lift (%)",
            customdata=list(zip(d["week_start_ist"], d["week_end_ist"], d["welch_p_value"])),
            hovertemplate=(
                "<b>%{x}</b> (%{customdata[0]} to %{customdata[1]})<br>"
                "Lift: <b>%{y:+.2f}%</b><br>"
                "Welch p-value: %{customdata[2]:.4g}<extra></extra>"
            ),
        )
    )
    fig.add_hline(
        y=0,
        line_dash="dash",
        line_color=CRIMSON,
        line_width=1.6,
        annotation_text="0% Lift (No Effect)",
        annotation_font=dict(size=12, color=CRIMSON),
        annotation_position="bottom right",
    )
    y_min = min(-12, d["lift_ci95_low_pct"].min() - 4)
    y_max = d["lift_ci95_high_pct"].max() + 9
    fig.update_yaxes(title_text="% Lift in Night Orders / Assigned User", range=[y_min, y_max])
    return _apply_base_layout(fig, "Weekly Night Order Lift (%) — Free Delivery vs Control (All 42,000 Users)", height=height)


def grouped_customer_orders_chart(df_beh: pd.DataFrame, height: int = 370) -> go.Figure:
    night_row = df_beh.loc[df_beh["customer_segment"].str.startswith("Night Customer")].iloc[0]
    non_row = df_beh.loc[df_beh["customer_segment"].str.startswith("Non-Night")].iloc[0]
    labels = ["Avg Day Orders", "Avg Night Orders", "Avg Total Orders"]
    night_vals = [
        float(night_row["avg_day_orders_per_customer_sl"]),
        float(night_row["avg_night_orders_per_customer_sl"]),
        float(night_row["avg_total_orders_per_customer_sl"]),
    ]
    non_vals = [
        float(non_row["avg_day_orders_per_customer_sl"]),
        float(non_row["avg_night_orders_per_customer_sl"]),
        float(non_row["avg_total_orders_per_customer_sl"]),
    ]
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            name="Night Customers (≥1 Night Ord)",
            x=labels,
            y=night_vals,
            text=[f"<b>{v:.2f}</b>" for v in night_vals],
            textposition="outside",
            textfont=dict(size=12.5, color=DARK_TEXT),
            marker_color=NAVY,
        )
    )
    fig.add_trace(
        go.Bar(
            name="Non-Night Customers (0 Night Ord)",
            x=labels,
            y=non_vals,
            text=[f"<b>{v:.2f}</b>" for v in non_vals],
            textposition="outside",
            textfont=dict(size=12.5, color=DARK_TEXT),
            marker_color=AMBER,
        )
    )
    fig.update_layout(barmode="group")
    fig.update_yaxes(title_text="Orders per Customer (Since Launch)", range=[0, max(night_vals + non_vals) * 1.25])
    return _apply_base_layout(fig, "Orders per Customer: Night vs Non-Night Buyers (Descriptive)", height=height)


def data_cleaning_waterfall(acct: dict, height: int = 390) -> go.Figure:
    fig = go.Figure(
        go.Waterfall(
            orientation="v",
            measure=["absolute", "relative", "relative", "relative", "total"],
            x=[
                "Raw Orders<br>(orders.csv)",
                "QA Test Rows<br>(is_test=True)",
                "Exact Raw<br>Duplicates",
                "Near-Equiv.<br>Duplicates",
                "Clean Production<br>Records",
            ],
            y=[
                acct["raw_orders_rows"],
                -acct["test_rows_excluded"],
                -acct["exact_duplicate_rows_removed_non_test"],
                -acct["near_duplicate_rows_removed_non_test"],
                acct["raw_orders_rows"]
                - acct["test_rows_excluded"]
                - acct["duplicate_rows_removed_non_test"],
            ],
            text=[
                f"<b>{acct['raw_orders_rows']:,}</b>",
                f"<b>-{acct['test_rows_excluded']:,}</b>",
                f"<b>-{acct['exact_duplicate_rows_removed_non_test']:,}</b>",
                f"<b>-{acct['near_duplicate_rows_removed_non_test']:,}</b>",
                f"<b>{acct['cleaned_delivered_orders'] + acct['cleaned_cancelled_orders'] + acct['cleaned_refunds']:,}</b>",
            ],
            textposition="outside",
            textfont=dict(size=12, color=DARK_TEXT),
            connector={"line": {"color": "#64748B", "width": 1.4}},
            increasing={"marker": {"color": TEAL}},
            decreasing={"marker": {"color": CRIMSON}},
            totals={"marker": {"color": NAVY}},
        )
    )
    fig.update_yaxes(title_text="Row Count", range=[300000, 355000])
    return _apply_base_layout(fig, "Data Cleaning Row-Accounting Waterfall (Zoomed Scale)", height=height)


def horizontal_bar_labels(labels: list[str], values: list[int], title: str, x_title: str, color: str = NAVY, height: int = 350) -> go.Figure:
    fig = go.Figure(
        go.Bar(
            y=labels,
            x=values,
            orientation="h",
            text=[f"<b>{v:,}</b>" for v in values],
            textposition="outside",
            textfont=dict(size=12, color=DARK_TEXT),
            marker_color=color,
            hovertemplate="<b>%{y}</b><br>Rows: %{x:,}<extra></extra>",
        )
    )
    fig.update_xaxes(title_text=x_title, range=[0, max(values) * 1.24] if values else [0, 1], showgrid=True, gridcolor=LIGHT_GRID)
    fig.update_yaxes(showgrid=False, autorange="reversed")
    return _apply_base_layout(fig, title, height=height)
