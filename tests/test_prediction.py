from fastapi.testclient import TestClient
from backend.main import app, MODEL
import pytest


@pytest.mark.skipif(not MODEL.exists(), reason="Train model first")
def test_prediction():
    payload = dict(
        order_timestamp="2026-06-01T19:00:00",
        distance_km=5,
        preparation_time_min=12,
        rider_rating=4.5,
        active_orders=2,
        weather="Rainy",
        traffic_level="High",
        vehicle_type="Scooter",
        city_zone="Urban",
    )
    client = TestClient(app)
    assert client.get("/health").status_code == 200
    r = client.post("/predict", json=payload)
    assert r.status_code == 200
    assert r.json()["predicted_delivery_time_min"] > 0
    result = r.json()
    assert not result["history_used"]
    if result["interval_80"]:
        low, high = result["interval_80"]
        assert low <= result["predicted_delivery_time_min"] <= high
    if result["explanation"]:
        explanation = result["explanation"]
        total = explanation["base"] + sum(explanation["minutes"].values())
        assert total == pytest.approx(result["predicted_delivery_time_min"], abs=0.01)
    assert "festival" in client.get("/evaluation").json()["slices"]
