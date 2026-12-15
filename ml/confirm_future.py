"""Single-use confirmation of the pre-registered, future synthetic holdout.

No training or hyperparameter search occurs in this module. Predictions are
persisted before holdout labels are loaded, so labels cannot affect inference.
"""
import argparse
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from ml.history import attach_history
from ml.train import features
from data.sealed_confirmation import sha256, FUTURE_SEED, FUTURE_ROWS

def confirm(sealed_dir: Path, models_dir: Path, reports_dir: Path, prediction_path: Path):
    manifest=json.loads((sealed_dir/"manifest.json").read_text())
    x_path=sealed_dir/"orders_unlabelled.csv"
    y_path=sealed_dir/"sealed_labels.csv"
    if sha256(x_path)!=manifest["features_sha256"] or sha256(y_path)!=manifest["labels_sha256"]:
        raise ValueError("Sealed confirmation data checksum mismatch")
    if manifest["seed"]!=FUTURE_SEED or manifest["rows"]!=FUTURE_ROWS:
        raise ValueError("Unexpected confirmation experiment specification")
    orders=pd.read_csv(x_path,dtype={"order_id":"string"})
    if "actual_delivery_time_min" in orders:
        raise ValueError("Future outcomes must not appear in model features")
    if len(orders)!=FUTURE_ROWS or orders.order_id.isna().any() or orders.order_id.duplicated().any():
        raise ValueError("Bad confirmation set cardinality or IDs")

    # Verify strict temporal separation from prior test and festival sets.
    original_end=pd.to_datetime(pd.read_csv("data/generated/festival.csv",usecols=["order_timestamp"]).order_timestamp).max()
    first_confirmation=pd.to_datetime(orders.order_timestamp).min()
    if first_confirmation<=original_end:
        raise ValueError("Future confirmation period overlaps original festival evaluation")

    model=joblib.load(models_dir/"model.joblib")
    history=pd.read_csv(models_dir/"history.csv")
    estimate=np.maximum(0.0,model.predict(features(attach_history(orders,history))))
    prediction_path.parent.mkdir(parents=True,exist_ok=True)
    pd.DataFrame({
      "order_id":orders.order_id,
      "predicted_delivery_time_min":np.round(estimate,6)
    }).to_csv(prediction_path,index=False)

    # Read labels ONLY AFTER the prediction CSV exists.
    labels=pd.read_csv(y_path,dtype={"order_id":"string"})
    if labels.order_id.tolist()!=orders.order_id.tolist():
        raise ValueError("Order identifiers were changed between features and labels")
    actual=labels.actual_delivery_time_min.to_numpy()
    previous_model_metrics=json.loads((models_dir/"metrics.json").read_text())
    naive=float(previous_model_metrics["baseline_minutes"])
    mae=float(np.abs(actual-estimate).mean())
    naive_mae=float(np.abs(actual-naive).mean())
    summary={
      "source":"synthetic; pre-registered independent future period",
      "not_used_for_model_selection":True,
      "seed":manifest["seed"],
      "n_orders":len(orders),
      "period_start":str(first_confirmation),
      "period_end":str(pd.to_datetime(orders.order_timestamp).max()),
      "selected_model":previous_model_metrics.get("selected_model"),
      "model_mae_minutes":mae,
      "naive_baseline_mae_minutes":naive_mae,
      "relative_mae_reduction_pct":float(100*(naive_mae-mae)/naive_mae),
      "feature_file_sha256":manifest["features_sha256"],
      "prediction_file_sha256":sha256(prediction_path),
      "evaluation_protocol":"Inference first; labels read only after output saved; no retraining or tuning",
      "caveat":"Same synthetic generator family as training; not independent real-world validation"
    }
    reports_dir.mkdir(parents=True,exist_ok=True)
    (reports_dir/"future_confirmation.json").write_text(json.dumps(summary,indent=2)+"\n")
    print(json.dumps(summary,indent=2))
    return summary

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--sealed-dir",type=Path,default=Path("data/generated/future_confirmation"))
    p.add_argument("--models-dir",type=Path,default=Path("models"))
    p.add_argument("--reports-dir",type=Path,default=Path("reports"))
    p.add_argument("--output",type=Path,default=Path("predictions/future_confirmation.csv"))
    a=p.parse_args()
    confirm(a.sealed_dir,a.models_dir,a.reports_dir,a.output)

if __name__=="__main__":
    main()
