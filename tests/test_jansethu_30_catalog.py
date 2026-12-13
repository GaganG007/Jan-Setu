from fastapi.testclient import TestClient

from app import database
from app.main import SEED_SCHEMES, app
from app.services.national_catalog import initialize_national_catalog, list_regions

client = TestClient(app)


def _isolate_catalog_db(monkeypatch, tmp_path):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "jansethu-national-test.sqlite3")
    database.initialize_database(SEED_SCHEMES)
    initialize_national_catalog()


def _service_record():
    return {
        "id": "karnataka-income-certificate-service",
        "record_type": "service",
        "scope": "state",
        "region_id": "karnataka",
        "category": "certificates",
        "title": "Income Certificate — Karnataka",
        "summary": "Official guidance for applying for an income certificate in Karnataka.",
        "department": "Relevant Karnataka state authority",
        "eligibility": ["Applicants who need an income certificate and meet the current state requirements."],
        "documents": ["Documents listed in the latest official Karnataka service instructions."],
        "steps": ["Read the official instructions.", "Apply through the authorised channel."],
        "official_url": "https://sevasindhu.karnataka.gov.in/",
        "application_url": "https://sevasindhu.karnataka.gov.in/",
        "sources": [{
            "title": "Karnataka official service portal",
            "publisher": "Government of Karnataka",
            "url": "https://sevasindhu.karnataka.gov.in/"
        }],
        "languages": ["en", "kn"],
        "tags": ["income", "certificate"]
    }


def test_regions_directory_covers_28_states_and_8_union_territories():
    regions = list_regions()
    assert sum(item["kind"] == "state" for item in regions) == 28
    assert sum(item["kind"] == "union_territory" for item in regions) == 8
    assert len(regions) == 37  # India + 28 States + 8 Union Territories


def test_public_catalog_only_returns_human_verified_records(monkeypatch, tmp_path):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    _isolate_catalog_db(monkeypatch, tmp_path)
    auth = ("catalog-admin", "a-long-test-password")
    monkeypatch.setenv("JANSETHU_ADMIN_USERNAME", auth[0])
    monkeypatch.setenv("JANSETHU_ADMIN_PASSWORD", auth[1])

    created = client.post(
        "/api/admin/v3/catalog",
        auth=auth,
        json={"record": _service_record(), "reviewer_note": "Initial service record."},
    )
    assert created.status_code == 200
    assert created.json()["record"]["status"] == "needs_review"

    hidden = client.get("/api/v3/catalog", params={"type": "service", "region": "karnataka"})
    assert hidden.status_code == 200
    assert hidden.json()["total"] == 0

    verified = client.post(
        "/api/admin/v3/catalog/karnataka-income-certificate-service/verification",
        auth=auth,
        json={
            "status": "verified",
            "evidence_url": "https://sevasindhu.karnataka.gov.in/",
            "reviewer_note": "Checked official service instructions and confirmed the linked authority source.",
        },
    )
    assert verified.status_code == 200
    assert verified.json()["record"]["status"] == "verified"

    visible = client.get("/api/v3/catalog", params={"type": "service", "region": "karnataka"})
    assert visible.status_code == 200
    assert visible.json()["total"] == 1
    assert visible.json()["records"][0]["id"] == "karnataka-income-certificate-service"


    assistant = client.post(
        "/api/v3/assistant",
        json={"query": "How do I apply for an income certificate?", "region_id": "karnataka"},
    )
    assert assistant.status_code == 200
    assistant_payload = assistant.json()
    assert assistant_payload["needs_clarification"] is False
    assert "Documents:" in assistant_payload["answer"]
    assert "Application steps:" in assistant_payload["answer"]
    assert assistant_payload["sources"]


def test_national_catalog_rejects_non_https_sources(monkeypatch, tmp_path):
    _isolate_catalog_db(monkeypatch, tmp_path)
    auth = ("catalog-admin", "a-long-test-password")
    monkeypatch.setenv("JANSETHU_ADMIN_USERNAME", auth[0])
    monkeypatch.setenv("JANSETHU_ADMIN_PASSWORD", auth[1])
    record = _service_record()
    record["sources"][0]["url"] = "http://sevasindhu.karnataka.gov.in/"
    response = client.post(
        "/api/admin/v3/catalog",
        auth=auth,
        json={"record": record},
    )
    assert response.status_code == 422
    assert "HTTPS" in response.json()["detail"]


def test_national_catalog_sources_and_coverage_endpoints():
    sources = client.get("/api/v3/sources")
    assert sources.status_code == 200
    source_ids = {item["id"] for item in sources.json()["sources"]}
    assert {"myscheme", "umang", "india-gov-services", "data-gov-in"} <= source_ids

    coverage = client.get("/api/v3/coverage")
    assert coverage.status_code == 200
    assert coverage.json()["states_total"] == 28
    assert coverage.json()["union_territories_total"] == 8


def test_national_assistant_asks_for_region_before_state_specific_guidance(monkeypatch, tmp_path):
    _isolate_catalog_db(monkeypatch, tmp_path)
    from app.services.national_catalog import validate_national_record, save_national_record, verify_national_record

    record = validate_national_record(_service_record())
    save_national_record(record, "test-admin", "Added state-specific test service.")
    verify_national_record(
        "karnataka-income-certificate-service",
        "verified",
        "test-admin",
        "Verified against the official service portal and checked current source details.",
        "https://sevasindhu.karnataka.gov.in/",
    )
    response = client.post(
        "/api/v3/assistant",
        json={"query": "How do I apply for an income certificate?"},
    )
    assert response.status_code == 200
    assert response.json()["needs_clarification"] is True
    assert "Karnataka" in response.json()["clarification_question"]


def test_national_import_rejects_invalid_field_mapping(monkeypatch, tmp_path):
    _isolate_catalog_db(monkeypatch, tmp_path)
    auth = ("catalog-admin", "a-long-test-password")
    monkeypatch.setenv("JANSETHU_ADMIN_USERNAME", auth[0])
    monkeypatch.setenv("JANSETHU_ADMIN_PASSWORD", auth[1])
    response = client.post(
        "/api/admin/v3/ingest",
        auth=auth,
        json={
            "source_id": "invalid-mapping-test",
            "mapping": ["not", "an", "object"],
            "records": [],
        },
    )
    assert response.status_code == 422
    assert "mapping must be an object" in response.json()["detail"]
