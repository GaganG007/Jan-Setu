import json
import os
import re
import secrets
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT.parent / ".env")

from app.database import (
    initialize_database, list_schemes, get_scheme,
    list_audit, save_scheme_record,
)
from app.schemas import MatchRequest, ReadinessRequest, AssistantRequest, NationalAssistantRequest, VerificationUpdate
from app.services.eligibility import evaluate
from app.services.assistant import answer_question
from app.services.national_assistant import answer_national_question
from app.services.scheme_catalog import applicable_to_profile
from app.services.application_readiness import build_readiness
from app.services.scheme_verification import update_scheme_verification
from app.services.national_catalog import (
    initialize_national_catalog, list_regions, list_sources,
    national_catalog_coverage, search_national_catalog, get_national_record,
    validate_national_record, save_national_record, verify_national_record,
    list_admin_national_records, list_national_audit, bootstrap_legacy_schemes, list_verified_districts,
    bootstrap_curated_national_records, validate_location_unit, save_location_unit,
    verify_location_unit, list_admin_location_units, list_verified_location_units,
    list_national_location_audit,
)
from app.services.national_ingestion import (
    parse_import_content, extract_records, ingest_records, sync_myscheme, list_import_runs,
    parse_lgd_import_content, ingest_lgd_units,
)
with (ROOT / "data" / "schemes.json").open(encoding="utf-8") as file:
    SEED_SCHEMES = json.load(file)
with (ROOT / "data" / "national_services.json").open(encoding="utf-8") as file:
    SEED_NATIONAL_SERVICES = json.load(file)

initialize_database(SEED_SCHEMES)
initialize_national_catalog()
SCHEMES = list_schemes()
bootstrap_legacy_schemes(SCHEMES)
bootstrap_curated_national_records(SEED_NATIONAL_SERVICES)

app = FastAPI(title="JanSethu", version="3.0.0-alpha.1")
app.mount("/static", StaticFiles(directory=str(ROOT / "static")), name="static")
templates = Jinja2Templates(directory=str(ROOT / "templates"))
security = HTTPBasic(auto_error=False)


SCHEME_CATEGORIES = {"student", "farmer", "self_employed", "unemployed", "employed", "senior_citizen"}
RULE_OPERATORS = {"eq", "neq", "in", "not_in", "gte", "lte", "between", "any_of", "lte_if", "lte_or_true"}

def _validate_scheme_record(raw: Any, expected_id: str | None = None) -> dict[str, Any]:
    if not isinstance(raw, dict):
        raise ValueError("Scheme data must be a JSON object")
    record = dict(raw)
    scheme_id = str(record.get("id", "")).strip()
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+){1,8}", scheme_id) or len(scheme_id) > 90:
        raise ValueError("Scheme ID must be a lowercase, hyphen-separated slug")
    if expected_id and scheme_id != expected_id:
        raise ValueError("The scheme ID cannot be changed during an edit")
    for field in ("name", "state", "description"):
        if not isinstance(record.get(field), str) or not record[field].strip():
            raise ValueError(f"{field} is required")
    category = record.get("category")
    if category not in SCHEME_CATEGORIES:
        raise ValueError("Choose one of the six supported citizen categories")
    audiences = record.get("audiences")
    if not isinstance(audiences, list) or not audiences or category not in audiences:
        raise ValueError("Audiences must include the scheme's primary category")
    if any(audience not in SCHEME_CATEGORIES for audience in audiences):
        raise ValueError("Audience contains an unsupported citizen category")
    criteria = record.get("criteria")
    if not isinstance(criteria, list) or not criteria:
        raise ValueError("At least one documented eligibility criterion is required")
    for index, condition in enumerate(criteria):
        if not isinstance(condition, dict) or not condition.get("field") or condition.get("op", "eq") not in RULE_OPERATORS:
            raise ValueError(f"Eligibility criterion {index + 1} has an unsupported field or operator")
        if "value" not in condition:
            raise ValueError(f"Eligibility criterion {index + 1} needs a value")
    for field in ("documents", "steps", "sources"):
        if not isinstance(record.get(field), list) or not record[field]:
            raise ValueError(f"At least one {field} entry is required")
    for index, source in enumerate(record["sources"]):
        if not isinstance(source, dict):
            raise ValueError(f"Source {index + 1} must be an object")
        url = source.get("url", "")
        if not isinstance(url, str):
            raise ValueError(f"Source {index + 1} must include a URL string")
        try:
            parsed = urlparse(url)
        except ValueError as error:
            raise ValueError(f"Source {index + 1} must use a valid HTTPS URL") from error
        if parsed.scheme != "https" or not parsed.hostname:
            raise ValueError(f"Source {index + 1} must use a valid HTTPS URL")
        if not source.get("title") or not source.get("publisher"):
            raise ValueError(f"Source {index + 1} needs a title and publisher")
    application_url = record.get("application_url")
    if application_url:
        if not isinstance(application_url, str):
            raise ValueError("Application URL must be a URL string")
        try:
            parsed = urlparse(application_url)
        except ValueError as error:
            raise ValueError("Application URL must use a valid HTTPS URL") from error
        if parsed.scheme != "https" or not parsed.hostname:
            raise ValueError("Application URL must use a valid HTTPS URL")
    for field in ("documents", "steps"):
        if any(not isinstance(item, str) or not item.strip() for item in record[field]):
            raise ValueError(f"Every {field} entry must be non-empty text")
    record.setdefault("benefits", "")
    record.setdefault("exclusions", [])
    record.setdefault("any_of", [])
    record.setdefault("translations", {})
    record["verification_status"] = "manual_review"
    record["last_verified"] = None
    record.pop("verification_evidence_url", None)
    return record

def _profile_dict(profile: Any) -> dict[str, Any]:
    if hasattr(profile, "model_dump"):
        return profile.model_dump(exclude_none=True)
    return profile.dict(exclude_none=True)

def _is_applicable(profile: dict[str, Any], scheme: dict[str, Any]) -> bool:
    return applicable_to_profile(profile, scheme)

def require_admin(
    request: Request,
    credentials: HTTPBasicCredentials | None = Depends(security),
) -> str:
    origin = request.headers.get("origin")
    fetch_site = request.headers.get("sec-fetch-site", "").casefold()
    request_host = request.headers.get("host", "").casefold()
    if fetch_site == "cross-site":
        raise HTTPException(status_code=403, detail="Cross-site admin requests are not allowed")
    if origin:
        origin_host = urlparse(origin).netloc.casefold()
        if not origin_host or origin_host != request_host:
            raise HTTPException(status_code=403, detail="Admin requests must originate from this site")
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
    coverage = national_catalog_coverage()
    return {
        "status": "ok",
        "version": "3.0.0-alpha.1",
        "legacy_scheme_records": len(schemes),
        "legacy_verified_records": sum(s.get("verification_status") == "verified" for s in schemes),
        "legacy_manual_review_records": sum(s.get("verification_status") != "verified" for s in schemes),
        "national_catalogue": {
            "records_total": coverage["records_total"],
            "states_total": coverage["states_total"],
            "union_territories_total": coverage["union_territories_total"],
            "verified_records": sum(region["verified"] for region in coverage["by_region"]),
            "needs_review_records": sum(region["needs_review"] for region in coverage["by_region"]),
            "outdated_records": sum(region["outdated"] for region in coverage["by_region"]),
        },
    }

@app.get("/api/schemes")
async def schemes():
    return {"schemes": list_schemes()}

@app.get("/api/v3/regions")
async def national_regions():
    return {"regions": list_regions()}

@app.get("/api/v3/sources")
async def national_sources():
    return {"sources": list_sources()}

@app.get("/api/v3/districts")
async def national_districts(region: str | None = None):
    try:
        return {"districts": list_verified_districts(region)}
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error



@app.get("/api/v3/locations")
async def national_locations(
    region: str | None = None,
    type: str | None = None,
    district: str | None = None,
    q: str | None = None,
    limit: int = 50,
    offset: int = 0,
):
    try:
        return list_verified_location_units(
            region_id=region, unit_type=type, district_id=district,
            query=q, limit=limit, offset=offset,
        )
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error

@app.get("/api/v3/coverage")
async def national_coverage():
    return national_catalog_coverage()

@app.get("/api/v3/catalog")
async def national_catalog(
    type: str | None = None,
    region: str | None = None,
    district: str | None = None,
    category: str | None = None,
    q: str | None = None,
    limit: int = 30,
    offset: int = 0,
):
    try:
        return search_national_catalog(
            record_type=type, region_id=region, district_id=district, category=category,
            query=q, limit=limit, offset=offset,
        )
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error

@app.get("/api/v3/catalog/{record_id}")
async def national_catalog_record(record_id: str):
    record = get_national_record(record_id)
    if not record:
        raise HTTPException(status_code=404, detail="Verified catalogue record not found")
    return record

@app.get("/api/admin/v3/locations")
async def admin_national_locations(
    status: str | None = "needs_review",
    region: str | None = None,
    type: str | None = None,
    limit: int = 200,
    actor: str = Depends(require_admin),
):
    try:
        return {"locations": list_admin_location_units(status, region, type, limit)}
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error


@app.post("/api/admin/v3/locations/ingest")
async def admin_ingest_lgd_locations(
    payload: dict[str, Any],
    actor: str = Depends(require_admin),
):
    source_id = str(payload.get("source_id") or "lgd-ogd-import").strip()
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,79}", source_id):
        raise HTTPException(status_code=422, detail="source_id must be a lowercase slug")
    mapping = payload.get("mapping")
    if mapping is not None and (
        not isinstance(mapping, dict)
        or any(not isinstance(key, str) or not key.strip() or not isinstance(value, str) or not value.strip()
               for key, value in mapping.items())
    ):
        raise HTTPException(status_code=422, detail="mapping must be an object of non-empty LGD field names to source field paths")
    try:
        file_name = str(payload.get("file_name") or "lgd-import.json")
        if "content" in payload:
            records = parse_lgd_import_content(str(payload.get("content", "")), file_name)
        else:
            records = extract_records(payload)
        return ingest_lgd_units(
            raw_units=records,
            source_id=source_id,
            source_dataset_title=str(payload.get("source_dataset_title") or ""),
            source_url=str(payload.get("source_url") or ""),
            source_updated_on=payload.get("source_updated_on"),
            actor=actor,
            dry_run=bool(payload.get("dry_run", True)),
            mapping=mapping,
            default_unit_type=str(payload.get("default_unit_type") or "district"),
        )
    except (ValueError, TypeError) as error:
        raise HTTPException(status_code=422, detail=str(error)) from error


@app.post("/api/admin/v3/locations/{lgd_code}/verification")
async def admin_verify_lgd_location(
    lgd_code: str,
    payload: dict[str, Any],
    actor: str = Depends(require_admin),
):
    try:
        updated = verify_location_unit(
            lgd_code=lgd_code,
            status=str(payload.get("status") or ""),
            actor=actor,
            reviewer_note=str(payload.get("reviewer_note") or ""),
            evidence_url=payload.get("evidence_url"),
        )
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    if updated is None:
        raise HTTPException(status_code=404, detail="LGD location code not found")
    return {"location": updated, "message": "LGD location review status updated."}


@app.get("/api/admin/v3/locations/audit")
async def admin_lgd_location_audit(
    limit: int = 100,
    actor: str = Depends(require_admin),
):
    return {"events": list_national_location_audit(limit)}


@app.get("/api/admin/v3/catalog")
async def admin_national_catalog(
    type: str | None = None,
    status: str | None = None,
    limit: int = 100,
    actor: str = Depends(require_admin),
):
    try:
        return {"records": list_admin_national_records(type, status, limit)}
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error

@app.get("/api/admin/v3/audit")
async def admin_national_catalog_audit(
    limit: int = 100,
    actor: str = Depends(require_admin),
):
    return {"events": list_national_audit(limit)}


@app.get("/api/admin/v3/ingest/runs")
async def admin_national_import_runs(
    limit: int = 50,
    actor: str = Depends(require_admin),
):
    return {"runs": list_import_runs(limit)}

@app.post("/api/admin/v3/ingest")
async def admin_import_national_catalog(
    payload: dict[str, Any],
    actor: str = Depends(require_admin),
):
    source_id = str(payload.get("source_id") or "manual-import").strip()
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,79}", source_id):
        raise HTTPException(status_code=422, detail="source_id must be a lowercase slug")
    mapping = payload.get("mapping")
    if mapping is not None and (
        not isinstance(mapping, dict)
        or any(not isinstance(key, str) or not key.strip() or not isinstance(value, str) or not value.strip()
               for key, value in mapping.items())
    ):
        raise HTTPException(status_code=422, detail="mapping must be an object of non-empty JanSethu field names to source field paths")
    try:
        if "content" in payload:
            file_name = str(payload.get("file_name") or "import.json")
            records = parse_import_content(str(payload.get("content", "")), file_name, source_id)
        else:
            records = extract_records(payload)
        result = ingest_records(
            raw_records=records,
            source_id=source_id,
            actor=actor,
            dry_run=bool(payload.get("dry_run", True)),
            mapping=mapping,
            default_type=str(payload.get("default_type") or "scheme"),
        )
        return result
    except (ValueError, TypeError) as error:
        raise HTTPException(status_code=422, detail=str(error)) from error

@app.post("/api/admin/v3/ingest/myscheme")
async def admin_sync_myscheme(
    payload: dict[str, Any] | None = None,
    actor: str = Depends(require_admin),
):
    dry_run = True if payload is None else bool(payload.get("dry_run", True))
    try:
        return sync_myscheme(actor=actor, dry_run=dry_run)
    except RuntimeError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error

@app.post("/api/admin/v3/catalog")
async def create_national_catalog_record(
    payload: dict[str, Any],
    actor: str = Depends(require_admin),
):
    try:
        record = validate_national_record(payload.get("record", payload))
        saved = save_national_record(record, actor, str(payload.get("reviewer_note", "")))
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    return {
        "record": saved,
        "message": "Catalogue record saved in needs_review. Verify its official evidence before publication.",
    }

@app.put("/api/admin/v3/catalog/{record_id}")
async def edit_national_catalog_record(
    record_id: str,
    payload: dict[str, Any],
    actor: str = Depends(require_admin),
):
    try:
        record = validate_national_record(payload.get("record", payload), expected_id=record_id)
        saved = save_national_record(
            record, actor, str(payload.get("reviewer_note", "")), expected_id=record_id,
        )
    except KeyError as error:
        raise HTTPException(status_code=404, detail="Catalogue record not found") from error
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    return {
        "record": saved,
        "message": "Catalogue record updated and returned to needs_review.",
    }

@app.post("/api/admin/v3/catalog/{record_id}/verification")
async def review_national_catalog_record(
    record_id: str,
    payload: dict[str, Any],
    actor: str = Depends(require_admin),
):
    try:
        updated = verify_national_record(
            record_id=record_id,
            status=str(payload.get("status", "")),
            actor=actor,
            reviewer_note=str(payload.get("reviewer_note", "")),
            evidence_url=payload.get("evidence_url"),
        )
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    if updated is None:
        raise HTTPException(status_code=404, detail="Catalogue record not found")
    return {"record": updated, "message": "Catalogue verification state updated and audit event recorded."}

@app.post("/api/match")
async def match(payload: MatchRequest):
    profile = _profile_dict(payload.profile)
    if not profile.get("state") or not profile.get("occupation"):
        return {"results": [], "message_key": "complete_profile", "applicable_count": 0}

    applicable = [scheme for scheme in list_schemes() if _is_applicable(profile, scheme)]
    results = []
    excluded_results = []
    for scheme in applicable:
        eligibility = evaluate(profile, scheme)
        item = {"scheme": scheme, "eligibility": eligibility}
        if eligibility["status"] == "not_matched":
            excluded_results.append(item)
        else:
            results.append(item)

    order = {"potential_match": 0, "needs_information": 1, "needs_review": 2, "not_matched": 3}
    for collection in (results, excluded_results):
        collection.sort(key=lambda item: (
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
        "excluded_results": excluded_results,
        "message_key": message_key,
        "applicable_count": len(applicable),
        "excluded_count": len(excluded_results),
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
    documents = scheme.get("documents", [])
    steps = scheme.get("steps", [])
    return {
        "scheme_id": scheme["id"],
        "scheme_name": scheme["name"],
        "verification_status": scheme.get("verification_status"),
        "last_verified": scheme.get("last_verified"),
        "review_due": scheme.get("review_due", True),
        "readiness_status": result["status"] if result else "profile_not_supplied",
        "eligibility_checks": result["checks"] if result else [],
        "eligibility_explanation": result.get("explanation", {}) if result else {},
        "documents": documents,
        "document_items": [{"id": f"{scheme['id']}:document:{index}", "label": item} for index, item in enumerate(documents)],
        "steps": steps,
        "step_items": [{"id": f"{scheme['id']}:step:{index}", "label": item} for index, item in enumerate(steps)],
        "application_url": scheme.get("application_url"),
        "sources": scheme.get("sources", []),
        "translations": scheme.get("translations", {}),
        "notice": "Preparation checklist only. Completing it does not submit an application or confirm eligibility. Confirm the latest official requirements before submitting.",
    }

@app.post("/api/assistant")
async def assistant(payload: AssistantRequest):
    result = answer_question(payload.query, payload.language, list_schemes())
    return result


@app.post("/api/v3/assistant")
async def national_assistant(payload: NationalAssistantRequest):
    try:
        return answer_national_question(
            query=payload.query,
            language=payload.language,
            region_id=payload.region_id,
            district_id=payload.district_id,
        )
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error

@app.get("/api/admin/schemes")
async def admin_schemes(actor: str = Depends(require_admin)):
    return {"schemes": list_schemes(include_archived=True)}

@app.get("/api/admin/audit")
async def admin_audit(actor: str = Depends(require_admin)):
    return {"events": list_audit(150)}

@app.post("/api/admin/schemes")
async def create_scheme_record(payload: dict[str, Any], actor: str = Depends(require_admin)):
    try:
        record = _validate_scheme_record(payload.get("scheme", payload))
        if get_scheme(record["id"]):
            raise ValueError("A scheme with this ID already exists")
        saved = save_scheme_record(record, actor, str(payload.get("reviewer_note", "")))
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    return {"scheme": saved, "message": "Scheme record created in manual review. Verify its sources before publication."}

@app.put("/api/admin/schemes/{scheme_id}")
async def edit_scheme_record(scheme_id: str, payload: dict[str, Any], actor: str = Depends(require_admin)):
    try:
        record = _validate_scheme_record(payload.get("scheme", payload), expected_id=scheme_id)
        if not get_scheme(scheme_id):
            raise HTTPException(status_code=404, detail="Scheme not found")
        saved = save_scheme_record(record, actor, str(payload.get("reviewer_note", "")))
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    return {"scheme": saved, "message": "Scheme record updated and returned to manual review."}

@app.post("/api/admin/schemes/{scheme_id}/verification")
async def update_verification(
    scheme_id: str,
    payload: VerificationUpdate,
    actor: str = Depends(require_admin),
):
    try:
        updated = update_scheme_verification(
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
