WITH raw AS (
 SELECT DISTINCT order_id,customer_id,store_id,
 CASE WHEN source_system='app' THEN strptime(created_at,'%d-%m-%Y %H:%M')
 ELSE date_trunc('minute',strptime(created_at,'%Y-%m-%dT%H:%M:%SZ')+INTERVAL '330 minutes') END AS ist,
 gmv,discount,delivery_fee
 FROM read_csv_auto('upload/orders.csv') WHERE status='DELIVERED' AND NOT is_test
), night AS (
 SELECT *,gross_margin_on_goods*(gmv-discount)+delivery_fee-rider_cost_per_order-packaging_cost_per_order AS v,
 night_store_cost_per_store_per_night_inr/count(*) OVER (PARTITION BY store_id,ist::DATE) AS fixed
 FROM raw JOIN read_csv_auto('upload/cost_rider_by_hour.csv') h ON h.hour=hour(ist)
 CROSS JOIN read_json_auto('upload/cost_sheet.json')
 WHERE ist>='2026-09-28' AND hour(ist)<4
), per_user AS (
 SELECT experiment_group AS arm,customer_id,count(order_id) AS k,sum(gmv) AS gross,sum(v) AS variable_cm,sum(v-fixed) AS allocated_cm
 FROM read_csv_auto('upload/experiment_assignment.csv') LEFT JOIN night USING(customer_id)
 GROUP BY 1,2
)
SELECT arm,count(*) AS assigned,sum(k) AS orders,countif(k>0) AS buyers,countif(k=0) AS zero_buyers,
 countif(k>=2) AS repeaters,sum(gross) AS gmv,sum(variable_cm),sum(allocated_cm)
FROM per_user GROUP BY arm;
