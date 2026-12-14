# Proposed Data Model

Start with an orders table using primary key order_id, order_timestamp, rider_id, city_zone, the known-at-order-time attributes and a nullable actual_delivery_time_min observed after completion.

Use appropriate numeric/categorical constraints and parameterized queries. Plan queries for orders by zone/time and rider/time. Add only useful indexes and capture before/after EXPLAIN ANALYZE on the large history table.

Prevent target leakage in window features by ending the frame at **1 PRECEDING**. Document a date-based partitioning strategy as stretch work. Do not claim performance improvements before measuring.
