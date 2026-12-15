# Runbook — fresh clone, evaluate, serve, submit and troubleshoot

## 1. Prerequisites
Python 3.11, Node 20+, Git, Docker with Compose, a PostgreSQL client (psql), and optionally a Render account for deployment. No cloud credentials are required for local ML/DB processing.

## 2. One-command local synthetic ML demo
```bash
python -m pip install -r requirements-runtime.txt
python run_all.py --rows 2000
```
This generates reproducible synthetic data; trains and tunes several regressors using a chronological split; creates SQL rolling rider history; writes `models/model.joblib`, `models/history.csv`, `models/metrics.json`; generates validation permutation-importance, segment error, festival robustness and one-page operations reports; and runs the full pytest suite.

Use `python run_all.py` to train on 500,000 historical synthetic orders plus 50,000 festival examples.

## 3. API and React dashboard
Terminal 1:
```bash
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000
```
Terminal 2:
```bash
cd frontend
npm install
npm run dev
```
Set frontend API URL to localhost for local development: `VITE_API_URL=http://localhost:8000 npm run dev` (macOS/Linux); configure the equivalent environment variable on Windows. FastAPI allows localhost:5173 through CORS. Swagger: http://localhost:8000/docs.

## 4. PostgreSQL load and query-plan proof
```bash
docker compose up -d db
export DATABASE_URL=postgresql://delivery:local_demo_only@localhost:5432/delivery
python database/load.py
psql "$DATABASE_URL" -f database/benchmark.sql > reports/before_indexes.txt
psql "$DATABASE_URL" -f database/indexes.sql
psql "$DATABASE_URL" -f database/benchmark.sql > reports/after_indexes.txt
psql "$DATABASE_URL" -f database/features.sql > reports/sql_features_sample.txt
psql "$DATABASE_URL" -f database/partition_design.sql > reports/partition_pruning.txt
```
On Windows PowerShell, set `$env:DATABASE_URL` instead of `export` and quote appropriately. Run the optional partition script only once per fresh database: its alternative primary key and indexes are not idempotent. Full-scale CI runs the complete sequence on ephemeral PostgreSQL.

## 5. Unseen test predictions — organiser submission format
After receiving the organiser's unlabelled CSV with required column names:
```bash
python -m ml.predict --input data/unseen_test.csv --output predictions/submission.csv
```
The Track B file is predictions/synthetic_test.csv. Score it after full data generation with `python -m ml.verify`. For a fresh local model export use `python -m ml.verify --predictions reports/predictions.csv`.

## 6. Verification
```bash
python -m pytest -q
cd frontend && npm install && npm run build
```
GitHub Actions additionally runs: full 550K-row PostgreSQL evaluation, partition-pruning EXPLAIN, model comparison, and headless Chromium live API / React browser interactions.

## 7. Render deployment
- **Backend**: deploy repository root using `Dockerfile`. It builds a separate 20K-record demo model and evaluation reports, serves FastAPI on `PORT`, and exposes `/health`, `/version`, `/insights` and prediction endpoints.
- **Frontend**: deploy the same repo using `frontend/Dockerfile`, which builds React with Vite and serves it from Nginx. The public frontend is allowlisted in FastAPI CORS. `VITE_API_URL` is a Vite **build-time** setting (its default points at the current public Render API).
- Both services support Render's `RENDER_GIT_COMMIT` injected environment value for release identity. Free services can cold-start.

## 8. Troubleshooting
- 503 `/health`: verify `model.joblib` and `history.csv` exist, and run training before starting the API.
- 422 `/predict`: check numeric ranges, categories, timestamp and mandatory fields from Swagger/OpenAPI.
- CORS: verify frontend origin in `FRONTEND_ORIGINS` and backend deploy commit.
- CSV failure: ensure column names exactly match `docs/api.md`, unique order IDs and no blank numeric fields.
- DB connection refused: verify `docker compose ps`, port 5432 and `DATABASE_URL` from `.env.example`.
- Validation/test leakage: only `fit_history(train)` may read outcomes; `attach_history` looks up strictly earlier completion events.
- Slow/free-tier requests: Render may spin down idle instances; retry after the service has started and inspect Render logs.

## Optional research experiments

Install with `python -m pip install -r requirements-research.txt`. Run `python -m ml.train --research` for optional validation challengers and `python -m ml.simulation` for the separate workload and delivery-stage experiment. Verify fresh predictions with `python -m ml.verify --predictions reports/predictions.csv`.

## One-command packaged local stack

The repository now includes three Compose services: PostgreSQL, the training-at-build-time FastAPI demo, and the production-built React/Nginx dashboard. From a fresh clone with Docker installed:

```bash
docker compose --profile app up --build -d
# React: http://localhost:8501
# API docs: http://localhost:8000/docs
# PostgreSQL: 127.0.0.1:5432
```

The image trains a **20K synthetic demo**; it is not the full 550K-order benchmark. Docker Compose's dashboard build argument points the browser to your **localhost API**, and the API's CORS allowlist includes localhost:8501. To stop: `docker compose --profile app down`.

Independent later-period confirmation, after the full 500K training run:
```bash
python -m data.sealed_confirmation
python -m ml.confirm_future
```

Read `data/generated/future_confirmation/manifest.json` (ignored local storage), `reports/future_confirmation.json` and `predictions/future_confirmation.csv`. Do not tune against the confirmation labels.

For the kickoff's new data-layer requirement, the full-evaluation workflow runs `database/new_requirement.sql` **after** the indexes and saves `reports/new_requirement_plan.txt`. This festival high-traffic hourly query deliberately reuses the existing `(city_zone, order_timestamp)` index where selective; no speculative new index or table is added.
