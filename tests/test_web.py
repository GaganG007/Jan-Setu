from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_homepage_loads():
    response = client.get("/")
    assert response.status_code == 200
    assert "JanSethu" in response.text

def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_scheme_catalogue():
    response = client.get("/api/schemes")
    assert response.status_code == 200
    assert len(response.json()["schemes"]) >= 4

def test_profile_matching_endpoint():
    response = client.post("/api/match", json={"profile": {
        "age": 19,
        "state": "Karnataka",
        "occupation": "student",
        "education": "Undergraduate"
    }})
    assert response.status_code == 200
    assert response.json()["results"]
