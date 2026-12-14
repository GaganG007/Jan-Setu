from app import main as main_module


def _record(record_id, region_id, title):
    return {
        "id": record_id,
        "record_type": "service",
        "scope": "central" if region_id == "india" else "state",
        "region_id": region_id,
        "category": "citizen-services",
        "title": title,
    }


def test_first_release_catalogue_scope_is_central_plus_karnataka(monkeypatch):
    catalogue = [
        _record("central-service", "india", "Central service"),
        _record("karnataka-service", "karnataka", "Karnataka service"),
        _record("maharashtra-service", "maharashtra", "Maharashtra service"),
    ]
    monkeypatch.setattr(
        main_module,
        "search_national_catalog",
        lambda record_type=None, region_id=None, category=None, query=None, limit=100, offset=0: {
            "total": len(catalogue),
            "records": catalogue[offset:offset + limit],
        },
    )
    monkeypatch.setattr(main_module, "list_schemes", lambda: [])

    all_launch = main_module._public_catalogue_search("service", None, None, None, 100, 0)
    karnataka = main_module._public_catalogue_search("service", "karnataka", None, None, 100, 0)
    other_state = main_module._public_catalogue_search("service", "maharashtra", None, None, 100, 0)

    assert {item["id"] for item in all_launch["records"]} == {
        "central-service", "karnataka-service"
    }
    assert {item["id"] for item in karnataka["records"]} == {
        "central-service", "karnataka-service"
    }
    assert other_state["total"] == 0


def test_public_catalogue_search_reads_more_than_one_hundred_records(monkeypatch):
    catalogue = [
        _record(f"service-{index:03d}", "india", f"Central service {index:03d}")
        for index in range(205)
    ]
    monkeypatch.setattr(
        main_module,
        "search_national_catalog",
        lambda record_type=None, region_id=None, category=None, query=None, limit=100, offset=0: {
            "total": len(catalogue),
            "records": catalogue[offset:offset + limit],
        },
    )
    monkeypatch.setattr(main_module, "list_schemes", lambda: [])

    result = main_module._public_catalogue_search("service", None, None, None, 100, 200)

    assert result["total"] == 205
    assert len(result["records"]) == 5
    assert result["records"][0]["id"] == "service-200"


def test_national_catalog_rejects_non_official_verification_evidence(monkeypatch, tmp_path):
    import pytest
    from app import database
    from app.main import SEED_SCHEMES
    from app.services.national_catalog import (
        initialize_national_catalog,
        save_national_record,
        validate_national_record,
        verify_national_record,
    )

    monkeypatch.setattr(database, "DB_PATH", tmp_path / "jansetu-source-check.sqlite3")
    database.initialize_database(SEED_SCHEMES)
    initialize_national_catalog()
    raw = {
        "id": "test-central-service",
        "record_type": "service",
        "scope": "central",
        "region_id": "india",
        "category": "test",
        "title": "Test government service",
        "summary": "Test service record.",
        "department": "Test government department",
        "eligibility": ["Review the current official eligibility."],
        "documents": ["Review the current official document list."],
        "steps": ["Follow the official service workflow."],
        "sources": [{
            "title": "Official service source",
            "publisher": "Government department",
            "url": "https://example.gov.in/service",
        }],
    }
    record = validate_national_record(raw)
    save_national_record(record, "test-admin", "Added for verification-source test.")

    with pytest.raises(ValueError, match="listed source host or an official government domain"):
        verify_national_record(
            "test-central-service",
            "verified",
            "test-admin",
            "Checked the service details against the submitted source.",
            "https://unrelated-example.com/evidence",
        )
