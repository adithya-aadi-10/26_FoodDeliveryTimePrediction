"""Leakage-free rider history computed by SQL windows over COMPLETED train orders.

An order's duration becomes observable only once the order has completed.
The prediction-time as-of join is strict (<), preventing self/future leakage.
Validation/test labels are never read for history.
"""
import sqlite3
import pandas as pd

COLS = ["rider_history_mean", "rider_history_count"]
WINDOW_SQL = """
SELECT
    rider_id, order_id, completed_at,
    AVG(actual_delivery_time_min) OVER (
        PARTITION BY rider_id
        ORDER BY completed_at, order_id
        ROWS BETWEEN 19 PRECEDING AND CURRENT ROW
    ) AS rider_history_mean,
    COUNT(*) OVER (
        PARTITION BY rider_id
        ORDER BY completed_at, order_id
        ROWS BETWEEN 19 PRECEDING AND CURRENT ROW
    ) AS rider_history_count
FROM completed_train_orders
ORDER BY completed_at, order_id
"""

def fit_history(train):
    """Return snapshots for past completed training orders and train cutoff."""
    required = {"rider_id", "order_id", "order_timestamp", "actual_delivery_time_min"}
    missing = required.difference(train.columns)
    if missing:
        raise ValueError(f"Training history missing columns: {sorted(missing)}")
    if train.empty:
        raise ValueError("Training history cannot be empty")
    times = pd.to_datetime(train["order_timestamp"], utc=True, errors="raise")
    durations = pd.to_numeric(train["actual_delivery_time_min"], errors="raise")
    if durations.isna().any() or (durations <= 0).any():
        raise ValueError("Training outcomes must be positive and non-null")
    cutoff = times.max()
    completed = times + pd.to_timedelta(durations, unit="m")
    # Freeze history at end of training; exclude rows not yet completed.
    visible = completed < cutoff
    past = pd.DataFrame({
        "rider_id": pd.to_numeric(train.loc[visible, "rider_id"], errors="raise").astype("int64"),
        "order_id": train.loc[visible, "order_id"].astype(str),
        "completed_at": completed.loc[visible].dt.strftime("%Y-%m-%dT%H:%M:%S.%f"),
        "actual_delivery_time_min": durations.loc[visible].astype(float)
    }).reset_index(drop=True)
    with sqlite3.connect(":memory:") as connection:
        past.to_sql("completed_train_orders", connection, index=False, if_exists="replace")
        connection.execute("CREATE INDEX completed_rider_time ON completed_train_orders (rider_id, completed_at, order_id)")
        events = pd.read_sql_query(WINDOW_SQL, connection)
    return events.drop(columns=["order_id"]), cutoff


def attach_history(df, history):
    """Strict as-of lookup: only a rider's completed events BEFORE order time."""
    result = df.copy()
    if result.empty:
        for col in COLS:
            result[col] = pd.Series(dtype=float)
        return result
    if "order_timestamp" not in result:
        raise ValueError("Missing order_timestamp for history lookup")
    for col in COLS:
        result = result.drop(columns=col, errors="ignore")
    if history.empty or "rider_id" not in result:
        result["rider_history_mean"] = float("nan")
        result["rider_history_count"] = 0
        return result
    left = result.copy()
    left["_history_row"] = range(len(left))
    left["_history_timestamp"] = pd.to_datetime(left["order_timestamp"], utc=True, errors="raise").astype("datetime64[ns, UTC]")
    left["rider_id"] = pd.to_numeric(left["rider_id"], errors="coerce").fillna(-1).astype("int64")
    right = history[["rider_id", "completed_at", *COLS]].copy()
    right["completed_at"] = pd.to_datetime(right["completed_at"], utc=True, errors="raise").astype("datetime64[ns, UTC]")
    right["rider_id"] = right["rider_id"].astype("int64")
    # pandas merge_asof requires keys sorted globally, not just within riders.
    joined = pd.merge_asof(
        left.sort_values(["_history_timestamp", "_history_row"]),
        right.sort_values(["completed_at", "rider_id"]),
        left_on="_history_timestamp", right_on="completed_at", by="rider_id",
        direction="backward", allow_exact_matches=False
    )
    joined = joined.sort_values("_history_row").drop(
        columns=["_history_row", "_history_timestamp", "completed_at"]
    )
    joined["rider_history_count"] = joined["rider_history_count"].fillna(0).astype(int)
    joined.index = result.index
    return joined
