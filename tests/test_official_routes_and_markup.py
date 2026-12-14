from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_schemes_heading_renders_safe_emphasis_markup():
    response = client.get("/schemes")
    assert response.status_code == 200
    assert "<h1>Find support that may <em>fit your situation.</em></h1>" in response.text
    assert "&lt;em&gt;" not in response.text


def test_official_routes_api_exposes_central_and_karnataka_shortcuts():
    response = client.get("/api/v3/official-routes", params={"region": "karnataka"})
    assert response.status_code == 200
    records = response.json()["records"]
    titles = {record["title"] for record in records}
    assert "Driving Licence" in titles
    assert "Aadhaar Enrolment and Updates" in titles
    assert "PAN Application and Corrections" in titles
    assert "Karnataka Citizen Services (Seva One)" in titles
    assert all("aliases" not in record for record in records)


def test_official_routes_reject_unknown_region():
    response = client.get("/api/v3/official-routes", params={"region": "not-a-state"})
    assert response.status_code == 422
