"""Retrieval-grounded assistant for JanSethu 3.0."""
from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request
from typing import Any

from app.services.national_catalog import REGION_BY_ID, verified_national_records

STOP_WORDS = {
    "how", "can", "could", "do", "does", "the", "a", "an", "i", "my", "me",
    "for", "to", "of", "in", "on", "at", "is", "are", "was", "were", "what",
    "where", "when", "which", "and", "or", "with", "from", "get", "apply",
    "application", "process", "tell", "please", "about", "need", "want",
}
LANGUAGE_NAMES = {"en": "English", "kn": "Kannada", "hi": "Hindi"}


def _tokens(value: str) -> set[str]:
    return {
        token for token in re.findall(r"[a-z0-9]+", value.casefold())
        if len(token) > 2 and token not in STOP_WORDS
    }


def _record_text(record: dict[str, Any]) -> str:
    values: list[str] = []
    for key in ("title", "summary", "department", "category", "benefits", "tags", "eligibility", "documents", "steps"):
        value = record.get(key, "")
        if isinstance(value, list):
            values.extend(str(item) for item in value)
        elif isinstance(value, dict):
            values.extend(str(item) for item in value.values())
        else:
            values.append(str(value))
    region = REGION_BY_ID.get(record.get("region_id"), {})
    values.append(region.get("name", ""))
    return " ".join(values).casefold()


def _score(query_tokens: set[str], record: dict[str, Any]) -> int:
    record_tokens = _tokens(_record_text(record))
    return sum(1 for token in query_tokens if token in record_tokens)


def _format_items(items: list[Any]) -> str:
    if not items:
        return "Not specified in the verified JanSethu record."
    return "\n".join(
        f"{index}. {item if isinstance(item, str) else json.dumps(item, ensure_ascii=False)}"
        for index, item in enumerate(items, 1)
    )


def _fallback_answer(record: dict[str, Any], language: str) -> str:
    title = record.get("title", "Government record")
    region = REGION_BY_ID.get(record.get("region_id"), {}).get("name", "All India")
    lines = [
        f"{title}",
        f"Coverage: {region} ({record.get('scope', 'not specified')})",
        f"About: {record.get('summary') or 'Not specified in the verified record.'}",
        "Eligibility:",
        _format_items(record.get("eligibility", [])),
        "Documents:",
        _format_items(record.get("documents", [])),
        "Application steps:",
        _format_items(record.get("steps", [])),
        f"Benefits: {record.get('benefits') or 'Not specified in the verified record.'}",
        f"Fees: {record.get('fees') or 'Not specified in the verified record.'}",
        f"Processing time: {record.get('processing_time') or 'Not specified in the verified record.'}",
    ]
    if record.get("application_url"):
        lines.append(f"Apply / official portal: {record['application_url']}")
    elif record.get("official_url"):
        lines.append(f"Official information: {record['official_url']}")
    lines.append("This is guidance from a verified source record, not an official approval or eligibility decision.")
    if language != "en":
        lines.append("Note: This record currently has no reviewed translation for the selected language; the source wording is shown.")
    return "\n\n".join(lines)


def answer_national_question(
    query: str,
    language: str = "en",
    region_id: str | None = None,
    district_id: str | None = None,
) -> dict[str, Any]:
    language = language if language in LANGUAGE_NAMES else "en"
    query_tokens = _tokens(query)
    # Recognise an explicitly named State/UT so state-specific procedures are not mixed.
    if not region_id:
        folded_query = query.casefold()
        for candidate in sorted(REGION_BY_ID.items(), key=lambda item: len(item[1]["name"]), reverse=True):
            region_key, region_value = candidate
            aliases = {region_value["name"].casefold(), region_key.replace("-", " ")}
            if any(re.search(r"(?<![a-z])" + re.escape(alias) + r"(?![a-z])", folded_query) for alias in aliases):
                region_id = region_key
                break
    if not query_tokens:
        return {
            "answer": "Please describe the scheme or government service you need help with.",
            "sources": [], "records": [], "mode": "clarification",
            "needs_clarification": True, "clarification_question": "What service or scheme are you asking about?",
        }

    candidates = verified_national_records(region_id=region_id, limit=10000)
    normalized_query = " " + " ".join(re.findall(r"[^\\W_]+", query.casefold(), flags=re.UNICODE)) + " "
    # Detect district names only from verified district-scoped records.
    if not district_id:
        for candidate in candidates:
            district_name = str(candidate.get("district_name") or "").strip()
            aliases = {district_name, *(str(item) for item in candidate.get("district_aliases", []))}
            for alias in aliases:
                normalized_alias = " " + " ".join(re.findall(r"[^\\W_]+", alias.casefold(), flags=re.UNICODE)) + " "
                if alias and normalized_alias in normalized_query:
                    district_id = candidate.get("district_id")
                    break
            if district_id:
                break
    if district_id:
        candidates = verified_national_records(region_id=region_id, district_id=district_id, limit=10000)
    ranked = sorted(
        (( _score(query_tokens, record), record) for record in candidates),
        key=lambda item: (item[0], item[1].get("title", "")),
        reverse=True,
    )
    relevant = [record for score, record in ranked if score > 0][:5]
    if not relevant:
        return {
            "answer": "I don't yet have a verified JanSethu record for this request. Tell me your State/UT and the exact certificate, service or scheme name, or use the official government directory links.",
            "sources": [],
            "records": [],
            "mode": "catalogue_gap",
            "needs_clarification": True,
            "clarification_question": "Which State or Union Territory is this for, and what is the exact service or scheme?",
        }

    regional_records = [record for record in relevant if record.get("region_id") != "india"]
    matched_regions = {record.get("region_id") for record in regional_records}
    if not region_id and len(matched_regions) > 1:
        region_options = [
            {"id": region, "name": REGION_BY_ID.get(region, {}).get("name", region)}
            for region in sorted(matched_regions)
        ]
        return {
            "answer": "The application process differs by State/UT. Select the location so I can use the correct official instructions.",
            "sources": [],
            "records": [],
            "mode": "clarification",
            "needs_clarification": True,
            "clarification_question": "Which State or Union Territory should I use?",
            "region_options": region_options,
        }
    if not region_id and len(matched_regions) == 1 and regional_records:
        selected_region = next(iter(matched_regions))
        return {
            "answer": f"I found a potentially relevant record for {REGION_BY_ID[selected_region]['name']}. Please confirm that this is the State/UT you need.",
            "sources": [],
            "records": [],
            "mode": "clarification",
            "needs_clarification": True,
            "clarification_question": "Is this for " + REGION_BY_ID[selected_region]["name"] + "?",
            "region_options": [{"id": selected_region, "name": REGION_BY_ID[selected_region]["name"]}],
        }

    # A district-only procedure must never be treated as the default for an entire State.
    district_records = [
        record for record in relevant
        if record.get("scope") in {"district", "local_body"} and record.get("district_id")
    ]
    if district_records and not district_id:
        options_by_id = {}
        for record in district_records:
            identifier = str(record["district_id"])
            options_by_id[identifier] = {
                "id": identifier,
                "name": str(record.get("district_name") or identifier),
            }
        return {
            "answer": "I found location-specific instructions. Choose your district so I can show the correct local process.",
            "sources": [],
            "records": [],
            "mode": "clarification",
            "needs_clarification": True,
            "clarification_question": "Which district are you applying from?",
            "district_options": list(options_by_id.values()),
        }

    context = [{
        "id": record["id"],
        "record_type": record["record_type"],
        "title": record["title"],
        "scope": record["scope"],
        "region": REGION_BY_ID.get(record.get("region_id"), {}).get("name", "All India"),
        "district": record.get("district_name"),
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
            "You are JanSethu, an Indian government schemes and citizen-services guide. "
            "Answer only from the supplied verified records. Do not invent or infer eligibility, "
            "documents, fees, processing times, validity, deadlines, office locations or steps. "
            "When a field is absent, explicitly say it is not available in the verified record. "
            "Explain the recorded eligibility, documents and application process in clear numbered steps. "
            "Cite only URLs included in the records. Never claim to submit an application or determine official eligibility. "
            "Do not request Aadhaar numbers, bank details, passwords or document uploads. "
            "Reply in " + LANGUAGE_NAMES[language] + "."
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

    if len(relevant) == 1:
        answer = _fallback_answer(relevant[0], language)
    else:
        answer = "\n\n".join(_fallback_answer(record, language) for record in relevant)
    return {
        "answer": answer,
        "sources": [source for record in relevant for source in record.get("sources", [])],
        "records": [{"id": record["id"], "title": record["title"], "record_type": record["record_type"]} for record in relevant],
        "mode": "verified_record_fallback",
        "needs_clarification": False,
    }
