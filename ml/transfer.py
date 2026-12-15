"""Offline cross-city parcel delivery benchmark using LaDe public data."""
import json
from pathlib import Path
from urllib.request import urlretrieve

import pandas as pd
from xgboost import XGBRegressor

BASE = "https://huggingface.co/datasets/Cainiao-AI/LaDe/resolve/main/delivery"
FEATURES = ["minute", "month", "aoi_type"]


def city_orders(city):
    path = Path("data/generated") / f"delivery_{city}.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        urlretrieve(f"{BASE}/{path.name}", path)
    frame = pd.read_csv(path, usecols=["accept_time", "delivery_time", "aoi_type"])
    for col in ("accept_time", "delivery_time"):
        frame[col] = pd.to_datetime(frame[col], format="%m-%d %H:%M:%S", errors="coerce")
    frame["minutes"] = (frame.delivery_time - frame.accept_time).dt.total_seconds() / 60
    frame["minute"] = frame.accept_time.dt.hour * 60 + frame.accept_time.dt.minute
    frame["month"] = frame.accept_time.dt.month
    return frame.loc[frame.minutes > 0].sort_values("accept_time")


def fit(frame, base=None):
    model = XGBRegressor(n_estimators=80, max_depth=4, learning_rate=.06,
                         random_state=42, n_jobs=3, objective="reg:absoluteerror")
    return model.fit(frame[FEATURES], frame.minutes, xgb_model=base)


def main():
    source = city_orders("yt")
    target = city_orders("jl")
    cutoff = target.accept_time.iloc[int(.8 * len(target))]
    source = source.loc[source.delivery_time < cutoff]
    adaptation = target.loc[target.delivery_time < cutoff].tail(2000)
    test = target.loc[target.accept_time >= cutoff]
    pretrained = fit(source)
    models = {"source_only": pretrained, "target_only": fit(adaptation),
              "continued_boosting": fit(adaptation, pretrained.get_booster())}
    scores = {"target_median": float((test.minutes-adaptation.minutes.median()).abs().mean())}
    for label, model in models.items():
        scores[label] = float((test.minutes-model.predict(test[FEATURES])).abs().mean())
    result = {"source_rows":len(source), "adaptation_rows":len(adaptation),
              "test_rows":len(test), "cutoff":cutoff.strftime("%m-%d %H:%M"),
              "parcel_mae_minutes":scores}
    print(json.dumps(result, indent=2))
    Path("docs/transfer.json").write_text(json.dumps(result, indent=2)+"\n")


if __name__ == "__main__":
    main()
