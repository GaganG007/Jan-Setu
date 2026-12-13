import json

from fastapi.testclient import TestClient

from app import database
from app.main import SEED_SCHEMES, app
from app.services.national_catalog import (
    expire_stale_national_records,
    initialize_national_catalog,
    search_national_catalog,
    save_national_record,
    validate_national_record,
    verify_national_record,
)
from app.services.national_ingestion import (
    initialize_ingestion,
    normalize_import_record,
    parse_import_content,
)

client = TestClient(app)


def isolate_db(monkeypatch, tmp_path):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "jansethu-3-hardening.sqlite3")
    database.initialize_database(SEED_SCHEMES)
    initialize_national_catalog()
    initialize_ingestion()


def district_service(record_id="karnataka-income-tumakuru-test", district_id="tumakuru", district_name="Tumakuru"):
    return {
        "id": record_id,
        "record_type": "service",
        "scope": "district",
        "region_id": "karnataka",
        "district_id": district_id,
        "district_name": district_name,
        "category": "certificates",
        "title": "Income Certificate — " + district_name,
        "summary": "Official guidance for applying for an income certificate in " + district_name + ".",
        "department": "District Administration, Government of Karnataka",
        "eligibility": ["Applicants who meet the requirements currently stated by the issuing authority."],
        "documents": ["Income proof", "Address proof", "Identity proof"],
        "steps": ["Open the authorised service portal.", "Submit the application and requested documents."],
        "official_url": "https://district.karnataka.gov.in/income-certificate/",
        "application_url": "https://sevasindhu.karnataka.gov.in/",
        "sources": [{
            "title": "Official district service page",
            "publisher": "Government of Karnataka",
            "url": "https://district.karnataka.gov.in/income-certificate/"
        }],
        "tags": ["income certificate", "certificate", "income"],
        "languages": ["en"],
    }


def add_and_verify(record, actor="test-reviewer"):
    saved = save_national_record(validate_national_record(record), actor, "Initial import for automated verification tests.")
    verified = verify_national_record(
        record_id=saved["id"],
        status="verified",
        actor=actor,
        reviewer_note="Reviewed the issuing department's official page and cross-checked the application guidance.",
        evidence_url=record["sources"][0]["url"],
    )
    return verified


def test_json_and_csv_import_parsing():
    json_rows = parse_import_content('{"records":[{"id":"a"},{"id":"b"}]}', "json")
    assert len(json_rows) == 2
    csv_rows = parse_import_content("id,title\na,Scheme A\nb,Scheme B\n", "csv")
    assert csv_rows == [{"id": "a", "title": "Scheme A"}, {"id": "b", "title": "Scheme B"}]


def test_import_normalises_human_state_names_and_never_preserves_verified_status():
    raw = district_service()
    raw["region_id"] = "Karnataka"
    raw["status"] = "verified"
    record = normalize_import_record(
        raw,
        mapping={},
        defaults={},
        source={
            "title": "Official import source",
            "publisher": "Government of Karnataka",
            "url": "https://karnataka.gov.in/catalogue/",
        },
        source_id="official-karnataka",
    )
    assert record["region_id"] == "karnataka"
    assert record["scope"] == "district"
    assert record["status"] == "needs_review"
    assert record["last_verified"] is None
    assert len(record["sources"]) == 2


def test_ingestion_preview_commit_duplicate_and_publication_gate(monkeypatch, tmp_path):
    isolate_db(monkeypatch, tmp_path)
    auth = ("catalog-admin", "test-only-long-password")
    monkeypatch.setenv("JANSETHU_ADMIN_USERNAME", auth[0])
    monkeypatch.setenv("JANSETHU_ADMIN_PASSWORD", auth[1])
    record = district_service(record_id="imported-income-certificate-tumakuru")

    payload = {
        "source_id": "tumakuru-official-import",
        "format": "json",
        "records": [record],
        "source": {
            "title": "District service directory import",
            "publisher": "Tumakuru District Administration",
            "url": "https://tumkur.nic.in/en/service/",
        },
        "mapping": {},
        "defaults": {},
        "dry_run": True,
    }
    preview = client.post("/api/admin/v3/ingest", auth=auth, json=payload)
    assert preview.status_code == 200
    assert preview.json()["valid"] == 1
    assert preview.json()["committed"] == 0
    assert preview.json()["status"] == "preview"

    hidden_before_commit = client.get(
        "/api/v3/catalog",
        params={"type": "service", "region": "karnataka", "district": "tumakuru", "q": "income"},
    )
    assert hidden_before_commit.status_code == 200
    assert hidden_before_commit.json()["total"] == 0

    payload["dry_run"] = False
    committed = client.post("/api/admin/v3/ingest", auth=auth, json=payload)
    assert committed.status_code == 200
    assert committed.json()["committed"] == 1

    hidden_until_reviewed = client.get(
        "/api/v3/catalog",
        params={"type": "service", "region": "karnataka", "district": "tumakuru", "q": "income"},
    )
    assert hidden_until_reviewed.status_code == 200
    assert hidden_until_reviewed.json()["total"] == 0

    duplicate = client.post("/api/admin/v3/ingest", auth=auth, json={**payload, "dry_run": True})
    assert duplicate.status_code == 200
    assert duplicate.json()["duplicates"]
    assert duplicate.json()["valid"] == 0

    admin_records = client.get(
        "/api/admin/v3/catalog?type=service&status=needs_review",
        auth=auth,
    )
    assert admin_records.status_code == 200
    assert any(item["id"] == "imported-income-certificate-tumakuru" for item in admin_records.json()["records"])


def test_verification_rejects_unrelated_evidence_domain(monkeypatch, tmp_path):
    isolate_db(monkeypatch, tmp_path)
    record = district_service(record_id="untrusted-evidence-test")
    saved = save_national_record(validate_national_record(record), "admin", "Added record for evidence validation.")
    # The validation raises before changing the row; assert that unlisted, non-government
    # evidence cannot be used to publish an imported record.
    from pytest import raises
    with raises(ValueError, match="official government domain"):
        verify_national_record(
            saved["id"],
            "verified",
            "admin",
            "Reviewed the official page but evidence link was changed for this negative test.",
            "https://not-government.example/evidence",
        )


def test_verified_record_expires_after_freshness_window(monkeypatch, tmp_path):
    isolate_db(monkeypatch, tmp_path)
    record = district_service(record_id="stale-record-test")
    add_and_verify(record)
    with database.connect() as db:
        row = db.execute(
            "SELECT data_json FROM national_catalog_records WHERE record_id=?",
            (record["id"],),
        ).fetchone()
        data = json.loads(row["data_json"])
        data["last_verified"] = "2026-01-01"
        db.execute(
            "UPDATE national_catalog_records SET last_verified=?, data_json=? WHERE record_id=?",
            ("2026-01-01", json.dumps(data), record["id"]),
        )
    expired = expire_stale_national_records(review_after_days=90)
    assert expired == 1
    assert search_national_catalog(
        record_type="service",
        region_id="karnataka",
        district_id="tumakuru",
        query="income",
    )["total"] == 0


def test_assistant_requires_district_for_district_only_instructions(monkeypatch, tmp_path):
    isolate_db(monkeypatch, tmp_path)
    add_and_verify(district_service(record_id="tumakuru-income-test"))
    add_and_verify(district_service(
        record_id="bidar-income-test",
        district_id="bidar",
        district_name="Bidar",
    ))
    from app.services.national_assistant import answer_national_question

    statewide = answer_national_question(
        "How do I apply for an income certificate?",
        region_id="karnataka",
    )
    assert statewide["needs_clarification"] is True
    assert {item["id"] for item in statewide["district_options"]} == {"tumakuru", "bidar"}

    district_answer = answer_national_question(
        "How do I apply for an income certificate?",
        region_id="karnataka",
        district_id="tumakuru",
    )
    assert district_answer["needs_clarification"] is False
    assert "Tumakuru" in district_answer["answer"]
    assert district_answer["sources"]


def test_assistant_can_infer_region_from_named_verified_district(monkeypatch, tmp_path):
    isolate_db(monkeypatch, tmp_path)
    add_and_verify(district_service(record_id="tumakuru-income-infer"))
    from app.services.national_assistant import answer_national_question

    result = answer_national_question("How do I apply in Tumakuru for an income certificate?")
    assert result["needs_clarification"] is False
    assert "Tumakuru" in result["answer"]



def test_bootstrapped_karnataka_demo_services_are_public_and_district_scoped():
    coverage = client.get("/api/v3/coverage")
    assert coverage.status_code == 200
    assert coverage.json()["states_total"] == 28
    assert coverage.json()["union_territories_total"] == 8
    assert coverage.json()["records_total"] >= 21

    tumakuru = client.get(
        "/api/v3/catalog",
        params={"type": "service", "region": "karnataka", "district": "tumakuru", "q": "income"},
    )
    assert tumakuru.status_code == 200
    assert any(record["id"] == "service-income-certificate-tumakuru" for record in tumakuru.json()["records"])

    bidar = client.get(
        "/api/v3/catalog",
        params={"type": "service", "region": "karnataka", "district": "bidar", "q": "income"},
    )
    assert bidar.status_code == 200
    assert any(record["id"] == "service-income-certificate-bidar" for record in bidar.json()["records"])

    from app.services.national_assistant import answer_national_question
    answer = answer_national_question(
        "How do I apply for an income certificate?",
        language="en",
        region_id="karnataka",
        district_id="tumakuru",
    )
    assert answer["needs_clarification"] is False
    assert any(record["id"] == "service-income-certificate-tumakuru" for record in answer["records"])
    assert all("tumkur.nic.in" in source["url"] for source in answer["sources"])



def test_lgd_district_import_requires_review_before_public_location_lookup(monkeypatch, tmp_path):
    isolate_db(monkeypatch, tmp_path)
    auth = ("catalog-admin", "test-only-long-password")
    monkeypatch.setenv("JANSETHU_ADMIN_USERNAME", auth[0])
    monkeypatch.setenv("JANSETHU_ADMIN_PASSWORD", auth[1])

    source = {
        "title": "Local Government Directory (LGD) — Districts",
        "publisher": "Ministry of Panchayati Raj, Government of India",
        "url": "https://data.gov.in/resource/local-government-directory-lgd-districts",
        "source_updated_on": "2026-12-02",
    }
    mapping = {
        "lgd_code": ["districtCode", "district_code"],
        "region_id": ["stateNameEnglish", "state_name_english"],
        "unit_type": "unit_type",
        "name_english": ["districtNameEnglish", "district_name_english"],
        "district_name": ["districtNameEnglish", "district_name_english"],
        "state_code": ["stateCode", "state_code"],
    }
    defaults = {"unit_type": "district"}
    row = {
        "stateCode": "29",
        "stateNameEnglish": "Karnataka",
        "districtCode": "571",
        "districtNameEnglish": "Tumakuru",
    }
    payload = {
        "source_id": "lgd-karnataka-districts",
        "format": "json",
        "records": [row],
        "source": source,
        "mapping": mapping,
        "defaults": defaults,
        "dry_run": True,
    }
    preview = client.post("/api/admin/v3/locations/ingest", auth=auth, json=payload)
    assert preview.status_code == 200
    assert preview.json()["valid"] == 1
    assert preview.json()["committed"] == 0

    hidden = client.get(
        "/api/v3/locations",
        params={"region": "karnataka", "type": "district", "q": "Tumakuru"},
    )
    assert hidden.status_code == 200
    assert hidden.json()["total"] == 0

    payload["dry_run"] = False
    committed = client.post("/api/admin/v3/locations/ingest", auth=auth, json=payload)
    assert committed.status_code == 200
    assert committed.json()["committed"] == 1

    still_hidden = client.get(
        "/api/v3/locations",
        params={"region": "karnataka", "type": "district", "q": "Tumakuru"},
    )
    assert still_hidden.status_code == 200
    assert still_hidden.json()["total"] == 0

    queue = client.get(
        "/api/admin/v3/locations?region=karnataka&type=district&status=needs_review",
        auth=auth,
    )
    assert queue.status_code == 200
    assert queue.json()["records"][0]["lgd_code"] == "571"

    verified = client.post(
        "/api/admin/v3/locations/571/verification",
        auth=auth,
        json={
            "status": "verified",
            "evidence_url": source["url"],
            "reviewer_note": "Compared the LGD code and State/district hierarchy with the latest official OGD export.",
        },
    )
    assert verified.status_code == 200
    assert verified.json()["record"]["status"] == "verified"

    visible = client.get(
        "/api/v3/locations",
        params={"region": "karnataka", "type": "district", "q": "Tumakuru"},
    )
    assert visible.status_code == 200
    assert visible.json()["total"] == 1
    assert visible.json()["records"][0]["lgd_code"] == "571"

    districts = client.get("/api/v3/districts", params={"region": "karnataka"})
    assert districts.status_code == 200
    assert any(item["id"] == "tumakuru" for item in districts.json()["districts"])
