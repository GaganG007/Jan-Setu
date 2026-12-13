import copy

from app import database
from app.main import SEED_SCHEMES


def test_all_scheme_documents_and_steps_have_kannada_and_hindi_versions():
    for scheme in SEED_SCHEMES:
        for language in ("kn", "hi"):
            localized = scheme["translations"][language]
            assert len(localized["documents"]) == len(scheme["documents"]), scheme["id"]
            assert len(localized["steps"]) == len(scheme["steps"]), scheme["id"]
            assert all(item.strip() for item in localized["documents"])
            assert all(item.strip() for item in localized["steps"])


def test_translation_only_seed_refresh_preserves_verified_status(monkeypatch, tmp_path):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "migration.sqlite3")
    monkeypatch.setattr(database, "SEED_VERSION", "4")
    old_seed = copy.deepcopy(SEED_SCHEMES)
    for scheme in old_seed:
        for language in ("kn", "hi"):
            scheme["translations"][language].pop("documents", None)
            scheme["translations"][language].pop("steps", None)

    database.initialize_database(old_seed)
    before = database.get_scheme("student-top-class-sc")
    assert before["stored_verification_status"] == "verified"

    monkeypatch.setattr(database, "SEED_VERSION", "5")
    database.initialize_database(SEED_SCHEMES)
    after = database.get_scheme("student-top-class-sc")
    assert after["stored_verification_status"] == "verified"
    assert after["verification_status"] == "verified"
    assert after["translations"]["kn"]["documents"]
    assert after["translations"]["hi"]["steps"]
