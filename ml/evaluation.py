"""Chronological calibration and diagnostics shared by training and serving."""

import math
import numpy as np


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
