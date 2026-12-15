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
