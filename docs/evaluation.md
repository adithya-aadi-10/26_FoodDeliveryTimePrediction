# Evaluation & error analysis

The food evaluation uses synthetic orders from data/generate.py. See DATA.md for the independent parcel experiment.

## Evaluation protocol
1. Chronologically split the 500K historical synthetic orders into 70% training, 15% validation and 15% held-out test. Generate the festival-shift examples as a subsequent period.
2. Make rider outcome history visible only after order completion. SQL window is `ROWS BETWEEN 19 PRECEDING AND CURRENT ROW` on completed train events; a strict backward timestamp join excludes the current or future order.
3. Compare median baseline, two Random Forest configurations and two XGBoost configurations. Select **only by validation MAE**, with all preprocessing fitted to the train set.
4. Score held-out normal and festival data only after model selection. Report segment errors and permutation importance on validation data.
5. Write `models/metrics.json`, `reports/feature_importance.csv`, `reports/segment_errors.csv`, `reports/robustness.json`, `reports/operations.md`.

## Historical verified benchmark (before the revised rolling-history implementation)

[GitHub Actions run 49477781389](https://github.com/adithya-aadi-10/26_FoodDeliveryTimePrediction/actions/runs/49477781389) selected XGBoost with 2.4444 min normal test MAE and 2.4855 min festival MAE on 550K generated orders (including 50K festival). This is a **previous model variant**, not the newer completed-order SQL rolling-window implementation.

## Pre-merge verified rolling-history results

**[Verified GitHub Actions run 49489794911](https://github.com/adithya-aadi-10/26_FoodDeliveryTimePrediction/actions/runs/49489794911)** used 350,000 training orders, 75,000 validation orders, 75,000 held-out normal test orders and 50,000 festival orders. It computed **349,951 visible completed-order history events** and used a rolling window of 20 per rider.

| Configuration | Validation MAE (minutes) |
| --- | ---: |
| Median baseline | 9.1752 |
| Random Forest | 2.5275 |
| Deep Random Forest | 2.5275 |
| XGBoost | 2.4407 |
| **Tuned XGBoost (selected)** | **2.4385** |

**Held-out normal test MAE: 2.4393 minutes. Festival test MAE: 2.4797 minutes.** These are from generated data, not real deliveries or organiser hidden labels. All 13 automated tests passed. The CSV scoring step exported 75,000 test predictions; schema/index and partition-pruning audit queries completed.

Latest index timing sample (same 550K dataset):

| SQL query | Before indexes | After indexes |
| --- | ---: | ---: |
| Rider/time range | 32.347 ms | 0.312 ms |
| Zone/time range | 33.605 ms | 0.440 ms |

Results are one CI run, subject to caching and query-selectivity variation. [Download full evaluation artifacts](https://github.com/adithya-aadi-10/26_FoodDeliveryTimePrediction/actions/runs/49489794911/artifacts/16854559983) (metrics, CSVs, SQL plans and operations report).



### Data-layer query evidence
The previously verified 550K-order benchmark measured 31.350 ms → 0.275 ms for rider/time lookup and 32.749 ms → 0.443 ms for zone/time lookup. New CI runs additionally capture explicit SQL previous-20 rider features and monthly partition pruning, with raw EXPLAIN plans retained as artifacts. Timings are environment-dependent and not causally attributable without a controlled cache/warmup comparison.

## How to interpret errors

- `MAE` is measured in minutes; lower is better.
- Compare signed errors to detect systematic early/late ETA bias (the current report provides absolute error, not signed-bias conclusions).
- Stratify by traffic, weather, city zone, vehicle type and active order load; check sample sizes before interpreting noisy groups.
- Festival MAE shift indicates sensitivity to the synthetic demand/traffic distribution, not real holiday performance.
- Permutation importance ranks predictive sensitivity; it does not prove a change in traffic or rider assignments would causally improve ETA.

For actionable, measured recommendations see `reports/operations.md` (generated), [operations brief](operations-recommendations.md), and [limitations](limitations.md).

## Merge evaluation protocol

The CI measurements above are from main before this merge. The merged workflow reserves the last third of validation for calibration, reports the median baseline on the same test IDs and writes stress slices to models/metrics.json. Calibrated coverage can decline under disruption. Compare CatBoost and LightGBM with --research and use ml.simulation for the separate workload experiment.

### Current evaluation

After excluding unfinished orders, 349,951 orders fit the models, 49,951 selected candidates and 24,947 calibrated the ranges. Tuned XGBoost reached 2.4374 minutes MAE on all 75,000 test orders versus 9.1971 for the training median. Festival MAE was 2.4806. See [metrics](metrics.json).

Each traffic category is split by distance above or below 7 km (7 included in the shorter group). Groups with at least 100 calibration observations use their own 80% absolute residual quantile and report the observed fraction arriving over five minutes later than predicted. Smaller groups use the global radius. This is a historical group statistic. Coverage reached 79.90% on ordinary test orders and 46.74% under simulated combined disruption.

## Pre-registered future 2027 confirmation protocol

The 75,000-order 2026 test was previously examined during development. A **separate confirmation protocol**, committed before its first evaluation (`data/sealed_confirmation.py`, seed **271828**, 40,000 later 2027 events), guards against treating prior test iterations as untouched. It regenerates separate unlabelled input and label CSV files with SHA-256 checksums. `ml/confirm_future.py` scores the frozen model first, persists `predictions/future_confirmation.csv`, then reads labels solely to calculate model MAE and the **same-set** frozen median baseline MAE. No retraining, hyperparameter adjustment or calibration is run after labels are read.

Run:
```bash
python run_all.py
python -m data.sealed_confirmation
python -m ml.confirm_future
```

The full GitHub Actions job archives `reports/future_confirmation.json`, the sealed hash manifest and scored CSV. This future slice is another sample of the same synthetic generator; it addresses test-set reuse but **does not** establish accuracy on independent real-world food delivery data.
