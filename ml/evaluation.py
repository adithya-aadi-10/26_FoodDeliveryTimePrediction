"""Chronological calibration and diagnostics shared by training and serving."""

import math
import numpy as np
import pandas as pd


def completed_before(frame, next_period):
    end = pd.to_datetime(frame.order_timestamp, utc=True) + pd.to_timedelta(
        frame.actual_delivery_time_min, unit="m"
    )
    return frame.loc[end < pd.to_datetime(next_period.order_timestamp, utc=True).min()]


def risk_group(frame):
    return frame["traffic_level"].astype(str) + np.where(
        frame.distance_km > 7, "_long", "_shorter"
    )


def calibration_table(frame, predictions):
    errors = frame.actual_delivery_time_min - predictions
    table = {}
    for key, sample in errors.groupby(risk_group(frame)):
        if len(sample) >= 100:
            table[key] = {
                "radius": calibrate(sample.abs()),
                "late_over_5": float((sample > 5).mean()),
                "count": len(sample),
            }
    return table


def radii(frame, table, default):
    if default is None:
        return None
    return risk_group(frame).map(
        {key: item["radius"] for key, item in table.items()}
    ).fillna(default).to_numpy()


def calibrate(errors, coverage=0.8):
    errors = np.sort(np.asarray(errors))
    rank = math.ceil((len(errors) + 1) * coverage)
    if rank > len(errors):
        return None
    return float(errors[rank - 1])


def diagnostics(actual, prediction, radius):
    late = np.asarray(actual) - prediction
    absolute = np.abs(late)
    return {
        "orders": len(late),
        "mae": float(absolute.mean()),
        "rmse": float(np.sqrt(np.mean(late**2))),
        "median_error_abs": float(np.median(absolute)),
        "p90_error_abs": float(np.quantile(absolute, 0.9)),
        "within_5": float(np.mean(absolute <= 5)),
        "underestimated": float(np.mean(late > 0)),
        "late_over_10": float(np.mean(late > 10)),
        "coverage": float(np.mean(absolute <= radius)) if radius is not None else None,
    }


def stress_cases(festival):
    """Paired sensitivity tests. Shocks are unobserved at order time."""
    rng = np.random.default_rng(2027)
    kitchen = rng.gamma(2, 2, len(festival)) * (festival.active_orders >= 3)
    shortage = rng.exponential(6, len(festival)) * (festival.traffic_level == "High")
    return {
        "kitchen_backlog": kitchen,
        "rider_shortage": shortage,
        "combined": kitchen + shortage,
    }
