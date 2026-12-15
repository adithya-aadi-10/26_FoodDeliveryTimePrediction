"""Guard pre-registered future-period confirmation against label contamination."""
import json
import pandas as pd
import pytest

from data.sealed_confirmation import FUTURE_ROWS, FUTURE_SEED, TIMESHIFT_DAYS, sha256
from ml.confirm_future import confirm


def test_pre_registered_seed_and_dates():
    assert FUTURE_SEED == 271828
    assert FUTURE_ROWS == 40000
    assert TIMESHIFT_DAYS == 365


def test_confirmation_rejects_tampered_labels_without_loading_model(tmp_path):
    root = tmp_path / "sealed"
    root.mkdir()
    features_path = root / "orders_unlabelled.csv"
    labels_path = root / "sealed_labels.csv"
    pd.DataFrame({
        "order_id": ["H0000000"],
        "order_timestamp": ["2027-01-01T00:00:00"],
        "distance_km": [5],
    }).to_csv(features_path, index=False)
    pd.DataFrame({
        "order_id": ["H0000000"],
        "actual_delivery_time_min": [22.0],
    }).to_csv(labels_path, index=False)
    manifest = {
        "seed": FUTURE_SEED,
        "rows": FUTURE_ROWS,
        "features_sha256": sha256(features_path),
        "labels_sha256": sha256(labels_path),
    }
    (root / "manifest.json").write_text(json.dumps(manifest))
    # A single tampered label must be detected BEFORE any model loads.
    pd.DataFrame({
        "order_id": ["H0000000"],
        "actual_delivery_time_min": [900.0],
    }).to_csv(labels_path, index=False)
    with pytest.raises(ValueError, match="checksum mismatch"):
        confirm(root, tmp_path / "models", tmp_path / "reports", tmp_path / "prediction.csv")
