-- ============================================================================
-- Zippto – Night Owl Analytics | Phase 6 SQL Analysis
-- File: sql/05_additional_analysis.sql
-- Purpose: Supplemental SQL queries for store-level night P&L, hourly demand,
--          promo codes, cancelled orders, and descriptive customer overlap.
-- ============================================================================

-- [ADD_STORE_NIGHT_PNL] Store-level night profitability (all 16 night-enabled stores)
WITH params AS (
    SELECT
        MAX(CASE WHEN param_key = 'gross_margin_on_goods' THEN param_value END) AS gm_rate,
        MAX(CASE WHEN param_key = 'packaging_cost_per_order' THEN param_value END) AS pkg_cost
    FROM cost_sheet
),
store_fixed AS (
    SELECT
        store_id,
        city,
        COUNT(*) AS store_nights,
        SUM(night_store_cost_inr) AS fixed_cost_inr
    FROM store_night_calendar
    GROUP BY store_id, city
),
store_var AS (
    SELECT
        d.store_id,
        COUNT(DISTINCT d.order_id) AS night_orders,
        SUM(p.gm_rate * (d.gmv - d.discount) + d.delivery_fee)
            - SUM(rc.rider_cost_per_order)
            - SUM(p.pkg_cost) AS var_cm_inr
    FROM cleaned_delivered_orders d
    CROSS JOIN params p
    JOIN cost_rider_by_hour rc ON d.order_hour_ist = rc.hour
    WHERE d.is_since_launch = 1
      AND d.is_night = 1
    GROUP BY d.store_id
)
SELECT
    f.store_id,
    f.city,
    f.store_nights,
    COALESCE(v.night_orders, 0) AS night_orders,
    ROUND(1.0 * COALESCE(v.night_orders, 0) / f.store_nights, 2) AS avg_orders_per_night,
    ROUND(COALESCE(v.var_cm_inr, 0.0), 2) AS var_cm_total_inr,
    ROUND(f.fixed_cost_inr, 2) AS fixed_cost_inr,
    ROUND(COALESCE(v.var_cm_inr, 0.0) - f.fixed_cost_inr, 2) AS net_night_cm_inr,
    ROUND((COALESCE(v.var_cm_inr, 0.0) - f.fixed_cost_inr) / NULLIF(v.night_orders, 0), 2) AS net_night_cm_per_order_inr
FROM store_fixed f
LEFT JOIN store_var v ON f.store_id = v.store_id
ORDER BY net_night_cm_per_order_inr ASC;

-- [ADD_HOURLY_PROFILE] Post-launch order volume and rider cost tier by IST hour
SELECT
    d.order_hour_ist,
    CASE WHEN d.is_night = 1 THEN 'Night' ELSE 'Day' END AS window_type,
    rc.rider_cost_per_order,
    COUNT(DISTINCT d.order_id) AS delivered_orders,
    ROUND(AVG(d.gmv), 2) AS avg_gmv_inr,
    ROUND(AVG(d.delivered_minutes), 2) AS avg_delivered_minutes
FROM cleaned_delivered_orders d
JOIN cost_rider_by_hour rc ON d.order_hour_ist = rc.hour
WHERE d.is_since_launch = 1
GROUP BY d.order_hour_ist, d.is_night, rc.rider_cost_per_order
ORDER BY d.order_hour_ist;

-- [ADD_PROMO_BREAKDOWN] Promo code usage (post-launch delivered orders)
SELECT
    CASE WHEN is_night = 1 THEN 'Night' ELSE 'Day' END AS segment,
    COALESCE(promo_code, 'NONE') AS promo_code,
    COUNT(DISTINCT order_id) AS delivered_orders,
    ROUND(AVG(gmv), 2) AS avg_gmv_inr,
    ROUND(AVG(discount), 2) AS avg_discount_inr,
    ROUND(AVG(delivery_fee), 2) AS avg_delivery_fee_inr
FROM cleaned_delivered_orders
WHERE is_since_launch = 1
GROUP BY is_night, COALESCE(promo_code, 'NONE')
ORDER BY is_night DESC, delivered_orders DESC;

-- [ADD_CANCELLED_SUMMARY] Cleaned cancelled orders post-launch by city & window
SELECT
    city,
    CASE WHEN is_night = 1 THEN 'Night' ELSE 'Day' END AS segment,
    COUNT(DISTINCT order_id) AS cancelled_orders,
    ROUND(SUM(gmv), 2) AS cancelled_gmv_inr
FROM cleaned_cancelled_orders
WHERE is_since_launch = 1
GROUP BY city, is_night
ORDER BY city, is_night DESC;

-- [ADD_CUSTOMER_OVERLAP_DESCRIPTIVE] Observational daytime ordering: night vs non-night buyers (all 42,000)
WITH user_orders AS (
    SELECT
        customer_id,
        SUM(CASE WHEN is_night = 1 THEN 1 ELSE 0 END) AS night_orders,
        SUM(CASE WHEN is_night = 0 THEN 1 ELSE 0 END) AS day_orders
    FROM cleaned_delivered_orders
    WHERE is_since_launch = 1
    GROUP BY customer_id
)
SELECT
    CASE WHEN COALESCE(u.night_orders, 0) >= 1 THEN 'Night Buyer (>=1 Night Ord)' ELSE 'Non-Night Buyer (0 Night Ord)' END AS customer_segment,
    COUNT(*) AS customers,
    SUM(CASE WHEN COALESCE(u.day_orders, 0) >= 1 THEN 1 ELSE 0 END) AS ordered_daytime,
    ROUND(100.0 * SUM(CASE WHEN COALESCE(u.day_orders, 0) >= 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS pct_ordered_daytime,
    ROUND(AVG(COALESCE(u.day_orders, 0)), 2) AS avg_day_orders,
    ROUND(AVG(COALESCE(u.night_orders, 0)), 2) AS avg_night_orders,
    ROUND(AVG(COALESCE(u.night_orders, 0) + COALESCE(u.day_orders, 0)), 2) AS avg_total_orders
FROM customers c
LEFT JOIN user_orders u ON c.customer_id = u.customer_id
GROUP BY CASE WHEN COALESCE(u.night_orders, 0) >= 1 THEN 'Night Buyer (>=1 Night Ord)' ELSE 'Non-Night Buyer (0 Night Ord)' END;
