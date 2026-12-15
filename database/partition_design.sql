-- Optional stretch demonstration. Execute ONCE after database/load.py.
-- Range partitions provide month-pruning for date filters; order_id alone cannot
-- be globally unique without including the partition key in the PK.
CREATE TABLE IF NOT EXISTS orders_partitioned
    (LIKE orders INCLUDING DEFAULTS INCLUDING CONSTRAINTS)
    PARTITION BY RANGE (order_timestamp);
ALTER TABLE orders_partitioned
    ADD CONSTRAINT orders_partitioned_pk PRIMARY KEY (order_id, order_timestamp);
DO $$
DECLARE m date;
BEGIN
 FOR m IN SELECT generate_series(date '2026-01-01',date '2026-12-01',interval '1 month')::date LOOP
   EXECUTE format(
    'CREATE TABLE IF NOT EXISTS %I PARTITION OF orders_partitioned FOR VALUES FROM (%L) TO (%L)',
     'orders_'||to_char(m,'YYYYMM'), m, m+interval '1 month'
   );
 END LOOP;
END $$;
CREATE INDEX orders_partitioned_rider_time_idx ON orders_partitioned (rider_id, order_timestamp);
CREATE INDEX orders_partitioned_zone_time_idx ON orders_partitioned (city_zone, order_timestamp);
INSERT INTO orders_partitioned SELECT * FROM orders ON CONFLICT DO NOTHING;
ANALYZE orders_partitioned;

-- Evidence: planner should scan only orders_202608 for this month range.
EXPLAIN (ANALYZE, BUFFERS)
SELECT count(*) FROM orders_partitioned
WHERE order_timestamp >= timestamp '2026-08-01'
  AND order_timestamp <  timestamp '2026-09-01';

-- Contrast: no partition pruning without a date range.
EXPLAIN (ANALYZE, BUFFERS)
SELECT count(*) FROM orders_partitioned WHERE city_zone='Urban';
