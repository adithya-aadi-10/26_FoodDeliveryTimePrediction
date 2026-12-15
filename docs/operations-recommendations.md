# Delivery Operations — Decision Brief (Track B)

**Scope:** Synthetic data only. This is an operational validation plan, not an assertion about real-world courier performance.

## Findings and evidence

The project's prior 550K-record benchmark produced normal test MAE near 2.44 minutes and festival MAE near 2.49 minutes; these figures predate the revised SQL rolling-window feature. Consult the current `models/metrics.json` for updated performance. The updated `ml/explain.py` generates a model-specific one-page operations report with measured permutation importance and the largest held-out error segments.

SQL rider/time and zone/time indexes produced large reductions in an ephemeral query-plan benchmark. These should be retested after changes in data distribution, selectivity and deployment size.

## Recommended near-term actions

1. **Segment-aware ETA calibration.** Measure absolute and signed errors by traffic, weather, distance band, city zone and workload. Test a buffer only for repeatedly high-error groups with enough observations. Compare cancellations and on-time arrivals against existing estimates.
2. **Model festival shifts separately.** Monitor festival vs normal MAE; retrain/calibrate on newly labelled festival deliveries and use chronological validation. Do not presume normal-day statistics generalise.
3. **Audit preparation estimates.** Confirm they exist before dispatch; never substitute actual realised preparation time. Track missing estimates and use a measured fallback.
4. **Monitor rider history freshness.** The demo uses frozen completion-based history, not active real-time features. Production needs event-driven updates, snapshot timestamps and clear cache TTL/consistency rules.
5. **Validate explanations.** Prioritise measured high-error segments and high-importance predictors, but run interventions before claiming causality.
6. **Protect users.** Never expose real customer addresses or rider personal information on unauthenticated demo endpoints. Add auth, throttling, audit logs, observability and an incident runbook before production.

## Suggested experiment

Run shadow-mode evaluation on anonymised real chronological deliveries; record MAE, signed bias, interval coverage, inference latency, and stale-feature rate. Compare against a simple baseline by operational segment, then stage an A/B test of dispatch and ETA policies.

**Limitations:** No real road networks, GPS routing, traffic feeds or organiser unseen test labels have been provided.
