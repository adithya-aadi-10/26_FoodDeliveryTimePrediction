<p align="center">
  <img src="docs/assets/routeiq-banner.svg" alt="RouteIQ — Delivery Intelligence" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/adithya-aadi-10/26_FoodDeliveryTimePrediction/actions/workflows/smoke.yml"><img alt="Python smoke tests" src="https://github.com/adithya-aadi-10/26_FoodDeliveryTimePrediction/actions/workflows/smoke.yml/badge.svg" /></a>
  <a href="https://github.com/adithya-aadi-10/26_FoodDeliveryTimePrediction/actions/workflows/full.yml"><img alt="Full ML evaluation" src="https://github.com/adithya-aadi-10/26_FoodDeliveryTimePrediction/actions/workflows/full.yml/badge.svg" /></a>
  <a href="https://github.com/adithya-aadi-10/26_FoodDeliveryTimePrediction/actions/workflows/frontend-build.yml"><img alt="React build" src="https://github.com/adithya-aadi-10/26_FoodDeliveryTimePrediction/actions/workflows/frontend-build.yml/badge.svg" /></a>
  <img alt="Data source: Synthetic" src="https://img.shields.io/badge/data-synthetic%20only-8abf69?style=flat-square" />
  <img alt="Track B" src="https://img.shields.io/badge/ValueHealth-Track%20B-74bbce?style=flat-square" />
</p>

<h3 align="center">A reproducible, explainable delivery-time prediction system</h3>
<p align="center">Synthetic order generation · leakage-aware temporal features · PostgreSQL query optimization · XGBoost · calibrated ETA ranges · FastAPI · React</p>

<p align="center">
  <a href="https://food-delivery-time-ui-26.onrender.com"><strong>Launch dashboard</strong></a> ·
  <a href="https://food-delivery-time-api-26.onrender.com/docs"><strong>Explore API</strong></a> ·
  <a href="docs/architecture.md">Architecture</a> ·
  <a href="docs/evaluation.md">Evaluation</a> ·
  <a href="docs/runbook.md">Runbook</a>
</p>

> [!IMPORTANT]
> **Official Track B rule:** The organisers provide **no dataset**. Our food-delivery data is seeded and synthetic by design. All accuracy and operational figures below refer to **simulated orders, not real customers**. The deployed free-tier demonstration trains a smaller **20,000-record model** at image build time; the 500K+50K offline benchmark is a **separate fitted model**.

---

## At a glance

| | Measurement | What it means |
|:--|--:|:--|
| **Historical orders** | **500,000** | Reproducible, seeded 2026 order generator |
| **Festival shift** | **50,000** | Later synthetic distribution-shift slice |
| **Original sealed test** | **75,000** | 15% chronologically later than training/validation |
| **Normal test MAE** | **2.4374 min** | Tuned XGBoost, simulated orders |
| **Fresh 2027 confirmation MAE** | **2.4227 min** | Separate 40K-order generator/seed; model frozen |
| **Future naive baseline** | **9.1988 min** | Same 2027 confirmation rows |
| **Naive baseline MAE** | **9.1971 min** | Median-duration predictor on the *same* held-out orders |
| **Relative reduction in MAE** | **73.5%** | Versus that naive baseline, synthetic only |
| **Festival test MAE** | **2.4806 min** | Synthetic festival conditions |
| **Range coverage** | **79.90%** | Empirical coverage of nominal 80% ETA ranges on ordinary test orders |

**Source of these frozen figures:** [committed evaluation metrics](docs/metrics.json) · [reproduction instructions](docs/evaluation.md). This synthetic generator uses preparation time in its target equation; its exceptionally low error must **not** be interpreted as real-world ETA accuracy.

<p align="center">
  <img src="docs/assets/mae-comparison.svg" width="100%" alt="Bar chart: baseline versus tuned XGBoost MAE on normal and festival synthetic test slices, plus combined disruption" />
</p>

The fresh 2027 confirmation achieved **2.4227 min** MAE against a **9.1988 min** naive baseline (73.66% relative MAE reduction). The generator seed and hashes were committed before evaluation; [see recorded CI evidence](https://github.com/adithya-aadi-10/26_FoodDeliveryTimePrediction/actions/runs/49500506489) and [machine-readable result](docs/future_confirmation.json). It uses the **same synthetic family** as training, so this is not real-world generalisation evidence.

The combined simulated kitchen-backlog + rider-shortage stress scenario increases the model's MAE to **6.04 minutes**; the app explicitly displays this failure mode rather than hiding it.

## System architecture

```mermaid
flowchart LR
  classDef data fill:#20333b,stroke:#6bb7c8,color:#f0f7f7
  classDef ml fill:#273927,stroke:#a0da7d,color:#f2ffe5
  classDef app fill:#213340,stroke:#b5d6e6,color:#eef8fc
  classDef proof fill:#3d3029,stroke:#d6ab84,color:#fff6ee

  subgraph OFFLINE["Offline training and database evidence"]
    GEN["Seeded order generator"]:::data --> SPLIT["Chronological split and sealed test"]:::data
    SPLIT --> SQL["SQL completed-order window / 20-order rider history"]:::data
    SQL --> ML["Median + Random Forest + XGBoost tuning"]:::ml
    ML --> ART[("Model + frozen history + calibration")]:::ml
    ML --> EVAL["Held-out MAE / festival shift / diagnostics"]:::proof
    GEN --> PG[("PostgreSQL: 550K orders")]:::data
    PG --> PLAN["EXPLAIN indexes / partitions / new festival query"]:::proof
  end

  subgraph SERVE["Live Render demonstration"]
    UI["React dashboard / single, batch, scenario, replay"]:::app --> API["FastAPI /predict /insights /health"]:::app
    API --> ART
  end

  EVAL --> CI["GitHub Actions evidence"]:::proof
  PLAN --> CI
```

**Important separation:** PostgreSQL stores the **offline** 550K-order demonstration and is measured with query plans; the publicly hosted API uses a **frozen training-history snapshot**. We do not imply that the live endpoint reads current courier events from PostgreSQL. See [detailed architecture and trade-offs](docs/architecture.md).

### Prediction request path

```mermaid
sequenceDiagram
    participant Customer as Browser / React
    participant API as FastAPI
    participant History as Frozen completed-order history
    participant Model as XGBoost regressor
    Customer->>API: POST /predict (distance, prep, weather, traffic, rider...)
    API->>API: Pydantic validation + time features
    API->>History: Strict as-of rider-history lookup
    History-->>API: Previous completed orders only
    API->>Model: Encode features and infer ETA
    Model-->>API: Minutes + optional calibrated range / explanation
    API-->>Customer: JSON ETA with model metadata
```

## Explore the live product

| Workspace | What it does |
|:--|:--|
| **Prediction Studio** | Validates order, distance, preparation, rider, traffic and weather inputs; shows an ETA and calibrated range. |
| **Scenario Explorer** | Calls the actual API for comparative low/high traffic, rainy weather and rider-workload forecasts. Sensitivities are *not causal effects*. |
| **Order Replay** | Replays scripted order events with real API estimates using accelerated simulated time. Not a live dispatch integration. |
| **Batch Scoring** | Validates uploaded CSV orders, calls the batch API and exports one prediction per order ID. |
| **Model Insights** | Shows current deployed-demo model metrics, permutation importance, segment errors and simulated disruptions. |
| **System Health** | Shows API readiness, version and model fingerprint. |

**Live:** https://food-delivery-time-ui-26.onrender.com · **Swagger/OpenAPI:** https://food-delivery-time-api-26.onrender.com/docs. Free Render instances can cold-start after inactivity.

## Data, feature engineering and leakage safeguards

- **Synthetic inputs:** restaurant-to-customer distance (km), estimated kitchen preparation minutes, order timestamp/day, traffic, weather, rider rating, active orders, vehicle type and city zone. Target: actual delivery minutes.
- **Seed and split:** `data/generate.py` deterministically creates the 500K history (seed 42) and 50K festival shift (seed 43). A chronological 70/15/15 split creates the original test IDs *before* model training; the **15% test set is not used for model tuning**.
- **Selection and calibration:** the earlier part of validation selects the estimator; the later portion calibrates ETA range widths. History only contains orders that have **completed** before prediction time.
- **Point-in-time SQL:** `ml/history.py` uses an explicit rolling frame (`ROWS BETWEEN 19 PRECEDING AND CURRENT ROW`) over completed events, followed by a **strict as-of join** that excludes the current and future prediction. `database/features.sql` demonstrates equivalent PostgreSQL historical lookups.
- **New independent confirmation:** `data/sealed_confirmation.py` pre-registers a **separate 40,000-order future 2027 set (seed 271828)**, hashes both unlabelled inputs and withheld labels, and `ml/confirm_future.py` scores the **already-trained** model *before* reading its labels. This is confirmation, **not another tuning round**. Because it uses the same generator family, it is not a substitute for real-world independent validation.

```mermaid
flowchart LR
  A["Fit: early 2026"] --> B["Validation selection"]
  B --> C["Later validation calibration"]
  C --> D["Sealed 15% test / late June 2026"]
  D --> E["Festival shift / Jul–Dec 2026"]
  E --> F["Independent 2027 confirmation / new seed"]
  style D fill:#304735,stroke:#b8e77a,color:#fff
  style F fill:#29424a,stroke:#82d4db,color:#fff
```

[Read DATA.md](DATA.md) · [Leakage protocol](docs/evaluation.md) · [Data realism and failure modes](docs/data-realism.md) · [Known limits](docs/limitations.md)

## Model comparison and evaluation

| Candidate | Selection validation MAE (min) |
|:--|--:|
| Median baseline | 9.1694 |
| Random Forest | 2.5292 |
| XGBoost | 2.4430 |
| Deep Random Forest | 2.5296 |
| **Tuned XGBoost — deployed family** | **2.4420** |

The model is selected by **validation MAE**, not by test MAE. The original 75K test scores **2.4374** MAE against the **9.1971** same-test naive baseline. Test RMSE is 3.0733 minutes. The festival test scores **2.4806** minutes MAE; under simultaneous synthetic kitchen/rider disruption it worsens to **6.0389** minutes. Source: [docs/metrics.json](docs/metrics.json).

**Additional research:** [Cainiao LaDe parcel cross-city study](DATA.md) is separately labelled *parcel* research, not food ETA validation. Local median outperformed the transfer-learning experiment. The repo reports negative results explicitly.

### Data-layer engineering evidence

**Store decision:** a lean wide PostgreSQL `orders` table avoids unnecessary joins for this ML query pattern. Model-time rider aggregates use SQL + chronological as-of logic. Composite B-tree indexes match the actual rider/time and zone/time range queries. A separate monthly partition design demonstrates pruning for festival dates.

| Actual query (550K simulated orders) | Without indexes | With indexes |
|:--|--:|--:|
| Rider + timestamp lookup | 32.347 ms | 0.312 ms |
| Zone + timestamp lookup | 33.605 ms | 0.440 ms |

Recorded in [GitHub Actions run 49489794911](https://github.com/adithya-aadi-10/26_FoodDeliveryTimePrediction/actions/runs/49489794911). These are single CI-run timings, influenced by cache and planner choice; the raw EXPLAIN/BUFFERS artifacts are available from the workflow. **Kickoff change:** [database/new_requirement.sql](database/new_requirement.sql) adds a query for hourly high-traffic festival operations **without rewriting the schema**; CI saves its query plan.

**Trade-off:** live frozen history is reproducible and cheap but becomes stale; a real system would need event-driven feature updates, TTL/cache invalidation, reliable restaurant preparation estimates, privacy controls and live route/traffic data.

## Get running on a fresh clone

### Option A — one command for the full local demonstration

Requires Docker and Docker Compose:

```bash
git clone https://github.com/adithya-aadi-10/26_FoodDeliveryTimePrediction.git
cd 26_FoodDeliveryTimePrediction
docker compose --profile app up --build -d
```

- Dashboard: **http://localhost:8501**
- API docs: **http://localhost:8000/docs**
- Postgres: local **127.0.0.1:5432** (development-only credential from Compose).
- The Docker image builds a **20K-record** synthetic model. Database load and full-scale benchmarks are **separate** commands below; the live FastAPI service does not silently train on 550K records.

### Option B — reproduce the 500K + 50K scientific evaluation

Python 3.11+:

```bash
python -m pip install -r requirements-runtime.txt
python run_all.py
python -m ml.verify --predictions reports/predictions.csv
python -m data.sealed_confirmation
python -m ml.confirm_future
```

The last two commands evaluate the independently seeded **future 2027 holdout** and generate `reports/future_confirmation.json`. **Do not tune on those labels.** To generate a short smoke demo instead, use `python run_all.py --rows 2000`.

For the actual PostgreSQL benchmark:

```bash
docker compose up -d db
# Set DATABASE_URL as described in .env.example / docs/runbook.md
python database/load.py
# Run EXPLAIN before indexes, apply indexes, then rerun EXPLAIN
```

See [full setup and Windows commands](docs/runbook.md) for PostgreSQL connection configuration, exact SQL commands, tests and deployment instructions.

### Output format / self-sealed test

`predictions/synthetic_test.csv` contains one ETA per original sealed test order ID; it is already part of the GitHub submission. Verify it using `python -m ml.verify --predictions predictions/synthetic_test.csv` after regenerating the data. For another unlabelled CSV, use:

```bash
python -m ml.predict --input data/your_orders.csv --output predictions/other_predictions.csv
```

The organisers **do not** provide a hidden test CSV. These are self-supplied test-set predictions under the Track B rules.

## Quality gates

- **Python:** data validation, chronological split checks, leakage regression tests, model inference/batch API, CSV output verification and CI smoke tests.
- **Database:** PostgreSQL load, EXPLAIN before/after, temporal SQL feature query, monthly partition pruning and the new high-traffic festival query.
- **Browser:** Playwright/Chromium exercises live predictions, comparative scenarios, batch upload/download and mobile navigation.
- **CI:** [smoke](.github/workflows/smoke.yml) · [full reproducible evaluation](.github/workflows/full.yml) · [frontend build](.github/workflows/frontend-build.yml) · [live browser E2E](.github/workflows/live-smoke.yml).
- **AI audit:** [three actual agent mistakes, fixes and supporting commits](AI_USAGE.md), not fabricated independent human debugging.
- **Realistic constraints:** [limitations](docs/limitations.md) explain simulated labels, sensitivity to missing inputs, future-feature freshness and noncausal explanations.

## Team 26 contributions

The following contribution descriptions and ordering are **confirmed by the team representative**.

| Team Member | Role | Contributions |
|:--|:--|:--|
| **Varshenee Thiruvenkatam** | **Advanced ML Research & Explainability** | XGBoost improvements, SHAP explainability, adaptive prediction intervals, temporal leakage fixes, festival stress testing, live order simulation, and transfer-learning research. |
| **Katamoni Adithya** | **ML Research, Full-Stack Development & Deployment** | Synthetic dataset generation, ML pipeline development, feature engineering, Random Forest and XGBoost training and evaluation, React frontend, FastAPI backend, GitHub Actions, Render deployment, and documentation. |
| **Sai Kishen K M** | **Database Validation & Testing** | PostgreSQL schema verification, SQL query validation, data-integrity checks, and prediction testing. |

The project used AI-assisted development, disclosed in [AI_USAGE.md](AI_USAGE.md). For [member-specific GitHub attribution](docs/TEAM_REVIEW_CHECKLIST.md), Varshenee's [fd480f0 commit](https://github.com/adithya-aadi-10/26_FoodDeliveryTimePrediction/commit/fd480f012670af1c02f6e53948679842289c29f0) is verified, Adithya's account has repository commits, and Sai Kishen's independent account/commit mapping is still to be verified. That administrative check does **not** change the team-confirmed contribution descriptions.

[Detailed team contributions](docs/TEAM_CONTRIBUTIONS.md) · [Final review checklist](docs/TEAM_REVIEW_CHECKLIST.md)

## Submission requirements

ValueHealth Track B uses a single GitHub repository. The final judged `main` commit should be pushed before the announced hackathon-day cutoff. A deployed URL is supplementary and does not replace the repository. The team must still confirm organiser email/submission completion and any individual-commit requirements.

[Submission checklist](docs/submission.md)

## Documentation index

| Engineering | Research & handoff |
|:--|:--|
| [Architecture](docs/architecture.md) | [Evaluation and error analysis](docs/evaluation.md) · [Realism audit](docs/data-realism.md) |
| [SQL schema, indexes and partitioning](docs/data-model.md) | [DATA.md](DATA.md) |
| [API reference](docs/api.md) | [Operations recommendations](docs/operations-recommendations.md) |
| [Full runbook](docs/runbook.md) | [Known limitations](docs/limitations.md) |
| [GitHub/Render deployment config](render.yaml) | [AI_USAGE.md](AI_USAGE.md) |
| [Team verification checklist](docs/TEAM_REVIEW_CHECKLIST.md) | [Submission checklist](docs/submission.md) |

---

<p align="center"><strong>RouteIQ · Team 26 · Research prototype only</strong><br/>Synthetic-data evidence first. No real customer data, real-time road navigation or production dispatch claims.</p>
