import numpy as np
import pandas as pd
import pytest
from data.generate import main as generate_orders
from ml.evaluation import calibrate, diagnostics, completed_before, calibration_table, radii
from ml.history import attach_history, fit_history


def test_boundary_excludes_exact_and_unfinished_deliveries():
    rows = pd.DataFrame({"order_timestamp": ["2026-01-01 12:00"] * 3,
                         "actual_delivery_time_min": [9, 10, 11]})
    future = pd.DataFrame({"order_timestamp": ["2026-01-01 12:10"]})
    assert completed_before(rows, future).index.tolist() == [0]


def test_group_calibration_and_sparse_fallback():
    rows = pd.DataFrame({"traffic_level": ["High"] * 101,
                         "distance_km": [9] * 100 + [2],
                         "actual_delivery_time_min": [16] * 101})
    groups = calibration_table(rows, np.full(101, 10))
    assert groups["High_long"]["late_over_5"] == 1
    assert radii(rows.iloc[[0, 100]], groups, 4).tolist() == [6, 4]


def test_chronological_split(tmp_path, monkeypatch):
    monkeypatch.setattr(
        "sys.argv", ["generate", "--rows", "200", "--output", str(tmp_path)]
    )
    generate_orders()
    parts = [
        pd.read_csv(tmp_path / f"{name}.csv")
        for name in ("train", "validation", "test")
    ]
    assert [len(part) for part in parts] == [140, 30, 30]
    orders = pd.concat(parts)
    assert orders.order_timestamp.is_monotonic_increasing
    assert orders.order_id.is_unique


def test_calibration_and_lateness():
    assert calibrate([1, 2, 3]) is None
    assert calibrate(range(1, 10)) == 8
    scores = diagnostics([10, 32], np.array([12, 20]), 2)
    assert scores["coverage"] == scores["late_over_10"] == 0.5


def test_only_last_twenty_completed_orders():
    orders = pd.DataFrame({
        "order_id": range(50),
        "order_timestamp": pd.date_range("2026-01-01", periods=50, freq="h"),
        "rider_id": 1,
        "actual_delivery_time_min": list(range(1, 25)) + [5000] * 26,
    })
    history, cutoff = fit_history(orders)
    assert cutoff == pd.Timestamp(orders.order_timestamp.iloc[-1], tz="UTC")
    assert len(history) == 24
    result = attach_history(orders.iloc[[0, 24]], history)
    assert result.rider_history_count.tolist() == [0, 20]
    assert result.rider_history_mean.iloc[1] == pytest.approx(14.5)
    at_completion = orders.iloc[[0]].assign(order_timestamp=pd.Timestamp("2026-01-01 00:01"))
    assert attach_history(at_completion, history).rider_history_count.iloc[0] == 0
