from typing import Any

UNKNOWN = "unknown"
MATCHED = "matched"
NOT_MATCHED = "not_matched"

def _normalise(value: Any) -> Any:
    if isinstance(value, str):
        return value.strip().casefold()
    return value

def _condition_status(profile: dict[str, Any], condition: dict[str, Any]) -> str:
    field = condition.get("field")
    op = condition.get("op", "eq")
    expected = condition.get("value")
    actual = profile.get(field)

    if op == "any_of":
        # A vendor can qualify through a certificate OR inclusion in a ULB survey.
        fields = expected if isinstance(expected, list) else []
        values = [profile.get(item) for item in fields]
        if any(value is True or _normalise(value) == "yes" for value in values):
            return MATCHED
        if all(value is False or _normalise(value) in {"no", "false"} for value in values):
            return NOT_MATCHED
        return UNKNOWN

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
            choices = {_normalise(item) for item in (expected or [])}
            return MATCHED if actual_n in choices else NOT_MATCHED
        if op == "not_in":
            choices = {_normalise(item) for item in (expected or [])}
            return MATCHED if actual_n not in choices else NOT_MATCHED
        if op == "gte":
            return MATCHED if float(actual) >= float(expected) else NOT_MATCHED
        if op == "lte":
            return MATCHED if float(actual) <= float(expected) else NOT_MATCHED
        if op == "between":
            low, high = expected
            return MATCHED if float(low) <= float(actual) <= float(high) else NOT_MATCHED
    except (TypeError, ValueError, ZeroDivisionError):
        return UNKNOWN
    return UNKNOWN

def evaluate(profile: dict[str, Any], scheme: dict[str, Any]) -> dict[str, Any]:
    checks: list[dict[str, Any]] = []
    criteria = scheme.get("criteria") or []
    if not criteria:
        return {
            "status": "needs_review", "score": 0, "checks": [],
            "summary": "This catalogue record has no documented automated eligibility criteria. Review its official source.",
        }

    for condition in criteria:
        status = _condition_status(profile, condition)
        checks.append({
            "label": condition.get("label", condition.get("field", "Requirement")),
            "field": condition.get("field"),
            "expected": condition.get("value"),
            "actual": profile.get(condition.get("field")),
            "status": status,
            "source_url": (scheme.get("sources") or [{}])[0].get("url"),
        })

    any_groups = scheme.get("any_of") or []
    for group in any_groups:
        group_checks = [_condition_status(profile, item) for item in group]
        status = MATCHED if MATCHED in group_checks else NOT_MATCHED if all(x == NOT_MATCHED for x in group_checks) else UNKNOWN
        checks.append({
            "label": group[0].get("group_label", "At least one alternative condition"),
            "field": "alternative",
            "expected": "One of the alternatives must match",
            "actual": None,
            "status": status,
            "alternatives": [
                {"field": item.get("field"), "label": item.get("label"), "status": result}
                for item, result in zip(group, group_checks)
            ],
            "source_url": (scheme.get("sources") or [{}])[0].get("url"),
        })

    exclusion_checks = []
    for condition in scheme.get("exclusions") or []:
        status = _condition_status(profile, condition)
        exclusion_checks.append({
            "label": condition.get("label", condition.get("field", "Exclusion")),
            "field": condition.get("field"),
            "status": status,
            "source_url": (scheme.get("sources") or [{}])[0].get("url"),
        })
        if status == MATCHED:
            checks.append({**exclusion_checks[-1], "expected": "Must not apply", "actual": profile.get(condition.get("field")), "status": NOT_MATCHED, "is_exclusion": True})
        elif status == UNKNOWN:
            checks.append({**exclusion_checks[-1], "expected": "Must be confirmed as not applicable", "actual": None, "status": UNKNOWN, "is_exclusion": True})

    known_failed = any(item["status"] == NOT_MATCHED for item in checks)
    has_unknown = any(item["status"] == UNKNOWN for item in checks)
    total = len(checks)
    score = round(100 * sum(item["status"] == MATCHED for item in checks) / total) if total else 0

    if known_failed:
        status = "not_matched"
        summary = "At least one mandatory condition does not match the profile."
    elif scheme.get("verification_status") != "verified":
        status = "needs_review"
        summary = "The source record requires human verification before JanSethu can present an eligibility conclusion."
    elif has_unknown:
        status = "needs_information"
        summary = "Some required information is missing. Answer the follow-up questions before assessing this scheme."
    else:
        status = "potential_match"
        summary = "All configured checks match. This is a preliminary match, not an official eligibility decision."

    return {"status": status, "score": score, "checks": checks, "summary": summary}
