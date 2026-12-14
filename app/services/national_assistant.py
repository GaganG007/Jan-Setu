"""Intent-routed, source-grounded assistant for JanSetu."""
from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request
from typing import Any

from app.services.national_catalog import REGION_BY_ID, verified_national_records
from app.services.official_routes import find_official_routes

STOP_WORDS = {
    "how", "can", "could", "do", "does", "the", "a", "an", "i", "my", "me",
    "for", "to", "of", "in", "on", "at", "is", "are", "was", "were", "what",
    "where", "when", "which", "and", "or", "with", "from", "get", "apply",
    "application", "process", "tell", "please", "about", "need", "want", "required",
}
LANGUAGE_NAMES = {"en": "English", "kn": "Kannada", "hi": "Hindi"}
RESPONSE_LABELS = {
    "en": {"coverage":"Coverage","about":"About","eligibility":"Eligibility","documents":"Documents","steps":"Application steps","benefits":"Benefits","fees":"Fees","time":"Processing time","apply":"Apply / official portal","info":"Official information"},
    "kn": {"coverage":"ವ್ಯಾಪ್ತಿ","about":"ವಿವರ","eligibility":"ಅರ್ಹತೆ","documents":"ಅಗತ್ಯ ದಾಖಲೆಗಳು","steps":"ಅರ್ಜಿ ಸಲ್ಲಿಸುವ ಹಂತಗಳು","benefits":"ಪ್ರಯೋಜನಗಳು","fees":"ಶುಲ್ಕ","time":"ಪ್ರಕ್ರಿಯೆ ಸಮಯ","apply":"ಅರ್ಜಿ / ಅಧಿಕೃತ ಪೋರ್ಟಲ್","info":"ಅಧಿಕೃತ ಮಾಹಿತಿ"},
    "hi": {"coverage":"क्षेत्र","about":"विवरण","eligibility":"पात्रता","documents":"आवश्यक दस्तावेज़","steps":"आवेदन के चरण","benefits":"लाभ","fees":"शुल्क","time":"प्रक्रिया का समय","apply":"आवेदन / आधिकारिक पोर्टल","info":"आधिकारिक जानकारी"},
}
TRANSLATION_NOTES = {
    "kn":"ಸೂಚನೆ: ಪರಿಶೀಲಿತ ಕನ್ನಡ ಅನುವಾದ ಲಭ್ಯವಿಲ್ಲದಿದ್ದಲ್ಲಿ, ಅಧಿಕೃತ ಮೂಲದ ಪದಗಳನ್ನು ಬದಲಿಸದೆ ತೋರಿಸಲಾಗಿದೆ.",
    "hi":"नोट: जहाँ सत्यापित हिंदी अनुवाद उपलब्ध नहीं है, वहाँ आधिकारिक स्रोत की मूल भाषा दिखाई गई है।",
}

SERVICE_INTENT = re.compile(
    r"\b(driving\s+licen[cs]e|driver'?s?\s+licen[cs]e|learner'?s?\s+licen[cs]e|"
    r"\bdl\b|sarathi|aadhaar|aadhar|uidai|pan\s+card|\bpan\b|passport|"
    r"voter\s*(?:id|card)|\bepic\b|ration\s+card|birth\s+certificate|"
    r"death\s+certificate|income\s+certificate|caste\s+certificate|"
    r"residence\s+certificate|domicile\s+certificate|"
    r"community\s+certificate|nativity\s+certificate|"
    r"certificate|document|identity\s+card|seva\s+sindhu|seva\s+one)\b",
    re.IGNORECASE,
)
SCHEME_INTENT = re.compile(
    r"\b(scheme|yojana|scholarship|subsidy|pension|grant|benefit|"
    r"pm[\s-]?kisan|pmfby|ayushman|pmegp|employment\s+generation|"
    r"welfare\s+programme|welfare\s+program|financial\s+assistance)\b",
    re.IGNORECASE,
)


def _tokens(value: str) -> set[str]:
    return {
        token for token in re.findall(r"[a-z0-9]+", value.casefold())
        if len(token) > 2 and token not in STOP_WORDS
    }


def _normalise(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", str(value or "").casefold()).strip()


def _detect_region(query: str, region_id: str | None) -> str | None:
    if region_id:
        if region_id not in {"india", *REGION_BY_ID.keys()}:
            raise ValueError("Unknown region_id")
        return region_id
    folded_query = query.casefold()
    for key, region in sorted(REGION_BY_ID.items(), key=lambda item: len(item[1]["name"]), reverse=True):
        aliases = {region["name"].casefold(), key.replace("-", " ")}
        if any(re.search(r"(?<![a-z])" + re.escape(alias) + r"(?![a-z])", folded_query) for alias in aliases):
            return key
    return None


def _intent(query: str) -> str | None:
    # Explicit scheme language takes priority for questions such as
    # "documents required for the PM-KISAN scheme".
    if SCHEME_INTENT.search(query):
        return "scheme"
    if SERVICE_INTENT.search(query):
        return "service"
    return None


def _record_text(record: dict[str, Any]) -> str:
    values: list[str] = []
    for key in ("title", "summary", "department", "category", "benefits", "tags", "eligibility", "documents", "steps"):
        value = record.get(key, "")
        if isinstance(value, list):
            values.extend(
                json.dumps(item, ensure_ascii=False) if isinstance(item, (dict, list)) else str(item)
                for item in value
            )
        elif isinstance(value, dict):
            values.extend(str(item) for item in value.values())
        else:
            values.append(str(value))
    region = REGION_BY_ID.get(record.get("region_id"), {})
    values.append(region.get("name", ""))
    return " ".join(values).casefold()


def _score(query_tokens: set[str], record: dict[str, Any]) -> int:
    title_tokens = _tokens(str(record.get("title", "")))
    tag_tokens = _tokens(" ".join(str(item) for item in record.get("tags", [])))
    all_tokens = _tokens(_record_text(record))
    title_score = sum(6 for token in query_tokens if token in title_tokens)
    tag_score = sum(3 for token in query_tokens if token in tag_tokens)
    body_score = sum(1 for token in query_tokens if token in all_tokens)
    return title_score + tag_score + body_score


def _format_items(items: list[Any]) -> str:
    if not items:
        return "Not specified in the verified JanSetu record."
    return "\n".join(
        f"{index}. {item if isinstance(item, str) else json.dumps(item, ensure_ascii=False)}"
        for index, item in enumerate(items, 1)
    )


def _fallback_answer(record: dict[str, Any], language: str) -> str:
    labels = RESPONSE_LABELS.get(language, RESPONSE_LABELS["en"])
    title = record.get("title", "Government record")
    region = REGION_BY_ID.get(record.get("region_id"), {}).get("name", "All India")
    lines = [
        f"{title}",
        f"{labels['coverage']}: {region} ({record.get('scope', 'not specified')})",
        f"{labels['about']}: {record.get('summary') or 'Not specified in the verified record.'}",
        f"{labels['eligibility']}:",
        _format_items(record.get("eligibility", [])),
        f"{labels['documents']}:",
        _format_items(record.get("documents", [])),
        f"{labels['steps']}:",
        _format_items(record.get("steps", [])),
        f"{labels['benefits']}: {record.get('benefits') or 'Not specified in the verified record.'}",
        f"{labels['fees']}: {record.get('fees') or 'Not specified in the verified record.'}",
        f"{labels['time']}: {record.get('processing_time') or 'Not specified in the verified record.'}",
    ]
    if record.get("application_url"):
        lines.append(f"{labels['apply']}: {record['application_url']}")
    elif record.get("official_url"):
        lines.append(f"{labels['info']}: {record['official_url']}")
    lines.append("This is guidance from a verified source record, not an official approval or eligibility decision.")
    if language != "en":
        lines.append(TRANSLATION_NOTES[language])
    return "\n\n".join(lines)


def _route_answer(route: dict[str, Any], language: str = "en") -> str:
    labels = RESPONSE_LABELS.get(language, RESPONSE_LABELS["en"])
    region = REGION_BY_ID.get(route.get("region_id"), {}).get("name", "All India")
    lines = [
        route.get("title", "Government service"),
        f"{labels['coverage']}: {region} ({route.get('scope', 'not specified')})",
        route.get("summary", ""),
        "",
        f"{labels['eligibility']} — confirm on the official portal:",
        _format_items(route.get("eligibility", [])),
        f"{labels['documents']} — use the service-specific checklist on the official portal:",
        _format_items(route.get("documents", [])),
        f"{labels['steps']}:",
        _format_items(route.get("steps", [])),
    ]
    if route.get("application_url"):
        lines.append(f"{labels['apply']}: {route['application_url']}")
    if route.get("portal_note"):
        lines.append(route["portal_note"])
    lines.append(
        "JanSetu has verified this as an official portal entry point, not as a complete "
        "service-rule guide. Confirm current eligibility, accepted documents, fees and "
        "appointments with the responsible authority before applying."
    )
    if language != "en":
        lines.append(TRANSLATION_NOTES[language])
    return "\n\n".join(part for part in lines if part is not None)


def _clarification(question: str, region_options: list[dict[str, str]] | None = None) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "answer": question,
        "sources": [],
        "records": [],
        "mode": "clarification",
        "needs_clarification": True,
        "clarification_question": question,
    }
    if region_options:
        payload["region_options"] = region_options
    return payload


def answer_national_question(
    query: str,
    language: str = "en",
    region_id: str | None = None,
) -> dict[str, Any]:
    language = language if language in LANGUAGE_NAMES else "en"
    region_id = _detect_region(query, region_id)
    query_tokens = _tokens(query)
    if not query_tokens:
        return _clarification("Please describe the scheme or government service you need help with.")

    intent = _intent(query)
    if intent == "service" and not region_id and re.search(
        r"\b(driving\s+licen[cs]e|driver'?s?\s+licen[cs]e|learner'?s?\s+licen[cs]e|\bdl\b|sarathi)\b",
        query, re.IGNORECASE,
    ):
        return _clarification(
            "Driving-licence steps and available transactions depend on the State/UT and RTO. Which State or Union Territory will you apply in?",
            [{"id": key, "name": value["name"]} for key, value in sorted(REGION_BY_ID.items())],
        )
    candidates = verified_national_records(region_id=region_id, limit=10000)
    if intent:
        candidates = [record for record in candidates if record.get("record_type") == intent]

    ranked = sorted(
        ((_score(query_tokens, record), record) for record in candidates),
        key=lambda item: (item[0], item[1].get("title", "")),
        reverse=True,
    )
    # A title or tag match is required. Broad body-word overlap alone is not enough.
    relevant = [record for score, record in ranked if score >= 6][:3]

    if relevant:
        regional_records = [record for record in relevant if record.get("region_id") != "india"]
        matched_regions = {record.get("region_id") for record in regional_records}
        if not region_id and len(matched_regions) > 1:
            options = [
                {"id": region, "name": REGION_BY_ID.get(region, {}).get("name", region)}
                for region in sorted(matched_regions)
            ]
            return _clarification(
                "The application process differs by State/UT. Select the location so I can use the correct official instructions.",
                options,
            )
        if not region_id and len(matched_regions) == 1 and regional_records:
            selected_region = next(iter(matched_regions))
            name = REGION_BY_ID.get(selected_region, {}).get("name", selected_region)
            return _clarification(
                f"I found a potentially relevant {name} record. Is this the State/UT you need?",
                [{"id": selected_region, "name": name}],
            )

        context = [{
            "id": record["id"],
            "record_type": record["record_type"],
            "title": record["title"],
            "scope": record["scope"],
            "region": REGION_BY_ID.get(record.get("region_id"), {}).get("name", "All India"),
            "summary": record.get("summary"),
            "eligibility": record.get("eligibility", []),
            "documents": record.get("documents", []),
            "steps": record.get("steps", []),
            "benefits": record.get("benefits"),
            "fees": record.get("fees"),
            "processing_time": record.get("processing_time"),
            "validity": record.get("validity"),
            "official_url": record.get("official_url"),
            "application_url": record.get("application_url"),
            "sources": record.get("sources", []),
        } for record in relevant]

        api_key = os.getenv("OPENAI_API_KEY")
        base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
        model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        if api_key:
            system = (
                "You are JanSetu, an Indian government schemes and citizen-services guide. "
                "Answer only from the supplied verified records and stay within their record_type. "
                "Do not mix schemes with document services. Do not invent or infer eligibility, "
                "documents, fees, processing times, validity, deadlines, office locations or steps. "
                "When a field is absent, explicitly say it is not available in the verified record. "
                "Explain the recorded eligibility, documents and application process in clear steps. "
                "Cite only URLs included in the records. Never claim to submit an application or "
                "determine official eligibility. Do not request Aadhaar numbers, bank details, "
                "passwords, OTPs or document uploads. Reply in " + LANGUAGE_NAMES[language] + "."
            )
            payload = {
                "model": model,
                "temperature": 0.1,
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": "Question: " + query + "\nVerified records: " + json.dumps(context, ensure_ascii=False)},
                ],
            }
            try:
                request = urllib.request.Request(
                    base_url.rstrip("/") + "/chat/completions",
                    data=json.dumps(payload).encode("utf-8"),
                    headers={"Authorization": "Bearer " + api_key, "Content-Type": "application/json"},
                    method="POST",
                )
                with urllib.request.urlopen(request, timeout=15) as response:
                    data = json.loads(response.read().decode("utf-8"))
                answer = data["choices"][0]["message"]["content"].strip()
                if answer:
                    return {
                        "answer": answer,
                        "sources": [source for record in relevant for source in record.get("sources", [])],
                        "records": [{"id": record["id"], "title": record["title"], "record_type": record["record_type"]} for record in relevant],
                        "mode": "grounded_llm",
                        "needs_clarification": False,
                    }
            except (urllib.error.URLError, TimeoutError, KeyError, ValueError, IndexError):
                pass

        answer = "\n\n".join(_fallback_answer(record, language) for record in relevant)
        return {
            "answer": answer,
            "sources": [source for record in relevant for source in record.get("sources", [])],
            "records": [{"id": record["id"], "title": record["title"], "record_type": record["record_type"]} for record in relevant],
            "mode": "verified_record_fallback",
            "needs_clarification": False,
        }

    if intent == "service":
        routes = find_official_routes(query, region_id=region_id, limit=3)
        if routes:
            state_routes = [route for route in routes if route.get("scope") in {"state", "union_territory"}]
            if not region_id and state_routes and not any(route.get("scope") == "central" for route in routes):
                names = sorted({
                    route.get("region_id") for route in state_routes
                    if route.get("region_id") in REGION_BY_ID
                })
                options = [{"id": key, "name": REGION_BY_ID[key]["name"]} for key in names]
                return _clarification(
                    "Certificate and local-service procedures vary by State/UT. Which State or Union Territory is this for?",
                    options,
                )
            route = routes[0]
            # Prefer a matching state route when the user has selected that state.
            if region_id:
                regional = [item for item in routes if item.get("region_id") == region_id]
                if regional:
                    route = regional[0]
            return {
                "answer": _route_answer(route, language),
                "sources": route.get("sources", []),
                "records": [{"id": route["id"], "title": route["title"], "record_type": "service"}],
                "mode": "official_portal_route",
                "needs_clarification": False,
                "guide_status": route.get("guide_status", "official_portal_route_only"),
            }
        return {
            "answer": "I don't yet have a reviewed service guide or a matching official portal route for that request. I won't substitute unrelated scheme information. Tell me the State/UT and exact service name, or use the official government service directory.",
            "sources": [],
            "records": [],
            "mode": "catalogue_gap",
            "needs_clarification": True,
            "clarification_question": "Which State/UT is this for, and what exact service do you need?",
        }

    if intent == "scheme":
        return {
            "answer": "I don't yet have a sufficiently relevant, verified scheme record for that question. I won't fill the gap with unrelated scheme listings. Please share the State/UT and exact scheme name, or browse the official myScheme directory.",
            "sources": [],
            "records": [],
            "mode": "catalogue_gap",
            "needs_clarification": True,
            "clarification_question": "Which State/UT and scheme are you asking about?",
        }

    return _clarification(
        "Are you asking about a government scheme or a document/public service? Please include the service or scheme name and your State/UT."
    )
