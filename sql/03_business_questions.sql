-- ============================================================================
-- Zippto – Night Owl Analytics | Phase 6 SQL Analysis
-- File: sql/03_business_questions.sql
-- Purpose: Official SQL queries answering all 12 competition business questions
--          (Q1–Q12). Note: Refunds are ALWAYS aggregated by parent_order_id first
--          to avoid double counting, and inherit parent IST/night-day/launch flags.
-- ============================================================================

-- [Q01_DELIVERED_ORDERS_16W] Total cleaned delivered orders across all 16 weeks
SELECT
    COUNT(DISTINCT order_id) AS delivered_orders_all_16_weeks,
    MIN(created_at_ist) AS min_created_at_ist,
    MAX(created_at_ist) AS max_created_at_ist
FROM cleaned_delivered_orders;

-- [Q02_NET_GMV_BY_CITY] Net GMV (GMV minus linked refunds) by city since launch, ranked
WITH refunds_by_parent AS (
    SELECT
        parent_order_id,
        SUM(ABS(gmv)) AS refund_gmv_abs
    FROM cleaned_refunds
    WHERE is_since_launch = 1
    GROUP BY parent_order_id
),
city_gmv AS (
    SELECT
        d.city,
        COUNT(DISTINCT d.order_id) AS delivered_orders,
        SUM(d.gmv) AS gross_gmv_inr,
        COALESCE(SUM(r.refund_gmv_abs), 0.0) AS refund_gmv_abs_inr,
        SUM(d.gmv) - COALESCE(SUM(r.refund_gmv_abs), 0.0) AS net_gmv_inr
    FROM cleaned_delivered_orders d
    LEFT JOIN refunds_by_parent r
      ON d.order_id = r.parent_order_id
    WHERE d.is_since_launch = 1
    GROUP BY d.city
)
SELECT
    RANK() OVER (ORDER BY net_gmv_inr DESC) AS net_gmv_rank,
    city,
    delivered_orders,
    ROUND(gross_gmv_inr, 2) AS gross_gmv_inr,
    ROUND(refund_gmv_abs_inr, 2) AS refund_gmv_abs_inr,
    ROUND(net_gmv_inr, 2) AS net_gmv_inr
FROM city_gmv
ORDER BY net_gmv_rank;

-- [Q03_NIGHT_ORDER_SHARE] Night order share (%) since launch (00:00–03:59 IST)
SELECT
    SUM(CASE WHEN is_night = 1 THEN 1 ELSE 0 END) AS night_orders,
    SUM(CASE WHEN is_night = 0 THEN 1 ELSE 0 END) AS day_orders,
    COUNT(DISTINCT order_id) AS total_orders_since_launch,
    ROUND(100.0 * SUM(CASE WHEN is_night = 1 THEN 1 ELSE 0 END) / COUNT(DISTINCT order_id), 4) AS night_order_share_pct
FROM cleaned_delivered_orders
WHERE is_since_launch = 1;

-- [Q04_AOV_NIGHT_VS_DAY] Average Order Value (gross GMV) — Night vs Day since launch
SELECT
    CASE WHEN is_night = 1 THEN 'Night (00:00-03:59 IST)' ELSE 'Day (04:00-23:59 IST)' END AS segment,
    COUNT(DISTINCT order_id) AS delivered_orders,
    ROUND(SUM(gmv), 2) AS total_gross_gmv_inr,
    ROUND(AVG(gmv), 2) AS aov_gross_gmv_inr
FROM cleaned_delivered_orders
WHERE is_since_launch = 1
GROUP BY is_night
ORDER BY is_night DESC;

-- [Q05_ONTIME_PCT_NIGHT_VS_DAY] On-time delivery % since launch
-- IMPORTANT CAVEAT: Night uses a 15-minute SLA while Day uses a 10-minute SLA.
-- Raw percentages are NOT directly apples-to-apples comparable across different SLAs.
SELECT
    CASE WHEN is_night = 1 THEN 'Night (00:00-03:59 IST)' ELSE 'Day (04:00-23:59 IST)' END AS segment,
    COUNT(DISTINCT order_id) AS delivered_orders,
    SUM(CASE WHEN delivered_minutes <= promised_minutes THEN 1 ELSE 0 END) AS on_time_orders,
    ROUND(100.0 * SUM(CASE WHEN delivered_minutes <= promised_minutes THEN 1 ELSE 0 END) / COUNT(DISTINCT order_id), 2) AS on_time_pct,
    ROUND(AVG(promised_minutes), 1) AS avg_promised_sla_minutes,
    ROUND(AVG(delivered_minutes), 2) AS avg_delivered_minutes
FROM cleaned_delivered_orders
WHERE is_since_launch = 1
GROUP BY is_night
ORDER BY is_night DESC;

-- [Q06_CONTRIBUTION_MARGIN_NIGHT_VS_DAY] Official Contribution Margin — Night vs Day
-- Net Revenue = (gross_margin_on_goods * (GMV - discount)) + delivery_fee
-- Variable CM = Net Revenue - Rider Cost (by IST hour) - Packaging Cost (₹7/order)
-- Fixed Night Store Cost = SUM(store_night_calendar.night_store_cost_inr) ONCE (896 x ₹2,300 = ₹2,060,800)
WITH params AS (
    SELECT
        MAX(CASE WHEN param_key = 'gross_margin_on_goods' THEN param_value END) AS gm_rate,
        MAX(CASE WHEN param_key = 'packaging_cost_per_order' THEN param_value END) AS pkg_cost
    FROM cost_sheet
),
fixed_night_cost AS (
    SELECT
        COUNT(*) AS total_store_nights,
        SUM(night_store_cost_inr) AS total_night_store_cost_inr
    FROM store_night_calendar
),
seg_agg AS (
    SELECT
        d.is_night,
        COUNT(DISTINCT d.order_id) AS delivered_orders,
        SUM(d.gmv) AS gross_gmv_inr,
        SUM(d.discount) AS discount_inr,
        SUM(d.delivery_fee) AS delivery_fee_inr,
        SUM(p.gm_rate * (d.gmv - d.discount) + d.delivery_fee) AS net_revenue_inr,
        SUM(rc.rider_cost_per_order) AS rider_cost_inr,
        SUM(p.pkg_cost) AS packaging_cost_inr,
        SUM(p.gm_rate * (d.gmv - d.discount) + d.delivery_fee)
            - SUM(rc.rider_cost_per_order)
            - SUM(p.pkg_cost) AS variable_cm_total_inr
    FROM cleaned_delivered_orders d
    CROSS JOIN params p
    JOIN cost_rider_by_hour rc
      ON d.order_hour_ist = rc.hour
    WHERE d.is_since_launch = 1
    GROUP BY d.is_night
)
SELECT
    CASE WHEN s.is_night = 1 THEN 'Night (00:00-03:59 IST)' ELSE 'Day (04:00-23:59 IST)' END AS segment,
    s.delivered_orders,
    ROUND(s.net_revenue_inr, 2) AS net_revenue_inr,
    ROUND(s.rider_cost_inr, 2) AS rider_cost_inr,
    ROUND(s.packaging_cost_inr, 2) AS packaging_cost_inr,
    ROUND(s.variable_cm_total_inr, 2) AS variable_cm_total_inr,
    ROUND(s.variable_cm_total_inr / s.delivered_orders, 2) AS variable_cm_per_order_inr,
    CASE WHEN s.is_night = 1 THEN f.total_store_nights ELSE 0 END AS store_nights,
    ROUND(CASE WHEN s.is_night = 1 THEN f.total_night_store_cost_inr ELSE 0.0 END, 2) AS fixed_night_store_cost_inr,
    ROUND(s.variable_cm_total_inr - CASE WHEN s.is_night = 1 THEN f.total_night_store_cost_inr ELSE 0.0 END, 2) AS total_cm_inr,
    ROUND((s.variable_cm_total_inr - CASE WHEN s.is_night = 1 THEN f.total_night_store_cost_inr ELSE 0.0 END) / s.delivered_orders, 2) AS total_cm_per_order_inr
FROM seg_agg s
CROSS JOIN fixed_night_cost f
ORDER BY s.is_night DESC;

-- [Q07_CITY_NIGHT_CM_WORST] Night Contribution Margin per order by city (worst first)
WITH params AS (
    SELECT
        MAX(CASE WHEN param_key = 'gross_margin_on_goods' THEN param_value END) AS gm_rate,
        MAX(CASE WHEN param_key = 'packaging_cost_per_order' THEN param_value END) AS pkg_cost
    FROM cost_sheet
),
city_fixed AS (
    SELECT
        city,
        COUNT(*) AS store_nights,
        SUM(night_store_cost_inr) AS fixed_store_cost_inr
    FROM store_night_calendar
    GROUP BY city
),
city_night_var AS (
    SELECT
        d.city,
        COUNT(DISTINCT d.order_id) AS night_orders,
        SUM(p.gm_rate * (d.gmv - d.discount) + d.delivery_fee) AS net_revenue_inr,
        SUM(rc.rider_cost_per_order) AS rider_cost_inr,
        SUM(p.pkg_cost) AS packaging_cost_inr,
        SUM(p.gm_rate * (d.gmv - d.discount) + d.delivery_fee)
            - SUM(rc.rider_cost_per_order)
            - SUM(p.pkg_cost) AS variable_cm_total_inr
    FROM cleaned_delivered_orders d
    CROSS JOIN params p
    JOIN cost_rider_by_hour rc
      ON d.order_hour_ist = rc.hour
    WHERE d.is_since_launch = 1
      AND d.is_night = 1
    GROUP BY d.city
)
SELECT
    RANK() OVER (ORDER BY (v.variable_cm_total_inr - f.fixed_store_cost_inr) / v.night_orders ASC) AS worst_cm_rank,
    v.city,
    v.night_orders,
    f.store_nights,
    ROUND(v.variable_cm_total_inr / v.night_orders, 2) AS variable_cm_per_order_inr,
    ROUND(f.fixed_store_cost_inr, 2) AS fixed_store_cost_inr,
    ROUND(f.fixed_store_cost_inr / v.night_orders, 2) AS fixed_cost_per_order_inr,
    ROUND(v.variable_cm_total_inr - f.fixed_store_cost_inr, 2) AS total_night_cm_inr,
    ROUND((v.variable_cm_total_inr - f.fixed_store_cost_inr) / v.night_orders, 2) AS night_cm_per_order_inr
FROM city_night_var v
JOIN city_fixed f
  ON v.city = f.city
ORDER BY night_cm_per_order_inr ASC;

-- [Q08_NIGHT_REPEAT_RATE] Night repeat customer rate (2+ night orders / 1+ night orders SL)
WITH customer_night_orders AS (
    SELECT
        customer_id,
        COUNT(DISTINCT order_id) AS night_order_count
    FROM cleaned_delivered_orders
    WHERE is_since_launch = 1
      AND is_night = 1
    GROUP BY customer_id
)
SELECT
    COUNT(*) AS customers_ge1_night_order,
    SUM(CASE WHEN night_order_count >= 2 THEN 1 ELSE 0 END) AS customers_ge2_night_orders,
    ROUND(100.0 * SUM(CASE WHEN night_order_count >= 2 THEN 1 ELSE 0 END) / COUNT(*), 4) AS night_repeat_rate_pct
FROM customer_night_orders;

-- [Q09_REFUND_RATE_NIGHT_VS_DAY] Refund rate (abs refund GMV / gross GMV * 100)
-- Refunds use parent_order_id attribution (parent IST timestamp, NOT lagged refund timestamp).
WITH refunds_by_parent AS (
    SELECT
        parent_order_id,
        SUM(ABS(gmv)) AS refund_gmv_abs
    FROM cleaned_refunds
    WHERE is_since_launch = 1
    GROUP BY parent_order_id
)
SELECT
    CASE WHEN d.is_night = 1 THEN 'Night (00:00-03:59 IST)' ELSE 'Day (04:00-23:59 IST)' END AS segment,
    ROUND(COALESCE(SUM(r.refund_gmv_abs), 0.0), 2) AS refunded_gmv_abs_inr,
    ROUND(SUM(d.gmv), 2) AS gross_gmv_inr,
    ROUND(100.0 * COALESCE(SUM(r.refund_gmv_abs), 0.0) / SUM(d.gmv), 4) AS refund_rate_pct
FROM cleaned_delivered_orders d
LEFT JOIN refunds_by_parent r
  ON d.order_id = r.parent_order_id
WHERE d.is_since_launch = 1
GROUP BY d.is_night
ORDER BY d.is_night DESC;

-- [Q10_DUPLICATES_REMOVED] Phase 2 audited duplicate order rows removed
-- Clearly distinguishes 3,685 non-test duplicate rows removed from 3,702 raw duplicate groups (incl. 17 test dup groups).
SELECT
    metric_name,
    metric_value,
    notes
FROM cleaning_audit_metrics
WHERE metric_name IN (
    'exact_duplicate_rows_removed_non_test',
    'near_duplicate_rows_removed_non_test',
    'duplicate_rows_removed_non_test',
    'test_duplicate_order_ids_excluded',
    'raw_order_id_dup_groups_incl_test'
)
ORDER BY metric_name;

-- [Q11_RAW_UTC_ROWS] Raw order rows stamped in UTC (verified directly from raw orders.csv)
SELECT
    metric_name,
    metric_value,
    notes
FROM cleaning_audit_metrics
WHERE metric_name = 'raw_utc_rows_legacy_pos';

-- [Q12_EXPERIMENT_HEADLINE] Quick headline lift (full 12-metric readout in 04_experiment_analysis.sql)
WITH user_night AS (
    SELECT
        customer_id,
        COUNT(DISTINCT order_id) AS night_orders
    FROM cleaned_delivered_orders
    WHERE is_since_launch = 1
      AND is_night = 1
    GROUP BY customer_id
),
grp AS (
    SELECT
        e.experiment_group,
        COUNT(*) AS assigned_users,
        SUM(COALESCE(u.night_orders, 0)) AS night_orders,
        1.0 * SUM(COALESCE(u.night_orders, 0)) / COUNT(*) AS night_orders_per_user
    FROM experiment_assignment e
    LEFT JOIN user_night u
      ON e.customer_id = u.customer_id
    GROUP BY e.experiment_group
)
SELECT
    f.assigned_users AS free_delivery_users,
    c.assigned_users AS control_users,
    f.night_orders AS free_delivery_night_orders,
    c.night_orders AS control_night_orders,
    ROUND(f.night_orders_per_user, 6) AS free_delivery_orders_per_user,
    ROUND(c.night_orders_per_user, 6) AS control_orders_per_user,
    ROUND(100.0 * (f.night_orders_per_user - c.night_orders_per_user) / c.night_orders_per_user, 4) AS lift_pct
FROM grp f
JOIN grp c
  ON f.experiment_group = 'free_delivery'
 AND c.experiment_group = 'control';
