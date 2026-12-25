-- ============================================================================
-- Zippto – Night Owl Analytics | Phase 6 SQL Analysis
-- File: sql/01_create_tables.sql
-- Purpose: Create relational SQLite schema with primary keys, foreign keys,
--          data types, CHECK constraints, and indexes for fast analysis.
-- Engine:  SQLite 3 (loaded strictly read-only from validated Phase 2 CSVs
--          and reference tables inside data/raw/Zippto-Dataset.zip).
-- ============================================================================

PRAGMA foreign_keys = ON;

-- 1. Dimension: customers
DROP TABLE IF EXISTS customers;
CREATE TABLE customers (
    customer_id   TEXT PRIMARY KEY,
    city          TEXT NOT NULL,
    signup_date   TEXT NOT NULL
);

-- 2. Dimension: stores
DROP TABLE IF EXISTS stores;
CREATE TABLE stores (
    store_id       TEXT PRIMARY KEY,
    city           TEXT NOT NULL,
    night_enabled  INTEGER NOT NULL CHECK (night_enabled IN (0, 1))
);

-- 3. Dimension: riders
DROP TABLE IF EXISTS riders;
CREATE TABLE riders (
    rider_id  TEXT PRIMARY KEY,
    city      TEXT NOT NULL
);

-- 4. Reference: experiment_assignment (1 row per assigned customer)
DROP TABLE IF EXISTS experiment_assignment;
CREATE TABLE experiment_assignment (
    customer_id       TEXT PRIMARY KEY,
    experiment_group  TEXT NOT NULL CHECK (experiment_group IN ('free_delivery', 'control')),
    assigned_at       TEXT NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES customers (customer_id)
);

-- 5. Reference: cost_rider_by_hour (IST hour 0..23)
DROP TABLE IF EXISTS cost_rider_by_hour;
CREATE TABLE cost_rider_by_hour (
    hour                  INTEGER PRIMARY KEY CHECK (hour BETWEEN 0 AND 23),
    rider_cost_per_order  REAL NOT NULL CHECK (rider_cost_per_order >= 0)
);

-- 6. Reference: cost_sheet (single-row unit economics parameters)
DROP TABLE IF EXISTS cost_sheet;
CREATE TABLE cost_sheet (
    param_key    TEXT PRIMARY KEY,
    param_value  REAL NOT NULL,
    description  TEXT
);

-- 7. Reference: cleaning_audit_metrics (Phase 2 audited raw/duplicate/UTC counts)
DROP TABLE IF EXISTS cleaning_audit_metrics;
CREATE TABLE cleaning_audit_metrics (
    metric_name   TEXT PRIMARY KEY,
    metric_value  INTEGER NOT NULL,
    notes         TEXT
);

-- 8. Fact: cleaned_delivered_orders (316,981 unique delivered production orders)
DROP TABLE IF EXISTS cleaned_delivered_orders;
CREATE TABLE cleaned_delivered_orders (
    order_id                  TEXT PRIMARY KEY,
    customer_id               TEXT NOT NULL,
    store_id                  TEXT NOT NULL,
    rider_id                  TEXT NOT NULL,
    city                      TEXT NOT NULL,
    city_raw                  TEXT NOT NULL,
    city_was_corrected        INTEGER NOT NULL CHECK (city_was_corrected IN (0, 1)),
    night_enabled             INTEGER NOT NULL CHECK (night_enabled IN (0, 1)),
    created_at_ist            TEXT NOT NULL,
    order_date_ist            TEXT NOT NULL,
    order_hour_ist            INTEGER NOT NULL CHECK (order_hour_ist BETWEEN 0 AND 23),
    is_night                  INTEGER NOT NULL CHECK (is_night IN (0, 1)),
    is_since_launch           INTEGER NOT NULL CHECK (is_since_launch IN (0, 1)),
    created_at_raw            TEXT NOT NULL,
    source_system             TEXT NOT NULL CHECK (source_system IN ('app', 'legacy_pos')),
    source_tz_detected        TEXT NOT NULL CHECK (source_tz_detected IN ('IST', 'UTC')),
    status                    TEXT NOT NULL CHECK (status = 'DELIVERED'),
    gmv                       REAL NOT NULL CHECK (gmv > 0),
    discount                  REAL NOT NULL CHECK (discount >= 0),
    delivery_fee              REAL NOT NULL CHECK (delivery_fee >= 0),
    promo_code                TEXT,
    promised_minutes          INTEGER NOT NULL CHECK (promised_minutes > 0),
    delivered_minutes         REAL NOT NULL CHECK (delivered_minutes > 0),
    rider_cost_per_order      REAL NOT NULL CHECK (rider_cost_per_order >= 0),
    packaging_cost_per_order  REAL NOT NULL CHECK (packaging_cost_per_order >= 0),
    is_test                   INTEGER NOT NULL CHECK (is_test = 0),
    FOREIGN KEY (customer_id) REFERENCES customers (customer_id),
    FOREIGN KEY (store_id) REFERENCES stores (store_id),
    FOREIGN KEY (rider_id) REFERENCES riders (rider_id),
    FOREIGN KEY (order_hour_ist) REFERENCES cost_rider_by_hour (hour)
);

-- 9. Fact: cleaned_cancelled_orders (8,661 unique cancelled production orders)
DROP TABLE IF EXISTS cleaned_cancelled_orders;
CREATE TABLE cleaned_cancelled_orders (
    order_id            TEXT PRIMARY KEY,
    customer_id         TEXT NOT NULL,
    store_id            TEXT NOT NULL,
    rider_id            TEXT NOT NULL,
    city                TEXT NOT NULL,
    city_raw            TEXT NOT NULL,
    city_was_corrected  INTEGER NOT NULL CHECK (city_was_corrected IN (0, 1)),
    night_enabled       INTEGER NOT NULL CHECK (night_enabled IN (0, 1)),
    created_at_ist      TEXT NOT NULL,
    order_date_ist      TEXT NOT NULL,
    order_hour_ist      INTEGER NOT NULL CHECK (order_hour_ist BETWEEN 0 AND 23),
    is_night            INTEGER NOT NULL CHECK (is_night IN (0, 1)),
    is_since_launch     INTEGER NOT NULL CHECK (is_since_launch IN (0, 1)),
    created_at_raw      TEXT NOT NULL,
    source_system       TEXT NOT NULL CHECK (source_system IN ('app', 'legacy_pos')),
    source_tz_detected  TEXT NOT NULL CHECK (source_tz_detected IN ('IST', 'UTC')),
    status              TEXT NOT NULL CHECK (status = 'CANCELLED'),
    gmv                 REAL NOT NULL CHECK (gmv > 0),
    discount            REAL NOT NULL CHECK (discount >= 0),
    delivery_fee        REAL NOT NULL CHECK (delivery_fee >= 0),
    promo_code          TEXT,
    promised_minutes    INTEGER NOT NULL CHECK (promised_minutes > 0),
    delivered_minutes   REAL,
    is_test             INTEGER NOT NULL CHECK (is_test = 0),
    FOREIGN KEY (customer_id) REFERENCES customers (customer_id),
    FOREIGN KEY (store_id) REFERENCES stores (store_id),
    FOREIGN KEY (rider_id) REFERENCES riders (rider_id)
);

-- 10. Fact: cleaned_refunds (10,005 linked refund rows; negative GMV preserved)
DROP TABLE IF EXISTS cleaned_refunds;
CREATE TABLE cleaned_refunds (
    order_id               TEXT PRIMARY KEY,
    base_order_id          TEXT NOT NULL,
    parent_order_id        TEXT NOT NULL,
    customer_id            TEXT NOT NULL,
    store_id               TEXT NOT NULL,
    rider_id               TEXT NOT NULL,
    city                   TEXT NOT NULL,
    refund_city_raw        TEXT NOT NULL,
    night_enabled          INTEGER NOT NULL CHECK (night_enabled IN (0, 1)),
    created_at_ist         TEXT NOT NULL,
    order_date_ist         TEXT NOT NULL,
    order_hour_ist         INTEGER NOT NULL CHECK (order_hour_ist BETWEEN 0 AND 23),
    is_night               INTEGER NOT NULL CHECK (is_night IN (0, 1)),
    is_since_launch        INTEGER NOT NULL CHECK (is_since_launch IN (0, 1)),
    parent_created_at_ist  TEXT NOT NULL,
    refund_created_at_ist  TEXT NOT NULL,
    refund_lag_hours       REAL NOT NULL,
    created_at_raw         TEXT NOT NULL,
    source_system          TEXT NOT NULL CHECK (source_system IN ('app', 'legacy_pos')),
    source_tz_detected     TEXT NOT NULL CHECK (source_tz_detected IN ('IST', 'UTC')),
    status                 TEXT NOT NULL CHECK (status = 'REFUNDED'),
    gmv                    REAL NOT NULL CHECK (gmv < 0),
    parent_gmv             REAL NOT NULL CHECK (parent_gmv > 0),
    discount               REAL NOT NULL CHECK (discount >= 0),
    delivery_fee           REAL NOT NULL CHECK (delivery_fee >= 0),
    promo_code             TEXT,
    promised_minutes       INTEGER NOT NULL CHECK (promised_minutes > 0),
    delivered_minutes      REAL,
    is_unmatched_refund    INTEGER NOT NULL CHECK (is_unmatched_refund = 0),
    is_test                INTEGER NOT NULL CHECK (is_test = 0),
    FOREIGN KEY (parent_order_id) REFERENCES cleaned_delivered_orders (order_id)
);

-- 11. Calendar: store_night_calendar (16 night-enabled stores x 56 nights = 896 rows)
DROP TABLE IF EXISTS store_night_calendar;
CREATE TABLE store_night_calendar (
    store_id              TEXT NOT NULL,
    city                  TEXT NOT NULL,
    night_enabled         INTEGER NOT NULL CHECK (night_enabled = 1),
    night_date_ist        TEXT NOT NULL,
    night_order_count     INTEGER NOT NULL CHECK (night_order_count >= 0),
    has_zero_orders       INTEGER NOT NULL CHECK (has_zero_orders IN (0, 1)),
    night_store_cost_inr  REAL NOT NULL CHECK (night_store_cost_inr >= 0),
    PRIMARY KEY (store_id, night_date_ist),
    FOREIGN KEY (store_id) REFERENCES stores (store_id)
);

-- Helpful query-performance indexes (created after bulk load via runner too)
CREATE INDEX IF NOT EXISTS idx_deliv_launch_night   ON cleaned_delivered_orders (is_since_launch, is_night);
CREATE INDEX IF NOT EXISTS idx_deliv_city_launch    ON cleaned_delivered_orders (city, is_since_launch, is_night);
CREATE INDEX IF NOT EXISTS idx_deliv_customer       ON cleaned_delivered_orders (customer_id, is_since_launch, is_night);
CREATE INDEX IF NOT EXISTS idx_deliv_store_date     ON cleaned_delivered_orders (store_id, order_date_ist);
CREATE INDEX IF NOT EXISTS idx_refund_parent        ON cleaned_refunds (parent_order_id);
CREATE INDEX IF NOT EXISTS idx_refund_launch_night  ON cleaned_refunds (is_since_launch, is_night);
CREATE INDEX IF NOT EXISTS idx_cal_city             ON store_night_calendar (city);
