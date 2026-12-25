-- ============================================================================
-- Zippto – Night Owl Analytics | Phase 6 SQL Analysis
-- File: sql/04_experiment_analysis.sql
-- Purpose: Comprehensive Q12 Free Night Delivery A/B experiment queries using
--          ALL 42,000 assigned users (intention-to-treat).
-- ============================================================================

-- [EXP_FULL_METRICS] All 12 requested Q12 metrics by experiment group
WITH params AS (
    SELECT
        MAX(CASE WHEN param_key = 'gross_margin_on_goods' THEN param_value END) AS gm_rate,
        MAX(CASE WHEN param_key = 'packaging_cost_per_order' THEN param_value END) AS pkg_cost
    FROM cost_sheet
),
user_night AS (
    SELECT
        d.customer_id,
        COUNT(DISTINCT d.order_id) AS night_orders,
        SUM(d.gmv) AS night_gmv,
        SUM(p.gm_rate * (d.gmv - d.discount) + d.delivery_fee)
            - SUM(rc.rider_cost_per_order)
            - SUM(p.pkg_cost) AS night_var_cm
    FROM cleaned_delivered_orders d
    CROSS JOIN params p
    JOIN cost_rider_by_hour rc
      ON d.order_hour_ist = rc.hour
    WHERE d.is_since_launch = 1
      AND d.is_night = 1
    GROUP BY d.customer_id
),
user_day AS (
    SELECT
        customer_id,
        COUNT(DISTINCT order_id) AS day_orders,
        SUM(gmv) AS day_gmv
    FROM cleaned_delivered_orders
    WHERE is_since_launch = 1
      AND is_night = 0
    GROUP BY customer_id
)
SELECT
    e.experiment_group,
    COUNT(*) AS assigned_users,
    SUM(COALESCE(n.night_orders, 0)) AS night_orders,
    SUM(CASE WHEN COALESCE(n.night_orders, 0) >= 1 THEN 1 ELSE 0 END) AS night_converters,
    ROUND(100.0 * SUM(CASE WHEN COALESCE(n.night_orders, 0) >= 1 THEN 1 ELSE 0 END) / COUNT(*), 4) AS night_conversion_rate_pct,
    ROUND(1.0 * SUM(COALESCE(n.night_orders, 0)) / COUNT(*), 6) AS night_orders_per_assigned_user,
    ROUND(1.0 * SUM(COALESCE(n.night_orders, 0)) / SUM(CASE WHEN COALESCE(n.night_orders, 0) >= 1 THEN 1 ELSE 0 END), 4) AS night_orders_per_converter,
    ROUND(SUM(COALESCE(n.night_gmv, 0.0)) / COUNT(*), 2) AS night_gmv_per_assigned_user_inr,
    ROUND(AVG(CASE WHEN COALESCE(n.night_orders, 0) >= 1 THEN n.night_gmv / n.night_orders END), 2) AS customer_level_night_aov_inr,
    ROUND(SUM(COALESCE(n.night_var_cm, 0.0)) / COUNT(*), 2) AS variable_cm_per_assigned_user_inr,
    ROUND(SUM(COALESCE(n.night_var_cm, 0.0)) / SUM(COALESCE(n.night_orders, 0)), 2) AS variable_cm_per_night_order_inr,
    ROUND(1.0 * SUM(COALESCE(dy.day_orders, 0)) / COUNT(*), 4) AS day_orders_per_assigned_user,
    ROUND(1.0 * (SUM(COALESCE(n.night_orders, 0)) + SUM(COALESCE(dy.day_orders, 0))) / COUNT(*), 4) AS total_orders_per_assigned_user
FROM experiment_assignment e
LEFT JOIN user_night n ON e.customer_id = n.customer_id
LEFT JOIN user_day dy ON e.customer_id = dy.customer_id
GROUP BY e.experiment_group
ORDER BY e.experiment_group DESC;

-- [EXP_CITY_BALANCE] Randomization balance across the 4 cities
SELECT
    c.city,
    SUM(CASE WHEN e.experiment_group = 'free_delivery' THEN 1 ELSE 0 END) AS free_delivery_users,
    SUM(CASE WHEN e.experiment_group = 'control' THEN 1 ELSE 0 END) AS control_users,
    COUNT(*) AS total_users,
    ROUND(100.0 * SUM(CASE WHEN e.experiment_group = 'free_delivery' THEN 1 ELSE 0 END) / COUNT(*), 2) AS free_delivery_share_pct
FROM experiment_assignment e
JOIN customers c ON e.customer_id = c.customer_id
GROUP BY c.city
ORDER BY total_users DESC;

-- [EXP_PRELAUNCH_AA] Pre-launch A/A check (ALL pre-launch delivered orders before 2026-09-28)
WITH pre_user AS (
    SELECT
        customer_id,
        COUNT(DISTINCT order_id) AS pre_orders
    FROM cleaned_delivered_orders
    WHERE is_since_launch = 0
    GROUP BY customer_id
)
SELECT
    e.experiment_group,
    COUNT(*) AS assigned_users,
    SUM(COALESCE(p.pre_orders, 0)) AS total_pre_launch_orders,
    ROUND(1.0 * SUM(COALESCE(p.pre_orders, 0)) / COUNT(*), 4) AS pre_orders_per_assigned_user
FROM experiment_assignment e
LEFT JOIN pre_user p ON e.customer_id = p.customer_id
GROUP BY e.experiment_group
ORDER BY e.experiment_group DESC;

-- [EXP_DELIVERY_FEE_COMPLIANCE] Verify 100% treatment compliance (₹0 vs ₹25 at night)
SELECT
    e.experiment_group,
    d.delivery_fee,
    COUNT(DISTINCT d.order_id) AS night_orders
FROM cleaned_delivered_orders d
JOIN experiment_assignment e ON d.customer_id = e.customer_id
WHERE d.is_since_launch = 1
  AND d.is_night = 1
GROUP BY e.experiment_group, d.delivery_fee
ORDER BY e.experiment_group DESC, d.delivery_fee ASC;

-- [EXP_WEEKLY_LIFT] Exploratory weekly night order lift (Weeks 1–8 post-launch; all 42,000 users)
WITH user_totals AS (
    SELECT
        SUM(CASE WHEN experiment_group = 'free_delivery' THEN 1 ELSE 0 END) AS free_users,
        SUM(CASE WHEN experiment_group = 'control' THEN 1 ELSE 0 END) AS ctrl_users
    FROM experiment_assignment
),
weekly_orders AS (
    SELECT
        CAST((julianday(d.order_date_ist) - julianday('2026-09-28')) / 7 AS INTEGER) + 1 AS week_since_launch,
        SUM(CASE WHEN e.experiment_group = 'free_delivery' THEN 1 ELSE 0 END) AS free_orders,
        SUM(CASE WHEN e.experiment_group = 'control' THEN 1 ELSE 0 END) AS ctrl_orders
    FROM cleaned_delivered_orders d
    JOIN experiment_assignment e ON d.customer_id = e.customer_id
    WHERE d.is_since_launch = 1
      AND d.is_night = 1
    GROUP BY week_since_launch
)
SELECT
    w.week_since_launch,
    w.week_since_launch + 8 AS dataset_week,
    w.free_orders,
    w.ctrl_orders,
    ROUND(1.0 * w.free_orders / u.free_users, 4) AS free_orders_per_user,
    ROUND(1.0 * w.ctrl_orders / u.ctrl_users, 4) AS ctrl_orders_per_user,
    ROUND(100.0 * ((1.0 * w.free_orders / u.free_users) - (1.0 * w.ctrl_orders / u.ctrl_users)) / (1.0 * w.ctrl_orders / u.ctrl_users), 2) AS lift_pct
FROM weekly_orders w
CROSS JOIN user_totals u
ORDER BY w.week_since_launch;
