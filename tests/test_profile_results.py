from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_farmer_results_exclude_student_schemes():
    response = client.post("/api/match", json={"profile": {
        "state": "Karnataka", "occupation": "farmer"
    }})
    assert response.status_code == 200
    ids = {item["scheme"]["id"] for item in response.json()["results"]}
    assert "farmer-pm-kisan" in ids
    assert "student-top-class-sc" not in ids
    assert "student-maha-rajarshi-ebc" not in ids
    assert "farmer-telangana-rythu-bharosa" not in ids

def test_student_results_exclude_other_occupations_and_states():
    response = client.post("/api/match", json={"profile": {
        "state": "Karnataka", "occupation": "student"
    }})
    assert response.status_code == 200
    ids = {item["scheme"]["id"] for item in response.json()["results"]}
    assert "student-top-class-sc" in ids
    assert "farmer-pm-kisan" not in ids
    assert "student-maha-rajarshi-ebc" not in ids

def test_telangana_farmer_can_see_telangana_state_scheme():
    response = client.post("/api/match", json={"profile": {
        "state": "Telangana", "occupation": "farmer"
    }})
    assert response.status_code == 200
    ids = {item["scheme"]["id"] for item in response.json()["results"]}
    assert "farmer-telangana-rythu-bharosa" in ids

def test_readiness_endpoint_returns_source_documents_and_steps():
    response = client.post("/api/readiness", json={"scheme_id": "student-top-class-sc"})
    assert response.status_code == 200
    payload = response.json()
    assert payload["documents"]
    assert payload["steps"]
    assert payload["sources"]

def test_assistant_responds_with_sources_when_scheme_is_named():
    response = client.post("/api/assistant", json={"query": "PM-KISAN farmer income support", "language": "en"})
    assert response.status_code == 200
    assert response.json()["answer"]
    assert response.json()["sources"]
