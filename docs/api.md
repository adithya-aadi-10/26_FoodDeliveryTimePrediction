# FastAPI contract — v1

Swagger UI: https://food-delivery-time-api-26.onrender.com/docs

| Route | Meaning |
| --- | --- |
| `GET /health` | Model + training-history readiness; 503 if unavailable |
| `GET /version` | API version, actual Render commit SHA, model artifact fingerprint, synthetic training rows |
| `POST /predict` | One ETA in minutes |
| `POST /predict/batch` | Up to 500 orders at a time, one prediction per `order_id` |
| `GET /insights` | Actual deployed demo metrics, validation permutation importance, largest error segments and operational report |

`POST /predict` example:
```json
{
  "order_id": "DEMO001",
  "rider_id": 42,
  "order_timestamp": "2026-12-15T12:00:00+05:30",
  "distance_km": 5,
  "preparation_time_min": 12,
  "rider_rating": 4.5,
  "active_orders": 2,
  "weather": "Clear",
  "traffic_level": "Medium",
  "vehicle_type": "Motorcycle",
  "city_zone": "Urban"
}
```
Returns `{"predicted_delivery_time_min": <positive float>}`. `order_id` and `rider_id` are optional in single prediction requests. No model input includes actual delivery duration.

Batch body: `{"orders":[<object as above>,...]}`. Returns `count`, `model_version`, `data_source`, and `predictions:[{"order_id": "...","predicted_delivery_time_min":...}]`. Use the CLI for larger unseen test files:
`python -m ml.predict --input data/unseen_test.csv --output predictions/submission.csv`

**Validation.** Pydantic rejects out-of-range numbers, invalid categories, missing fields, invalid timestamps and unexpected fields with HTTP 422; unavailable models return 503. CORS allowlists the deployed frontend and localhost:5173. Batch limit is 500 per request. Health/version and diagnostic endpoints are read-only. No authentication is implemented because this is a public synthetic demo; don't submit private real-user order data.

## Prediction ranges and evaluation

A single prediction also includes interval_80, history_used and the XGBoost explanation with base and signed minutes. Interval and explanation may be null. GET /evaluation returns split sizes, same-test baseline, coverage and disruption slices. Batch responses and CSV exports keep point predictions.
