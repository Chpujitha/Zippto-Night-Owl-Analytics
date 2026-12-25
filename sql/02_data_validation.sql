-- ============================================================================
-- Zippto – Night Owl Analytics | Phase 6 SQL Analysis
-- File: sql/02_data_validation.sql
-- Purpose: Automated SQL integrity checks verifying row counts, uniqueness,
--          referential integrity, nulls, store-night calendar completeness,
--          and experiment assignment integrity.
-- ============================================================================

-- [VAL_ROW_COUNTS] Row counts across every loaded SQLite table
SELECT 'customers' AS table_name, COUNT(*) AS row_count FROM customers
UNION ALL SELECT 'stores', COUNT(*) FROM stores
UNION ALL SELECT 'riders', COUNT(*) FROM riders
UNION ALL SELECT 'experiment_assignment', COUNT(*) FROM experiment_assignment
UNION ALL SELECT 'cost_rider_by_hour', COUNT(*) FROM cost_rider_by_hour
UNION ALL SELECT 'cleaned_delivered_orders', COUNT(*) FROM cleaned_delivered_orders
UNION ALL SELECT 'cleaned_cancelled_orders', COUNT(*) FROM cleaned_cancelled_orders
UNION ALL SELECT 'cleaned_refunds', COUNT(*) FROM cleaned_refunds
UNION ALL SELECT 'store_night_calendar', COUNT(*) FROM store_night_calendar;

-- [VAL_DUPLICATE_KEYS] Verify zero duplicate primary keys
SELECT 'delivered_dup_order_id' AS check_name, COUNT(*) - COUNT(DISTINCT order_id) AS issue_count FROM cleaned_delivered_orders
UNION ALL SELECT 'cancelled_dup_order_id', COUNT(*) - COUNT(DISTINCT order_id) FROM cleaned_cancelled_orders
UNION ALL SELECT 'refunds_dup_order_id', COUNT(*) - COUNT(DISTINCT order_id) FROM cleaned_refunds
UNION ALL SELECT 'experiment_dup_customer_id', COUNT(*) - COUNT(DISTINCT customer_id) FROM experiment_assignment
UNION ALL SELECT 'calendar_dup_store_date', COUNT(*) - COUNT(DISTINCT store_id || '|' || night_date_ist) FROM store_night_calendar;

-- [VAL_INTEGRITY_CHECKS] Check orphans, nulls, negative GMV, discount > GMV, city mismatches
SELECT 'delivered_missing_store' AS check_name, COUNT(*) AS issue_count
FROM cleaned_delivered_orders d LEFT JOIN stores s ON d.store_id = s.store_id WHERE s.store_id IS NULL
UNION ALL
SELECT 'delivered_store_city_mismatch', COUNT(*)
FROM cleaned_delivered_orders d JOIN stores s ON d.store_id = s.store_id WHERE d.city <> s.city
UNION ALL
SELECT 'delivered_missing_rider_cost', COUNT(*)
FROM cleaned_delivered_orders d LEFT JOIN cost_rider_by_hour rc ON d.order_hour_ist = rc.hour WHERE rc.hour IS NULL
UNION ALL
SELECT 'delivered_rider_cost_mismatch', COUNT(*)
FROM cleaned_delivered_orders d JOIN cost_rider_by_hour rc ON d.order_hour_ist = rc.hour
WHERE ABS(d.rider_cost_per_order - rc.rider_cost_per_order) > 1e-6
UNION ALL
SELECT 'delivered_discount_gt_gmv', COUNT(*)
FROM cleaned_delivered_orders WHERE discount > gmv
UNION ALL
SELECT 'refunds_unmatched_parent', COUNT(*)
FROM cleaned_refunds r LEFT JOIN cleaned_delivered_orders d ON r.parent_order_id = d.order_id WHERE d.order_id IS NULL
UNION ALL
SELECT 'refunds_exceed_parent_gmv', COUNT(*)
FROM cleaned_refunds r JOIN cleaned_delivered_orders d ON r.parent_order_id = d.order_id WHERE ABS(r.gmv) > d.gmv + 1e-6
UNION ALL
SELECT 'non_night_store_night_orders_sl', COUNT(*)
FROM cleaned_delivered_orders WHERE is_since_launch = 1 AND is_night = 1 AND night_enabled = 0
UNION ALL
SELECT 'assigned_users_not_in_customers', COUNT(*)
FROM experiment_assignment e LEFT JOIN customers c ON e.customer_id = c.customer_id WHERE c.customer_id IS NULL;

-- [VAL_STORE_NIGHT_CALENDAR] Independently compare calendar counts vs delivered night orders
WITH recalc AS (
    SELECT
        store_id,
        order_date_ist AS night_date_ist,
        COUNT(DISTINCT order_id) AS recalc_count
    FROM cleaned_delivered_orders
    WHERE is_since_launch = 1
      AND is_night = 1
      AND night_enabled = 1
    GROUP BY store_id, order_date_ist
)
SELECT
    COUNT(*) AS calendar_rows,
    COUNT(DISTINCT c.store_id) AS night_enabled_stores,
    COUNT(DISTINCT c.night_date_ist) AS distinct_nights,
    SUM(c.night_order_count) AS calendar_order_sum,
    SUM(COALESCE(r.recalc_count, 0)) AS recalc_order_sum,
    SUM(CASE WHEN c.night_order_count <> COALESCE(r.recalc_count, 0) THEN 1 ELSE 0 END) AS count_mismatches,
    SUM(CASE WHEN c.night_order_count = 0 THEN 1 ELSE 0 END) AS zero_order_store_nights,
    ROUND(SUM(c.night_store_cost_inr), 2) AS total_fixed_night_store_cost_inr
FROM store_night_calendar c
LEFT JOIN recalc r
  ON c.store_id = r.store_id
 AND c.night_date_ist = r.night_date_ist;
