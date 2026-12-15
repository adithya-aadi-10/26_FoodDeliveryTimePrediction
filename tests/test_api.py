"""Contract and error-handling coverage for production API endpoints."""
from fastapi.testclient import TestClient
from backend.main import app, MODEL

client = TestClient(app)


def order(**updates):
    base = dict(order_timestamp="2026-06-01T19:00:00+00:00",distance_km=5,
                preparation_time_min=12,rider_rating=4.5,active_orders=2,
                weather="Rainy",traffic_level="High",vehicle_type="Scooter",
                city_zone="Urban")
    base.update(updates)
    return base


def test_invalid_order():
    assert client.post("/predict", json={"distance_km": -1}).status_code == 422
    assert client.post("/predict", json=order(weather="Storm", rider_id=-4)).status_code == 422
    assert client.post("/predict", json=order(order_timestamp="not-a-date")).status_code == 422


def test_version_and_docs():
    r = client.get("/version")
    assert r.status_code == 200
    assert {"commit_sha","model_version","model_training_rows","data_source"} <= r.json().keys()
    assert client.get("/openapi.json").status_code == 200


def test_batch_limits():
    assert client.post("/predict/batch", json={"orders":[]}).status_code == 422
    assert client.post("/predict/batch", json={"orders":[order()] * 501}).status_code == 422


def test_cors_for_public_dashboard():
    r = client.options("/predict", headers={
        "Origin":"https://food-delivery-time-ui-26.onrender.com",
        "Access-Control-Request-Method":"POST",
        "Access-Control-Request-Headers":"content-type"
    })
    assert r.status_code == 200
    assert r.headers["access-control-allow-origin"] == "https://food-delivery-time-ui-26.onrender.com"


def test_batch_and_insights():
    if not MODEL.exists():
        return
    response = client.post("/predict/batch",json={
        "orders":[order(order_id="x001",rider_id=1),
                  order(order_id="x002",rider_id=None,weather="Clear")]
    })
    assert response.status_code == 200, response.text
    data = response.json()
    assert [r["order_id"] for r in data["predictions"]] == ["x001","x002"]
    assert all(r["predicted_delivery_time_min"] > 0 for r in data["predictions"])
    summary = client.get("/insights")
    assert summary.status_code == 200
    assert summary.json()["data_source"] == "synthetic"
