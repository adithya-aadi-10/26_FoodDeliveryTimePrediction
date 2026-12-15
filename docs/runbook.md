# Runbook

Use Python 3.11 from the repository root. Install with `python -m pip install -r requirements-runtime.txt`. For a fast smoke run use `python run_all.py --rows 2000`. This replaces generated data and local model artifacts. Restore full size with `python run_all.py` before verification. Run `python -m pytest -q` to repeat tests.

## Full research reproduction

```sh
python -m pip install -r requirements-research.txt
python data/generate.py
python -m ml.train --research
python -m ml.explain
python -m ml.simulation
python -m ml.verify
```

The last command scores the repository CSV. Compare a fresh export with `python -m ml.verify --predictions reports/predictions.csv`. Only an explicit training argument `--predictions predictions/synthetic_test.csv` replaces the submission.

## Services

Start `python -m uvicorn backend.main:app --port 8000` and `python -m streamlit run frontend/app.py` in separate terminals. Set API_URL for a remote backend. Set GIT_SHA and MODEL_VERSION for traceability. Restart the API after training to refresh cached artifacts. On a 503 check model.joblib, metrics.json and history.csv under models.

## Database

With Docker running and port 5432 available, run `python -m database.benchmark`. It regenerates the full data, starts Compose, loads a unique temporary schema, writes plans to reports/before_indexes.txt and reports/after_indexes.txt and removes that schema. The default local credentials match Compose. Set DATABASE_URL if using a customized local password. To keep orders in the public schema, set DATABASE_URL and run `python database/load.py` separately. Existing IDs are skipped.
