"""Service-aware retrieval-grounded assistant for JanSetu.

The assistant answers from verified citizen-service records and currently
verified legacy scheme entries. It never substitutes unrelated schemes for
a missing document/service match.
"""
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
    "show", "find", "guide", "help", "steps", "procedure",
}
LANGUAGE_NAMES = {"en": "English", "kn": "Kannada", "hi": "Hindi"}
SERVICE_TERMS = {
    "document", "certificate", "licence", "license", "driving", "aadhaar",
    "aadhar", "pan", "passport", "voter", "epic", "ration", "eshram",
    "e-shram", "fruits", "farmer id", "apply for", "how to apply",
    "how to get", "enrolment", "enrollment", "registration", "update",
    "renewal", "duplicate", "birth certificate", "income certificate",
    "caste certificate", "domicile", "residence certificate",
}
SCHEME_TERMS = {
    "scheme", "yojana", "subsidy", "scholarship", "pension", "benefit",
    "benefits", "grant", "stipend", "welfare", "insurance", "pm-kisan",
    "pm kisan", "pmfby", "pmay", "ayushman",
}


def _tokens(value: str) -> set[str]:
    output = {
        token for token in re.findall(r"[a-z0-9]+", value.casefold())
        if len(token) > 2 and token not in STOP_WORDS
    }
    folded = value.casefold()
    if "licence" in folded or "license" in folded or re.search(r"\bdl\b", folded):
        output.update({"driving", "licence", "license"})
    if "aadhaar" in folded or "aadhar" in folded:
        output.update({"aadhaar", "aadhar"})
    if re.search(r"\bpan\b", folded):
        output.update({"pan", "permanent", "account"})
    if "e-shram" in folded or "eshram" in folded:
        output.update({"eshram", "shram"})
    return output


def _record_text(record: dict[str, Any]) -> str:
    values: list[str] = []
    for key in (
        "title", "summary", "department", "category", "benefits",
        "tags", "eligibility", "documents", "steps",
    ):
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
    title_tokens = _tokens(str(record.get("title", "")))
    tag_tokens = _tokens(" ".join(str(tag) for tag in record.get("tags", [])))
    record_tokens = _tokens(_record_text(record))
    title_hits = len(query_tokens & title_tokens)
    tag_hits = len(query_tokens & tag_tokens)
    body_hits = len(query_tokens & record_tokens)
    return title_hits * 5 + tag_hits * 3 + body_hits


def _query_intent(query: str) -> str | None:
    folded = query.casefold()
    service_match = any(term in folded for term in SERVICE_TERMS)
    scheme_match = any(term in folded for term in SCHEME_TERMS)
    if service_match and not scheme_match:
        return "service"
    if scheme_match and not service_match:
        return "scheme"
    if service_match and re.search(
        r"\b(apply|application|document|certificate|licen[cs]e|passport|aadhaar|aadhar|pan|voter|ration)\b",
        folded,
    ):
        return "service"
    return None


def _legacy_scheme_record(scheme: dict[str, Any]) -> dict[str, Any]:
    state = str(scheme.get("state") or "All India")
    is_central = state.casefold() in {"all india", "india", "central"}
    region_id = "india" if is_central else re.sub(r"[^a-z0-9]+", "-", state.casefold()).strip("-")
    category_map = {
        "student": "education", "farmer": "agriculture",
        "self_employed": "employment", "unemployed": "employment",
        "employed": "employment", "senior_citizen": "welfare",
    }
    return {
        "id": scheme["id"], "record_type": "scheme",
        "scope": "central" if is_central else "state", "region_id": region_id,
        "category": category_map.get(scheme.get("category"), scheme.get("category", "public-support")),
        "title": scheme.get("name", "Government scheme"),
        "summary": scheme.get("description", ""),
        "department": ((scheme.get("sources") or [{}])[0]).get("publisher", ""),
        "benefits": scheme.get("benefits", ""),
        "eligibility": scheme.get("criteria", []),
        "documents": scheme.get("documents", []),
        "steps": scheme.get("steps", []),
        "sources": scheme.get("sources", []),
        "official_url": ((scheme.get("sources") or [{}])[0]).get("url"),
        "application_url": scheme.get("application_url"),
        "verification_status": scheme.get("verification_status"),
        "last_verified": scheme.get("last_verified"),
        "tags": [scheme.get("category", ""), *scheme.get("audiences", [])],
    }


def _format_items(items: list[Any]) -> str:
    if not items:
        return "Not specified in the verified JanSetu record."
    lines = []
    for index, item in enumerate(items, 1):
        if isinstance(item, str):
            lines.append(f"{index}. {item}")
        elif isinstance(item, dict):
            label = item.get("label") or item.get("description") or json.dumps(item, ensure_ascii=False)
            lines.append(f"{index}. {label}")
        else:
            lines.append(f"{index}. {item}")
    return "\n".join(lines)


def _fallback_answer(record: dict[str, Any], language: str) -> str:
    title = record.get("title", "Government record")
    region = REGION_BY_ID.get(record.get("region_id"), {}).get("name", "All India")
    lines = [
        title,
        f"Coverage: {region} ({record.get('scope', 'not specified')})",
        f"About: {record.get('summary') or 'Not specified in the verified record.'}",
    ]
    if record.get("benefits"):
        lines.append(f"What it provides: {record['benefits']}")
    lines.extend([
        "Eligibility:",
        _format_items(record.get("eligibility", [])),
        "Documents to prepare:",
        _format_items(record.get("documents", [])),
        "Application steps:",
        _format_items(record.get("steps", [])),
        f"Fees: {record.get('fees') or 'Not specified; check the official portal.'}",
        f"Processing time: {record.get('processing_time') or 'Not specified; check the official portal.'}",
    ])
    if record.get("application_url"):
        lines.append(f"Official application portal: {record['application_url']}")
    if record.get("official_url"):
        lines.append(f"Official information: {record['official_url']}")
    lines.append(
        "JanSetu guidance only. The responsible department determines eligibility and approves the application. "
        "State/UT-specific requirements and live portal instructions take precedence."
    )
    if language != "en":
        lines.append("Note: This record does not yet have a reviewed translation for the selected language; source wording is shown.")
    return "\n\n".join(lines)


def answer_national_question(
    query: str,
    language: str = "en",
    region_id: str | None = None,
    legacy_schemes: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    language = language if language in LANGUAGE_NAMES else "en"
    query_tokens = _tokens(query)
    if not query_tokens:
        return {
            "answer": "Please describe the scheme or government service you need help with.",
            "sources": [], "records": [], "mode": "clarification",
            "needs_clarification": True,
            "clarification_question": "Which scheme, document or service do you need help with?",
        }

    folded_query = query.casefold()
    if not region_id:
        for candidate in sorted(REGION_BY_ID.items(), key=lambda item: len(item[1]["name"]), reverse=True):
            region_key, region_value = candidate
            aliases = {region_value["name"].casefold(), region_key.replace("-", " ")}
            if any(re.search(r"(?<![a-z])" + re.escape(alias) + r"(?![a-z])", folded_query) for alias in aliases):
                region_id = region_key
                break

    # The selected location is a filter, not a keyword for matching every
    # service in that state.
    if region_id:
        region = REGION_BY_ID.get(region_id)
        if region:
            query_tokens -= _tokens(region.get("name", ""))
        query_tokens -= _tokens(region_id.replace("-", " "))

    intent = _query_intent(query)
    records = verified_national_records(region_id=region_id, limit=10000)
    if intent:
        records = [record for record in records if record.get("record_type") == intent]

    if intent in (None, "scheme"):
        for scheme in legacy_schemes or []:
            if scheme.get("verification_status") != "verified" or not scheme.get("last_verified"):
                continue
            item = _legacy_scheme_record(scheme)
            if region_id and item["region_id"] not in {"india", region_id}:
                continue
            if not any(existing.get("id") == item["id"] for existing in records):
                records.append(item)

    ranked = sorted(
        ((_score(query_tokens, record), record) for record in records),
        key=lambda item: (item[0], item[1].get("title", "")),
        reverse=True,
    )
    relevant = [record for score, record in ranked if score >= 3][:5]
    if not relevant:
        if intent == "service":
            message = (
                "I couldn't find a verified JanSetu guide for that document or service yet. "
                "I don't want to show unrelated scheme results. Please check the official department directory, "
                "or tell me the exact service and State/UT so I can narrow the guide."
            )
        else:
            message = (
                "I couldn't find a sufficiently relevant verified JanSetu record for that question. "
                "Try the exact scheme/service name or provide your State/UT."
            )
        return {
            "answer": message, "sources": [], "records": [], "mode": "catalogue_gap",
            "needs_clarification": True,
            "clarification_question": "Which State/UT is this for, and what is the exact scheme, certificate or service name?",
            "intent": intent,
        }

    regional_records = [record for record in relevant if record.get("region_id") != "india"]
    matched_regions = {record.get("region_id") for record in regional_records}
    if not region_id and len(matched_regions) > 1:
        region_options = [
            {"id": region, "name": REGION_BY_ID.get(region, {}).get("name", region)}
            for region in sorted(matched_regions)
        ]
        return {
            "answer": "The procedure differs by State/UT. Choose the location so I can show the correct department and official portal.",
            "sources": [], "records": [], "mode": "clarification",
            "needs_clarification": True,
            "clarification_question": "Which State or Union Territory should I use?",
            "region_options": region_options, "intent": intent,
        }
    if not region_id and len(matched_regions) == 1 and regional_records:
        selected_region = next(iter(matched_regions))
        return {
            "answer": f"I found a potentially relevant state-specific record for {REGION_BY_ID[selected_region]['name']}. Please confirm this is the State/UT you need.",
            "sources": [], "records": [], "mode": "clarification",
            "needs_clarification": True,
            "clarification_question": "Is this for " + REGION_BY_ID[selected_region]["name"] + "?",
            "region_options": [{"id": selected_region, "name": REGION_BY_ID[selected_region]["name"]}],
            "intent": intent,
        }

    context = [{
        "id": record["id"], "record_type": record["record_type"],
        "title": record["title"], "scope": record["scope"],
        "region": REGION_BY_ID.get(record.get("region_id"), {}).get("name", "All India"),
        "summary": record.get("summary"), "benefits": record.get("benefits"),
        "eligibility": record.get("eligibility", []), "documents": record.get("documents", []),
        "steps": record.get("steps", []), "fees": record.get("fees"),
        "processing_time": record.get("processing_time"),
        "official_url": record.get("official_url"), "application_url": record.get("application_url"),
        "sources": record.get("sources", []),
    } for record in relevant]

    api_key = os.getenv("OPENAI_API_KEY")
    base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    if api_key:
        system = (
            "You are JanSetu, a careful Indian citizen-services and public-benefits guide. "
            "Use only the supplied verified official-source records. The records have already been "
            "retrieved for the user's service/scheme intent; do not substitute other record types. "
            "Do not invent eligibility, documents, fees, timelines, deadlines, office locations or steps. "
            "When a field is absent, state that it is not specified in the record. Explain the process "
            "in clear numbered steps and include the official application link. State and vehicle/service "
            "class variations must be highlighted. Never claim to submit an application, read another "
            "website's form, or determine official eligibility. Never ask for Aadhaar/PAN numbers, OTPs, "
            "bank details, document images or government-portal passwords. "
            "Answer in " + LANGUAGE_NAMES[language] + "."
        )
        payload = {
            "model": model, "temperature": 0.1,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": "Question: " + query + "\nVerified official records: " + json.dumps(context, ensure_ascii=False)},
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
                    "mode": "grounded_llm", "needs_clarification": False, "intent": intent,
                }
        except (urllib.error.URLError, TimeoutError, KeyError, ValueError, IndexError):
            pass

    answer = "\n\n---\n\n".join(_fallback_answer(record, language) for record in relevant)
    return {
        "answer": answer,
        "sources": [source for record in relevant for source in record.get("sources", [])],
        "records": [{"id": record["id"], "title": record["title"], "record_type": record["record_type"]} for record in relevant],
        "mode": "verified_record_fallback", "needs_clarification": False, "intent": intent,
    }
