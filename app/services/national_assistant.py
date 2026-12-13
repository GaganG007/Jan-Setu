"""Retrieval-grounded assistant for JanSethu 3.0.

Only human-verified catalogue records are retrieved. Location-specific instructions
are withheld until the citizen selects the correct State/UT and, where required,
district. The template fallback works without an LLM provider.
"""
from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request
from typing import Any

from app.services.national_catalog import REGION_BY_ID, verified_national_records

LANGUAGE_NAMES = {"en": "English", "kn": "Kannada", "hi": "Hindi"}
STOP_WORDS = {
    "how", "can", "could", "do", "does", "the", "a", "an", "i", "my", "me",
    "for", "to", "of", "in", "on", "at", "is", "are", "was", "were", "what",
    "where", "when", "which", "and", "or", "with", "from", "get", "apply",
    "application", "process", "tell", "please", "about", "need", "want",
    "show", "explain", "guide", "steps", "documents", "required", "certificate",
}
QUERY_SYNONYMS = {
    "ಆದಾಯ ಪ್ರಮಾಣಪತ್ರ": "income certificate",
    "ಆದಾಯ ಪ್ರಮಾಣ ಪತ್ರ": "income certificate",
    "ಆದಾಯ ಪ್ರಮಾಣ": "income certificate",
    "ಜಾತಿ ಪ್ರಮಾಣಪತ್ರ": "caste certificate",
    "ಜಾತಿ ಪ್ರಮಾಣ ಪತ್ರ": "caste certificate",
    "ವಾಸಸ್ಥಳ ಪ್ರಮಾಣಪತ್ರ": "residence certificate",
    "ನಿವಾಸ ಪ್ರಮಾಣಪತ್ರ": "residence certificate",
    "आय प्रमाण पत्र": "income certificate",
    "आय प्रमाणपत्र": "income certificate",
    "जाति प्रमाण पत्र": "caste certificate",
    "जाति प्रमाणपत्र": "caste certificate",
    "निवास प्रमाण पत्र": "residence certificate",
    "मूल निवास प्रमाण पत्र": "residence certificate",
    "किसान": "farmer",
    "छात्रवृत्ति": "scholarship",
}
REGION_ALIASES = {
    "karnataka": {"ಕರ್ನಾಟಕ", "कर्नाटक"},
    "maharashtra": {"महाराष्ट्र"},
    "tamil-nadu": {"தமிழ்நாடு", "तमिलनाडु"},
    "telangana": {"తెలంగాణ", "तेलंगाना"},
    "andhra-pradesh": {"ఆంధ్రప్రదేశ్", "आंध्र प्रदेश"},
    "kerala": {"കേരളം", "केरल"},
    "delhi": {"दिल्ली"},
    "gujarat": {"ગુજરાત", "गुजरात"},
    "punjab": {"ਪੰਜਾਬ", "पंजाब"},
    "west-bengal": {"পশ্চিমবঙ্গ", "पश्चिम बंगाल"},
    "uttar-pradesh": {"उत्तर प्रदेश"},
    "rajasthan": {"राजस्थान"},
    "bihar": {"बिहार"},
    "odisha": {"ଓଡ଼ିଶା", "ओडिशा"},
}


def _normalise_text(value: str) -> str:
    normalized = value.casefold()
    for source, target in sorted(QUERY_SYNONYMS.items(), key=lambda item: len(item[0]), reverse=True):
        normalized = normalized.replace(source.casefold(), target)
    return normalized


def _tokens(value: str) -> set[str]:
    return {
        token for token in re.findall(r"[a-z0-9]+", _normalise_text(value))
        if len(token) > 2 and token not in STOP_WORDS
    }


def _score(query_tokens: set[str], record: dict[str, Any]) -> int:
    def collect(value: Any) -> str:
        if isinstance(value, list):
            return " ".join(collect(item) for item in value)
        if isinstance(value, dict):
            return " ".join(collect(item) for item in value.values())
        return str(value or "")

    title_tokens = _tokens(str(record.get("title", "")))
    tag_tokens = _tokens(collect(record.get("tags", [])) + " " + collect(record.get("aliases", [])))
    body_tokens = _tokens(" ".join(
        collect(record.get(key, ""))
        for key in ("summary", "department", "category", "benefits", "eligibility", "documents", "steps")
    ))
    title_hits = sum(token in title_tokens for token in query_tokens)
    tag_hits = sum(token in tag_tokens for token in query_tokens)
    body_hits = sum(token in body_tokens for token in query_tokens)
    # Exact name/topic signals matter more than a word that appears incidentally
    # in a document list or long description.
    return title_hits * 5 + tag_hits * 3 + body_hits


def _normalised_phrase(value: str) -> str:
    return " ".join(re.findall(r"[^\W_]+", _normalise_text(value), flags=re.UNICODE))


def _find_region_in_query(query: str) -> str | None:
    folded = " " + _normalised_phrase(query) + " "
    for region_id, region in sorted(REGION_BY_ID.items(), key=lambda item: len(item[1]["name"]), reverse=True):
        aliases = {region["name"], region_id.replace("-", " ")}
        aliases.update(REGION_ALIASES.get(region_id, set()))
        for alias in aliases:
            normalized_alias = " " + _normalised_phrase(alias) + " "
            if normalized_alias.strip() and normalized_alias in folded:
                return region_id
    return None


def _find_district_in_query(query: str, records: list[dict[str, Any]]) -> dict[str, str] | None:
    folded = " " + _normalised_phrase(query) + " "
    for record in records:
        district_id = str(record.get("district_id") or "").strip()
        district_name = str(record.get("district_name") or "").strip()
        aliases = {district_name}
        aliases.update(str(item) for item in record.get("district_aliases", []))
        for alias in aliases:
            if alias.strip() and (" " + _normalised_phrase(alias) + " ") in folded:
                return {
                    "id": district_id,
                    "name": district_name or district_id,
                    "region_id": str(record.get("region_id") or ""),
                }
    return None


def _format_items(items: list[Any], missing: str) -> str:
    if not items:
        return missing
    return "\n".join(
        f"{index}. {item if isinstance(item, str) else json.dumps(item, ensure_ascii=False)}"
        for index, item in enumerate(items, 1)
    )


def _fallback_answer(record: dict[str, Any], language: str) -> str:
    labels = {
        "en": {
            "coverage": "Coverage", "about": "About", "eligibility": "Eligibility",
            "documents": "Documents", "steps": "Application steps", "benefits": "Benefits",
            "fees": "Fees", "time": "Processing time", "validity": "Validity",
            "unknown": "Not specified in the verified record.",
            "disclaimer": "This is guidance from a verified source record, not an official approval or eligibility decision.",
        },
        "kn": {
            "coverage": "ವ್ಯಾಪ್ತಿ", "about": "ವಿವರಣೆ", "eligibility": "ಅರ್ಹತೆ",
            "documents": "ಅಗತ್ಯ ದಾಖಲೆಗಳು", "steps": "ಅರ್ಜಿ ಸಲ್ಲಿಸುವ ಹಂತಗಳು", "benefits": "ಪ್ರಯೋಜನಗಳು",
            "fees": "ಶುಲ್ಕ", "time": "ಪ್ರಕ್ರಿಯೆ ಸಮಯ", "validity": "ಮಾನ್ಯತಾ ಅವಧಿ",
            "unknown": "ಪರಿಶೀಲಿತ ದಾಖಲೆಯಲ್ಲಿ ಈ ಮಾಹಿತಿ ಲಭ್ಯವಿಲ್ಲ.",
            "disclaimer": "ಇದು ಪರಿಶೀಲಿತ ಮೂಲದ ಆಧಾರದ ಮಾರ್ಗದರ್ಶನ ಮಾತ್ರ; ಅಧಿಕೃತ ಅನುಮೋದನೆ ಅಥವಾ ಅರ್ಹತಾ ನಿರ್ಧಾರವಲ್ಲ.",
        },
        "hi": {
            "coverage": "क्षेत्र", "about": "विवरण", "eligibility": "पात्रता",
            "documents": "आवश्यक दस्तावेज़", "steps": "आवेदन के चरण", "benefits": "लाभ",
            "fees": "शुल्क", "time": "प्रसंस्करण समय", "validity": "वैधता",
            "unknown": "सत्यापित रिकॉर्ड में यह जानकारी उपलब्ध नहीं है।",
            "disclaimer": "यह सत्यापित स्रोत पर आधारित मार्गदर्शन है, आधिकारिक स्वीकृति या पात्रता का निर्णय नहीं।",
        },
    }[language]
    translated = record.get("translations", {}).get(language, {})
    title = translated.get("title") or translated.get("name") or record.get("title", "Government record")
    summary = translated.get("summary") or translated.get("description") or record.get("summary")
    eligibility = translated.get("eligibility") or record.get("eligibility", [])
    documents = translated.get("documents") or record.get("documents", [])
    steps = translated.get("steps") or record.get("steps", [])
    benefits = translated.get("benefits") or record.get("benefits")
    region = REGION_BY_ID.get(record.get("region_id"), {}).get("name", "All India")
    if record.get("district_name"):
        region += " / " + str(record["district_name"])
    lines = [
        str(title),
        f"{labels['coverage']}: {region} ({record.get('scope', 'not specified')})",
        f"{labels['about']}: {summary or labels['unknown']}",
        f"{labels['eligibility']}:",
        _format_items(eligibility, labels["unknown"]),
        f"{labels['documents']}:",
        _format_items(documents, labels["unknown"]),
        f"{labels['steps']}:",
        _format_items(steps, labels["unknown"]),
        f"{labels['benefits']}: {benefits or labels['unknown']}",
        f"{labels['fees']}: {translated.get('fees') or record.get('fees') or labels['unknown']}",
        f"{labels['time']}: {translated.get('processing_time') or record.get('processing_time') or labels['unknown']}",
        f"{labels['validity']}: {translated.get('validity') or record.get('validity') or labels['unknown']}",
    ]
    if record.get("application_url"):
        lines.append(f"Apply / official portal: {record['application_url']}")
    elif record.get("official_url"):
        lines.append(f"Official information: {record['official_url']}")
    lines.append(labels["disclaimer"])
    if language != "en" and not all(translated.get(field) for field in ("eligibility", "documents", "steps")):
        notes = {
            "kn": "ಸೂಚನೆ: ಕೆಲವು ವಿವರಗಳಿಗೆ ಪರಿಶೀಲಿತ ಅನುವಾದ ಲಭ್ಯವಿಲ್ಲ; ಅವು ಮೂಲ ಭಾಷೆಯಲ್ಲಿ ತೋರಿಸಲಾಗಿದೆ. ಅಧಿಕೃತ ಮೂಲವೇ ಅಂತಿಮ.",
            "hi": "नोट: कुछ विवरणों का सत्यापित अनुवाद उपलब्ध नहीं है; वे मूल भाषा में दिखाए गए हैं। आधिकारिक स्रोत को प्राथमिकता दें।",
        }
        lines.append(notes[language])
    return "\n\n".join(lines)


def answer_national_question(
    query: str,
    language: str = "en",
    region_id: str | None = None,
    district_id: str | None = None,
) -> dict[str, Any]:
    language = language if language in LANGUAGE_NAMES else "en"
    query_tokens = _tokens(query)
    if not query_tokens:
        return {
            "answer": "Please describe the scheme or government service you need help with.",
            "sources": [], "records": [], "mode": "clarification",
            "needs_clarification": True,
            "clarification_question": "What service or scheme are you asking about?",
        }

    explicit_region = bool(region_id)
    if not region_id:
        region_id = _find_region_in_query(query)
        explicit_region = region_id is not None

    candidates = verified_national_records(region_id=region_id, limit=10000)
    district_match = _find_district_in_query(query, candidates)
    if not district_id and district_match:
        district_id = district_match["id"]
    if district_id and not region_id and district_match:
        region_id = district_match["region_id"]
        explicit_region = bool(region_id)

    if district_id:
        candidates = verified_national_records(region_id=region_id, district_id=district_id, limit=10000)

    ranked = sorted(
        ((_score(query_tokens, record), record) for record in candidates),
        key=lambda item: (item[0], item[1].get("title", "")),
        reverse=True,
    )
    if not ranked or ranked[0][0] == 0:
        return {
            "answer": "I don't yet have a verified JanSethu record for this request. Please tell me the exact service or scheme name and your State/UT, or use the official government directories listed below.",
            "sources": [],
            "records": [],
            "mode": "catalogue_gap",
            "needs_clarification": True,
            "clarification_question": "Which State or Union Territory is this for, and what is the exact service or scheme?",
        }

    best_score = ranked[0][0]
    # Exclude weak incidental matches (for example, a caste certificate record
    # that merely lists an income report as one of its documents).
    minimum_score = max(2, int(best_score * 0.6))
    relevant = [record for score, record in ranked if score >= minimum_score][:5]
    regional_records = [record for record in relevant if record.get("region_id") != "india"]
    matched_regions = {record.get("region_id") for record in regional_records}

    if not explicit_region and not district_id and len(matched_regions) > 1:
        options = [
            {"id": identifier, "name": REGION_BY_ID.get(identifier, {}).get("name", identifier)}
            for identifier in sorted(matched_regions)
        ]
        return {
            "answer": "The process differs by State/UT. Choose your location before I show application instructions.",
            "sources": [], "records": [], "mode": "clarification",
            "needs_clarification": True,
            "clarification_question": "Which State or Union Territory should I use?",
            "region_options": options,
        }

    if not explicit_region and not district_id and len(matched_regions) == 1:
        selected_region = next(iter(matched_regions))
        return {
            "answer": f"I found a relevant record for {REGION_BY_ID[selected_region]['name']}. Confirm that this is the State/UT you need.",
            "sources": [], "records": [], "mode": "clarification",
            "needs_clarification": True,
            "clarification_question": "Is this for " + REGION_BY_ID[selected_region]["name"] + "?",
            "region_options": [{"id": selected_region, "name": REGION_BY_ID[selected_region]["name"]}],
        }

    district_records = [
        record for record in relevant
        if record.get("scope") in {"district", "local_body"} and record.get("district_id")
    ]
    if district_records and not district_id:
        options_by_id: dict[str, dict[str, str]] = {}
        for record in district_records:
            identifier = str(record["district_id"])
            options_by_id[identifier] = {
                "id": identifier,
                "name": str(record.get("district_name") or identifier),
            }
        return {
            "answer": "The available detailed instructions are district-specific. Choose your district so I don't show you another district's process.",
            "sources": [], "records": [], "mode": "clarification",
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
            "Explain eligibility, documents and application steps in clear numbered sections. "
            "Use only the URLs included in the records as citations. Never claim to submit an application "
            "or determine official eligibility. Do not ask for Aadhaar numbers, bank details, passwords, "
            "OTP codes or document uploads. Do not offer to collect or store personal documents. "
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
        except (urllib.error.URLError, TimeoutError, KeyError, ValueError, IndexError, TypeError):
            pass

    answer = "\n\n".join(_fallback_answer(record, language) for record in relevant)
    return {
        "answer": answer,
        "sources": [source for record in relevant for source in record.get("sources", [])],
        "records": [{"id": record["id"], "title": record["title"], "record_type": record["record_type"]} for record in relevant],
        "mode": "verified_record_fallback",
        "needs_clarification": False,
    }
