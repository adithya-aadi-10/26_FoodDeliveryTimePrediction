# AI usage and contribution record

ChatGPT generated the initial scaffold, synthetic generator, SQL scripts, ML training and explainability code, API, UI, tests, CI and documentation at the repository owner's direction.

Verified evidence: full evaluation run 49471715654 completed successfully on synthetic data. Six tests passed.

## Review findings
- Earlier documentation implied execution readiness before dependencies and tests existed. Runtime dependencies and CI were subsequently added.
- Initial model selection compared only one configuration per model family. Additional validation-only configurations were added in commit 9c11a216da1a0673f9388f9521285d7e43a22593.
- SQL historical features were initially separate from the ML pipeline. This is an integration gap, not a verified correction yet.

These findings were identified during AI-assisted development; they are not claims of independent student debugging.

## Individual contributions
Team members: Varshenee Thiruvenkatam, Katamoni Adithya, Sai Kishen K M.
Adithya directed the project and requested AI-assisted implementation. Individual technical contributions and independently caught AI mistakes must be recorded by each member based on actual work and commits. No equal-contribution claim is made.
