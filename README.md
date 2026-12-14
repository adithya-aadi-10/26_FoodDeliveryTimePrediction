# Food Delivery Time Prediction and Delay Analysis

**Value Health AI/ML Hackathon 2027 | Team 26 | Track B**

> Status: Initial project scaffold. No trained model, tests or deployed application have been completed yet.

## Objective
Predict food delivery time in minutes using distance, restaurant preparation time, order time/day, traffic, weather, rider rating, active orders, vehicle type and city zone. Explain factors behind late deliveries and evaluate the robustness of predictions during festival-season shifts.

## Planned stack
Python 3.11, pandas, scikit-learn, PostgreSQL, SQLAlchemy, FastAPI, Streamlit and pytest. Only add further libraries as needed.

## Team
- Katamoni Adithya — coordination and proposed ML lead
- Varshenee Thiruvenkatam — responsibilities to be agreed
- Sai Kishen K M — responsibilities to be agreed

Each teammate should commit meaningful work using their own GitHub identity. Module assignments are provisional until agreed.

## Roadmap
- [ ] Confirm final hackathon schedule and starter-template/submission instructions
- [ ] Agree on responsibilities and common dataset/API contract
- [ ] Generate or load documented order data
- [ ] Seal a chronological test set before training (at least 15% if generating our own data)
- [ ] Compare naive baseline and at least two models using MAE in minutes
- [ ] Implement past-only SQL window features (no current/future outcome leakage)
- [ ] Build database schema, constraints, indexes and before/after query plan evidence
- [ ] Analyse errors by traffic/weather/zone and festival season
- [ ] Implement prediction, health and version API endpoints
- [ ] Build a simple UI and automated tests
- [ ] Produce the final prediction file in the official required format
- [ ] Finalize README, docs, AI_USAGE.md and reproducible runbook

## Structure
- `data/`: dataset loader or generator
- `ml/`: feature preparation, training and evaluation
- `database/`: schema, seed/load scripts, SQL features, indexes, query plans
- `backend/`: FastAPI service
- `frontend/`: Streamlit UI
- `models/`: generated model artifacts (not committed by default)
- `tests/`: automated tests
- `docs/`: architecture, database, API, evaluation, runbook and limitations
- `predictions/`: required official-format test predictions

## Run instructions
**Not runnable yet.** This commit provides an agreed starting structure only; installation and run commands will be added and verified during implementation.

## Submission
The official track instructions and latest organizer communication take priority. Submit one consolidated repository and the required predictions file, with all team members' commits. Do not commit keys, credentials, personal data or unlicensed datasets.
