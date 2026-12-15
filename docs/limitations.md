# Limitations and honest claims

1. **Synthetic food orders.** Food estimates require independent validation. LaDe covers parcel deliveries and provides a separate domain-transfer experiment.
2. **Different demo and offline models.** Render trains a ~20,000-row synthetic demonstration at build time. Offline GitHub Actions evaluates ~500,000 historical orders plus ~50,000 festival examples. Do not attribute offline MAE to the deployed small model; consult `GET /insights` for measured demo metrics.
3. **Historical snapshot freshness.** Model history is frozen at training cutoff and is not updated as real orders complete. This is a reproducible batch-feature design, not a streaming feature store.
4. **Not a routing engine.** Distance is supplied as a feature, not computed from live road networks or navigation APIs. No live rider GPS, traffic API or promised delivery guarantee.
5. **Feature availability.** Preparation time must be estimated at request time, not replaced by a value observed after the order is delivered. Real production data will require missing-value policies, telemetry and monitoring.
6. **Synthetic shift.** Festival demand, weather and traffic distributions are simulated; results do not establish robustness to real holidays, cities or extreme events.
7. **Interpretation.** Permutation importance measures predictive sensitivity. Scenario comparisons hold inputs fixed but cannot show causal savings from policy changes.
8. **Security and privacy.** Public unauthenticated demo endpoints are unsuitable for customer personal information, billing or real dispatch decisions. No credentials or real customer records are used.
9. **Team contributions.** Roles and descriptions for Varshenee Thiruvenkatam, Katamoni Adithya and Sai Kishen K M are team-confirmed in [TEAM_CONTRIBUTIONS.md](TEAM_CONTRIBUTIONS.md). Independent GitHub authorship and individual account attribution are separate evidence checks, and AI assistance is disclosed; no fabricated commits or equal-work claims.
10. **Database benchmark.** PostgreSQL query plans are from ephemeral CI; costs and timings are specific to the sample and runner. Partitioning is demonstrated on a secondary table, not used for the live API.

The delivery window uses a traffic and distance group radius with a global fallback for sparse groups. Distribution shifts can lower its coverage. Scripted replay and queue delays measure sensitivity under stated assumptions.

## Holdout and reproducibility caveat

The original 75K synthetic test set was repeatedly evaluated during development, so it must not be described as never viewed afterward. A **separately seeded and later-dated 40K-event 2027 confirmation** was pre-registered in commit `308db793` before its first evaluation and is scored without using its labels in training or model selection. Since it still uses `data/generate.py` as its generating family, strong scores can overstate transfer to independent cities, restaurants and real operations. The separate real parcel-transfer study reports a negative result and is not food-delivery validation.

The advanced dashboard's order replay runs **scripted simulation**, not real dispatch telemetry. The PostgreSQL 550K-order table is a benchmark/offline source; the public API serves a frozen history snapshot, not live rider states. Docker Compose's demo is smaller than the full offline evaluation.
