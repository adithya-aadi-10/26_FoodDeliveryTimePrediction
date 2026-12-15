"""Versioned, validated delivery ETA inference API (synthetic demonstration)."""
import hashlib
import json
import logging
import os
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
def load_model():
    return joblib.load(MODEL)


@lru_cache(maxsize=1)
def load_history():
    path = MODEL.parent / "history.csv"
    if not path.exists():
        raise FileNotFoundError("Frozen rider feature history is missing")
    return pd.read_csv(path)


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


def predict_many(orders):
    started = time.monotonic()
    try:
        model, history = load_model(), load_history()
    except (OSError, FileNotFoundError, ValueError, EOFError) as error:
        log.error("model artifacts unavailable: %s", type(error).__name__)
        raise HTTPException(503, "Prediction model or feature history unavailable")
    frame = pd.DataFrame([order.model_dump() for order in orders])
    try:
        if frame["order_timestamp"].isna().any():
            raise ValueError("order_timestamp cannot be null")
        frame["order_timestamp"] = pd.to_datetime(frame["order_timestamp"], errors="raise", utc=True)
        historical = attach_history(frame, history)
        values = model.predict(features(historical))
        predictions = [round(max(0.0, float(value)), 2) for value in values]
    except (ValueError, KeyError, TypeError) as error:
        log.warning("invalid prediction inputs: %s", type(error).__name__)
        raise HTTPException(422, "Could not engineer features from supplied order data")
    log.info("completed %d prediction(s) in %0.3f sec", len(predictions), time.monotonic() - started)
    return predictions


@app.get("/health", summary="Readiness: model and history loaded")
def health():
    try:
        load_model()
        load_history()
    except Exception as error:
        log.error("health check failed: %s", type(error).__name__)
        raise HTTPException(503, "Prediction artifacts not ready")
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


@app.post("/predict", summary="Predict one food-order delivery ETA")
def predict(order: Order):
    result = predict_many([order])[0]
    return {"predicted_delivery_time_min": result}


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
