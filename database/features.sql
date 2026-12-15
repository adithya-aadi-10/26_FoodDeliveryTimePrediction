-- Historical outcomes must be observed before the current order.
-- Explicit window frame excludes the current row.
WITH history AS (
 SELECT o.order_id, h.actual_delivery_time_min,
 avg(h.actual_delivery_time_min) OVER (
 PARTITION BY o.order_id ORDER BY h.order_timestamp, h.order_id
 ROWS BETWEEN 19 PRECEDING AND CURRENT ROW
 ) AS rider_mean,
 row_number() OVER (PARTITION BY o.order_id ORDER BY h.order_timestamp DESC, h.order_id DESC) AS rn
 FROM orders o
 JOIN LATERAL (
  SELECT p.order_id,p.order_timestamp,p.actual_delivery_time_min
  FROM orders p
  WHERE p.rider_id=o.rider_id
    AND p.order_timestamp < o.order_timestamp
    AND p.actual_delivery_time_min IS NOT NULL
    AND p.order_timestamp + p.actual_delivery_time_min * interval '1 minute' <= o.order_timestamp
  ORDER BY p.order_timestamp DESC,p.order_id DESC LIMIT 20
 ) h ON true
)
SELECT o.order_id, extract(hour FROM o.order_timestamp)::int AS order_hour,
 extract(isodow FROM o.order_timestamp)::int AS day_of_week,
 h.rider_mean AS rider_previous_20_mean
FROM orders o LEFT JOIN history h ON h.order_id=o.order_id AND h.rn=1;
