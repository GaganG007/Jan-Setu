from app.services import national_assistant


def _catalog_record(record_id, record_type, title, region_id="india", tags=None):
    return {
        "id": record_id,
        "record_type": record_type,
        "scope": "central" if region_id == "india" else "state",
        "region_id": region_id,
        "category": "transport" if record_type == "service" else "agriculture",
        "title": title,
        "summary": title + " official information.",
        "department": "Government department",
        "eligibility": ["See current official instructions."],
        "documents": ["See the service-specific or scheme-specific checklist."],
        "steps": ["Read the official instructions."],
        "benefits": "",
        "fees": None,
        "processing_time": None,
        "official_url": "https://example.gov.in/",
        "application_url": "https://example.gov.in/apply",
        "sources": [{
            "title": "Official source",
            "publisher": "Government department",
            "url": "https://example.gov.in/"
        }],
        "tags": tags or [],
    }


def test_driving_licence_query_uses_service_route_not_scheme(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setattr(
        national_assistant,
        "verified_national_records",
        lambda region_id=None, limit=10000: [
            _catalog_record(
                "pmegp-employment-scheme",
                "scheme",
                "Prime Minister's Employment Generation Programme",
                tags=["employment", "micro enterprise"],
            )
        ],
    )

    result = national_assistant.answer_national_question(
        "How to apply for Driving License in Karnataka"
    )

    assert result["mode"] == "official_portal_route"
    assert result["needs_clarification"] is False
    assert result["records"] == [{
        "id": "driving-licence",
        "title": "Driving Licence",
        "record_type": "service",
    }]
    assert "sarathi.parivahan.gov.in" in result["answer"]
    assert "Prime Minister" not in result["answer"]
    assert all(item["record_type"] == "service" for item in result["records"])


def test_state_specific_certificate_asks_for_state_when_missing(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setattr(national_assistant, "verified_national_records", lambda **kwargs: [])

    result = national_assistant.answer_national_question(
        "How do I apply for an income certificate?"
    )

    assert result["needs_clarification"] is True
    assert result["mode"] == "clarification"
    assert result["region_options"] == [{"id": "karnataka", "name": "Karnataka"}]
    assert "State/UT" in result["answer"]


def test_unknown_service_never_falls_back_to_unrelated_schemes(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setattr(
        national_assistant,
        "verified_national_records",
        lambda region_id=None, limit=10000: [
            _catalog_record(
                "pmegp-employment-scheme",
                "scheme",
                "Prime Minister's Employment Generation Programme",
                tags=["employment", "enterprise"],
            )
        ],
    )

    result = national_assistant.answer_national_question(
        "How do I get a vehicle fitness certificate in Karnataka?"
    )

    assert result["mode"] == "catalogue_gap"
    assert result["records"] == []
    assert "Prime Minister" not in result["answer"]
    assert result["needs_clarification"] is True


def test_scheme_query_keeps_service_records_out_of_retrieval(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setattr(
        national_assistant,
        "verified_national_records",
        lambda region_id=None, limit=10000: [
            _catalog_record(
                "driving-licence",
                "service",
                "Driving Licence",
                tags=["transport"],
            ),
            _catalog_record(
                "pm-kisan-scheme",
                "scheme",
                "PM-KISAN Samman Nidhi Scheme",
                tags=["farmer", "agriculture", "income support"],
            ),
        ],
    )

    result = national_assistant.answer_national_question(
        "Tell me about the PM Kisan scheme"
    )

    assert result["mode"] == "verified_record_fallback"
    assert result["records"]
    assert all(item["record_type"] == "scheme" for item in result["records"])
    assert "Driving Licence" not in result["answer"]
