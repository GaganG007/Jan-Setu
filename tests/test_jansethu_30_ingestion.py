import csv
import io
import json

from app import database
from app.main import SEED_SCHEMES
from app.services import national_catalog
from app.services.national_ingestion import (
    extract_records, parse_import_content, ingest_records, list_import_runs, sync_myscheme,
)


def _isolate(monkeypatch, tmp_path):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "jansethu-ingestion-test.sqlite3")
    database.initialize_database(SEED_SCHEMES)
    national_catalog.initialize_national_catalog()


def _record(record_id="karnataka-income-certificate"):
    return {
        "id": record_id,
        "record_type": "service",
        "scope": "state",
        "region_id": "karnataka",
        "category": "certificates",
        "title": "Income Certificate Application — Karnataka",
        "summary": "Official state service information for an income certificate.",
        "department": "Government of Karnataka",
        "eligibility": ["Applicant must meet the current state service conditions."],
        "documents": ["Refer to the current official service document list."],
        "steps": ["Read the official service instructions.", "Apply using the authorised route."],
        "official_url": "https://sevasindhu.karnataka.gov.in/",
        "application_url": "https://sevasindhu.karnataka.gov.in/",
        "sources": [{
            "title": "Seva Sindhu official portal",
            "publisher": "Government of Karnataka",
            "url": "https://sevasindhu.karnataka.gov.in/",
        }],
        "tags": ["income", "certificate"],
        "languages": ["en"],
    }


def test_import_preview_validates_but_does_not_insert(monkeypatch, tmp_path):
    _isolate(monkeypatch, tmp_path)
    result = ingest_records([_record()], "test-source", "test-admin", dry_run=True)
    assert result["discovered"] == 1
    assert result["accepted"] == 1
    assert result["inserted"] == 0
    assert result["dry_run"] is True
    assert national_catalog.list_admin_national_records(status="needs_review") == []


def test_import_commits_to_review_queue_and_detects_duplicates(monkeypatch, tmp_path):
    _isolate(monkeypatch, tmp_path)
    first = ingest_records([_record()], "test-source", "test-admin", dry_run=False)
    assert first["inserted"] == 1
    records = national_catalog.list_admin_national_records(status="needs_review")
    assert len(records) == 1
    assert records[0]["status"] == "needs_review"

    second = ingest_records([_record()], "test-source", "test-admin", dry_run=False)
    assert second["inserted"] == 0
    assert second["duplicates"] == 1
    assert second["invalid"] == 0


def test_import_deduplicates_by_title_geography_even_with_different_ids(monkeypatch, tmp_path):
    _isolate(monkeypatch, tmp_path)
    ingest_records([_record("karnataka-income-certificate")], "test-source", "test-admin", dry_run=False)
    duplicate = _record("income-certificate-karnataka-copy")
    result = ingest_records([duplicate], "second-source", "test-admin", dry_run=False)
    assert result["inserted"] == 0
    assert result["duplicates"] == 1


def test_json_and_csv_import_parsers():
    json_rows = extract_records({"records": [_record()]})
    assert len(json_rows) == 1
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow([
        "id", "record_type", "scope", "region_id", "category", "title",
        "summary", "department", "eligibility", "documents", "steps", "sources",
    ])
    writer.writerow([
        "karnataka-income-certificate", "service", "state", "karnataka",
        "certificates", "Income Certificate", "Summary", "Department",
        json.dumps(["Eligibility"]),
        json.dumps(["Identity proof"]),
        json.dumps(["Apply"]),
        json.dumps([{
            "title": "Official portal",
            "publisher": "Government of Karnataka",
            "url": "https://sevasindhu.karnataka.gov.in/",
        }]),
    ])
    csv_text = buffer.getvalue()
    rows = parse_import_content(csv_text, "services.csv")
    assert rows[0]["documents"] == ["Identity proof"]
    assert rows[0]["sources"][0]["publisher"] == "Government of Karnataka"


def test_import_history_records_previews_and_commits(monkeypatch, tmp_path):
    _isolate(monkeypatch, tmp_path)
    ingest_records([_record()], "test-source", "test-admin", dry_run=True)
    ingest_records([_record()], "test-source", "test-admin", dry_run=False)
    runs = list_import_runs(10)
    assert len(runs) == 2
    assert runs[0]["inserted"] == 1
    assert runs[1]["dry_run"] is True


def test_myscheme_connector_requires_operator_authorised_credentials(monkeypatch):
    monkeypatch.delenv("MYSCHEME_API_URL", raising=False)
    monkeypatch.delenv("MYSCHEME_API_TOKEN", raising=False)
    try:
        sync_myscheme("test-admin", dry_run=True)
    except RuntimeError as error:
        assert "publisher access" in str(error)
    else:
        raise AssertionError("Connector must not attempt an unauthorised API call")


def test_legacy_scheme_bootstrap_copies_records_into_manual_review(monkeypatch, tmp_path):
    _isolate(monkeypatch, tmp_path)
    result = national_catalog.bootstrap_legacy_schemes(SEED_SCHEMES)
    assert result["imported"] == len(SEED_SCHEMES)
    records = national_catalog.list_admin_national_records(limit=100)
    assert len(records) == len(SEED_SCHEMES)
    expected_verified = {
        scheme["id"].casefold() for scheme in SEED_SCHEMES
        if scheme.get("verification_status") == "verified"
        and scheme.get("last_verified")
        and scheme.get("verification_note")
    }
    visible = national_catalog.search_national_catalog()
    assert {record["id"] for record in visible["records"]} == expected_verified
    assert all(
        record["status"] == ("verified" if record["id"] in expected_verified else "needs_review")
        for record in records
    )


def test_field_mapping_converts_numeric_provider_ids_to_stable_slugs(monkeypatch, tmp_path):
    _isolate(monkeypatch, tmp_path)
    provider_record = {
        "schemeId": 12345,
        "schemeName": "National Demonstration Support",
        "description": "A mapped source record for a test.",
        "departmentName": "Government of India Department",
        "categoryName": "general",
        "geographicScope": "central",
        "regionCode": "india",
        "eligibilityRules": ["Meets the documented criteria."],
        "requiredDocuments": ["Proof of identity."],
        "applicationSteps": ["Use the official portal."],
        "sourceLinks": [{
            "title": "Official programme page",
            "publisher": "Government of India",
            "url": "https://example.gov.in/programme",
        }],
    }
    mapping = {
        "id": "schemeId",
        "title": "schemeName",
        "summary": "description",
        "department": "departmentName",
        "category": "categoryName",
        "scope": "geographicScope",
        "region_id": "regionCode",
        "eligibility": "eligibilityRules",
        "documents": "requiredDocuments",
        "steps": "applicationSteps",
        "sources": "sourceLinks",
    }
    result = ingest_records(
        [provider_record],
        "partner-feed",
        "test-admin",
        dry_run=True,
        mapping=mapping,
        default_type="scheme",
    )
    assert result["accepted"] == 1
    assert result["invalid"] == 0
    assert result["errors"] == []
