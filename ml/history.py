import sqlite3
import pandas as pd

COLS = ["rider_history_mean", "rider_history_count"]


def fit_history(train):
    # First half of training supplies history; second half fits the model.
    cutoff = pd.to_datetime(train.order_timestamp.iloc[len(train) // 2])
    ts = pd.to_datetime(train.order_timestamp)
    past = train.loc[
        (ts < cutoff)
        & (ts + pd.to_timedelta(train.actual_delivery_time_min, unit="m") < cutoff),
        ["rider_id", "actual_delivery_time_min"],
    ]
    with sqlite3.connect(":memory:") as conn:
        past.to_sql("completed_orders", conn, index=False)
        history = pd.read_sql_query(
            """
            WITH recent AS (
                SELECT rider_id,
                       AVG(actual_delivery_time_min) OVER recent_orders AS rider_history_mean,
                       COUNT(*) OVER recent_orders AS rider_history_count,
                       ROW_NUMBER() OVER (PARTITION BY rider_id ORDER BY rowid DESC) AS position
                FROM completed_orders
                WINDOW recent_orders AS (
                    PARTITION BY rider_id ORDER BY rowid
                    ROWS BETWEEN 19 PRECEDING AND CURRENT ROW
                )
            )
            SELECT rider_id, rider_history_mean, rider_history_count
            FROM recent WHERE position = 1
        """,
            conn,
        )
    return history, cutoff


def attach_history(df, history):
    x = df.copy()
    for col in COLS:
        if col in x:
            x = x.drop(columns=col)
    if "rider_id" in x and x["rider_id"].notna().any():
        x["rider_id"] = pd.to_numeric(x["rider_id"], errors="coerce")
        x = x.merge(history, on="rider_id", how="left", validate="many_to_one")
    else:
        for col in COLS:
            x[col] = float("nan")
    x["rider_history_count"] = x["rider_history_count"].fillna(0)
    return x
