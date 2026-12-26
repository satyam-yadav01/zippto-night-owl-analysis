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
-- Q1
SELECT count(*) AS delivered FROM orders;
-- Q2
SELECT city,sum(net_gmv) AS net_inr FROM post GROUP BY city ORDER BY net_inr DESC;
-- Q3
SELECT 100.0*count(*) FILTER (WHERE hour_band='Night')/count(*) AS pct FROM post;
-- Q4
SELECT hour_band,avg(gmv) AS aov FROM post GROUP BY hour_band ORDER BY hour_band DESC;
-- Q5
SELECT hour_band,100*avg((delivered_minutes<=promised_minutes)::INT) AS pct FROM post GROUP BY hour_band ORDER BY hour_band DESC;
-- Q6
SELECT hour_band,sum(cm)/sum(qty) AS cm_per_order FROM economics GROUP BY hour_band ORDER BY hour_band DESC;
-- Q7
SELECT city,cm/qty AS cm_per_order FROM economics WHERE hour_band='Night' AND qty>0 ORDER BY cm_per_order LIMIT 1;
-- Q8
SELECT 100*avg((k>=2)::INT) AS pct FROM (SELECT customer_id,count(*) AS k FROM night GROUP BY customer_id);
-- Q9
SELECT hour_band,100*sum(refund_amount)/sum(gmv) AS pct FROM post GROUP BY hour_band ORDER BY hour_band DESC;
-- Q10
SELECT count(*)-count(DISTINCT order_id) AS extra_rows FROM raw_orders;
-- Q11
SELECT count(*) AS utc_rows FROM raw_orders WHERE ends_with(created_at,'Z');
-- Q12
SELECT f.frequency AS free_delivery,c.frequency AS control,100*(f.frequency/c.frequency-1) AS lift_pct FROM arms f CROSS JOIN arms c WHERE f.experiment_group='free_delivery' AND c.experiment_group='control';
