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
- [x] Team-generated sealed 75K test scored in `predictions/synthetic_test.csv`. Re-score with `python -m ml.verify` after full generation.
- [x] Additional **pre-registered 40K future confirmation** using distinct seed, model frozen: [CI evidence](https://github.com/adithya-aadi-10/26_FoodDeliveryTimePrediction/actions/runs/49500506489), [metrics](future_confirmation.json).
- [x] Repository commit from [Varshenee](https://github.com/Varshenee) verified ([fd480f0](https://github.com/adithya-aadi-10/26_FoodDeliveryTimePrediction/commit/fd480f012670af1c02f6e53948679842289c29f0)); Adithya account also has commits.
- [x] All three member contribution descriptions confirmed; see [team contributions](TEAM_CONTRIBUTIONS.md). Sai Kishen's confirmed role is Database Validation & Testing.
- [ ] Independently map Sai Kishen's GitHub account and commit evidence if required by the organisers; keep this separate from his confirmed contribution.
- [ ] **Human AI review notes** confirmed by team. AI_USAGE records actual code/CI mistakes; it does not claim independent student discovery.
- [ ] Send the organiser email to `hr@valuehealthai.com` with subject `26_FoodDeliveryTimePrediction`, GitHub link, Team Number 26, Team Size 3 and names in the confirmed order: Varshenee Thiruvenkatam, Katamoni Adithya, Sai Kishen K M. Verify submission acknowledgment if provided.
- [ ] Confirm the hackathon-day cutoff time from organiser instructions.
- [ ] Render API and frontend versions checked on the same final main-branch commit.

Optional scoring for additional unlabelled orders

```bash
python -m ml.predict --input data/unseen_test.csv --output predictions/submission.csv
```

Required output: `order_id,predicted_delivery_time_min`, one row per input order with no target column. Consult the organiser's actual template before sending.

[Source repository](https://github.com/adithya-aadi-10/26_FoodDeliveryTimePrediction) · [React demo](https://food-delivery-time-ui-26.onrender.com) · [FastAPI](https://food-delivery-time-api-26.onrender.com/docs)
