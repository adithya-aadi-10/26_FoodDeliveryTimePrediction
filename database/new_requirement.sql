-- Track B kickoff change: operations wants an hourly high-traffic festival summary.
-- This introduces a NEW query pattern without rewriting the wide orders schema.
-- Existing (city_zone, order_timestamp) B-tree serves selective zone/time
-- lookups; traffic filtering is applied after the range lookup. Avoid an
-- additional speculative index until an actual plan demonstrates it is useful.
EXPLAIN (ANALYZE, BUFFERS)
SELECT date_trunc('hour',order_timestamp) AS hour_bucket,
       city_zone,
       traffic_level,
       COUNT(*) AS orders_count,
       AVG(preparation_time_min) AS mean_prep_minutes,
       AVG(actual_delivery_time_min) AS mean_completed_minutes
FROM orders
WHERE city_zone='Urban'
  AND order_timestamp >= timestamp '2026-08-15 00:00:00'
  AND order_timestamp < timestamp '2026-08-16 00:00:00'
  AND traffic_level='High'
GROUP BY hour_bucket, city_zone, traffic_level
ORDER BY hour_bucket;
-- EXPLAIN output is captured in reports/new_requirement_plan.txt by CI.
-- This is a data-layer query adaptation; it is not an ML feature and does
-- not require a new column, migration, or changing sealed labels.
