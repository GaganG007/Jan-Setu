from fastapi.testclient import TestClient

from app import database
from app.main import SEED_SCHEMES, app
from app.services import national_catalog
from app.services.national_ingestion import ingest_lgd_units

client = TestClient(app)
SOURCE_URL = "https://data.gov.in/resource/local-government-directory-lgd"


def _isolate(monkeypatch, tmp_path):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "jansethu-lgd-test.sqlite3")
    database.initialize_database(SEED_SCHEMES)
    national_catalog.initialize_national_catalog()


def _district(code="294", name="Tumakuru", district_id="tumakuru"):
    return {
        "lgd_code": code,
        "unit_type": "district",
        "name_english": name,
        "name_local": None,
        "region_id": "karnataka",
        "district_id": district_id,
        "source_id": "lgd-karnataka-districts",
        "source_dataset_title": "Local Government Directory (LGD) - Districts",
        "source_url": SOURCE_URL,
        "source_updated_on": "2026-12-02",
    }


def test_lgd_import_preview_and_commit_require_verification(monkeypatch, tmp_path):
    _isolate(monkeypatch, tmp_path)
    preview = ingest_lgd_units(
        [_district()], "lgd-karnataka-districts",
        "Local Government Directory (LGD) - Districts", SOURCE_URL,
        "2026-12-02", "test-admin", dry_run=True,
    )
    assert preview["accepted"] == 1
    assert preview["inserted"] == 0
    assert national_catalog.list_admin_location_units(status="needs_review") == []

    committed = ingest_lgd_units(
        [_district()], "lgd-karnataka-districts",
        "Local Government Directory (LGD) - Districts", SOURCE_URL,
        "2026-12-02", "test-admin", dry_run=False,
    )
    assert committed["inserted"] == 1
    queued = national_catalog.list_admin_location_units(status="needs_review")
    assert len(queued) == 1
    assert queued[0]["lgd_code"] == "294"
    assert national_catalog.list_verified_districts("karnataka") == []


def test_lgd_location_is_public_only_after_official_verification(monkeypatch, tmp_path):
    _isolate(monkeypatch, tmp_path)
    ingest_lgd_units(
        [_district()], "lgd-karnataka-districts",
        "Local Government Directory (LGD) - Districts", SOURCE_URL,
        "2026-12-02", "test-admin", dry_run=False,
    )
    auth = ("lgd-admin", "long-test-admin-password")
    monkeypatch.setenv("JANSETHU_ADMIN_USERNAME", auth[0])
    monkeypatch.setenv("JANSETHU_ADMIN_PASSWORD", auth[1])

    response = client.post(
        "/api/admin/v3/locations/294/verification",
        auth=auth,
        json={
            "status": "verified",
            "reviewer_note": "Checked official LGD dataset metadata and confirmed the district code and State mapping.",
            "evidence_url": SOURCE_URL,
        },
    )
    assert response.status_code == 200
    districts = client.get("/api/v3/districts", params={"region": "karnataka"})
    assert districts.status_code == 200
    assert districts.json()["districts"][0]["id"] == "tumakuru"

    locations = client.get(
        "/api/v3/locations",
        params={"region": "karnataka", "type": "district", "q": "Tumakuru"},
    )
    assert locations.status_code == 200
    assert locations.json()["total"] == 1
    assert locations.json()["records"][0]["lgd_code"] == "294"


def test_lgd_import_rejects_non_official_source_url(monkeypatch, tmp_path):
    _isolate(monkeypatch, tmp_path)
    result = ingest_lgd_units(
        [_district()], "lgd-test",
        "Test dataset", "https://unofficial.example/dataset",
        None, "test-admin", dry_run=True,
    )
    assert result["accepted"] == 0
    assert result["invalid"] == 1
    assert "official LGD/OGD" in result["errors"][0]["error"]


def test_lgd_dataset_refresh_resets_changed_location_to_review(monkeypatch, tmp_path):
    _isolate(monkeypatch, tmp_path)
    ingest_lgd_units(
        [_district()], "lgd-karnataka-districts",
        "Local Government Directory (LGD) - Districts", SOURCE_URL,
        "2026-12-02", "test-admin", dry_run=False,
    )
    national_catalog.verify_location_unit(
        "294", "verified", "test-admin",
        "Checked official LGD dataset and verified this district's published code and State mapping.",
        SOURCE_URL,
    )
    changed = _district(name="Tumakuru District")
    preview = ingest_lgd_units(
        [changed], "lgd-karnataka-districts",
        "Local Government Directory (LGD) - Districts", SOURCE_URL,
        "2026-12-03", "test-admin", dry_run=True,
    )
    assert preview["updated"] == 1
    ingest_lgd_units(
        [changed], "lgd-karnataka-districts",
        "Local Government Directory (LGD) - Districts", SOURCE_URL,
        "2026-12-03", "test-admin", dry_run=False,
    )
    updated = national_catalog.list_admin_location_units(status="needs_review")
    assert updated[0]["name_english"] == "Tumakuru District"
    assert updated[0]["last_verified"] is None


def test_admin_lgd_import_route_accepts_mapping_and_defaults_to_preview(monkeypatch, tmp_path):
    _isolate(monkeypatch, tmp_path)
    auth = ("lgd-admin", "long-test-admin-password")
    monkeypatch.setenv("JANSETHU_ADMIN_USERNAME", auth[0])
    monkeypatch.setenv("JANSETHU_ADMIN_PASSWORD", auth[1])
    payload = {
        "source_id": "lgd-karnataka-districts",
        "source_dataset_title": "Local Government Directory (LGD) - Districts",
        "source_url": SOURCE_URL,
        "source_updated_on": "2026-12-02",
        "default_unit_type": "district",
        "records": [{
            "districtCode": 294,
            "districtNameEnglish": "Tumakuru",
            "stateNameEnglish": "Karnataka",
        }],
        "mapping": {
            "lgd_code": "districtCode",
            "name_english": "districtNameEnglish",
            "state_name": "stateNameEnglish",
        },
    }
    response = client.post("/api/admin/v3/locations/ingest", auth=auth, json=payload)
    assert response.status_code == 200
    assert response.json()["dry_run"] is True
    assert response.json()["accepted"] == 1
    assert national_catalog.list_admin_location_units(status="needs_review") == []
