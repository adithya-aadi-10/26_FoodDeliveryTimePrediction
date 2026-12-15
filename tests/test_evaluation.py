import numpy as np
import pandas as pd
import pytest
from data.generate import main as generate_orders
from ml.evaluation import calibrate, diagnostics
from ml.history import fit_history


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
    orders = pd.DataFrame(
        {
            "order_timestamp": pd.date_range("2026-01-01", periods=50, freq="h"),
            "rider_id": 1,
            "actual_delivery_time_min": list(range(1, 25)) + [500] * 26,
        }
    )
    history, cutoff = fit_history(orders)
    assert cutoff == orders.order_timestamp.iloc[25]
    assert history.iloc[0].rider_history_count == 20
    assert history.iloc[0].rider_history_mean == pytest.approx(14.5)
