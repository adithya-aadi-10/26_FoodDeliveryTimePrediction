from fastapi.testclient import TestClient
from backend.main import app
client=TestClient(app)

def test_invalid_order():
    assert client.post("/predict",json={"distance_km":-1}).status_code==422

def test_version():
    assert "commit_sha" in client.get("/version").json()
