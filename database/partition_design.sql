-- Optional alternative schema; not applied automatically.
CREATE TABLE orders_partitioned (LIKE orders INCLUDING DEFAULTS INCLUDING CONSTRAINTS)
PARTITION BY RANGE (order_timestamp);
ALTER TABLE orders_partitioned ADD PRIMARY KEY (order_id,order_timestamp);
DO $$
DECLARE m date;
BEGIN
 FOR m IN SELECT generate_series(date '2026-01-01',date '2026-12-01',interval '1 month')::date LOOP
 EXECUTE format('CREATE TABLE IF NOT EXISTS %I PARTITION OF orders_partitioned FOR VALUES FROM (%L) TO (%L)', 'orders_'||to_char(m,'YYYYMM'),m,m+interval '1 month');
 END LOOP;
END $$;
CREATE INDEX ON orders_partitioned (rider_id,order_timestamp);
CREATE INDEX ON orders_partitioned (city_zone,order_timestamp);
-- Composite key does not enforce global uniqueness of order_id alone.
