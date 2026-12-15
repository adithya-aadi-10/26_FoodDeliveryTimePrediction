# Synthetic order data

Run `python data/generate.py` to generate 500,000 orders (seed 42) and 50,000 later festival orders (seed 43). No customer records are used. The generator and chronological split entered Git in e0c43e2 before training code in 23d04a2.

Order and rider IDs identify events and rider histories. Inputs include timestamp, distance in km, estimated preparation minutes, weather, traffic, rider rating, active orders, vehicle and zone. The label is actual_delivery_time_min. Timestamps use a single local clock.

The original 350,000 training, 75,000 validation and 75,000 test orders remain chronological. Validation splits into 50,000 selection and 25,000 calibration candidates. Fit, selection and calibration each exclude outcomes unavailable by the next block. Test order IDs remain fixed. Previous experiments have reported this test set, so independent confirmation requires a fresh future period.

The generator adds preparation, travel, rain, load, rating and Gaussian noise with a 3-minute standard deviation. Distance follows a clipped gamma distribution. Vehicle determines nominal speed. Traffic increases during peaks and in urban zones. Festival orders increase preparation, traffic and workload. Rider ratings are regenerated with the festival seed. The same preparation number enters both the label formula and the features, making prediction unusually easy.

The development-only stage experiment uses seed 2028 and the last 50,000 training rows. The final fifth has increased demand and reduced rider supply. Order counts and available riders are sampled proxies. The simulator adds kitchen queues, overlapping rider pickup, and rare handover delays. It creates no changes to the holdout.

## Cross-city transfer experiment

Run `python -m ml.transfer` from the project root. The script retrieves the Apache-2.0 [Cainiao LaDe delivery files](https://huggingface.co/datasets/Cainiao-AI/LaDe/tree/main/delivery) to ignored local storage. See [LaDe paper](https://arxiv.org/abs/2306.10675). The food application uses synthetic data exclusively.

The experiment predicts minutes from acceptance to delivery using month, time of day and destination area type. It excludes missing and nonpositive durations. The last 20% of Jilin by acceptance time is held out. Before that cutoff, pretrain 80 XGBoost trees on 145,799 completed Yantai orders and continue with 80 trees on the latest 2,000 completed Jilin orders. The comparison models use the same target training rows. City-specific schedules and limited shared inputs may explain the negative transfer. The experiment cannot establish food ETA accuracy.

On 6,276 Jilin orders, MAE in minutes was 146.44 for source only, 133.76 after transfer, 106.49 for target only and 105.28 for the local median. The local median performed best. [Machine-readable results](docs/transfer.json)

## Pre-registered future confirmation (additional audit, not a tuning set)

`data/sealed_confirmation.py` fixes **seed 271828** and **40,000 synthetic 2027 orders**, shifting the order timestamps by 365 days so all events occur *after* the prior festival shift. It writes separate `orders_unlabelled.csv`, `sealed_labels.csv` and a SHA-256 manifest into ignored generated storage. The generator and seed were committed in `308db793` **before the first independent confirmation run**.

`ml/confirm_future.py` verifies the hashes, uses the already-trained model to write predictions **before** it opens labels, and then computes MAE against a frozen median training baseline. GitHub Actions retains the result, manifest and prediction file as artifacts. Do not change model settings based on confirmation labels; doing so would invalidate the confirmation as an untouched test.

**Important caveat:** although a new seed and later timestamps provide independence from the original split, this experiment uses the **same synthetic generator family**, so it does not prove cross-generator or real-world accuracy. The original 75,000-order test has already been reported multiple times; this separate future period is more appropriate for a fresh confirmation claim.
