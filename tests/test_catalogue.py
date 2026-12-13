import json
from pathlib import Path

def test_catalogue_has_between_12_and_18_documented_records():
    path = Path(__file__).resolve().parents[1] / "app" / "data" / "schemes.json"
    schemes = json.loads(path.read_text(encoding="utf-8"))
    assert 12 <= len(schemes) <= 18

def test_every_occupation_has_at_least_two_records():
    path = Path(__file__).resolve().parents[1] / "app" / "data" / "schemes.json"
    schemes = json.loads(path.read_text(encoding="utf-8"))
    expected = {"student", "farmer", "self_employed", "unemployed", "employed", "senior_citizen"}
    for category in expected:
        count = sum(category in item.get("audiences", []) for item in schemes)
        assert 2 <= count <= 3

def test_every_scheme_has_official_source_and_preparation_content():
    path = Path(__file__).resolve().parents[1] / "app" / "data" / "schemes.json"
    schemes = json.loads(path.read_text(encoding="utf-8"))
    for scheme in schemes:
        assert scheme.get("sources")
        assert all(source.get("url", "").startswith("https://") for source in scheme["sources"])
        assert scheme.get("documents")
        assert scheme.get("steps")
        assert scheme.get("verification_status") in {"verified", "manual_review"}

def test_current_catalogue_is_balanced_at_three_records_per_category():
    path = Path(__file__).resolve().parents[1] / "app" / "data" / "schemes.json"
    schemes = json.loads(path.read_text(encoding="utf-8"))
    expected = {"student", "farmer", "self_employed", "unemployed", "employed", "senior_citizen"}
    for category in expected:
        assert sum(category in item.get("audiences", []) for item in schemes) == 3

def test_currently_researched_central_records_are_present():
    path = Path(__file__).resolve().parents[1] / "app" / "data" / "schemes.json"
    schemes = json.loads(path.read_text(encoding="utf-8"))
    ids = {item["id"] for item in schemes}
    assert "self-pmmy" in ids
    assert "senior-ayushman-vay-vandana" in ids
    assert "worker-pm-sym" in ids
