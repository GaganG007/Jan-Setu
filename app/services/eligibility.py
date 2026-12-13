from typing import Any

UNKNOWN = "unknown"
MATCHED = "matched"
NOT_MATCHED = "not_matched"

def _normalise(value: Any) -> Any:
    return value.strip().casefold() if isinstance(value, str) else value

def _condition_status(profile: dict[str, Any], condition: dict[str, Any]) -> str:
    field = condition.get("field")
    op = condition.get("op", "eq")
    expected = condition.get("value")

    if op == "any_of":
        alternatives = expected if isinstance(expected, list) else []
        statuses = []
        for alternative in alternatives:
            fields = alternative if isinstance(alternative, list) else [alternative]
            values = [profile.get(name) for name in fields]
            if all(value is True or _normalise(value) in {"yes", "true", 1} for value in values):
                statuses.append(MATCHED)
            elif any(value is False or _normalise(value) in {"no", "false", 0} for value in values):
                statuses.append(NOT_MATCHED)
            else:
                statuses.append(UNKNOWN)
        if MATCHED in statuses:
            return MATCHED
        if statuses and all(status == NOT_MATCHED for status in statuses):
            return NOT_MATCHED
        return UNKNOWN

    actual = profile.get(field)
    if actual is None or actual == "":
        return UNKNOWN
    actual_n = _normalise(actual)
    expected_n = _normalise(expected)
    try:
        if op == "eq":
            return MATCHED if actual_n == expected_n else NOT_MATCHED
        if op == "neq":
            return MATCHED if actual_n != expected_n else NOT_MATCHED
        if op == "in":
            return MATCHED if actual_n in {_normalise(item) for item in (expected or [])} else NOT_MATCHED
        if op == "not_in":
            return MATCHED if actual_n not in {_normalise(item) for item in (expected or [])} else NOT_MATCHED
        if op == "gte":
            return MATCHED if float(actual) >= float(expected) else NOT_MATCHED
        if op == "lte":
            return MATCHED if float(actual) <= float(expected) else NOT_MATCHED
        if op == "between":
            low, high = expected
            return MATCHED if float(low) <= float(actual) <= float(high) else NOT_MATCHED
        if op == "lte_if":
            amount = float(actual)
            base_limit = float(expected)
            alternate_limit = float(condition.get("alternate_value", expected))
            if amount <= base_limit:
                return MATCHED
            flag = profile.get(condition.get("if_field"))
            if flag is True or _normalise(flag) in {"yes", "true", 1}:
                return MATCHED if amount <= alternate_limit else NOT_MATCHED
            if flag is False or _normalise(flag) in {"no", "false", 0}:
                return NOT_MATCHED
            return UNKNOWN if amount <= alternate_limit else NOT_MATCHED
        if op == "lte_or_true":
            amount = float(actual)
            alternative = profile.get(condition.get("alternative_field"))
            if alternative is True or _normalise(alternative) in {"yes", "true", 1}:
                return MATCHED
            if amount <= float(expected):
                return MATCHED
            if alternative is False or _normalise(alternative) in {"no", "false", 0}:
                return NOT_MATCHED
            return UNKNOWN
    except (TypeError, ValueError, ZeroDivisionError):
        return UNKNOWN
    return UNKNOWN

def evaluate(profile: dict[str, Any], scheme: dict[str, Any]) -> dict[str, Any]:
    criteria = scheme.get("criteria") or []
    if not criteria:
        return {"status":"needs_review","score":0,"checks":[],"summary":"No documented automated eligibility criteria are available. Review the official source."}

    checks = []
    source_url = (scheme.get("sources") or [{}])[0].get("url")
    for condition in criteria:
        status = _condition_status(profile, condition)
        checks.append({
            "label": condition.get("label", condition.get("field", "Requirement")),
            "field": condition.get("field"),
            "expected": condition.get("value"),
            "actual": profile.get(condition.get("field")),
            "status": status,
            "source_url": source_url,
        })

    for condition in scheme.get("exclusions") or []:
        status = _condition_status(profile, condition)
        checks.append({
            "label": condition.get("label", condition.get("field", "Exclusion")),
            "field": condition.get("field"),
            "expected": "Must not apply",
            "actual": profile.get(condition.get("field")),
            "status": NOT_MATCHED if status == MATCHED else status,
            "is_exclusion": True,
            "source_url": source_url,
        })

    failed = any(item["status"] == NOT_MATCHED for item in checks)
    unknown = any(item["status"] == UNKNOWN for item in checks)
    score = round(100 * sum(item["status"] == MATCHED for item in checks) / len(checks)) if checks else 0

    matched_checks = [item for item in checks if item["status"] == MATCHED]
    failed_checks = [item for item in checks if item["status"] == NOT_MATCHED]
    missing_checks = [item for item in checks if item["status"] == UNKNOWN]

    if failed:
        status, summary = "not_matched", "At least one mandatory condition does not match the profile."
    elif scheme.get("verification_status", "verified") != "verified":
        status, summary = "needs_review", "The scheme record requires human verification before JanSethu can present an eligibility conclusion."
    elif unknown:
        status, summary = "needs_information", "Some required information is missing. Answer the follow-up questions before assessing this scheme."
    else:
        status, summary = "potential_match", "All configured checks match. This is a preliminary match, not an official eligibility decision."

    explanation = {
        "matched_count": len(matched_checks),
        "failed_count": len(failed_checks),
        "missing_count": len(missing_checks),
        "matched": [item["label"] for item in matched_checks],
        "failed": [item["label"] for item in failed_checks],
        "missing": [item["label"] for item in missing_checks],
    }
    return {
        "status": status,
        "score": score,
        "checks": checks,
        "summary": summary,
        "explanation": explanation,
    }
