import json
import re
from pathlib import Path

from app.services.national_catalog import validate_national_record


ROOT = Path(__file__).resolve().parents[1]
SEED_PATH = ROOT / "app" / "data" / "national_schemes_seed.json"


def load_seed():
    return json.loads(SEED_PATH.read_text(encoding="utf-8"))


def test_national_scheme_discovery_seed_has_at_least_100_distinct_records():
    records = load_seed()
    assert len(records) >= 100
    assert len({record["id"] for record in records}) == len(records)
    assert len({record["title"].casefold() for record in records}) == len(records)


def test_national_scheme_discovery_records_validate_and_remain_pending_review():
    records = load_seed()
    for raw in records:
        record = validate_national_record(raw)
        assert re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+){1,10}", record["id"])
        assert record["record_type"] == "scheme"
        assert record["scope"] == "central"
        assert record["region_id"] == "india"
        assert record["status"] == "needs_review"
        assert record["last_verified"] is None
        assert record["eligibility"] == []
        assert record["documents"] == []
        assert record["steps"] == []
        assert record["sources"]
        assert all(source["url"].startswith("https://") for source in record["sources"])
