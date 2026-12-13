from typing import Any
from app.database import set_verification_status

def update_scheme_verification(
    scheme_id: str,
    status: str,
    actor: str,
    reviewer_note: str,
    evidence_url: str | None = None,
) -> dict[str, Any] | None:
    """Validate and persist an admin-reviewed scheme status change."""
    return set_verification_status(
        scheme_id=scheme_id,
        status=status,
        actor=actor,
        reviewer_note=reviewer_note,
        evidence_url=evidence_url,
    )
