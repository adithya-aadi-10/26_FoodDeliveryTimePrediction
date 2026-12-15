# Synthetic Data Realism & Failure-Mode Audit

**Scope:** A reproducible, entirely simulated food-delivery dataset. We do not have organiser data and must generate or license our own Track B data. These limitations are deliberate and visible in the code, not hidden by the dashboard.

## Mechanism (from `data/generate.py`)

Delivery time (minutes) is simulated using:
- estimated kitchen preparation (normally distributed with hour/holiday effects);
- distance / vehicle-specific nominal speed (motorcycle, scooter, bicycle), multiplied by low/medium/high traffic conditions;
- rain, active rider workload and a rating-dependent delay;
- random Gaussian noise with standard deviation approximately **3 minutes**;
- a minimum delivered duration of **5 minutes**.

Distances use a clipped gamma distribution, riders are sampled from 2,000 synthetic IDs, and peak-hour traffic depends partly on zone and time. The festival case increases preparation estimates, demand/active orders and traffic probability. The model sees the *same estimated preparation value* used to construct the target, so the low synthetic MAE is unsurprising. It is not a guarantee of accuracy with actual restaurants.

## Gaps, biases and missing-data handling

| Assumption or gap | Operational consequence | Current handling |
|:--|:--|:--|
| The generator has nearly complete predictors | Real telemetry may have null preparation estimates, GPS gaps and unknown traffic | API rejects missing/invalid required inputs with HTTP 422; this is safer than silently guessing |
| Straight-line/generated distance proxies road travel | Actual routes, barriers and congestion are not modelled | Distance is a direct model input; no navigation API is claimed |
| Nominal vehicle speed is fixed by vehicle category | Travel-time variance and rider heterogeneity are understated | The generator adds some noise; no GPS trajectory inference |
| Synthetic restaurant preparation time is observed cleanly | Real preparation is an estimate and can be wrong | Operations brief calls for monitoring preparation-estimate quality |
| Gaussian target noise is modest | Rare extreme lateness is under-represented | Independent simulation shocks expose larger tail failures |
| All records are from one synthetic family | Strong MAE can fail across cities and restaurants | 2027 confirmation is separately seeded but same family; parcel transfer study had negative findings |
| Rider history snapshot is frozen | Predictions cannot use newly completed orders | Point-in-time features are safe offline; no streaming freshness claim |

## Observed model failures

Values are from committed `docs/metrics.json`; all are synthetic and not generalisable claims:

| Simulated slice | MAE (min) | 80% interval coverage |
|:--|--:|--:|
| Normal held-out orders | **2.437** | 79.9% |
| Festival shift | **2.481** | 79.3% |
| Kitchen backlog | **3.785** | 61.7% |
| Rider shortage | **4.392** | 62.1% |
| Both disruptions | **6.039** | 46.7% |

**Interpretation:** the main system underestimates late outcomes when unobserved kitchen queues and rider scarcity add delay. The calibrated ranges are **not** reliable under combined synthetic disruption, and the current UI should never imply guaranteed arrival.

## Independent confirmation

A fixed **40K-order 2027** set (seed 271828) was committed as a separate generator specification before its first run. On [GitHub Actions run 49500506489](https://github.com/adithya-aadi-10/26_FoodDeliveryTimePrediction/actions/runs/49500506489), frozen tuned XGBoost yielded **2.4227 min** MAE versus **9.1988 min** for the same-set naive baseline. The generator is still the same synthetic family and should not be interpreted as external validation.

## Practical next step before production

Use consented, anonymised and licensed real food-delivery observations (which this hackathon has not supplied), compare against naive baselines across a fresh chronological split, audit signed bias/90th-percentile error, test missing-feature fallbacks, and recalibrate under real festival season traffic. No real customer data should be uploaded to the public unprotected demo.
