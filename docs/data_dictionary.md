# Data Dictionary — Zippto Night Owl Analytics (Phase 1)

This document explains every column in every dataset (plus every key in `cost_sheet.json`) in simple English.

---

## 1. `orders.csv` (340,249 rows × 15 columns)

Each row represents either an order attempt (`DELIVERED` or `CANCELLED`), a QA test order (`is_test = True`), or a separate refund record (`REFUNDED`, negative `gmv`).

| Column Name | Data Type | Meaning (Simple English) | Example Value | Possible Usage in Analysis |
|---|---|---|---|---|
| `order_id` | string | Unique ID of an order. Refund rows append `-R` to the parent order ID. Duplicate rows exist in raw data. | `O0070731`, `O0306630-R`, `T0255645` | Deduplication, counting orders, linking refund rows back to their parent delivered order. |
| `customer_id` | string | ID of the customer who placed the order. Test orders use `C_TEST_QA`. | `C035633`, `C_TEST_QA` | Repeat rate (Q8), linking to `customers.csv` and `experiment_assignment.csv` (Q12). |
| `store_id` | string | ID of the Zippto dark store that fulfilled the order. | `SGUR06`, `SBEN02` | Linking to `stores.csv` to get clean city and `night_enabled` flag; store-night fixed cost allocation (Q6, Q7). |
| `rider_id` | string | ID of the delivery rider assigned to the order. | `RGUR039`, `RBEN015` | Linking to `riders.csv`; checking city consistency. |
| `city` | string | City name recorded on the order row. Contains 13 inconsistent spellings and trailing spaces in raw data. | `Gurugram`, `mumbai`, `bengaluru ` | Must be standardized before city-level breakdowns (Q2, Q7). |
| `created_at` | string (timestamp) | Date and time when the row was recorded. Mixed formats and timezones: IST for `app`, UTC (`Z`) for `legacy_pos`. Refund rows are stamped exactly 6 hours after parent orders. | `2026-11-10 18:02:19`, `2026-08-24T13:17:47Z` | Convert to IST; classify Night (00:00–04:00 IST) vs Day; filter since launch (`2026-09-28 00:00 IST`); count raw UTC rows (Q11); match hourly rider cost. |
| `source_system` | string | System that generated the record (`app` or `legacy_pos`). Determines timestamp format/timezone. | `app`, `legacy_pos` | Identifying UTC vs IST timestamps (Q11) and resolving duplicate rows. |
| `status` | string | Outcome/type of the row: `DELIVERED`, `CANCELLED`, or `REFUNDED`. | `DELIVERED`, `REFUNDED`, `CANCELLED` | Filtering to delivered orders (Q1–Q8) and isolating refund rows for net GMV and refund rate (Q2, Q9). |
| `gmv` | float | Gross Merchandise Value (total basket value of goods in INR). Negative for `REFUNDED` rows; `1.0` for all `is_test` rows. | `675.72`, `-369.65`, `1.0` | Net GMV (Q2), Average Order Value (Q4), revenue calculation (Q6, Q7), refund rate (Q9). |
| `discount` | float | Promotional discount amount in INR applied to the order (`0.0` if no promo or if refunded). | `0.0`, `71.1`, `75.0` | Net revenue formula: `0.22 * (gmv - discount) + delivery_fee` (Q6, Q7). |
| `delivery_fee` | float | Delivery fee charged to the customer in INR (`0.0`, `15.0`, or `25.0`). Always `0.0` on `REFUNDED` rows. | `15.0`, `0.0`, `25.0` | Net revenue calculation (Q6, Q7) and sanity-checking `free_delivery` experiment behavior. |
| `promo_code` | string (nullable) | Promo code used (`SAVE15` or `NIGHT15`), or blank/null when no promo was used. | `SAVE15`, `NIGHT15`, `NaN` | Understanding discount drivers; auditing promo usage on day vs night orders. |
| `promised_minutes` | integer | Promised delivery time SLA in minutes (`10` or `15`). | `10`, `15` | On-time % comparison (`delivered_minutes <= promised_minutes`) (Q5). |
| `delivered_minutes` | float (nullable) | Actual delivery time in minutes. Populated for all `DELIVERED` rows; null for `CANCELLED` and `REFUNDED`. | `9.0`, `13.0`, `NaN` | On-time % calculation (Q5). |
| `is_test` | boolean | Flag marking internal QA test orders (`True` = test, `False` = real). Matches `customer_id == 'C_TEST_QA'`. | `False`, `True` | Excluding test orders during cleaning (all questions except raw audits). |

---

## 2. `customers.csv` (42,000 rows × 3 columns)

One row per registered real customer (does not include `C_TEST_QA`).

| Column Name | Data Type | Meaning (Simple English) | Example Value | Possible Usage in Analysis |
|---|---|---|---|---|
| `customer_id` | string | Unique identifier of each customer (Primary Key). | `C000000` | Joining to `orders.csv` and `experiment_assignment.csv`. |
| `city` | string | Standardized home city of the customer (`Bengaluru`, `Mumbai`, `Gurugram`, `Hyderabad`). | `Bengaluru` | Cross-checking order city spelling and city balance of experiment groups. |
| `signup_date` | string (date) | Date the customer signed up (`YYYY-MM-DD`, range `2025-06-30` to `2026-08-03`). | `2026-04-28` | Customer cohort or tenure checks (if needed in deeper exploration). |

---

## 3. `stores.csv` (28 rows × 3 columns)

One row per dark store (7 stores per city across 4 cities).

| Column Name | Data Type | Meaning (Simple English) | Example Value | Possible Usage in Analysis |
|---|---|---|---|---|
| `store_id` | string | Unique identifier of each dark store (Primary Key). | `SBEN00` | Joining to `orders.csv` and allocating store-night costs. |
| `city` | string | Standardized city where the store operates (`Bengaluru`, `Mumbai`, `Gurugram`, `Hyderabad`). | `Bengaluru` | Authoritative reference for cleaning `orders.city` (Q2, Q7). |
| `night_enabled` | boolean | Whether the store stays open for midnight–4 AM night delivery (`True`: 16 stores, `False`: 12 stores). | `True`, `False` | Identifying which stores incur the `2300.0` INR night store operating cost (Q6, Q7). |

---

## 4. `riders.csv` (240 rows × 2 columns)

One row per delivery rider (60 riders per city across 4 cities).

| Column Name | Data Type | Meaning (Simple English) | Example Value | Possible Usage in Analysis |
|---|---|---|---|---|
| `rider_id` | string | Unique identifier of each rider (Primary Key). | `RBEN000` | Joining to `orders.csv` to validate rider assignment. |
| `city` | string | Standardized home city of the rider. | `Bengaluru` | Data integrity validation (matches `stores.city` 100%). |

---

## 5. `experiment_assignment.csv` (42,000 rows × 3 columns)

One row per customer showing their A/B experiment group assignment for the night free-delivery test.

| Column Name | Data Type | Meaning (Simple English) | Example Value | Possible Usage in Analysis |
|---|---|---|---|---|
| `customer_id` | string | Unique customer ID (Primary Key; exact 1-to-1 with `customers.csv`). | `C000000` | Joining to `orders.csv` and preserving zero-order assigned users in the denominator (Q12). |
| `experiment_group` | string | Assigned group: `free_delivery` (treatment, 21,098 users) or `control` (20,902 users). | `control`, `free_delivery` | Comparing night orders per assigned user and % lift (Q12). |
| `assigned_at` | string (date) | Date the customer was assigned to the experiment (`2026-09-28` for all rows). | `2026-09-28` | Confirming experiment start matches the night-delivery launch date. |

---

## 6. `cost_rider_by_hour.csv` (24 rows × 2 columns)

Lookup table giving the rider delivery payout cost for each hour of the day.

| Column Name | Data Type | Meaning (Simple English) | Example Value | Possible Usage in Analysis |
|---|---|---|---|---|
| `hour` | integer | Hour of the day in 24-hour format (`0` to `23`). Should be matched using the order's **IST** hour. | `0`, `4`, `12` | Joining to `orders.csv` after timestamp conversion to IST (Q6, Q7). |
| `rider_cost_per_order` | float | Rider cost paid by Zippto per delivered order in INR (`58.0` for 0–3, `42.0` for 4–5 & 22–23, `34.0` for 6–21). | `58.0`, `42.0`, `34.0` | Variable fulfillment cost subtracted in contribution margin (Q6, Q7). |

---

## 7. `cost_sheet.json` (4 keys)

Configuration JSON holding unit economics and fixed-cost assumptions.

| Key Name | Data Type | Meaning (Simple English) | Value | Possible Usage in Analysis |
|---|---|---|---|---|
| `gross_margin_on_goods` | float | Fraction of discounted basket value (`GMV - discount`) Zippto keeps as gross margin. | `0.22` (22%) | Net revenue formula: `0.22 * (GMV - discount) + delivery_fee` (Q6, Q7). |
| `packaging_cost_per_order` | float | Packaging material cost in INR incurred per delivered order. | `7.0` | Variable cost subtracted in contribution margin (Q6, Q7). |
| `night_store_cost_per_store_per_night_inr` | float | Fixed operating cost in INR per night-enabled store per night (00:00–04:00 IST) since launch. | `2300.0` | Fixed cost spread across night orders of each store-night (or total night orders in city/overall, including zero-order store-nights) (Q6, Q7). |
| `notes` | string | Official written definition of the net revenue formula and night store cost rule. | *(see `dataset_inventory.md`)* | Reference rule for Phase 3/4 financial calculations. |
