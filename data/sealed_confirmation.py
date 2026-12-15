"""Pre-registered independent future-period holdout, never used for model tuning.

Commit this generator/seed BEFORE the first confirmation evaluation. The original
sealed 75,000-order test remains the hackathon's official self-sealed test set.
This extra future set is an independent confirmation, not a new tuning set.
"""
import argparse
import hashlib
import json
from pathlib import Path

import pandas as pd
from data.generate import generate

FUTURE_SEED = 271828
FUTURE_ROWS = 40000
TIMESHIFT_DAYS = 365
TARGET = "actual_delivery_time_min"

def sha256(path: Path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--output", type=Path, default=Path("data/generated/future_confirmation"))
    a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=True)
    # Independent seeded events, shifted to 2027 so no training, selection,
    # original test, or festival period overlaps this confirmation period.
    frame=generate(FUTURE_ROWS, seed=FUTURE_SEED, festival=False)
    frame["order_timestamp"] = pd.to_datetime(frame.order_timestamp) + pd.Timedelta(days=TIMESHIFT_DAYS)
    frame["order_id"] = [f"H{i:07d}" for i in range(len(frame))]
    x=frame.drop(columns=[TARGET])
    y=frame[["order_id",TARGET]]
    features_path=a.output/"orders_unlabelled.csv"
    labels_path=a.output/"sealed_labels.csv"
    x.to_csv(features_path,index=False)
    y.to_csv(labels_path,index=False)
    manifest={
      "purpose":"one-time independent future-period confirmation; not hyperparameter tuning",
      "seed":FUTURE_SEED,"rows":FUTURE_ROWS,
      "generated_start":str(frame.order_timestamp.min()),
      "generated_end":str(frame.order_timestamp.max()),
      "features_sha256":sha256(features_path),
      "labels_sha256":sha256(labels_path),
      "target_excluded_from_model_inputs":TARGET not in x.columns,
      "split_protocol":"new fixed seed committed before evaluation, dates shifted beyond original festival and holdout"
    }
    (a.output/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    print(json.dumps({k:v for k,v in manifest.items() if "sha256" not in k},indent=2))

if __name__=="__main__":
    main()
