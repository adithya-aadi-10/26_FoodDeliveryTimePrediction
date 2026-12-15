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
Source code is committed; successful end-to-end execution and benchmark results have not yet been verified. SQL historical features are not yet integrated with model training or inference. Synthetic data is not real-world evidence or an official hidden test. Preparation time must be an estimate available at prediction time in a real deployment. No live deployment is claimed.

## Team and AI assistance
Team 26: Varshenee Thiruvenkatam, Katamoni Adithya, Sai Kishen K M. Individual contributions must be recorded from actual work, not inferred from this scaffold. ChatGPT assisted in generating the implementation. See AI_USAGE.md. Review, test and document actual corrections before submission.
