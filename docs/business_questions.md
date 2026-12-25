# The 12 Business Questions — Zippto Night Owl Analytics (Phase 1)

This document lists all 12 competition questions verbatim from `questions.md`, explains what each question means in simple English, and identifies the exact datasets, columns, and calculation logic required. **No final answers are calculated in Phase 1.**

---

## Global Definitions (from `questions.md`)

- **Night order:** Placed between `00:00` and `04:00` **IST** (`hour IN (0, 1, 2, 3)`).
- **Day order:** Everything else (`hour IN (4..23)` IST).
- **Since launch:** Placed on or after **`2026-09-28 00:00:00 IST`** (week 9 onward; dataset spans 16 weeks starting `2026-08-03`).
- **Cleaned data:** Delivered orders only (`status == 'DELIVERED'`), duplicates removed, test orders (`is_test == True`) removed, city spellings standardized, and timestamps converted to IST. Refunds are separate negative rows linked by stripping `-R` from `order_id`.
- **Cost data:** From `cost_sheet.json` and `cost_rider_by_hour.csv`.

---

## Question-by-Question Breakdown

### Q1. How many **delivered orders** are there after cleaning (all 16 weeks)?
- **Simple English:** After removing duplicates, QA test orders, cancelled orders, and refund rows, how many real orders were actually delivered across the whole 16-week period?
- **Datasets & Columns:** `orders.csv` → `order_id`, `status`, `is_test`, `created_at`, `source_system`, `city`
- **Calculation Needed:** Clean and deduplicate `orders.csv`, exclude `is_test == True`, filter `status == 'DELIVERED'`, then count distinct `order_id`.

### Q2. What is the **net GMV** (GMV minus refunds) by city since launch? Rank the cities.
- **Simple English:** Since night delivery started on 28 Sep 2026, what is the total sales value of goods delivered in each city after subtracting money refunded to customers? Order cities from highest to lowest.
- **Datasets & Columns:** `orders.csv` → `order_id`, `city`, `status`, `gmv`, `created_at`, `source_system`, `is_test`; `stores.csv` → `store_id`, `city` (for reliable standardized city name)
- **Calculation Needed:** Filter delivered orders since launch (`>= 2026-09-28 00:00 IST`), join matching cleaned `REFUNDED` rows using `base_order_id` (stripping `-R`), sum `delivered.gmv + refund.gmv` (since `refund.gmv` is negative) grouped by standardized city, and rank descending. *(Note: decide clearly in Phase 2 whether refunds are attributed by parent order timestamp — recommended because refund timestamps lag by 6 hours!)*

### Q3. What **share of orders** since launch are night orders (%)?
- **Simple English:** Out of all delivered orders since 28 Sep 2026, what percentage were placed between midnight and 4:00 AM IST?
- **Datasets & Columns:** `orders.csv` → `order_id`, `status`, `is_test`, `created_at`, `source_system`
- **Calculation Needed:** `(Count of delivered night orders since launch ÷ Total delivered orders since launch) × 100`.

### Q4. What is the **average order value** (GMV) of night orders and of day orders since launch?
- **Simple English:** On average, how big (in INR basket value) is a typical night order compared to a typical day order since launch?
- **Datasets & Columns:** `orders.csv` → `order_id`, `status`, `is_test`, `created_at`, `source_system`, `gmv`
- **Calculation Needed:** For delivered orders since launch, compute `AVG(gmv)` separately for `Night` (00:00–03:59 IST) and `Day` (04:00–23:59 IST). *(Note: uses gross GMV as specified in the question, not minus discounts or refunds.)*

### Q5. What is the **on-time %** (delivered within the promised minutes) for night and for day orders since launch?
- **Simple English:** What percentage of delivered orders arrived within their promised time limit (`10` or `15` minutes) during night hours vs day hours since launch?
- **Datasets & Columns:** `orders.csv` → `order_id`, `status`, `is_test`, `created_at`, `source_system`, `promised_minutes`, `delivered_minutes`
- **Calculation Needed:** Flag each delivered order since launch as on-time if `delivered_minutes <= promised_minutes`. Compute `(on-time count ÷ total count) × 100` for Night and for Day.

### Q6. What is the **contribution margin per order** for night and for day orders since launch?
*(Full wording: net revenue after discounts, minus rider cost, packaging and night store cost, including store-nights with no orders.)*
- **Simple English:** On average, how much profit (or loss) in INR does Zippto make per delivered order at night versus during the day, after paying for discounts/margin, riders, packaging, and keeping night stores open?
- **Datasets & Columns:**
  - `orders.csv` → `order_id`, `store_id`, `status`, `is_test`, `created_at`, `source_system`, `gmv`, `discount`, `delivery_fee`
  - `stores.csv` → `store_id`, `night_enabled`
  - `cost_rider_by_hour.csv` → `hour`, `rider_cost_per_order`
  - `cost_sheet.json` → `gross_margin_on_goods` (`0.22`), `packaging_cost_per_order` (`7.0`), `night_store_cost_per_store_per_night_inr` (`2300.0`)
- **Calculation Needed:**
  - `Net revenue` per order = `0.22 × (gmv - discount) + delivery_fee`
  - `Rider cost` = matched from `cost_rider_by_hour.csv` using the IST hour (`0..23`)
  - `Packaging cost` = `7.0` INR per order
  - `Night store cost` (night orders only) = `2300.0 × (count of night-enabled stores × count of nights since launch)` spread across night orders (including any store-nights with 0 orders if present).
  - `Contribution margin per order` = `(Total Net Revenue - Total Rider Cost - Total Packaging Cost - Total Night Store Cost) ÷ Order Count`, calculated separately for Night and Day. *(Note: verify in Phase 2 whether refunds adjust net revenue — the prompt defines net revenue explicitly as `22% of (GMV - discount) + delivery fee`, so document any refund sensitivity clearly.)*

### Q7. Which **city** has the most negative contribution margin per night order?
- **Simple English:** Among the 4 cities, which city loses the most money per midnight–4 AM order?
- **Datasets & Columns:** Same as Q6, plus `stores.csv` → `city` (standardized city name).
- **Calculation Needed:** Repeat the Q6 night-order contribution margin calculation grouped by city (using each city's night-enabled stores × nights since launch — 4 stores per city × 56 nights = 224 store-nights per city), then identify the city with the lowest (most negative) value.

### Q8. What is the **night repeat rate**: of customers with at least one night order since launch, what % placed 2 or more?
- **Simple English:** Among people who tried night delivery at least once since 28 Sep 2026, what percentage liked it enough to order at night a second time (or more)?
- **Datasets & Columns:** `orders.csv` → `customer_id`, `order_id`, `status`, `is_test`, `created_at`, `source_system`
- **Calculation Needed:** Filter delivered night orders since launch. Count distinct `order_id` per `customer_id`. Compute `(customers with >= 2 night orders ÷ customers with >= 1 night order) × 100`.

### Q9. What is the **refund rate** (refunded GMV as % of GMV) for night and for day orders since launch?
- **Simple English:** For every ₹100 worth of goods delivered at night (vs during the day), how many rupees are refunded to customers?
- **Datasets & Columns:** `orders.csv` → `order_id`, `status`, `is_test`, `created_at`, `source_system`, `gmv`
- **Calculation Needed:** Link cleaned `REFUNDED` rows to their parent `DELIVERED` order (by stripping `-R`). Group by the **parent order's** Night/Day classification (critical because refund timestamps lag by 6 hours!). Compute `(SUM(ABS(refund.gmv)) ÷ SUM(delivered.gmv)) × 100` for Night and for Day.

### Q10. How many **duplicate order rows** did you remove?
- **Simple English:** How many extra duplicate rows were sitting in `orders.csv` that needed to be removed during cleaning?
- **Datasets & Columns:** `orders.csv` → all columns (especially `order_id`, `status`, `is_test`, `city`, `created_at`, `source_system`)
- **Calculation Needed:** Count extra duplicate rows removed during the cleaning pipeline. *(Important Phase 2 note: clearly state whether the 17 test-order duplicate `order_id`s are excluded before deduplication [giving 3,685 non-test duplicate rows] or counted before test removal [giving 3,702 total duplicate rows], and also note exact vs near-duplicates.)*

### Q11. How many **raw rows** have timestamps stamped in UTC?
- **Simple English:** In the original untouched `orders.csv` file, how many rows came with timestamps in UTC instead of IST?
- **Datasets & Columns:** `orders.csv` → `created_at`, `source_system`
- **Calculation Needed:** Count raw rows in `orders.csv` with UTC timestamps (`source_system == 'legacy_pos'` / ending with `'Z'`). *(No cleaning applied here because the question specifically asks about **raw rows**.)*

### Q12. Experiment: how many **night orders per assigned user** did the free-delivery group and the control group place since launch, and what is the % lift?
- **Simple English:** In the A/B test comparing customers who got free night delivery versus normal control customers, how many night orders did each person place on average (including people who ordered zero times!), and by what percentage did free delivery increase night orders?
- **Datasets & Columns:**
  - `experiment_assignment.csv` → `customer_id`, `experiment_group`, `assigned_at`
  - `orders.csv` → `customer_id`, `order_id`, `status`, `is_test`, `created_at`, `source_system`
- **Calculation Needed:** Start with **all 42,000** assigned users (`LEFT JOIN` cleaned delivered night orders since launch onto `experiment_assignment.csv` so the 1,598 users with zero orders stay in the denominator!). Compute:
  - `free_delivery_avg = night_orders_free_delivery ÷ assigned_users_free_delivery`
  - `control_avg = night_orders_control ÷ assigned_users_control`
  - `% lift = ((free_delivery_avg - control_avg) ÷ control_avg) × 100`
  *(In later phases, also check statistical significance and whether extra orders offset the waived delivery fee!)*
