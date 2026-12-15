# Local setup
Python 3.11, from repository root.
```sh
pip install -r requirements-runtime.txt
python data/generate.py
python -m ml.train
python -m ml.explain
python -m pytest -q
python -m uvicorn backend.main:app --port 8000
```
In another terminal: `python -m streamlit run frontend/app.py`.
For PostgreSQL: run `docker compose up -d db`, set DATABASE_URL to your local PostgreSQL connection string, then run `python database/load.py`. Execute benchmark.sql before and after indexes.sql using psql. SQL historical features are not yet connected to the ML pipeline. All datasets and evaluation are synthetic; official hidden-test predictions are not available. Do not claim real-world performance.
