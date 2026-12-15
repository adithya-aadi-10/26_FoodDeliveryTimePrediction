# Synthetic order data

Run `python data/generate.py` to generate 500,000 orders (seed 42) and 50,000 later festival orders (seed 43). No customer records are used. The generator and chronological split entered Git in e0c43e2 before training code in 23d04a2.

Order and rider IDs identify events and rider histories. Inputs include timestamp, distance in km, estimated preparation minutes, weather, traffic, rider rating, active orders, vehicle and zone. The label is actual_delivery_time_min. Timestamps use a single local clock.

The first 350,000 orders supply training data. All 350,000 training orders fit the estimators. Only deliveries completed before the training period closes on May 7 at 01:46:59 feed the historical event table. Each prediction sees up to 20 outcomes completed strictly before its own timestamp. Of 75,000 validation orders, 50,000 select candidates and 25,000 calibrate the interval. The final 75,000 orders (June 2 at 23:01:09 through June 29 at 23:59:26) form the original 15% holdout. Previous versions have reported results on this holdout. Reserve a new future period for independent confirmation after further development.

The generator adds preparation, travel, rain, load, rating and Gaussian noise with a 3-minute standard deviation. Distance follows a clipped gamma distribution. Vehicle determines nominal speed. Traffic increases during peaks and in urban zones. Festival orders increase preparation, traffic and workload. Rider ratings are regenerated with the festival seed. The same preparation number enters both the label formula and the features, making prediction unusually easy.

The development-only stage experiment uses seed 2028 and the last 50,000 training rows. The final fifth has increased demand and reduced rider supply. Order counts and available riders are sampled proxies. The simulator adds kitchen queues, overlapping rider pickup, and rare handover delays. It creates no changes to the holdout.
