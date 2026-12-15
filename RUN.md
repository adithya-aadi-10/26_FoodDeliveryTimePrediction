# How to run RouteIQ

The maintained fresh-clone, database, API, dashboard, testing, deployment and hidden-test scoring instructions are in [docs/runbook.md](docs/runbook.md).

Quick start:

```bash
pip install -r requirements-runtime.txt
python run_all.py --rows 2000
python -m uvicorn backend.main:app --port 8000
```

In another terminal:

```bash
cd frontend
npm install
VITE_API_URL=http://localhost:8000 npm run dev
```

For full 550K-row history and festival evaluation, run `python run_all.py` without `--rows 2000`. The public demo builds a smaller model separately. No actual organiser hidden-test data was supplied.
