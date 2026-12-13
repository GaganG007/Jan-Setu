from typing import Any

def evaluate(profile: dict[str, Any], scheme: dict[str, Any]) -> dict[str, Any]:
    criteria = scheme.get("criteria", [])
    if not criteria:
        return {
            "status": "needs_review",
            "score": 0,
            "checks": [],
            "summary": "Detailed eligibility criteria have not been verified. Check the official source."
        }

    checks = []
    for rule in criteria:
        field = rule.get("field")
        op = rule.get("op")
        expected = rule.get("value")
        actual = profile.get(field)

        if actual in (None, ""):
            status = "unknown"
        elif op == "eq":
            status = "matched" if str(actual).strip().casefold() == str(expected).strip().casefold() else "not_matched"
        elif op == "lte":
            try:
                status = "matched" if float(actual) <= float(expected) else "not_matched"
            except (TypeError, ValueError):
                status = "unknown"
        elif op == "gte":
            try:
                status = "matched" if float(actual) >= float(expected) else "not_matched"
            except (TypeError, ValueError):
                status = "unknown"
        else:
            status = "unknown"

        checks.append({
            "label": rule.get("label", field),
            "field": field,
            "expected": expected,
            "actual": actual,
            "status": status
        })

    if any(check["status"] == "not_matched" for check in checks):
        overall = "not_matched"
    elif any(check["status"] == "unknown" for check in checks):
        overall = "needs_information"
    else:
        overall = "potential_match"

    score = round(100 * sum(check["status"] == "matched" for check in checks) / len(checks)) if checks else 0
    summaries = {
        "potential_match": "All configured checks match. Verify the full official notification and exclusions.",
        "not_matched": "At least one configured requirement does not match.",
        "needs_information": "Some required profile information is missing."
    }
    return {
        "status": overall,
        "score": score,
        "checks": checks,
        "summary": summaries[overall]
    }
