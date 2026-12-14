from fastapi.testclient import TestClient

from app.main import app
from app.services import national_assistant

client = TestClient(app)


def test_application_manager_page_and_record_action_are_available():
    page = client.get("/applications")
    assert page.status_code == 200
    assert 'id="applications-app"' in page.text
    assert 'href="/applications"' in page.text
    assert 'id="lang"' in page.text
    assert 'value="kn"' in page.text
    assert 'value="hi"' in page.text

    guide = client.get("/document/driving-licence")
    assert guide.status_code == 200
    assert 'id="save-to-applications"' in guide.text
    assert 'data-record-id="driving-licence"' in guide.text


def test_common_karnataka_services_have_separate_scoped_guides():
    response = client.get("/api/v3/official-routes", params={"region": "karnataka"})
    assert response.status_code == 200
    records = {item["id"]: item for item in response.json()["records"]}

    required = {
        "karnataka-income-certificate",
        "karnataka-caste-certificate",
        "karnataka-residence-certificate",
        "karnataka-birth-certificate",
        "karnataka-death-certificate",
        "karnataka-ration-card-services",
        "learner-driving-licence",
        "new-driving-licence",
        "driving-licence-renewal-duplicate",
    }
    assert required.issubset(records)

    for record_id in required:
        detail = client.get("/api/v3/catalog/" + record_id)
        assert detail.status_code == 200
        data = detail.json()
        assert data["last_verified"] == "2026-12-14"
        assert data["sources"]
        assert all(source["url"].startswith("https://") for source in data["sources"])
        assert data["guide_status"] == "official_portal_route_only"

    for record_id in (
        "karnataka-income-certificate",
        "karnataka-caste-certificate",
        "karnataka-residence-certificate",
        "karnataka-birth-certificate",
        "karnataka-death-certificate",
        "karnataka-ration-card-services",
    ):
        assert records[record_id]["region_id"] == "karnataka"
        assert records[record_id]["scope"] == "state"


def test_specific_certificate_route_wins_over_general_karnataka_directory(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setattr(national_assistant, "verified_national_records", lambda **kwargs: [])

    result = national_assistant.answer_national_question(
        "How do I apply for an income certificate in Karnataka?"
    )

    assert result["mode"] == "official_portal_route"
    assert result["records"][0]["id"] == "karnataka-income-certificate"


def test_driving_licence_assistant_asks_for_state_when_missing(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setattr(national_assistant, "verified_national_records", lambda **kwargs: [])

    result = national_assistant.answer_national_question(
        "How do I apply for a learner driving licence?"
    )

    assert result["mode"] == "clarification"
    assert result["needs_clarification"] is True
    assert "State/UT" in result["answer"]
    assert any(option["id"] == "karnataka" for option in result["region_options"])


def test_application_manager_javascript_contains_independent_local_journeys():
    from pathlib import Path

    source = Path("app/static/applications.js").read_text(encoding="utf-8")
    assert 'KEY = "jansetu:application-journeys:v1"' in source
    assert "function makeId()" in source
    assert "function update(id, patch)" in source
    assert "completedDocuments" in source
    assert "completedSteps" in source
    assert "localStorage.setItem(KEY" in source
