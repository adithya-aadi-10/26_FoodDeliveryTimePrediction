import os
from pathlib import Path
from datetime import datetime
from functools import lru_cache
from typing import Literal
import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from ml.train import features
from ml.history import attach_history

app=FastAPI(title="Food Delivery Intelligence",version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://food-delivery-time-ui-26.onrender.com", "http://localhost:5173"],
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type"],
)
MODEL=Path(os.getenv("MODEL_PATH","models/model.joblib"))

class Order(BaseModel):
    rider_id: int | None = Field(default=None,gt=0)
    order_timestamp: datetime
    distance_km: float=Field(gt=0,le=100)
    preparation_time_min: float=Field(ge=0,le=180)
    rider_rating: float=Field(ge=0,le=5)
    active_orders: int=Field(ge=0,le=100)
    weather: Literal["Clear","Cloudy","Rainy"]
    traffic_level: Literal["Low","Medium","High"]
    vehicle_type: Literal["Motorcycle","Scooter","Bicycle"]
    city_zone: Literal["Urban","Suburban","Rural"]

@lru_cache(maxsize=1)
def load_model():
    return joblib.load(MODEL)

@app.get("/health")
def health():
    try:
        load_model()
    except Exception:
        raise HTTPException(503,"Model unavailable")
    return {"status":"ok"}

@app.get("/version")
def version():
    return {"api_version":app.version,"commit_sha":os.getenv("GIT_SHA","unknown"),"model_version":os.getenv("MODEL_VERSION","unversioned")}

@app.post("/predict")
def predict(order:Order):
    try:
        model=load_model()
    except Exception:
        raise HTTPException(503,"Model unavailable")
    history=pd.read_csv(MODEL.parent/"history.csv")
    if order.rider_id is None:
        history=history.iloc[:0]
    x=features(attach_history(pd.DataFrame([order.model_dump()]),history))
    return {"predicted_delivery_time_min":round(max(0,float(model.predict(x)[0])),2)}
