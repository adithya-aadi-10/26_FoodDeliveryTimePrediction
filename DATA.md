# Data Protocol

The repository currently contains no training data and no official competition dataset.

## Expected inputs
order_id, rider_id (for history windows), order_timestamp, distance_km, preparation_time_min, weather, traffic_level, rider_rating, active_orders, vehicle_type, city_zone.

Target: actual_delivery_time_min.

The exact column names and available fields must be checked against the organizers' dataset or finalized synthetic-data schema.

## Plan
1. Preserve provenance, generation logic and a fixed random seed if using synthetic data.
2. Order observations chronologically and seal at least 15% as a test set **before model selection**, if required by the track PDF.
3. Train on earlier orders only; use separate chronological validation data.
4. Never use observed delivery time of the current/future order in features available at prediction time.
5. For rider or zone history features, use explicitly past-only SQL windows.
6. Evaluate baseline and competing models with MAE (minutes).
7. Record performance on festival-shift and high-traffic slices if such data exists.
8. Do not make claims about official test-set performance without verified labels.

If the organizers supply hidden/unlabelled data, respect the official split and submission format.
