"""Train and evaluate on synthetic orders. Run from repository root."""

import argparse
import json
from pathlib import Path
import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error
from xgboost import XGBRegressor

from ml.evaluation import calibrate, diagnostics, stress_cases, completed_before, calibration_table, radii
from ml.history import fit_history, attach_history, COLS

TARGET = "actual_delivery_time_min"
NUM = [
    "distance_km",
    "preparation_time_min",
    "rider_rating",
    "active_orders",
    "hour",
    "weekday",
    "peak",
] + COLS
CAT = ["weather", "traffic_level", "vehicle_type", "city_zone", "distance_band"]


def features(df):
    x = df.copy()
    ts = pd.to_datetime(x["order_timestamp"], errors="raise")
    x["hour"] = ts.dt.hour
    x["weekday"] = ts.dt.dayofweek
    x["peak"] = x["hour"].isin([12, 13, 19, 20, 21]).astype(int)
    x["distance_band"] = pd.cut(
        x["distance_km"],
        [-float("inf"), 3, 7, float("inf")],
        labels=["short", "medium", "long"],
    ).astype(object)
    for col in COLS:
        if col not in x:
            x[col] = 0 if col.endswith("count") else float("nan")
    return x[NUM + CAT]


def pipeline(model, numeric=NUM):
    return Pipeline(
        [
            (
                "prep",
                ColumnTransformer(
                    [
                        ("num", SimpleImputer(strategy="median"), numeric),
                        (
                            "cat",
                            Pipeline(
                                [
                                    ("impute", SimpleImputer(strategy="most_frequent")),
                                    ("encode", OneHotEncoder(handle_unknown="ignore")),
                                ]
                            ),
                            CAT,
                        ),
                    ]
                ),
            ),
            ("model", model),
        ]
    )


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--data", type=Path, default=Path("data/generated"))
    p.add_argument("--output", type=Path, default=Path("models"))
    p.add_argument(
        "--research",
        action="store_true",
        help="Benchmark optional challengers on validation",
    )
    p.add_argument("--predictions", type=Path, default=Path("reports/predictions.csv"))
    a = p.parse_args()
    train, val, test, festival = [
        pd.read_csv(a.data / f"{name}.csv")
        for name in ["train", "validation", "test", "festival"]
    ]
    for df in [train, val, test, festival]:
        assert df[TARGET].notna().all() and (df[TARGET] > 0).all()
    assert train.order_timestamp.max() <= val.order_timestamp.min()
    assert val.order_timestamp.max() <= test.order_timestamp.min()
    history, cutoff = fit_history(train)
    train = completed_before(train, val)
    train = attach_history(train, history)
    val, test, festival = [attach_history(d, history) for d in [val, test, festival]]
    candidates = {
        "median": DummyRegressor(strategy="median"),
        "random_forest": RandomForestRegressor(
            n_estimators=60, max_depth=14, min_samples_leaf=5, n_jobs=4, random_state=42
        ),
        "xgboost": XGBRegressor(
            n_estimators=250,
            max_depth=6,
            learning_rate=0.08,
            tree_method="hist",
            n_jobs=4,
            random_state=42,
        ),
    }
    candidates.update(
        {
            "random_forest_deep": RandomForestRegressor(
                n_estimators=80,
                max_depth=20,
                min_samples_leaf=3,
                n_jobs=4,
                random_state=42,
            ),
            "xgboost_tuned": XGBRegressor(
                n_estimators=400,
                max_depth=8,
                learning_rate=0.05,
                subsample=0.9,
                colsample_bytree=0.9,
                tree_method="hist",
                n_jobs=4,
                random_state=42,
            ),
        }
    )
    split = max(1, len(val) * 2 // 3)
    val, calibration = val.iloc[:split], val.iloc[split:]
    if len(calibration):
        val = completed_before(val, calibration)
        calibration = completed_before(calibration, test)
    scores = {}
    challengers = {}
    best = best_name = None
    train_x, val_x = features(train), features(val)
    baseline = float(train[TARGET].median())
    # Hold training rows fixed when measuring the value of rider history.
    from sklearn.base import clone

    plain = pipeline(clone(candidates["xgboost"]), numeric=[c for c in NUM if c not in COLS])
    plain.fit(features(train.drop(columns=COLS)), train[TARGET])
    challengers["xgboost_without_history"] = float(
        mean_absolute_error(
            val[TARGET], plain.predict(features(val.drop(columns=COLS)))
        )
    )
    if a.research:
        from catboost import CatBoostRegressor
        from lightgbm import LGBMRegressor

        for label, estimator in {
            "catboost": CatBoostRegressor(
                iterations=300,
                depth=7,
                random_seed=42,
                thread_count=4,
                verbose=False,
                allow_writing_files=False,
            ),
            "lightgbm": LGBMRegressor(
                n_estimators=300, random_state=42, n_jobs=4, verbosity=-1
            ),
        }.items():
            challenger = pipeline(estimator).fit(train_x, train[TARGET])
            challengers[label] = float(
                mean_absolute_error(val[TARGET], challenger.predict(val_x))
            )

    for name, model in candidates.items():
        fitted = pipeline(model).fit(train_x, train[TARGET])
        scores[name] = float(mean_absolute_error(val[TARGET], fitted.predict(val_x)))
        if best_name is None or scores[name] < scores[best_name]:
            best, best_name = fitted, name
    a.output.mkdir(parents=True, exist_ok=True)
    history.to_csv(a.output / "history.csv", index=False)
    joblib.dump(best, a.output / "model.joblib")
    radius = None
    groups = {}
    if len(calibration):
        estimates = best.predict(features(calibration)).clip(min=0)
        residuals = abs(calibration[TARGET] - estimates)
        radius = calibrate(residuals)
        groups = calibration_table(calibration, estimates)
    results = {
        "data_source": "synthetic",
        "validation_mae": scores,
        "validation_experiments": challengers,
        "selected_model": best_name,
        "history_cutoff": str(cutoff),
        "training_rows": len(train),
        "validation_rows": len(val),
        "test_rows": len(test),
        "festival_rows": len(festival),
        "history_events": len(history),
        "history_window": 20,
        "history_protocol": "Last 20 completed training orders strictly before each prediction",
        "baseline_minutes": baseline,
        "radius_80": radius,
        "calibration_groups": groups,
        "slices": {},
        "splits": {},
    }
    for name, frame in [
        ("fit", train),
        ("selection", val),
        ("calibration", calibration),
        ("test", test),
        ("festival", festival),
    ]:
        results["splits"][name] = {
            "rows": len(frame),
            "start": frame.order_timestamp.min() if len(frame) else None,
            "end": frame.order_timestamp.max() if len(frame) else None,
        }
    for name, df in [("test", test), ("festival", festival)]:
        pred = best.predict(features(df)).clip(min=0)
        widths = radii(df, groups, radius)
        metrics = diagnostics(df[TARGET], pred, widths)
        metrics["baseline_mae"] = float((df[TARGET] - baseline).abs().mean())
        results["slices"][name] = metrics
        results[name + "_mae"] = metrics["mae"]
        if name == "test":
            a.predictions.parent.mkdir(parents=True, exist_ok=True)
            pd.DataFrame(
                {"order_id": df.order_id, "predicted_delivery_time_min": pred}
            ).to_csv(a.predictions, index=False)
        else:
            for scenario, shock in stress_cases(df).items():
                results["slices"][scenario] = diagnostics(
                    df[TARGET] + shock, pred, widths
                )
    (a.output / "metrics.json").write_text(json.dumps(results, indent=2))
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
