import os
import json
import logging
import xgboost as xgb
from pathlib import Path
from datetime import datetime
from functools import lru_cache
from typing import Literal
import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from ml.train import features
from ml.history import attach_history

app = FastAPI(title="Food Delivery Intelligence", version="0.1.0")
MODEL = Path(os.getenv("MODEL_PATH", "models/model.joblib"))


class Order(BaseModel):
    rider_id: int | None = Field(default=None, gt=0)
    order_timestamp: datetime
    distance_km: float = Field(gt=0, le=100)
    preparation_time_min: float = Field(ge=0, le=180)
    rider_rating: float = Field(ge=0, le=5)
    active_orders: int = Field(ge=0, le=100)
    weather: Literal["Clear", "Cloudy", "Rainy"]
    traffic_level: Literal["Low", "Medium", "High"]
    vehicle_type: Literal["Motorcycle", "Scooter", "Bicycle"]
    city_zone: Literal["Urban", "Suburban", "Rural"]


@lru_cache(maxsize=1)
def load_bundle():
    model = joblib.load(MODEL)
    history = pd.read_csv(MODEL.parent / "history.csv")
    metrics = json.loads((MODEL.parent / "metrics.json").read_text())
    return model, history, metrics


def ready():
    try:
        return load_bundle()
    except Exception as exc:
        logging.exception("Could not load ETA artifacts")
        raise HTTPException(503, "Model or supporting files unavailable") from exc


@app.get("/health")
def health():
    ready()
    return {"status": "ok"}


@app.get("/version")
def version():
    return {
        "api_version": app.version,
        "commit_sha": os.getenv("GIT_SHA") or os.getenv("RENDER_GIT_COMMIT", "unknown"),
        "model_version": os.getenv("MODEL_VERSION", "unversioned"),
    }


@app.get("/evaluation")
def evaluation():
    return ready()[2]


def contributions(model, frame):
    estimator = model.named_steps["model"]
    if not isinstance(estimator, xgb.XGBRegressor):
        return None
    prep = model.named_steps["prep"]
    matrix = xgb.DMatrix(prep.transform(frame), nthread=1)
    values = estimator.get_booster().predict(matrix, pred_contribs=True)[0]
    grouped = {}
    for name, value in zip(prep.get_feature_names_out(), values[:-1]):
        label = name.split("__", 1)[1]
        field = next(
            (col for col in frame if label == col or label.startswith(col + "_")), label
        )
        grouped[field] = grouped.get(field, 0.0) + float(value)
    return {"base": float(values[-1]), "minutes": grouped}


@app.post("/predict")
def predict(order: Order):
    model, history, metrics = ready()
    timestamp = pd.Timestamp(order.order_timestamp).tz_localize(None)
    if timestamp < pd.Timestamp(metrics["history_cutoff"]):
        history = history.iloc[:0]
    frame = features(attach_history(pd.DataFrame([order.model_dump()]), history))
    prediction = max(0, float(model.predict(frame)[0]))
    radius = metrics["radius_80"]
    logging.info(
        "ETA model=%s history=%s",
        metrics["selected_model"],
        bool(frame.rider_history_count.iloc[0]),
    )
    return {
        "predicted_delivery_time_min": round(prediction, 2),
        "interval_80": [
            round(max(0, prediction - radius), 2),
            round(prediction + radius, 2),
        ]
        if radius is not None
        else None,
        "explanation": contributions(model, frame),
        "history_used": bool(frame.rider_history_count.iloc[0]),
    }
