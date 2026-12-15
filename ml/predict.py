"""Score an unseen, UNLABELLED Track B CSV in the official order-ID format.

Example:
 python -m ml.predict --input data/unseen_test.csv --output predictions/submission.csv

Predictions file: order_id,predicted_delivery_time_min
Labels (if accidentally supplied) are never used by the model.
"""
import argparse
import json
from pathlib import Path

import pandas as pd
from pydantic import ValidationError

from backend.main import Order, predict_many

REQUIRED = [
    "order_id", "order_timestamp", "distance_km", "preparation_time_min",
    "rider_rating", "active_orders", "weather", "traffic_level",
    "vehicle_type", "city_zone"
]


def predict_csv(input_file: Path, output_file: Path, batch_size=400):
    if batch_size < 1 or batch_size > 500:
        raise ValueError("Batch size must be between 1 and 500")
    if not input_file.is_file():
        raise FileNotFoundError(f"Unseen test file not found: {input_file}")
    dataset = pd.read_csv(input_file, dtype={"order_id": "string"})
    missing = set(REQUIRED).difference(dataset.columns)
    if missing:
        raise ValueError(f"Unseen test file missing fields: {sorted(missing)}")
    if dataset.empty:
        raise ValueError("Unseen test file contains no rows")
    if dataset.order_id.isna().any() or dataset.order_id.duplicated().any():
        raise ValueError("Every order_id must be nonempty and unique")
    output = []
    columns = REQUIRED + (["rider_id"] if "rider_id" in dataset else [])
    for start in range(0, len(dataset), batch_size):
        sample = dataset.iloc[start:start+batch_size]
        orders = []
        for index, row in sample[columns].iterrows():
            raw = row.to_dict()
            if pd.isna(raw.get("rider_id")):
                raw["rider_id"] = None
            try:
                orders.append(Order.model_validate(raw))
            except ValidationError as error:
                raise ValueError(f"Invalid unseen-test order on CSV row {index + 2}: {error.errors()[0]['msg']}") from error
        values = predict_many(orders)
        output.extend(zip(sample.order_id.tolist(), values))
    output_file.parent.mkdir(parents=True, exist_ok=True)
    result = pd.DataFrame(output, columns=["order_id", "predicted_delivery_time_min"])
    result.to_csv(output_file, index=False)
    return {"rows":len(result), "output":str(output_file), "labels_used":False}


def main():
    p = argparse.ArgumentParser(description="Score an unlabelled Track B CSV (no labels required)")
    p.add_argument("--input", type=Path, required=True)
    p.add_argument("--output", type=Path, default=Path("predictions/submission.csv"))
    p.add_argument("--batch-size", type=int, default=400)
    args = p.parse_args()
    print(json.dumps(predict_csv(args.input, args.output, args.batch_size), indent=2))


if __name__ == "__main__":
    main()
