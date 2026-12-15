"""Versioned, validated delivery ETA inference API (synthetic demonstration)."""
import hashlib
import json
import logging
import os
import xgboost as xgb
import time
from datetime import datetime
from functools import lru_cache
from pathlib import Path
from typing import Literal

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, ConfigDict

from ml.history import attach_history
from ml.train import features
from ml.evaluation import risk_group

log = logging.getLogger("routeiq")
logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"))
app = FastAPI(
    title="RouteIQ — Food Delivery Intelligence API",
    version="1.0.0",
    description="Synthetic-data ETA regression with point-in-time rider history, "
                "batch inference, model metadata and explainability."
)
frontend_origins = [
    origin.strip() for origin in
    os.getenv("FRONTEND_ORIGINS", "https://food-delivery-time-ui-26.onrender.com,http://localhost:5173").split(",")
    if origin.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=frontend_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type"],
)
MODEL = Path(os.getenv("MODEL_PATH", "models/model.joblib"))
MAX_BATCH = int(os.getenv("MAX_BATCH_SIZE", "500"))


class Order(BaseModel):
    model_config = ConfigDict(extra="forbid")
    order_id: str | None = Field(default=None, max_length=120)
    rider_id: int | None = Field(default=None, gt=0)
    order_timestamp: datetime  # Pydantic validates ISO datetime on input.
    distance_km: float = Field(gt=0, le=100)
    preparation_time_min: float = Field(ge=0, le=180)
    rider_rating: float = Field(ge=0, le=5)
    active_orders: int = Field(ge=0, le=100)
    weather: Literal["Clear", "Cloudy", "Rainy"]
    traffic_level: Literal["Low", "Medium", "High"]
    vehicle_type: Literal["Motorcycle", "Scooter", "Bicycle"]
    city_zone: Literal["Urban", "Suburban", "Rural"]


class PredictionBatch(BaseModel):
    orders: list[Order] = Field(min_length=1, max_length=500)


@lru_cache(maxsize=1)
def load_bundle():
    model = joblib.load(MODEL)
    history = pd.read_csv(MODEL.parent / "history.csv")
    if "completed_at" not in history:
        raise ValueError("Rider history requires regeneration with the rolling-window trainer")
    metrics = model_metrics()
    return model, history, metrics


def ready():
    try:
        return load_bundle()
    except Exception as exc:
        logging.exception("Could not load ETA artifacts")
        raise HTTPException(503, "Model or supporting files unavailable") from exc



@lru_cache(maxsize=1)
def model_metrics():
    path = MODEL.parent / "metrics.json"
    return json.loads(path.read_text()) if path.exists() else {}


@lru_cache(maxsize=1)
def model_sha():
    digest = hashlib.sha256()
    with MODEL.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()[:16]


def model_version():
    info = model_metrics()
    return f"{info.get('selected_model', 'unknown')}-synthetic-{info.get('training_rows', '?')}-sha{model_sha()}"


def score(orders):
    started = time.monotonic()
    model, history, metrics = ready()
    frame = pd.DataFrame([order.model_dump() for order in orders])
    try:
        timestamps = pd.to_datetime(frame["order_timestamp"], utc=True)
        frame["order_timestamp"] = timestamps.dt.tz_localize(None)
        inputs = features(attach_history(frame, history))
        values = model.predict(inputs)
    except (ValueError, KeyError, TypeError) as exc:
        raise HTTPException(422, "Could not process supplied order data") from exc
    log.info("Scored %d orders in %.3f seconds", len(orders), time.monotonic()-started)
    return [max(0, float(v)) for v in values], inputs


def predict_many(orders):
    """Return rounded ETAs for the batch API and CSV scoring."""
    values, _ = score(orders)
    return [round(value, 2) for value in values]


@app.get("/health", summary="Readiness: model and history loaded")
def health():
    ready()
    return {"status": "ok"}


@app.get("/version", summary="Source commit and actual model artifact version")
def version():
    try:
        selected = model_version()
    except Exception:
        selected = "unavailable"
    return {
        "api_version": app.version,
        "commit_sha": os.getenv("RENDER_GIT_COMMIT") or os.getenv("GIT_SHA") or os.getenv("GIT_COMMIT_SHA") or "unknown",
        "model_version": selected,
        "model_training_rows": model_metrics().get("training_rows"),
        "data_source": "synthetic"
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
    values, frame = score([order])
    model, _, metrics = ready()
    prediction = values[0]
    group = metrics.get("calibration_groups", {}).get(risk_group(frame).iloc[0], {})
    radius = group.get("radius", metrics.get("radius_80"))
    logging.info(
        "ETA model=%s history=%s",
        metrics["selected_model"],
        bool(frame.rider_history_count.iloc[0]),
    )
    return {
        "predicted_delivery_time_min": round(prediction, 2),
        "similar_orders_late_over_5": group.get("late_over_5"),
        "calibration_count": group.get("count"),
        "interval_80": [
            round(max(0, prediction - radius), 2),
            round(prediction + radius, 2),
        ]
        if radius is not None
        else None,
        "explanation": contributions(model, frame),
        "history_used": bool(frame.rider_history_count.iloc[0]),
    }


@app.post("/predict/batch", summary="Score up to 500 orders in one request")
def predict_batch(batch: PredictionBatch):
    if len(batch.orders) > MAX_BATCH:
        raise HTTPException(422, f"Batch limit is {MAX_BATCH} orders")
    values = predict_many(batch.orders)
    return {
        "count": len(values),
        "model_version": model_version(),
        "data_source": "synthetic",
        "predictions": [
            {"order_id": item.order_id or f"row_{index+1}",
             "predicted_delivery_time_min": value}
            for index, (item, value) in enumerate(zip(batch.orders, values))
        ]
    }


@lru_cache(maxsize=1)
def explainability_summary():
    results = Path(os.getenv("REPORTS_PATH", "reports"))
    metrics = model_metrics()
    drivers, segments = [], []
    if (results / "feature_importance.csv").exists():
        data = pd.read_csv(results / "feature_importance.csv")
        for row in data.head(15).itertuples(index=False):
            drivers.append({
                "feature": str(row.feature),
                "mae_increase_min": round(float(row.mae_increase_min), 5),
                "std": round(float(row.std), 5)
            })
    if (results / "segment_errors.csv").exists():
        data = pd.read_csv(results / "segment_errors.csv")
        data = data[data["count"] >= 30].sort_values("mae", ascending=False).head(8)
        for row in data.itertuples(index=False):
            segments.append({
                "dataset": str(row.dataset), "feature": str(row.feature),
                "segment": str(row.segment), "mae": round(float(row.mae), 4),
                "count": int(row.count)
            })
    operations = (results / "operations.md")
    return {
        "model_version": model_version(),
        "data_source": "synthetic",
        "metrics": metrics,
        "feature_importance_method": "Permutation importance on validation data; MAE increase on feature shuffle",
        "feature_importance": drivers,
        "largest_error_segments": segments,
        "operations_report": operations.read_text() if operations.exists() else "Not generated",
        "limitations": [
            "Synthetic demonstration only; no real delivery observations.",
            "Model importance is descriptive, not a causal explanation.",
            "The deployed 20k-record demo model differs from the 500k-record offline evaluation.",
            "Rider history comes from frozen completed training orders, not a live database."
        ]
    }


@app.get("/insights", summary="Actual model diagnostics and operational report")
def insights():
    return explainability_summary()
