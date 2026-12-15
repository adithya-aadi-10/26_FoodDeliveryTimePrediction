# RouteIQ — Food Delivery Time Prediction
**Team 26 · ValueHealth AI/ML Hackathon · Track B (classical ML)**

**[Live advanced React dashboard](https://food-delivery-time-ui-26.onrender.com)** · **[FastAPI Swagger docs](https://food-delivery-time-api-26.onrender.com/docs)** · **[Backend health](https://food-delivery-time-api-26.onrender.com/health)** · **[Source & CI](https://github.com/adithya-aadi-10/26_FoodDeliveryTimePrediction/actions)**

> **Synthetic-data demonstration.** The organiser's actual labelled dev/hidden unlabelled test files were not supplied. Do not claim official hidden-test performance. The public Render model trains on approximately 20,000 synthetic historical orders; the separate GitHub Actions full evaluation uses 500,000 historical + 50,000 festival examples. Their measured errors are **not interchangeable**.

## What this system does

- **Prediction Studio:** Validated distance, estimated kitchen prep, order timestamp, traffic, weather, rider rating, workload, vehicle, zone and optional rider ID. Queries FastAPI for a delivery ETA and displays estimated arrival time.
- **Scenario Explorer:** Recomputes live predictions under low/high traffic, rain and rider workload changes; charts model sensitivity and exports CSV. Not causal inference.
- **Batch Scoring:** Upload unlabelled CSV, infer up to 2,500 orders from the React interface (API chunks of 250), inspect predicted-minute distribution and export one ETA per order in `order_id,predicted_delivery_time_min` format.
- **Model Insights:** Live endpoint exposes selected demo model, actual synthetic demo MAE, validation permutation importance, high-error segments, festival robustness and operational recommendations.
- **System Health:** Backend readiness, version, model fingerprint and linked deployment/repository status.

## Requirement-by-requirement implementation

| Track B requirement | Implementation / evidence |
|---|---|
| Clean and load data with proper types, constraints | `data/generate.py`, `database/schema.sql`, `database/load.py` |
| Baseline regression, chronological train/validation | `ml/train.py`: median baseline, 70/15/15 time split |
| Features: peak hours and distance bands | `ml/train.py:features` |
| Historical features in SQL window functions | `ml/history.py` SQL completed-order rolling 20 + **strict** timestamp as-of join; PostgreSQL audit query in `database/features.sql` |
| Compare ≥2 models and tune best | Random Forest / XGBoost variants, validation MAE selection |
| Explain delay drivers and error segments | `ml/explain.py`, `GET /insights`, `reports/*` |
| Festival-season distribution shift | `data/generate.py`, normal/festival held-out MAE |
| Operations recommendations | `docs/operations-recommendations.md` and generated `reports/operations.md` |
| Indexes with plans before/after on ~500k orders | `database/indexes.sql`, `database/benchmark.sql`; raw CI evidence artifacts |
| Partition design and pruning demonstration | `database/partition_design.sql`; monthly ranges, EXPLAIN pruning |
| API health, version, validation, logging and batch | `backend/main.py`, Swagger and pytest |
| Production demo, reproducible setup and live URL | Docker backend + React/Nginx frontend on Render, pinned dependencies, GitHub Actions |
| Unseen test predictions with no label use | `ml/predict.py`, `tests/test_submission.py` (requires official input to submit) |

All work is scoped to **Track B**, not to the other four hackathon tracks.

## Fresh-clone quick start

Python 3.11+:

```bash
pip install -r requirements-runtime.txt
python run_all.py --rows 2000
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

In a second terminal (Node 20+):

```bash
cd frontend
npm install
VITE_API_URL=http://localhost:8000 npm run dev
```

Run `python run_all.py` without `--rows` to generate and evaluate 500,000 historical + 50,000 festival synthetic orders. Start PostgreSQL with `docker compose up -d db`, set `DATABASE_URL` from `.env.example`, then run `python database/load.py` and the documented SQL benchmarks. [Full runbook](docs/runbook.md).

### Official unlabelled test scoring (once supplied)

```bash
python -m ml.predict --input data/unseen_test.csv --output predictions/submission.csv
```

Output is two columns — `order_id,predicted_delivery_time_min` — preserving input order. The existing `predictions/synthetic_test.csv` is **not** an official submission. [Submission checklist](docs/submission.md).

## Latest verified full-scale result (rolling SQL-history model)

**[Verified GitHub Actions run 49489794911](https://github.com/adithya-aadi-10/26_FoodDeliveryTimePrediction/actions/runs/49489794911)** used 350,000 training orders, 75,000 validation orders, 75,000 held-out normal test orders and 50,000 festival orders. It computed **349,951 visible completed-order history events** and used a rolling window of 20 per rider.

| Configuration | Validation MAE (minutes) |
| --- | ---: |
| Median baseline | 9.1752 |
| Random Forest | 2.5275 |
| Deep Random Forest | 2.5275 |
| XGBoost | 2.4407 |
| **Tuned XGBoost (selected)** | **2.4385** |

**Held-out normal test MAE: 2.4393 minutes. Festival test MAE: 2.4797 minutes.** These are from generated data, not real deliveries or organiser hidden labels. All 13 automated tests passed. The CSV scoring step exported 75,000 test predictions; schema/index and partition-pruning audit queries completed.

Latest index timing sample (same 550K dataset):

| SQL query | Before indexes | After indexes |
| --- | ---: | ---: |
| Rider/time range | 32.347 ms | 0.312 ms |
| Zone/time range | 33.605 ms | 0.440 ms |

Results are one CI run, subject to caching and query-selectivity variation. [Download full evaluation artifacts](https://github.com/adithya-aadi-10/26_FoodDeliveryTimePrediction/actions/runs/49489794911/artifacts/16854559983) (metrics, CSVs, SQL plans and operations report).

## ML protocol and evidence

Training history uses SQL window `ROWS BETWEEN 19 PRECEDING AND CURRENT ROW` on events **completed before** the prediction timestamp. Predictions see only a rider's past completed orders, never the order being predicted. The model pipeline imputes numeric/categorical values, one-hot encodes categories, and selects the best regression model based solely on validation MAE. Permutation importance comes from validation, and festival results come from a separately generated later synthetic period.

The earlier frozen-aggregate SQL-history model (before the corrected rolling window) achieved **2.4444 min** normal test MAE and **2.4855 min** festival test MAE on 550K synthetic records: [historical run 49477781389](https://github.com/adithya-aadi-10/26_FoodDeliveryTimePrediction/actions/runs/49477781389). **Those figures are historical. The rolling-window CI benchmark is reported above.** The [full evaluation workflow](https://github.com/adithya-aadi-10/26_FoodDeliveryTimePrediction/actions/workflows/full.yml) generates its own current metrics and artifact bundle.

### Database plan measurements (previous verified 550K-run)

| PostgreSQL query | Before indexes | After indexes |
|---|---:|---:|
| Rider + timestamp lookup | 31.350 ms | 0.275 ms |
| Zone + timestamp lookup | 32.749 ms | 0.443 ms |

Source: [CI execution run 49477781389](https://github.com/adithya-aadi-10/26_FoodDeliveryTimePrediction/actions/runs/49477781389). Results depend on cache, runner and data selectivity. The new full workflow also tests explicit historical SQL features and month partition pruning. [Store and index rationale](docs/data-model.md).

## Architecture and documentation

- [Architecture](docs/architecture.md) · [Data model and SQL](docs/data-model.md) · [API contract](docs/api.md)
- [Evaluation and error analysis](docs/evaluation.md) · [Operations recommendations](docs/operations-recommendations.md)
- [Runbook](docs/runbook.md) · [Known limitations](docs/limitations.md) · [Submission checklist](docs/submission.md) · [AI usage and concrete corrections](AI_USAGE.md)

## Team and disclosures

Team 26: **Varshenee Thiruvenkatam, Katamoni Adithya, Sai Kishen K M**. AI assistance generated and modified much of this repository under user direction; each person's actual technical work and independent GitHub commits must be verified, not invented. Three real AI-generated mistakes and the observed fixes are documented in [AI_USAGE.md](AI_USAGE.md).

**Limits:** No real-order labels or official hidden test, no live navigation/traffic feed, no continuous SQL feature-serving layer, no causal claim from feature importance, and no authenticated private-data workflow. Free-tier Render services can cold-start.

## ETA ranges and research experiments

The merged pipeline selects on the earlier two-thirds of validation and calibrates on its final third. The dashboard shows the ETA range and strongest per-order XGBoost contributions. The evaluation includes a same-test median and stress scenarios. See [evaluation](docs/evaluation.md).

The merged local run independently rescored 75,000 synthetic test predictions at **2.4399 min MAE** against **9.1971 min** for the median. The earlier CI and deployment results above describe their respective builds. See the [current local metrics](docs/metrics.json).
