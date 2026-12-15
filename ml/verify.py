"""Re-score a submitted CSV without retraining the candidate."""

import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from ml.train import TARGET
from ml.evaluation import completed_before


def score(data, path):
    train = pd.read_csv(data / "train.csv")
    baseline = completed_before(train, pd.read_csv(data / "validation.csv"))[TARGET].median()
    test = pd.read_csv(data / "test.csv").set_index("order_id", verify_integrity=True)
    predicted = pd.read_csv(path).set_index("order_id", verify_integrity=True)
    if list(predicted) != [
        "predicted_delivery_time_min"
    ] or not test.index.sort_values().equals(predicted.index.sort_values()):
        raise ValueError("Expected one prediction for every test ID")
    eta = predicted.predicted_delivery_time_min
    if not np.isfinite(eta).all() or (eta < 0).any():
        raise ValueError("Invalid ETA")
    print(
        f"{len(test)} orders | median MAE {(test[TARGET] - baseline).abs().mean():.6f} | model MAE {(test[TARGET] - eta).abs().mean():.6f}"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, default=Path("data/generated"))
    parser.add_argument(
        "--predictions", type=Path, default=Path("predictions/synthetic_test.csv")
    )
    args = parser.parse_args()
    score(args.data, args.predictions)
