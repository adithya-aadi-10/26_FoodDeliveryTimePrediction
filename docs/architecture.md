# Architecture

The seeded generator sorts by order timestamp and writes chronological CSV partitions. SQLite computes a frozen last-20 snapshot for each rider from completed early orders. Python joins it to later orders. Median imputation and one-hot encoding are fitted inside each training pipeline.

Validation MAE selects the deployable estimator. A separate chronological calibration block estimates an absolute-error radius. The API loads the estimator, rider snapshot and metrics together and caches them for the process lifetime. Streamlit requests predictions and evaluation summaries over HTTP.

PostgreSQL stores the history for indexed lookups and query benchmarks. The served model uses the portable snapshot. The development-only stage simulation has separate inputs and labels.
