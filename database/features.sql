-- Point-in-time features for a small audit sample on the large history table.
-- Previous delivery outcomes count only once the order has COMPLETED.
-- The latest 20 completed historical orders are chosen per rider first,
-- and the explicit window never sees the order being predicted or future orders.
-- For full offline training, ml/history.py uses the same completion-time rule
-- and computes a reusable per-rider rolling window in SQLite.
WITH recent AS (
    SELECT order_id, rider_id, city_zone, order_timestamp
    FROM orders ORDER BY order_timestamp DESC, order_id DESC LIMIT 25
)
SELECT
    o.order_id,
    EXTRACT(hour FROM o.order_timestamp)::integer AS order_hour,
    EXTRACT(isodow FROM o.order_timestamp)::integer AS order_weekday,
    h.rider_previous_20_mean,
    COALESCE(h.rider_history_count,0) AS rider_history_count,
    z.zone_previous_hour_prep_mean
FROM recent o
LEFT JOIN LATERAL (
    SELECT rider_previous_20_mean, rider_history_count
    FROM (
        SELECT
            AVG(p.actual_delivery_time_min) OVER (
                ORDER BY p.completed_at, p.order_id
                ROWS BETWEEN 19 PRECEDING AND CURRENT ROW
            ) AS rider_previous_20_mean,
            COUNT(*) OVER (
                ORDER BY p.completed_at, p.order_id
                ROWS BETWEEN 19 PRECEDING AND CURRENT ROW
            ) AS rider_history_count,
            ROW_NUMBER() OVER (
                ORDER BY p.completed_at DESC,p.order_id DESC
            ) AS latest_row
        FROM (
            SELECT order_id, actual_delivery_time_min,
                   order_timestamp + actual_delivery_time_min * interval '1 minute' AS completed_at
            FROM orders
            WHERE rider_id=o.rider_id
              AND order_timestamp < o.order_timestamp
              AND actual_delivery_time_min IS NOT NULL
              AND order_timestamp + actual_delivery_time_min * interval '1 minute' < o.order_timestamp
            ORDER BY completed_at DESC,order_id DESC
            LIMIT 20
        ) p
    ) w
    WHERE latest_row=1
) h ON TRUE
LEFT JOIN LATERAL (
    SELECT AVG(p.preparation_time_min) AS zone_previous_hour_prep_mean
    FROM orders p
    WHERE p.city_zone=o.city_zone
      AND p.order_timestamp >= o.order_timestamp - interval '1 hour'
      AND p.order_timestamp < o.order_timestamp
) z ON TRUE
ORDER BY o.order_timestamp DESC, o.order_id DESC;
