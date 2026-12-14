# API Contract (Proposed; Not Implemented)

- `POST /predict`: accepts an order with features available at prediction time and returns predicted delivery minutes plus model version.
- `GET /health`: service and model readiness.
- `GET /version`: Git commit SHA and model version.

Validate types and ranges; surface clear errors. Exact JSON fields will be agreed before parallel development.
