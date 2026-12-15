# Track B submission checklist — Team 26

Submit only what exists and is verified. The source specification requires one GitHub repository, with the judged commit on main before the announced freeze.

- [x] One Track B repository and end-to-end implementation.
- [x] Baseline, two model families, validation-only tuning and synthetic test MAE.
- [x] Festival-shift evaluation, model importance, segment errors, one-page report.
- [x] PostgreSQL schema/load, keys and categorical/range checks.
- [x] Causal SQL window features and point-in-time tests.
- [x] Composite indexes and EXPLAIN before/after; month partition-pruning CI proof.
- [x] FastAPI version/health/predict/batch/insights, logging and automated validation tests.
- [x] Advanced React demo dashboard and batch CSV output.
- [x] Render URLs, Docker, pinned dependencies, reproducible scripts and CI.
- [ ] **Official unlabelled test CSV received and scored**. It has not been provided. The synthetic prediction CSV is not the organiser's hidden-test submission.
- [ ] **Individual commits and ownership** independently verified for all three human team members. No invented contributions.
- [ ] **Human AI review notes** confirmed by team. AI_USAGE records actual code/CI mistakes; it does not claim independent student discovery.
- [ ] Final link/team-form submission and cutoff confirmed from the organiser's live communication.

To score official data after receipt:

```bash
python -m ml.predict --input data/unseen_test.csv --output predictions/submission.csv
```

Required output: `order_id,predicted_delivery_time_min`, one row per input order with no target column. Consult the organiser's actual template before sending.

[Source repository](https://github.com/adithya-aadi-10/26_FoodDeliveryTimePrediction) · [React demo](https://food-delivery-time-ui-26.onrender.com) · [FastAPI](https://food-delivery-time-api-26.onrender.com/docs)
