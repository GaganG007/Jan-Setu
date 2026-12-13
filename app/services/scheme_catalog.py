from typing import Any

def applicable_to_profile(profile: dict[str, Any], scheme: dict[str, Any]) -> bool:
    primary = (profile.get("occupation") or "").strip().casefold()
    secondary = {str(value).strip().casefold() for value in profile.get("secondary_categories", [])}
    citizen_categories = {primary} | secondary
    scheme_categories = {str(value).strip().casefold() for value in scheme.get("audiences", [])}
    if not citizen_categories.intersection(scheme_categories):
        return False
    scheme_state = (scheme.get("state") or "").strip().casefold()
    user_state = (profile.get("state") or "").strip().casefold()
    if scheme_state in {"all india", "india", "central"}:
        return True
    return bool(user_state) and user_state == scheme_state

def filter_applicable(profile: dict[str, Any], schemes: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [scheme for scheme in schemes if applicable_to_profile(profile, scheme)]
