# Data model, SQL temporal features and query-plan evidence

## Lean wide schema

`database/schema.sql` creates `orders` with `order_id` primary key, positive `rider_id`, timestamp, distance, preparation estimate, allowed categorical weather/traffic/vehicle/zone, bounded rating and active orders, and nullable `actual_delivery_time_min`. The outcome is NULL for unlabelled orders.

**Choice: one wide fact table rather than rider/restaurant/zone dimensions.** Each synthetic observation already contains all predictors and the training query scans all columns. Breaking it into speculative dimension tables would add joins without reusable rider/restaurant metadata. If restaurant or zone metadata becomes shared and mutable, a dimension design may be warranted.

## Causal historical feature contract

`ml/history.py` uses SQLite window functions, explicitly `ROWS BETWEEN 19 PRECEDING AND CURRENT ROW`, ordered by each rider's order completion timestamp. This computes the 20 most recently **completed** training deliveries, not the 20 most recently placed or any orders whose outcome is unknown at prediction time.

Features are attached to each training, validation, test and API order via a strict backward as-of lookup (completed_at is **strictly earlier** than order_timestamp). Model history is frozen at the end of the training period, and no validation/test labels are used in the lookup. Unknown riders receive history count 0 and missing history mean.

`database/features.sql` is a PostgreSQL query demonstrating the equivalent past-only previous-20 window and zone previous-hour preparation summary on a 25-order audit sample. The zone feature is illustrative and **not** fed into the current ML model.

## Indexes — measured evidence

`database/indexes.sql` creates B-tree `(rider_id,order_timestamp)` and `(city_zone,order_timestamp)`. The query workload includes rider history/time-range lookup and zone/time-range filtering. The baseline run (550,000 synthetic rows; GitHub Actions [49477781389](https://github.com/adithya-aadi-10/26_FoodDeliveryTimePrediction/actions/runs/49477781389)) measured:

| Query | Before index | After index | Ratio |
| --- | ---: | ---: | ---: |
| Rider/time | 31.350 ms | 0.275 ms | 114× |
| Zone/time | 32.749 ms | 0.443 ms | 73.9× |

Individual EXPLAIN plans and BUFFERS are captured by the full evaluation workflow. Cache, query selectivity and runner conditions can change timings; these are **not** guaranteed production speedups.

## Partitioning — reproducible stretch test

`database/partition_design.sql` builds `orders_partitioned` with 12 monthly range partitions for 2026, copies the 550K-row synthetic history, and runs EXPLAIN ANALYZE for an August festival-season predicate. The month filter can prune all non-August partitions. It also runs a zone-only query without a date predicate to illustrate when pruning does not help. Partition key `order_timestamp` must be included in the partitioned primary key, so `order_id` alone is not globally enforced in this alternative table.

## Live feature freshness / storage trade-off

The demo serves a **frozen local history snapshot** bundled with the trained model: simple and consistent, but not fresh after deployment. A production alternative is a PostgreSQL materialized view updated every few minutes or a key-value rider/zone cache with TTL, updated on completion and assignment events. A TTL improves latency but can temporarily return stale data and requires invalidation/consistency checks. No such live cache is claimed here.

See [architecture](architecture.md) and [runbook](runbook.md).

## Kickoff data-layer change: new query access pattern

`database/new_requirement.sql` introduces the hourly **festival high-traffic order summary by zone** (counts, mean preparation and completed duration). This is a legitimate query-pattern change to the existing schema, not a speculative field. The same indexed zone/time predicate is used, followed by traffic filtering and hourly aggregation. The full CI job captures `EXPLAIN (ANALYZE, BUFFERS)` in `reports/new_requirement_plan.txt` to assess whether the existing index is appropriate; if the planner chooses sequential scan, document the selectivity instead of inventing a performance claim.
