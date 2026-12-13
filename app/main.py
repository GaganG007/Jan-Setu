import json
import os
import secrets
from pathlib import Path
from typing import Any

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.database import (
    initialize_database, list_schemes, get_scheme,
    set_verification_status, list_audit,
)
from app.schemas import MatchRequest, ReadinessRequest, AssistantRequest, VerificationUpdate
from app.services.eligibility import evaluate
from app.services.assistant import answer_question

ROOT = Path(__file__).resolve().parent
with (ROOT / "data" / "schemes.json").open(encoding="utf-8") as file:
    SEED_SCHEMES = json.load(file)

initialize_database(SEED_SCHEMES)

app = FastAPI(title="JanSethu", version="2.0.0")
app.mount("/static", StaticFiles(directory=str(ROOT / "static")), name="static")
templates = Jinja2Templates(directory=str(ROOT / "templates"))
security = HTTPBasic(auto_error=False)

def _profile_dict(profile: Any) -> dict[str, Any]:
    if hasattr(profile, "model_dump"):
        return profile.model_dump(exclude_none=True)
    return profile.dict(exclude_none=True)

def _is_applicable(profile: dict[str, Any], scheme: dict[str, Any]) -> bool:
    occupation = (profile.get("occupation") or "").strip().casefold()
    secondary = {str(value).strip().casefold() for value in profile.get("secondary_categories", [])}
    categories = {occupation} | secondary
    if not categories.intersection({str(value).strip().casefold() for value in scheme.get("audiences", [])}):
        return False
    scheme_state = (scheme.get("state") or "").strip().casefold()
    profile_state = (profile.get("state") or "").strip().casefold()
    if scheme_state in {"all india", "india", "central"}:
        return True
    return bool(profile_state) and scheme_state == profile_state

def require_admin(credentials: HTTPBasicCredentials | None = Depends(security)) -> str:
    username = os.getenv("JANSETHU_ADMIN_USERNAME")
    password = os.getenv("JANSETHU_ADMIN_PASSWORD")
    if not username or not password:
        raise HTTPException(status_code=503, detail="Admin access is disabled until JANSETHU_ADMIN_USERNAME and JANSETHU_ADMIN_PASSWORD are configured.")
    if credentials is None:
        raise HTTPException(status_code=401, detail="Admin authentication required", headers={"WWW-Authenticate": "Basic"})
    valid_user = secrets.compare_digest(credentials.username, username)
    valid_password = secrets.compare_digest(credentials.password, password)
    if not (valid_user and valid_password):
        raise HTTPException(status_code=401, detail="Invalid admin credentials", headers={"WWW-Authenticate": "Basic"})
    return username

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse(request=request, name="index.html", context={})

@app.get("/admin", response_class=HTMLResponse)
async def admin_page(request: Request, actor: str = Depends(require_admin)):
    return templates.TemplateResponse(request=request, name="admin.html", context={"admin_name": actor})

@app.get("/health")
async def health():
    schemes = list_schemes()
    return {
        "status": "ok",
        "version": "2.0.0",
        "scheme_records": len(schemes),
        "verified_records": sum(s.get("verification_status") == "verified" for s in schemes),
        "manual_review_records": sum(s.get("verification_status") != "verified" for s in schemes),
    }

@app.get("/api/schemes")
async def schemes():
    return {"schemes": list_schemes()}

@app.post("/api/match")
async def match(payload: MatchRequest):
    profile = _profile_dict(payload.profile)
    if not profile.get("state") or not profile.get("occupation"):
        return {"results": [], "message_key": "complete_profile", "applicable_count": 0}

    applicable = [scheme for scheme in list_schemes() if _is_applicable(profile, scheme)]
    results = []
    for scheme in applicable:
        eligibility = evaluate(profile, scheme)
        if eligibility["status"] != "not_matched":
            results.append({"scheme": scheme, "eligibility": eligibility})

    order = {"potential_match": 0, "needs_information": 1, "needs_review": 2}
    results.sort(key=lambda item: (
        order.get(item["eligibility"]["status"], 9),
        -item["eligibility"]["score"],
        item["scheme"]["name"],
    ))
    if not applicable:
        message_key = "no_catalogue"
    elif not results:
        message_key = "no_potential_matches"
    else:
        message_key = "results_intro"
    return {
        "results": results,
        "message_key": message_key,
        "applicable_count": len(applicable),
        "filtered_out_count": len(list_schemes()) - len(applicable),
    }

@app.get("/api/schemes/{scheme_id}")
async def scheme_detail(scheme_id: str):
    scheme = get_scheme(scheme_id)
    if not scheme or scheme.get("verification_status") == "archived":
        raise HTTPException(status_code=404, detail="Scheme not found")
    return scheme

@app.post("/api/readiness")
async def application_readiness(payload: ReadinessRequest):
    scheme = get_scheme(payload.scheme_id)
    if not scheme or scheme.get("verification_status") == "archived":
        raise HTTPException(status_code=404, detail="Scheme not found")
    profile = _profile_dict(payload.profile) if payload.profile else {}
    result = evaluate(profile, scheme) if profile else None
    return {
        "scheme_id": scheme["id"],
        "scheme_name": scheme["name"],
        "verification_status": scheme.get("verification_status"),
        "readiness_status": result["status"] if result else "profile_not_supplied",
        "eligibility_checks": result["checks"] if result else [],
        "documents": scheme.get("documents", []),
        "steps": scheme.get("steps", []),
        "application_url": scheme.get("application_url"),
        "sources": scheme.get("sources", []),
        "notice": "This checklist is preparation guidance only. Confirm the latest official requirements before submitting an application.",
    }

@app.post("/api/assistant")
async def assistant(payload: AssistantRequest):
    result = answer_question(payload.query, payload.language, list_schemes())
    return result

@app.get("/api/admin/schemes")
async def admin_schemes(actor: str = Depends(require_admin)):
    return {"schemes": list_schemes(include_archived=True)}

@app.get("/api/admin/audit")
async def admin_audit(actor: str = Depends(require_admin)):
    return {"events": list_audit(150)}

@app.post("/api/admin/schemes/{scheme_id}/verification")
async def update_verification(
    scheme_id: str,
    payload: VerificationUpdate,
    actor: str = Depends(require_admin),
):
    try:
        updated = set_verification_status(
            scheme_id=scheme_id,
            status=payload.status,
            actor=actor,
            reviewer_note=payload.reviewer_note,
            evidence_url=payload.evidence_url,
        )
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    if updated is None:
        raise HTTPException(status_code=404, detail="Scheme not found")
    return {"scheme": updated, "message": "Verification status updated and audit event recorded."}
