WITH per_customer AS (
 SELECT a.customer_id,
 SUM(CASE WHEN o.week >= 9 AND o.hour < 4 THEN 1 ELSE 0 END) AS nights,
 SUM(CASE WHEN o.week <= 8 AND o.hour >= 4 THEN 1 ELSE 0 END) AS pre_day,
 SUM(CASE WHEN o.week >= 9 AND o.hour >= 4 THEN 1 ELSE 0 END) AS post_day
 FROM assigned_users a LEFT JOIN orders_clean o ON a.customer_id=o.customer_id
 GROUP BY a.customer_id
)
SELECT nights>0 AS buyer, COUNT(*) AS users, AVG(pre_day) AS prior,
 AVG(post_day) AS after, AVG(post_day-pre_day) AS change,
 SUM(post_day) AS day_orders, SUM(post_day>0) AS day_buyers
FROM per_customer GROUP BY nights>0 ORDER BY buyer;
