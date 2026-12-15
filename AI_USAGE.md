# AI usage and contribution record

ChatGPT generated the initial scaffold, synthetic generator, SQL scripts, ML training and explainability code, API, UI, tests, CI and documentation at the repository owner's direction.

Verified evidence: full evaluation run 49471715654 completed successfully on synthetic data. Six tests passed.

## Review findings
- Earlier documentation implied execution readiness before dependencies and tests existed. Runtime dependencies and CI were subsequently added.
- Initial model selection compared only one configuration per model family. Additional validation-only configurations were added in commit 9c11a216da1a0673f9388f9521285d7e43a22593.
- SQL historical features were initially separate from the ML pipeline. The model now consumes a frozen SQLite snapshot. PostgreSQL remains separate.

## Codex branch review

Codex implemented the evaluation, dashboard, SQL window, stage simulation, tests and documentation on the ETA branch. These are agent-assisted checks for the team to review.

1. Inspection of the earlier training loop showed the median was scored only on validation. The updated loop records same-test baseline MAE and an independent CSV scorer reproduced the model and baseline scores.
2. The original API applied the rider snapshot even to orders predating its cutoff. The API now withholds history for those requests. The history test checks incomplete deliveries and the last-20 limit.
3. The first dashboard test failed because the unpinned PyArrow 26 installation required NumPy 2 while the project pins NumPy 1.26.4. Pinning PyArrow 18.1.0 restored the chart flow. The integration test exercises all four views.

These findings were identified during AI-assisted development; they are not claims of independent student debugging.

## Individual contributions
Team members: Varshenee Thiruvenkatam, Katamoni Adithya, Sai Kishen K M.
Adithya directed the project and requested AI-assisted implementation. Individual technical contributions and independently caught AI mistakes must be recorded by each member based on actual work and commits. No equal-contribution claim is made.
