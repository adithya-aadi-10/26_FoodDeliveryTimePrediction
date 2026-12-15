# AI Tool Usage — Track B / Team 26

This file records the **actual** uses of AI assistance and actual mistakes observed during building/testing. The authoring assistant is not a human team member and is not evidence that a student independently caught any error.

## Tools and scope

- **ChatGPT:** generated the initial repository scaffold, synthetic order generator, ML experiments, SQL database queries, model serving endpoints, React dashboard, tests, Render configurations, and documentation, under direction from the repository owner.
- **GitHub Actions:** independently executed installs, training, dataset tests, PostgreSQL benchmarks and browser smoke tests.
- **Render:** hosted the Docker FastAPI and React demo and exposed deployment logs.

The user directed the agent to implement Track B and complete the integration/deployment. Model evaluation results are reproducible but use simulated inputs rather than organiser official data.

## Three concrete AI-generated mistakes and corrections

1. **Historical feature leakage/contract mismatch.** Earlier assistant-written `ml/history.py` used one static `AVG` per rider from an early subset of training orders. It neither supplied a rolling 20-completed-order feature nor ensured a separate point-in-time value for every prediction. A later audit against the Track B specification caught this mismatch. **Correction:** SQL `ROWS BETWEEN 19 PRECEDING AND CURRENT ROW` over *completed* training events with strict `completed_at < order_timestamp` as-of joins. Code: [f150c000](https://github.com/adithya-aadi-10/26_FoodDeliveryTimePrediction/commit/f150c00035cd78ea524387ad6682e2b6cb3571a3); leakage regression tests: [342a0ee1](https://github.com/adithya-aadi-10/26_FoodDeliveryTimePrediction/commit/342a0ee1ec0a6e95913d70a256557c9ad78df199).
2. **Model evaluation report crash.** AI-generated operations reporting treated an ordinary Python dictionary like an object (`row.feature` rather than `row["feature"]`). GitHub Actions smoke run [49489603189](https://github.com/adithya-aadi-10/26_FoodDeliveryTimePrediction/actions/runs/49489603189) failed at `ml/explain.py` with `AttributeError`. **Correction:** access segment dictionary keys correctly in commit [3e6032d6](https://github.com/adithya-aadi-10/26_FoodDeliveryTimePrediction/commit/3e6032d61a3281b8a6054ccb34927a2449c3971a), then rerun smoke tests.
3. **React JSX runtime issue.** The generated dashboard initially omitted the `React` import needed for the production JSX transform configuration. The first Chromium E2E run [49486921889](https://github.com/adithya-aadi-10/26_FoodDeliveryTimePrediction/actions/runs/49486921889) caught the page not rendering. **Correction:** import `React` in commit [6aa9dab8](https://github.com/adithya-aadi-10/26_FoodDeliveryTimePrediction/commit/6aa9dab84702f1de68456523f71a876fdccb0513); rerun browser tests passed.

An additional real CI issue was the Playwright browser installer not supporting `ubuntu-26.04`. The workflow was pinned to `ubuntu-24.04` in [232b4e3d](https://github.com/adithya-aadi-10/26_FoodDeliveryTimePrediction/commit/232b4e3d7e3e42bcddb354d6baf6e77d2e3e2ae6).

These are facts from code reviews and CI output. They are not attributed to teammates as independent human discoveries without their confirmation.

## Team-confirmed contribution allocation

The team representative confirmed the following role distribution and display order:

| Team Member | Role | Contributions |
|:--|:--|:--|
| **Varshenee Thiruvenkatam** | **Advanced ML Research & Explainability** | XGBoost improvements, SHAP explainability, adaptive prediction intervals, temporal leakage fixes, festival stress testing, live order simulation, and transfer-learning research. |
| **Katamoni Adithya** | **ML Research, Full-Stack Development & Deployment** | Synthetic dataset generation, ML pipeline development, feature engineering, Random Forest and XGBoost training and evaluation, React frontend, FastAPI backend, GitHub Actions, Render deployment, and documentation. |
| **Sai Kishen K M** | **Database Validation & Testing** | PostgreSQL schema verification, SQL query validation, data-integrity checks, and prediction testing. |

These descriptions acknowledge each member's project responsibilities and work, but should **not** be interpreted as a claim that all corresponding code was authored without AI assistance. This document separately discloses AI-generated code and recorded mistakes.

**GitHub attribution evidence:** [Varshenee](https://github.com/Varshenee) is associated with [commit fd480f0](https://github.com/adithya-aadi-10/26_FoodDeliveryTimePrediction/commit/fd480f012670af1c02f6e53948679842289c29f0); [adithya-aadi-10](https://github.com/adithya-aadi-10) owns the repository and has integration/deployment commits. Sai Kishen's separate GitHub username and commit URL have not been independently established in this audit. This is an **attribution-evidence task**, not uncertainty about his team-confirmed database validation contribution.

Each team member should be able to explain the parts they contributed or reviewed; see [team review checklist](docs/TEAM_REVIEW_CHECKLIST.md) and [contributions document](docs/TEAM_CONTRIBUTIONS.md).

## Validation disclosure

All supplied datasets here are generated by `data/generate.py`. A separate official hidden-test file has not been provided; the judge's hidden-test performance is unknown. The live demo model is trained on fewer records than the full-scale offline benchmark.

## ETA branch integration

Codex merged the point-in-time SQL history with calibration, XGBoost contributions and scenario evaluation. Integration checks exposed different Pandas timestamp resolutions in the strict history join and an API function required by the CSV exporter. The merge aligns join keys to UTC nanoseconds and keeps the batch-scoring function.
