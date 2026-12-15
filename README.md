# Team 26 · Food delivery time prediction

[Streamlit demo](https://food-delivery-time-ui-26.onrender.com) · [FastAPI docs](https://food-delivery-time-api-26.onrender.com/docs)

The links refer to the earlier Render deployment. Its Docker build generates 20,000 orders. This branch was evaluated locally on 500,000 synthetic orders plus 50,000 festival orders.

## Track B results

On 75,000 later orders the training median scored **9.1971 minutes MAE** and XGBoost scored **2.4446**. The model improved MAE by 73.4%. Festival MAE was 2.4854. The nominal 80% window covered 79.99% of ordinary test deliveries and 46.84% under combined simulated disruptions.

| Validation candidate | MAE in minutes |
|---|---:|
| Median | 9.1743 |
| Random forest | 2.5549 |
| Deeper forest | 2.5621 |
| XGBoost | 2.4514 |
| Deeper XGBoost | 2.4598 |

Separate validation experiments scored 2.4411 for CatBoost, 2.4506 for LightGBM and 2.4506 for XGBoost without history. Deployment selection uses the five candidates above to keep the runtime dependencies stable. CatBoost's advantage was about 0.6 seconds per order on this split.

## Reproduce

Use Python 3.11 in an isolated environment at the repository root.

```sh
python -m pip install -r requirements-runtime.txt
python run_all.py
python -m ml.verify
```

Verification scores the submitted CSV against regenerated test IDs. Ordinary training writes reports/predictions.csv so a smoke run cannot replace the submission. For a clean local PostgreSQL benchmark with Docker Compose, run `python -m database.benchmark` after installing dependencies. See the [runbook](docs/runbook.md) for research experiments, service startup and recovery.

## Why PostgreSQL

One row per order matches the generator and avoids joins for the baseline. A primary key prevents duplicate loads. Composite indexes support equality by rider or zone followed by a time range. The earlier [CI benchmark](https://github.com/adithya-aadi-10/26_FoodDeliveryTimePrediction/actions/runs/49477781389) recorded rider queries at 31.350 → 0.275 ms and zone queries at 32.749 → 0.443 ms. These single-run timings depend on cache and hardware. See [data model and query plans](docs/data-model.md).

## Review guide

[Data](DATA.md) · [Architecture](docs/architecture.md) · [API](docs/api.md) · [Evaluation and operations](docs/evaluation.md) · [Limitations](docs/limitations.md) · [AI usage and attribution](AI_USAGE.md)

Team members are Varshenee Thiruvenkatam, Katamoni Adithya and Sai Kishen K M. The base history attributes the original implementation to Adithya. Individual ownership of subsequent work should follow the actual reviews and commits.
