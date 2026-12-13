from typing import Any
from app.services.eligibility import evaluate

def build_readiness(profile: dict[str, Any], scheme: dict[str, Any]) -> dict[str, Any]:
    result = evaluate(profile, scheme) if profile else None
    sources = scheme.get("sources", [])
    return {
        "scheme_id": scheme["id"],
        "scheme_name": scheme["name"],
        "verification_status": scheme.get("verification_status"),
        "readiness_status": result["status"] if result else "profile_not_supplied",
        "eligibility_checks": result["checks"] if result else [],
        "documents": scheme.get("documents", []),
        "steps": scheme.get("steps", []),
        "application_url": scheme.get("application_url"),
        "sources": sources,
        "notice": "Preparation guidance only. Confirm the latest official requirements and application window before submitting."
    }
