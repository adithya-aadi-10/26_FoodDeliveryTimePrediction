CREATE TABLE IF NOT EXISTS orders (
 order_id text PRIMARY KEY,
 rider_id integer NOT NULL CHECK (rider_id > 0),
 order_timestamp timestamp NOT NULL,
 distance_km double precision NOT NULL CHECK (distance_km > 0),
 preparation_time_min double precision NOT NULL CHECK (preparation_time_min >= 0),
 weather text NOT NULL,
 traffic_level text NOT NULL CHECK (traffic_level IN ('Low','Medium','High')),
 rider_rating double precision NOT NULL CHECK (rider_rating BETWEEN 0 AND 5),
 active_orders integer NOT NULL CHECK (active_orders >= 0),
 vehicle_type text NOT NULL,
 city_zone text NOT NULL,
 actual_delivery_time_min double precision CHECK (actual_delivery_time_min > 0)
);
