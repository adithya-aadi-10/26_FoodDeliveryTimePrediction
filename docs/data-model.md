# Data model

PostgreSQL stores a wide orders table keyed by order_id. Positive distances and rider IDs, bounded ratings, nonnegative workloads and allowed traffic categories are enforced. A nullable outcome allows incomplete orders.

The rider/time and zone/time indexes support range scans after equality filters. For a reproducible comparison run `python -m database.benchmark` and compare scan types, buffers and execution times in both plan files. The [earlier workflow](https://github.com/adithya-aadi-10/26_FoodDeliveryTimePrediction/actions/runs/49477781389) provides historical evidence. Monthly range partitioning is a design only. Its composite key permits duplicate IDs across dates.

The rider-history query adds a completed-by-time lookup to ordinary rider/time retrieval. The PostgreSQL query filters by completion and selects up to 20 earlier orders per rider. The training snapshot uses SQLite window functions over only rows already completed at the cutoff. Its current row is the latest eligible historical order. A serving request never supplies its own outcome. Snapshotting saves a query per request at the cost of freshness.
