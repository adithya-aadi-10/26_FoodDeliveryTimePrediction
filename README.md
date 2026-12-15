# Team 26 — Food Delivery Time Prediction

Value Health hackathon Track B. Synthetic-data demonstration of delivery ETA regression, database engineering and delay analysis.

## Quick start
Python 3.11, from repository root:
```bash
pip install -r requirements-runtime.txt
python run_all.py --rows 2000
```
For the full configured dataset run `python run_all.py` (500,000 historical and 50,000 festival orders).
Start the API with `python -m uvicorn backend.main:app --port 8000` and the UI in another terminal with `python -m streamlit run frontend/app.py`.

## Architecture
Synthetic generator -> chronological train/validation/test -> preprocessing -> median baseline, Random Forest and XGBoost configurations -> validation MAE selection -> test/festival evaluation -> model artifact -> FastAPI -> Streamlit.
PostgreSQL scripts support data loading, historical completed-order features, indexing and optional monthly partitioning. See RUN.md.

## Outputs
models/model.joblib, models/metrics.json, predictions/synthetic_test.csv, reports/feature_importance.csv, reports/segment_errors.csv, reports/robustness.json, reports/operations.md.

## Limitations and status
Full synthetic evaluation passed in GitHub Actions run 49471715654: 550,000 records loaded into PostgreSQL, six tests passed, and the benchmark commands completed. Exact query timing values have not yet been inspected. SQL historical features are not yet integrated with model training or inference. Synthetic data is not real-world evidence or an official hidden test. Preparation time must be an estimate available at prediction time in a real deployment. No live deployment is claimed.

## Team and AI assistance
Team 26: Varshenee Thiruvenkatam, Katamoni Adithya, Sai Kishen K M. Individual contributions must be recorded from actual work, not inferred from this scaffold. ChatGPT assisted in generating the implementation. See AI_USAGE.md. Review, test and document actual corrections before submission.

## Verified full-scale results
Validation MAE (minutes): median 9.175163, random forest 2.524895, deep random forest 2.530837, XGBoost 2.439382, tuned XGBoost 2.439028. Selected tuned XGBoost; test MAE 2.440083; festival MAE 2.484758. Synthetic data only. [Execution evidence](https://github.com/adithya-aadi-10/26_FoodDeliveryTimePrediction/actions/runs/49471715654).

## Latest verified SQL-history model (v2)
[Full evaluation run](https://github.com/adithya-aadi-10/26_FoodDeliveryTimePrediction/actions/runs/49477781389): XGBoost selected, test MAE 2.444409 min, festival MAE 2.485466 min, six tests passed, 550,000 synthetic orders loaded. These supersede the earlier model results for the current implementation.

| Query | Before index (ms) | After index (ms) | Speedup |
|---|---:|---:|---:|
| Rider/time | 31.350 | 0.275 | 114x |
| Zone/time | 32.749 | 0.443 | 73.9x |

Single CI benchmark run; cache and hardware effects are not controlled. Offline historical features use frozen SQLite aggregates from completed early-training orders, not live PostgreSQL outcomes. Public hosting is not yet verified.

## Live deployed demonstration (15 December 2026)
- **Streamlit interactive UI:** https://food-delivery-time-ui-26.onrender.com
- **FastAPI interactive Swagger docs:** https://food-delivery-time-api-26.onrender.com/docs
- **Backend health:** https://food-delivery-time-api-26.onrender.com/health
- **Service deployment:** Render, Singapore region, free-tier web services. Free instances can spin down when idle.
- **Live verification:** [public smoke-test workflow](https://github.com/adithya-aadi-10/26_FoodDeliveryTimePrediction/actions/workflows/live-smoke.yml) checks API readiness, real prediction response, Streamlit health and browser end-to-end flow.
- **Deployment builds:** FastAPI Docker image trains on **20,000 synthetic records** at build time; the 550,000-record GitHub Actions evaluation is separate. Do not conflate the model performance figures: large-scale 2.4444-minute MAE is *not* verified as the live service MAE.
- **Inputs:** optional rider ID enables frozen rider-history lookup, which is computed from early training records. It does not query live operational rider outcomes. No real order data is used.

### Verified public browser-to-API test
[GitHub Actions run 49484515081](https://github.com/adithya-aadi-10/26_FoodDeliveryTimePrediction/actions/runs/49484515081) passed on 15 Dec 2026: backend GET /health HTTP 200, POST /predict HTTP 200 returning 28.13 min for the sample order, Streamlit GET /_stcore/health HTTP 200, and Chromium opened the Streamlit form, submitted it and confirmed estimated delivery time rendered. [Browser screenshot artifact](https://github.com/adithya-aadi-10/26_FoodDeliveryTimePrediction/actions/runs/49484515081/artifacts/16853630844). Free hosting may cold-start after inactivity.
