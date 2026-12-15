# Limitations and honest claims

1. **Only synthetic data.** Neither the public demo nor the offline evaluation establishes real-world delivery accuracy; the organiser-provided labelled dev and hidden unlabelled test sets were not received. An official judged prediction file cannot be produced without the actual unseen test CSV.
2. **Different demo and offline models.** Render trains a ~20,000-row synthetic demonstration at build time. Offline GitHub Actions evaluates ~500,000 historical orders plus ~50,000 festival examples. Do not attribute offline MAE to the deployed small model; consult `GET /insights` for measured demo metrics.
3. **Historical snapshot freshness.** Model history is frozen at training cutoff and is not updated as real orders complete. This is a reproducible batch-feature design, not a streaming feature store.
4. **Not a routing engine.** Distance is supplied as a feature, not computed from live road networks or navigation APIs. No live rider GPS, traffic API or promised delivery guarantee.
5. **Feature availability.** Preparation time must be estimated at request time, not replaced by a value observed after the order is delivered. Real production data will require missing-value policies, telemetry and monitoring.
6. **Synthetic shift.** Festival demand, weather and traffic distributions are simulated; results do not establish robustness to real holidays, cities or extreme events.
7. **Interpretation.** Permutation importance measures predictive sensitivity. Scenario comparisons hold inputs fixed but cannot show causal savings from policy changes.
8. **Security and privacy.** Public unauthenticated demo endpoints are unsuitable for customer personal information, billing or real dispatch decisions. No credentials or real customer records are used.
9. **Team contributions.** Repository owners and actual commits must verify each human contributor's work; no fabricated equal-contribution claims.
10. **Database benchmark.** PostgreSQL query plans are from ephemeral CI; costs and timings are specific to the sample and runner. Partitioning is demonstrated on a secondary table, not used for the live API.

The delivery window uses one absolute-error radius estimated on a chronological calibration split. Distribution shifts can lower its coverage. Simulated queue delays measure sensitivity under stated assumptions.
