# Architecture — RouteIQ (Track B)

## Request/data flow

```text
Synthetic generator (or organiser-provided labelled dev data)
    │  chronological splits — train/validation/test + festival shift
    ├──> PostgreSQL orders table / indexes / EXPLAIN ANALYZE
    │      └── monthly partition demonstration and pruning plan
    ├──> SQLite completed-delivery SQL window (20 per rider)
    │      └── STRICT as-of join: completed_at < prediction_timestamp
    └──> sklearn preprocessing (numerics + one-hot categories)
             ├── median baseline
             ├── Random Forest variants
             └── XGBoost variants --> validation MAE selection
                    ├── model.joblib + history.csv + metrics.json
                    ├── permutation importance / segment errors / festival analysis
                    └── FastAPI: /health /version /predict /predict/batch /insights
                             └── React/Vite/Nginx on Render
                                  prediction / batch CSV / scenarios / real model insights
```

**Store choice.** PostgreSQL is the structured event store for typed historical orders, indexes, and partition benchmark; SQLite is an embedded analytical SQL engine for point-in-time model features, keeping local setup simple. The public demonstration is intentionally stateless: its model and frozen history snapshots are created at Docker build time, not updated by an online order-ingestion pipeline.

**No target leakage.** Only labelled training orders are allowed to become historical training events. They enter the feature history at completion time, not at order placement. A strict backward as-of join prevents future events and the current order from leaking into input features. Validation and test labels are used for scoring only.

**Deployment.** Render hosts (1) the Dockerized FastAPI Python/XGBoost demo and (2) a separate Nginx-served React dashboard. The frontend calls the backend over HTTPS from an allowlisted origin. Render injects the source commit SHA in RENDER_GIT_COMMIT; /version exposes it. Both services have free-tier cold starts.

**Reproducibility.** Pinned Python packages and pinned React package versions; GitHub Actions executes training, tests, PostgreSQL EXPLAIN benchmarks and browser end-to-end tests. See [runbook](runbook.md) and [API](api.md).

**Limit.** Real routes/maps, live traffic providers, live SQL ingestion, active-order feeds, and the organiser's unseen data are not connected. SQL zone-hour features are shown for database reasoning but not currently used in model input.

The early validation block selects the estimator. The later block calibrates the delivery range. The React predictor displays that range and the strongest XGBoost contributions, and Insights displays the synthetic disruption slices.
