-- Lean wide fact table: query-heavy ML training avoids unnecessary dimension joins.
CREATE TABLE IF NOT EXISTS orders (
 order_id text PRIMARY KEY CHECK (length(trim(order_id)) > 0),
 rider_id integer NOT NULL CHECK (rider_id > 0),
 order_timestamp timestamp NOT NULL,
 distance_km double precision NOT NULL CHECK (distance_km > 0 AND distance_km <= 100),
 preparation_time_min double precision NOT NULL CHECK (preparation_time_min >= 0 AND preparation_time_min <= 180),
 weather text NOT NULL CHECK (weather IN ('Clear','Cloudy','Rainy')),
 traffic_level text NOT NULL CHECK (traffic_level IN ('Low','Medium','High')),
 rider_rating double precision NOT NULL CHECK (rider_rating BETWEEN 0 AND 5),
 active_orders integer NOT NULL CHECK (active_orders BETWEEN 0 AND 100),
 vehicle_type text NOT NULL CHECK (vehicle_type IN ('Motorcycle','Scooter','Bicycle')),
 city_zone text NOT NULL CHECK (city_zone IN ('Urban','Suburban','Rural')),
 actual_delivery_time_min double precision CHECK (actual_delivery_time_min > 0)
);
