from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_farmer_api_hides_student_schemes():
    response = client.post("/api/match", json={"profile": {
        "state": "Karnataka",
        "occupation": "farmer",
        "cultivable_land": "yes"
    }})
    assert response.status_code == 200
    ids = {item["scheme"]["id"] for item in response.json()["results"]}
    assert ids == {"central-pmkisan"}

def test_student_api_hides_other_states_and_farmer_schemes():
    response = client.post("/api/match", json={"profile": {
        "state": "Karnataka",
        "occupation": "student"
    }})
    assert response.status_code == 200
    ids = {item["scheme"]["id"] for item in response.json()["results"]}
    assert "central-pmkisan" not in ids
    assert "mah-mahadbt" not in ids
    assert "hp-nsp" not in ids
    assert "kar-ssp" in ids

def test_farmer_without_land_details_gets_only_relevant_scheme_needing_information():
    response = client.post("/api/match", json={"profile": {
        "state": "Maharashtra",
        "occupation": "farmer"
    }})
    assert response.status_code == 200
    items = response.json()["results"]
    assert len(items) == 1
    assert items[0]["scheme"]["id"] == "central-pmkisan"
    assert items[0]["eligibility"]["status"] == "needs_information"
