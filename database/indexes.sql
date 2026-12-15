CREATE INDEX IF NOT EXISTS orders_rider_time_idx ON orders (rider_id, order_timestamp);
CREATE INDEX IF NOT EXISTS orders_zone_time_idx ON orders (city_zone, order_timestamp);
ANALYZE orders;
