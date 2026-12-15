-- Run before and after indexes.sql on the same loaded data.
EXPLAIN (ANALYZE, BUFFERS) SELECT * FROM orders WHERE rider_id=42 AND order_timestamp >= timestamp '2026-03-01' AND order_timestamp < timestamp '2026-04-01';
EXPLAIN (ANALYZE, BUFFERS) SELECT * FROM orders WHERE city_zone='Urban' AND order_timestamp >= timestamp '2026-03-01' AND order_timestamp < timestamp '2026-03-02';
