"""Controlled, synthetic stage experiment. Uses development orders only."""

import json

import numpy as np
import pandas as pd
from xgboost import XGBRegressor

from ml.train import CAT, TARGET, features, pipeline
from ml.evaluation import diagnostics


def simulate(orders):
    rng = np.random.default_rng(2028)
    size = len(orders)
    peak = features(orders)["peak"]
    late_period = np.arange(size) >= int(size * 0.8)
    demand = rng.poisson(8 + 5 * peak + 6 * late_period)
    supply = np.maximum(1, rng.poisson(9 - 2 * late_period, size))
    pressure = demand / supply
    pending = rng.poisson(1 + pressure * 2)
    pickup_distance = rng.uniform(0.1, 4, size)
    estimated = orders.preparation_time_min
    kitchen = np.maximum(2, estimated + 1.5 * pending + rng.normal(0, 3, size))
    pickup = 3 * pickup_distance + 4 * pressure + rng.exponential(2, size)
    # Preserve the original post-preparation component and inject rare disruptions.
    route = np.maximum(1, orders[TARGET] - estimated)
    route += (rng.random(size) < 0.035) * rng.exponential(10, size)
    inputs = features(orders).drop(
        columns=["rider_history_count", "rider_history_mean"]
    )
    extra = pd.DataFrame(
        {
            "pending": pending,
            "pickup_km": pickup_distance,
            "orders_15min": demand,
            "available": supply,
            "pressure": pressure,
        }
    )
    stages = pd.DataFrame({"kitchen": kitchen, "pickup": pickup, "route": route})
    return inputs, extra, stages


def combine(stages):
    return np.maximum(stages["kitchen"], stages["pickup"]) + stages["route"]


def main():
    orders = pd.read_csv("data/generated/train.csv").tail(50000).reset_index(drop=True)
    inputs, extra, stages = simulate(orders)
    target = combine(stages)
    split = int(len(orders) * 0.8)

    def predict(frame, labels):
        estimator = pipeline(
            XGBRegressor(n_estimators=150, max_depth=5, n_jobs=4, random_state=42),
            numeric=[c for c in frame if c not in CAT],
        )
        estimator.fit(frame.iloc[:split], labels.iloc[:split])
        return estimator.predict(frame.iloc[split:])

    expanded = inputs.join(extra)
    components = {name: predict(expanded, stages[name]) for name in stages}
    estimates = {
        "original_inputs": predict(inputs, target),
        "with_workload": predict(expanded, target),
        "parallel_stages": combine(components),
    }
    scores = {
        name: diagnostics(target.iloc[split:], prediction, None)["mae"]
        for name, prediction in estimates.items()
    }
    print(json.dumps(scores, indent=2))


if __name__ == "__main__":
    main()
