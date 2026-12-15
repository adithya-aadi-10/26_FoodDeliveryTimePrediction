# HTTP API

Run the API and open /docs for the input schema and interactive examples.

- POST /predict accepts an order timestamp in local time, distance_km, preparation_time_min, rider_rating, active_orders, weather, traffic_level, vehicle_type, city_zone and optional rider_id. It returns predicted_delivery_time_min, interval_80, history_used and an explanation with the base value and signed SHAP minutes when XGBoost wins. Tiny calibration sets return a null interval.
- GET /health checks that the model, rider CSV and metrics load together. Missing files return 503. Invalid input returns 422.
- GET /version reports API version, GIT_SHA or RENDER_GIT_COMMIT and MODEL_VERSION. Set these during deployment.
- GET /evaluation returns aggregate synthetic split sizes, model scores and disruption scenarios. Rates are fractions.

A rider ID absent from the snapshot, or an order predating the snapshot, uses zero count and the fitted median history mean.
