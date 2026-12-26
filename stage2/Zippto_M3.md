# Zippto Night Owl | M3 answer table

**Night deliveries lost ₹21.52 each on average.** All four cities had negative night contribution. The free-delivery group placed 14.8550% more night orders per assigned user. Statistical testing and margin effects by group belong to Stage 4.

Q1, Q10 and Q11 cover the full file. Other answers cover purchases from 28 September through 22 November 2026 IST. Night is midnight inclusive to 04:00 exclusive. Run the shared view definitions below before the queries.

| # | Metric | Answer | DuckDB query |
|---|---|---|---|
| 1 | Clean deliveries, 16 weeks | 316,981 | `SELECT count(*) AS delivered FROM orders;` |
| 2 | Net GMV by city, ranked | Bengaluru ₹32,123,771.74<br>Mumbai ₹29,164,027.49<br>Gurugram ₹17,017,372.66<br>Hyderabad ₹16,815,852.52 | `SELECT city,sum(net_gmv) AS net_inr FROM post GROUP BY city ORDER BY net_inr DESC;` |
| 3 | Night share | 16.89% | `SELECT 100.0*count(*) FILTER (WHERE hour_band='Night')/count(*) AS pct FROM post;` |
| 4 | Gross AOV | Night ₹475.08<br>Day ₹575.30 | `SELECT hour_band,avg(gmv) AS aov FROM post GROUP BY hour_band ORDER BY hour_band DESC;` |
| 5 | On-time rate | Night 80.31%<br>Day 66.58% | `SELECT hour_band,100*avg((delivered_minutes<=promised_minutes)::INT) AS pct FROM post GROUP BY hour_band ORDER BY hour_band DESC;` |
| 6 | Contribution per order | Night −₹21.52<br>Day ₹97.17 | `SELECT hour_band,sum(cm)/sum(qty) AS cm_per_order FROM economics GROUP BY hour_band ORDER BY hour_band DESC;` |
| 7 | Lowest night contribution per order | Hyderabad −₹52.14 | `SELECT city,cm/qty AS cm_per_order FROM economics WHERE hour_band='Night' AND qty>0 ORDER BY cm_per_order LIMIT 1;` |
| 8 | Night repeat rate | 85.72% | `SELECT 100*avg((k>=2)::INT) AS pct FROM (SELECT customer_id,count(*) AS k FROM night GROUP BY customer_id);` |
| 9 | Refunded GMV / gross GMV | Night 2.72%<br>Day 1.81% | `SELECT hour_band,100*sum(refund_amount)/sum(gmv) AS pct FROM post GROUP BY hour_band ORDER BY hour_band DESC;` |
| 10 | Extra raw event rows | 3,702 | `SELECT count(*)-count(DISTINCT order_id) AS extra_rows FROM raw_orders;` |
| 11 | Raw UTC rows | 102,224 | `SELECT count(*) AS utc_rows FROM raw_orders WHERE ends_with(created_at,'Z');` |
| 12 | Night orders per assigned user and lift | Free 0.746706 · Control 0.650129 · Lift +14.8550% | `SELECT f.frequency AS free_delivery,c.frequency AS control,100*(f.frequency/c.frequency-1) AS lift_pct FROM arms f CROSS JOIN arms c WHERE f.experiment_group='free_delivery' AND c.experiment_group='control';` |

## Reconciliation

- 29,343 night + 144,383 day = 173,726 post-launch orders. The four city totals sum to ₹95,121,024.41 net GMV.
- 7,687 of 8,968 night buyers ordered at least twice. This conditional rate alone cannot establish habit formation.
- Free delivery had 15,754 orders across 21,098 assignments. Control had 13,589 across 20,902. Lift uses the unrounded ratio. Zero-order assignments are included.
- Q10 counts extra full event IDs before filtering. This includes repeated refund records. Original deliveries and their suffixed refund IDs stay separate.
- Independent pandas reconstruction from the original inputs matched all 12 results, including city rank and the lowest-margin city.

## Refund sensitivity for Q6 and Q7

The cost sheet applies 22% to gross GMV less discount, then adds delivery fees. Deduct rider and packaging costs plus the full calendar cost at night. The alternative subtracts refunded GMV from the goods base before applying 22%. Q2 and Q9 assign refunds to the purchase timestamp in both cases.

| Scope | Cost sheet per order | Refund-adjusted per order |
|---|---:|---:|
| Night | −₹21.52 | −₹24.36 |
| Day | ₹97.17 | ₹94.88 |
| Hyderabad night | −₹52.14 | −₹54.67 |
| Gurugram night | −₹50.65 | −₹53.49 |
| Mumbai night | −₹9.41 | −₹12.34 |
| Bengaluru night | −₹1.77 | −₹4.69 |

Hyderabad remains lowest under both formulas.

## Shared DuckDB setup

```sql
-- Run from the project root containing upload/ and stage1/data/.
CREATE OR REPLACE VIEW raw_orders AS SELECT * FROM read_csv('upload/orders.csv',all_varchar=true);
CREATE OR REPLACE VIEW users AS SELECT * FROM read_csv_auto('stage1/data/assigned_users.csv');
CREATE OR REPLACE VIEW orders AS SELECT * REPLACE (
 gmv::DECIMAL(14,2) AS gmv, net_gmv::DECIMAL(14,2) AS net_gmv,
 discount::DECIMAL(14,2) AS discount, refund_amount::DECIMAL(14,2) AS refund_amount,
 delivery_fee::DECIMAL(14,2) AS delivery_fee, rider_cost::DECIMAL(14,2) AS rider_cost,
 packaging_cost::DECIMAL(14,2) AS packaging_cost)
 FROM read_csv_auto('stage1/data/orders_clean.csv');
CREATE OR REPLACE VIEW post AS SELECT * FROM orders
 WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00';
CREATE OR REPLACE VIEW night AS SELECT * FROM post WHERE hour_band='Night';
CREATE OR REPLACE VIEW fixed AS SELECT city,sum(store_cost::DECIMAL(14,2)) AS cost
 FROM read_csv_auto('stage1/data/store_nights.csv') GROUP BY city;
-- Aggregate the full calendar separately so fixed costs appear exactly once.
CREATE OR REPLACE VIEW economics AS
WITH variable AS (
 SELECT city,hour_band,count(*) AS qty,
 sum(gross_margin_on_goods::DECIMAL(8,4)*(gmv-discount)
     +delivery_fee-rider_cost-packaging_cost) AS subtotal,
 sum(gross_margin_on_goods::DECIMAL(8,4)*refund_amount) AS adjustment
 FROM post CROSS JOIN read_json_auto('upload/cost_sheet.json') GROUP BY city,hour_band
)
SELECT city,coalesce(hour_band,'Night') AS hour_band,coalesce(qty,0) AS qty,
 coalesce(subtotal,0)-coalesce(cost,0) AS cm,coalesce(adjustment,0) AS adjustment
FROM variable FULL OUTER JOIN (SELECT city,'Night' AS hour_band,cost FROM fixed) USING(city,hour_band);
CREATE OR REPLACE VIEW arms AS
SELECT u.experiment_group,count(DISTINCT u.customer_id) AS assigned,count(n.order_id) AS purchases,
 count(n.order_id)*1.0/count(DISTINCT u.customer_id) AS frequency
FROM users u LEFT JOIN night n USING(customer_id) GROUP BY u.experiment_group;
```

## Sensitivity queries

```sql
SELECT hour_band,sum(qty),sum(cm)/sum(qty),sum(cm-adjustment)/sum(qty)
FROM economics GROUP BY hour_band ORDER BY hour_band DESC;
SELECT city,cm/qty AS baseline,(cm-adjustment)/qty AS adjusted
FROM economics WHERE hour_band='Night' AND qty>0 ORDER BY baseline;
```
