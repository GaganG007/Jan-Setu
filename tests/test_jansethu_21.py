from datetime import date, timedelta

from fastapi.testclient import TestClient

from app import database
from app.main import SEED_SCHEMES, app
from app.services.eligibility import evaluate

client = TestClient(app)


def _sample_scheme():
    return {
        "id": "test-local-support-scheme",
        "name": "Test Local Support Scheme",
        "category": "student",
        "state": "All India",
        "audiences": ["student"],
        "description": "A test record used to validate the scheme editor.",
        "benefits": "Illustrative support description.",
        "criteria": [
            {"field": "age", "op": "gte", "value": 18, "label": "Applicant is at least 18"}
        ],
        "exclusions": [],
        "documents": ["Proof of identity"],
        "steps": ["Read the official notification"],
        "application_url": "https://example.gov.in/apply",
        "sources": [
            {
                "title": "Official test scheme page",
                "publisher": "Test Government Department",
                "url": "https://example.gov.in/scheme"
            }
        ],
        "translations": {}
    }


def _isolate_database(monkeypatch, tmp_path):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "jansethu-test.sqlite3")
    database.initialize_database(SEED_SCHEMES)


def test_eligibility_explanation_groups_matched_failed_and_missing_conditions():
    scheme = next(item for item in SEED_SCHEMES if item["id"] == "student-top-class-sc")
    result = evaluate(
        {
            "social_category": "General",
            "course_after_class12": True,
        },
        scheme,
    )
    explanation = result["explanation"]
    assert explanation["failed_count"] >= 1
    assert explanation["missing_count"] >= 1
    assert explanation["matched_count"] >= 1
    assert explanation["failed"]
    assert explanation["missing"]


def test_match_api_returns_separate_non_matching_schemes():
    response = client.post(
        "/api/match",
        json={
            "profile": {
                "state": "Karnataka",
                "occupation": "farmer",
                "landholding_farmer_family": False,
            }
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert "excluded_results" in payload
    assert "excluded_count" in payload
    assert any(
        item["scheme"]["id"] == "farmer-pm-kisan"
        for item in payload["excluded_results"]
    )


def test_readiness_api_returns_stable_checklist_items():
    response = client.post(
        "/api/readiness",
        json={"scheme_id": "student-top-class-sc"},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["document_items"]
    assert payload["step_items"]
    assert all(item["id"].startswith("student-top-class-sc:document:") for item in payload["document_items"])
    assert all(item["id"].startswith("student-top-class-sc:step:") for item in payload["step_items"])
    assert payload["review_due"] is False
    assert payload["translations"]["kn"]["documents"]
    assert payload["translations"]["hi"]["steps"]


def test_admin_can_create_edit_and_force_reverification(monkeypatch, tmp_path):
    _isolate_database(monkeypatch, tmp_path)
    auth = ("test-admin", "a-long-test-password")
    monkeypatch.setenv("JANSETHU_ADMIN_USERNAME", auth[0])
    monkeypatch.setenv("JANSETHU_ADMIN_PASSWORD", auth[1])

    scheme = _sample_scheme()
    created = client.post(
        "/api/admin/schemes",
        auth=auth,
        json={"scheme": scheme, "reviewer_note": "Added for a controlled test."},
    )
    assert created.status_code == 200
    assert created.json()["scheme"]["verification_status"] == "manual_review"

    verified = client.post(
        "/api/admin/schemes/test-local-support-scheme/verification",
        auth=auth,
        json={
            "status": "verified",
            "evidence_url": "https://example.gov.in/scheme",
            "reviewer_note": "Reviewed the official source and checked the documented eligibility criteria.",
        },
    )
    assert verified.status_code == 200
    assert verified.json()["scheme"]["verification_status"] == "verified"

    edited_scheme = dict(scheme)
    edited_scheme["description"] = "Updated description that now requires a new source review."
    edited = client.put(
        "/api/admin/schemes/test-local-support-scheme",
        auth=auth,
        json={"scheme": edited_scheme, "reviewer_note": "Updated description; verify source wording."},
    )
    assert edited.status_code == 200
    assert edited.json()["scheme"]["verification_status"] == "manual_review"
    assert edited.json()["scheme"]["last_verified"] is None

    audit = client.get("/api/admin/audit", auth=auth)
    assert audit.status_code == 200
    update_event = next(
        event for event in audit.json()["events"]
        if event["action"] == "scheme_record_updated_reverification_required"
    )
    assert update_event["old_value"]["sources"][0]["url"] == "https://example.gov.in/scheme"
    assert update_event["new_value"]["sources"][0]["url"] == "https://example.gov.in/scheme"


def test_admin_rejects_http_source_urls(monkeypatch, tmp_path):
    _isolate_database(monkeypatch, tmp_path)
    auth = ("test-admin", "a-long-test-password")
    monkeypatch.setenv("JANSETHU_ADMIN_USERNAME", auth[0])
    monkeypatch.setenv("JANSETHU_ADMIN_PASSWORD", auth[1])
    scheme = _sample_scheme()
    scheme["sources"][0]["url"] = "http://example.gov.in/scheme"
    response = client.post("/api/admin/schemes", auth=auth, json={"scheme": scheme})
    assert response.status_code == 422
    assert "HTTPS" in response.json()["detail"]


def test_verified_record_requires_review_after_ninety_days(monkeypatch, tmp_path):
    _isolate_database(monkeypatch, tmp_path)
    stale_date = (date.today() - timedelta(days=91)).isoformat()
    with database.connect() as db:
        db.execute(
            "UPDATE schemes SET last_verified=? WHERE scheme_id=?",
            (stale_date, "student-top-class-sc"),
        )
    scheme = database.get_scheme("student-top-class-sc")
    assert scheme is not None
    assert scheme["stored_verification_status"] == "verified"
    assert scheme["verification_status"] == "manual_review"
    assert scheme["review_due"] is True


def test_admin_rejects_cross_site_origin(monkeypatch):
    auth = ("test-admin", "a-long-test-password")
    monkeypatch.setenv("JANSETHU_ADMIN_USERNAME", auth[0])
    monkeypatch.setenv("JANSETHU_ADMIN_PASSWORD", auth[1])
    response = client.get(
        "/api/admin/schemes",
        auth=auth,
        headers={"Origin": "https://attacker.invalid", "Host": "testserver"},
    )
    assert response.status_code == 403
