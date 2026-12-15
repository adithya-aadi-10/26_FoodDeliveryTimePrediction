"""Point-in-time SQL rider history: no order can observe itself or later labels."""
import pandas as pd
import pytest
from ml.history import fit_history, attach_history, WINDOW_SQL


def orders():
    return pd.DataFrame({
        "order_id": ["o1", "o2", "o3", "o4", "o5"],
        "rider_id": [1, 1, 1, 2, 1],
        "order_timestamp": [
            "2026-01-01 00:00:00", "2026-01-01 00:10:00",
            "2026-01-01 00:30:00", "2026-01-01 00:40:00",
            "2026-01-01 02:00:00"
        ],
        "actual_delivery_time_min": [20., 1., 5., 8., 30.]
    })


def test_sql_has_explicit_past_only_window():
    assert "ROWS BETWEEN 19 PRECEDING AND CURRENT ROW" in WINDOW_SQL
    assert "PARTITION BY rider_id" in WINDOW_SQL


def test_rider_history_is_available_only_after_completion():
    train = orders()
    events, cutoff = fit_history(train)
    assert events.rider_history_count.max() == 3
    lookup = pd.DataFrame({
        "rider_id": [1, 1, 1, 1, 2, 99, None],
        "order_timestamp": [
            "2026-01-01 00:10:00", # o1 is not yet completed
            "2026-01-01 00:15:00", # o2 has completed (00:11)
            "2026-01-01 00:20:00", # o1 exact completion -> excluded
            "2026-01-01 00:30:00", # both o1 and o2 completed
            "2026-01-01 00:40:00", # rider 2 is ordering (no completed orders)
            "2026-01-01 01:30:00",
            "2026-01-01 01:30:00"
        ]
    })
    attached = attach_history(lookup, events)
    assert attached.rider_history_count.tolist() == [0, 1, 1, 2, 0, 0, 0]
    assert attached.rider_history_mean.iloc[1] == pytest.approx(1.0)
    assert attached.rider_history_mean.iloc[3] == pytest.approx(10.5)
    assert pd.isna(attached.rider_history_mean.iloc[0])


def test_future_labels_do_not_leak():
    data = orders()
    first, _ = fit_history(data)
    altered = data.copy()
    altered.loc[altered.order_id == "o5", "actual_delivery_time_min"] = 9999
    second, _ = fit_history(altered)
    before = pd.DataFrame({"rider_id": [1], "order_timestamp": ["2026-01-01 00:30:00"]})
    assert attach_history(before, first).rider_history_mean.iloc[0] == attach_history(before, second).rider_history_mean.iloc[0]


def test_empty_history_returns_cold_start():
    row = pd.DataFrame({"rider_id": [1], "order_timestamp": ["2026-01-01"]})
    result = attach_history(row, pd.DataFrame())
    assert result.rider_history_count.iloc[0] == 0
    assert pd.isna(result.rider_history_mean.iloc[0])
