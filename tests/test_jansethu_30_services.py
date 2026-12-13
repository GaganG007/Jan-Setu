from datetime import datetime, timedelta, timezone
import json
from pathlib import Path

from fastapi.testclient import TestClient

from app import database
from app.main import SEED_SCHEMES, app
from app.services import national_catalog
from app.services.national_catalog import bootstrap_curated_national_records
from app.services.national_assistant import answer_national_question

client = TestClient(app)


def _setup(monkeypatch, tmp_path):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "jansethu-services-test.sqlite3")
    database.initialize_database(SEED_SCHEMES)
    national_catalog.initialize_national_catalog()
    seed_path = Path(__file__).resolve().parents[1] / "app" / "data" / "national_services.json"
    with seed_path.open(encoding="utf-8") as file:
        seeds = json.load(file)
    result = bootstrap_curated_national_records(seeds)
    assert result["imported"] == 2


def test_curated_income_certificate_seeds_are_verified_and_district_scoped(monkeypatch, tmp_path):
    _setup(monkeypatch, tmp_path)
    districts = client.get("/api/v3/districts", params={"region": "karnataka"})
    assert districts.status_code == 200
    found = {item["id"] for item in districts.json()["districts"]}
    assert {"tumakuru", "bidar"} <= found

    records = client.get(
        "/api/v3/catalog",
        params={"type": "service", "region": "karnataka", "q": "income certificate"},
    )
    assert records.status_code == 200
    assert records.json()["total"] == 2
    assert {item["id"] for item in records.json()["records"]} == {
        "karnataka-tumakuru-income-certificate",
        "karnataka-bidar-income-certificate",
    }


def test_assistant_asks_for_state_then_district_instead_of_guessing(monkeypatch, tmp_path):
    _setup(monkeypatch, tmp_path)
    first = answer_national_question("How do I apply for an income certificate?")
    assert first["needs_clarification"] is True
    assert "Karnataka" in first["clarification_question"]

    second = answer_national_question(
        "How do I apply for an income certificate?",
        region_id="karnataka",
    )
    assert second["needs_clarification"] is True
    assert second["clarification_question"] == "Which district should I use?"
    assert {item["id"] for item in second["district_options"]} == {"tumakuru", "bidar"}


def test_generic_alias_does_not_select_first_district_automatically(monkeypatch, tmp_path):
    _setup(monkeypatch, tmp_path)
    answer = answer_national_question(
        "How do I apply for an income certificate?",
        region_id="karnataka",
    )
    assert answer["needs_clarification"] is True
    assert len(answer["district_options"]) == 2


def test_tumakuru_assistant_answer_uses_only_tumakuru_guidance(monkeypatch, tmp_path):
    _setup(monkeypatch, tmp_path)
    answer = answer_national_question(
        "How do I apply for an income certificate?",
        language="en",
        region_id="karnataka",
        district_id="tumakuru",
    )
    assert answer["needs_clarification"] is False
    assert len(answer["records"]) == 1
    assert answer["records"][0]["id"] == "karnataka-tumakuru-income-certificate"
    assert "₹15" in answer["answer"]
    assert "12 months" in answer["answer"]
    assert "Documents:" in answer["answer"]
    assert "Application steps:" in answer["answer"]
    assert "https://tumkur.nic.in/en/service/apply-for-income-certificate/" in [
        source["url"] for source in answer["sources"]
    ]


def test_bidar_assistant_does_not_invent_fee_or_processing_time(monkeypatch, tmp_path):
    _setup(monkeypatch, tmp_path)
    answer = answer_national_question(
        "income certificate Bidar",
        language="en",
    )
    assert answer["needs_clarification"] is False
    assert len(answer["records"]) == 1
    assert answer["records"][0]["id"] == "karnataka-bidar-income-certificate"
    assert "Not specified on the Bidar district service page" in answer["answer"]
    assert "AJSK" in answer["answer"]


def test_catalogue_stale_verified_record_becomes_outdated(monkeypatch, tmp_path):
    _setup(monkeypatch, tmp_path)
    stale = (datetime.now(timezone.utc) - timedelta(days=91)).isoformat(timespec="seconds")
    with database.connect() as db:
        db.execute(
            "UPDATE national_catalog_records SET last_verified=? WHERE record_id=?",
            (stale, "karnataka-tumakuru-income-certificate"),
        )
    national_catalog.expire_stale_national_records()
    record = next(
        item for item in national_catalog.list_admin_national_records(status="outdated")
        if item["id"] == "karnataka-tumakuru-income-certificate"
    )
    assert record["status"] == "outdated"
    assert record["review_due_reason"].startswith("Verification is older than")


def test_api_assistant_accepts_district_and_returns_sources(monkeypatch, tmp_path):
    _setup(monkeypatch, tmp_path)
    response = client.post(
        "/api/v3/assistant",
        json={
            "query": "How can I apply for an income certificate?",
            "language": "en",
            "region_id": "karnataka",
            "district_id": "tumakuru",
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["records"][0]["id"] == "karnataka-tumakuru-income-certificate"
    assert payload["sources"]


def test_seed_translation_refresh_preserves_verification_and_source_review(monkeypatch, tmp_path):
    _setup(monkeypatch, tmp_path)
    existing = next(
        item for item in national_catalog.list_admin_national_records(status="verified")
        if item["id"] == "karnataka-tumakuru-income-certificate"
    )
    original_verified_at = existing["last_verified"]
    seed_path = Path(__file__).resolve().parents[1] / "app" / "data" / "national_services.json"
    with seed_path.open(encoding="utf-8") as file:
        seed_records = json.load(file)
    seed_records[0]["translations"]["kn"]["description"] += " ಪರೀಕ್ಷಿತ ಅನುವಾದ."
    updated = bootstrap_curated_national_records(seed_records)
    assert updated["updated"] >= 1

    after_translation = next(
        item for item in national_catalog.list_admin_national_records(status="verified")
        if item["id"] == "karnataka-tumakuru-income-certificate"
    )
    assert after_translation["last_verified"] == original_verified_at
    assert after_translation["translations"]["kn"]["description"].endswith("ಪರೀಕ್ಷಿತ ಅನುವಾದ.")

    # A substantive document change in the seed is not silently copied into a verified record.
    seed_records[0]["documents"].append("New document not yet reviewed.")
    changed = bootstrap_curated_national_records(seed_records)
    after_core_change = next(
        item for item in national_catalog.list_admin_national_records(status="verified")
        if item["id"] == "karnataka-tumakuru-income-certificate"
    )
    assert changed["skipped"] >= 1
    assert "New document not yet reviewed." not in after_core_change["documents"]
    assert after_core_change["status"] == "verified"


def test_kannada_and_hindi_assistant_answers_use_reviewed_service_translations(monkeypatch, tmp_path):
    _setup(monkeypatch, tmp_path)
    kannada = answer_national_question(
        "income certificate Tumakuru",
        language="kn",
        region_id="karnataka",
        district_id="tumakuru",
    )
    hindi = answer_national_question(
        "income certificate Tumakuru",
        language="hi",
        region_id="karnataka",
        district_id="tumakuru",
    )
    assert "ಆದಾಯ ಪ್ರಮಾಣಪತ್ರಕ್ಕೆ ಅರ್ಜಿ" in kannada["answer"]
    assert "ಅಗತ್ಯ ದಾಖಲೆಗಳು" in kannada["answer"]
    assert "आय प्रमाणपत्र आवेदन" in hindi["answer"]
    assert "आवश्यक दस्तावेज़" in hindi["answer"]


def test_public_catalog_supports_offset_pagination(monkeypatch, tmp_path):
    _setup(monkeypatch, tmp_path)
    first = client.get(
        "/api/v3/catalog",
        params={"type": "service", "region": "karnataka", "limit": 1, "offset": 0},
    )
    second = client.get(
        "/api/v3/catalog",
        params={"type": "service", "region": "karnataka", "limit": 1, "offset": 1},
    )
    assert first.status_code == second.status_code == 200
    assert first.json()["total"] == second.json()["total"] == 2
    assert len(first.json()["records"]) == len(second.json()["records"]) == 1
    assert first.json()["records"][0]["id"] != second.json()["records"][0]["id"]
    assert first.json()["offset"] == 0
    assert second.json()["offset"] == 1
