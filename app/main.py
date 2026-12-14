import json
import os
import re
import secrets
import smtplib
import time
from email.message import EmailMessage
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, PlainTextResponse, JSONResponse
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
    validate_national_record, save_national_record, verify_national_record, verified_national_records,
    list_admin_national_records, list_national_audit,
)
from app.services.official_routes import list_official_routes, get_official_route
with (ROOT / "data" / "schemes.json").open(encoding="utf-8") as file:
    SEED_SCHEMES = json.load(file)

initialize_database(SEED_SCHEMES)
initialize_national_catalog()
SCHEMES = list_schemes()

app = FastAPI(title="JanSetu", version="3.0.0-alpha.1")
@app.exception_handler(404)
async def not_found_page(request: Request, exc: HTTPException):
    if request.url.path.startswith("/api/"):
        return JSONResponse(status_code=404, content={"detail": exc.detail})
    return templates.TemplateResponse(
        request=request, name="404.html",
        context={"canonical": str(request.base_url).rstrip("/") + request.url.path},
        status_code=404,
    )


app.mount("/static", StaticFiles(directory=str(ROOT / "static")), name="static")
templates = Jinja2Templates(directory=str(ROOT / "templates"))
security = HTTPBasic(auto_error=False)


# First public rollout: Central Government records plus Karnataka state records.
# The catalogue schema still supports every State/UT for later expansion.
LAUNCH_CATALOGUE_REGIONS = {"india", "karnataka"}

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


# Public-facing information pages and contact form.
_CONTACT_ATTEMPTS: dict[str, list[float]] = {}

def _public_page(request: Request, page_type: str, title: str, description: str,
                 heading: str, intro: str, kicker: str = "JANSETU / CITIZEN INFORMATION",
                 blocks: list[dict[str, Any]] | None = None, extra_context: dict[str, Any] | None = None):
    regions = list_regions()
    return templates.TemplateResponse(
        request=request, name="page.html",
        context={
            "page_type": page_type, "title": title, "description": description,
            "canonical": str(request.base_url).rstrip("/") + request.url.path,
            "heading": heading, "intro": intro, "kicker": kicker,
            "regions": regions, "content_blocks": blocks or [], **(extra_context or {}),
        },
    )

def _legacy_scheme_public_record(scheme: dict[str, Any]) -> dict[str, Any]:
    """Adapt a fresh, already-verified legacy scheme into the public directory shape."""
    state = str(scheme.get("state") or "All India")
    is_central = state.casefold() in {"all india", "india", "central"}
    region_id = "india" if is_central else re.sub(r"[^a-z0-9]+", "-", state.casefold()).strip("-")
    category_map = {
        "student": "education", "farmer": "agriculture",
        "self_employed": "employment", "unemployed": "employment",
        "employed": "employment", "senior_citizen": "welfare",
    }
    sources = scheme.get("sources", [])
    first_source = sources[0] if sources else {}
    return {
        "id": scheme["id"], "record_type": "scheme",
        "scope": "central" if is_central else "state", "region_id": region_id,
        "category": category_map.get(scheme.get("category"), scheme.get("category", "public-support")),
        "title": scheme.get("name", "Government scheme"),
        "summary": scheme.get("description", ""),
        "benefits": scheme.get("benefits", ""),
        "department": first_source.get("publisher", "See official source"),
        "eligibility": [
            item.get("label", item.get("field", "Eligibility condition"))
            if isinstance(item, dict) else str(item)
            for item in scheme.get("criteria", [])
        ],
        "documents": scheme.get("documents", []), "steps": scheme.get("steps", []),
        "sources": sources, "official_url": first_source.get("url"),
        "application_url": scheme.get("application_url"),
        "last_verified": scheme.get("last_verified"),
        "status": "verified",
    }


def _public_catalogue_search(record_type: str | None, region: str | None,
                             category: str | None, query: str | None,
                             limit: int, offset: int) -> dict[str, Any]:
    records: list[dict[str, Any]] = []
    catalogue_offset = 0
    while True:
        page = search_national_catalog(
            record_type=record_type, region_id=region, category=category,
            query=query, limit=100, offset=catalogue_offset,
        )
        batch = list(page.get("records", []))
        if not batch:
            break
        records.extend(batch)
        catalogue_offset += len(batch)
        if catalogue_offset >= int(page.get("total", 0)) or len(batch) < 100:
            break
    if record_type in (None, "scheme"):
        term = (query or "").strip().casefold()
        for scheme in list_schemes():
            if scheme.get("verification_status") != "verified" or not scheme.get("last_verified"):
                continue
            item = _legacy_scheme_public_record(scheme)
            if region:
                if region == "india" and item["region_id"] != "india":
                    continue
                if region != "india" and item["region_id"] not in {"india", region}:
                    continue
            if category and item["category"] != category:
                continue
            if term and term not in " ".join([
                item["title"], item["summary"], item["department"], item["category"],
            ]).casefold():
                continue
            if not any(existing.get("id") == item["id"] for existing in records):
                records.append(item)
    if region == "india":
        records = [item for item in records if item.get("region_id") == "india"]
    elif region == "karnataka":
        records = [item for item in records if item.get("region_id") in {"india", "karnataka"}]
    elif region:
        records = []
    else:
        records = [item for item in records if item.get("region_id") in LAUNCH_CATALOGUE_REGIONS]
    records.sort(key=lambda item: str(item.get("title", "")).casefold())
    safe_limit = max(1, min(int(limit), 100))
    safe_offset = max(0, int(offset))
    return {
        "total": len(records), "limit": safe_limit, "offset": safe_offset,
        "records": records[safe_offset:safe_offset + safe_limit],
    }


@app.get("/search", response_class=HTMLResponse)
async def search_page(request: Request, q: str = ""):
    query = q.strip()[:160]
    return _public_page(request, "search", "Search schemes and services",
        "Search published government scheme and public-service information on JanSetu.",
        "Search across public services", "Find scheme and service information from the JanSetu verified catalogue.",
        "JANSETU / SEARCH", extra_context={"query": query})

@app.get("/schemes", response_class=HTMLResponse)
async def schemes_page(request: Request):
    return _public_page(request, "schemes", "Explore Government Schemes",
        "Explore published central and state government scheme information, eligibility, required documents and official application sources.",
        "Find support that may <em>fit your situation.</em>",
        "Explore published scheme information by topic and region. Each public listing is drawn from records that have passed the catalogue's verification workflow.",
        "DISCOVER / GOVERNMENT SCHEMES")

@app.get("/applications", response_class=HTMLResponse)
async def applications_page(request: Request):
    return _public_page(request, "applications", "My Application Journeys",
        "Save and manage multiple independent government scheme and service application journeys on this device.",
        "Keep every application on track.",
        "Create separate journeys, retain document and step checklists, update your own progress and export a backup. This tool does not submit applications or verify external portal status.",
        "JANSETU / APPLICATION MANAGER")

@app.get("/documents", response_class=HTMLResponse)
async def documents_page(request: Request):
    return _public_page(request, "documents", "Government Documents and Services",
        "Find published government service guides, document requirements and official application steps across India.",
        "Documents and services, <em>made clearer.</em>",
        "Explore published public-service guides and understand the documents, steps and official channels involved. Requirements can vary by state and authority.",
        "EXPLORE / DOCUMENT GUIDES")

@app.get("/scheme/{record_id}", response_class=HTMLResponse)
async def scheme_detail_page(request: Request, record_id: str):
    record = get_national_record(record_id)
    if not record:
        legacy = get_scheme(record_id)
        if legacy and legacy.get("verification_status") == "verified" and legacy.get("last_verified"):
            record = _legacy_scheme_public_record(legacy)
    if not record or record.get("record_type") != "scheme":
        raise HTTPException(status_code=404, detail="Published scheme not found")
    title = str(record.get("title") or "Scheme details")
    summary = str(record.get("summary") or "Scheme information and official application guidance.")
    return _public_page(request, "record", title, summary[:155],
        title, summary, "JANSETU / VERIFIED SCHEME", extra_context={"record": record})

@app.get("/document/{record_id}", response_class=HTMLResponse)
async def document_detail_page(request: Request, record_id: str):
    record = get_national_record(record_id)
    if not record:
        record = get_official_route(record_id)
    if not record or record.get("record_type") != "service":
        raise HTTPException(status_code=404, detail="Published service not found")
    title = str(record.get("title") or "Service guide")
    summary = str(record.get("summary") or "Service requirements and application guidance.")
    kicker = "JANSETU / OFFICIAL PORTAL ROUTE" if record.get("guide_status") == "official_portal_route_only" else "JANSETU / VERIFIED SERVICE"
    return _public_page(request, "record", title, summary[:155],
        title, summary, kicker, extra_context={"record": record})

@app.get("/how-it-works", response_class=HTMLResponse)
async def how_it_works_page(request: Request):
    return _public_page(request, "info", "How JanSetu Works",
        "Learn how JanSetu helps citizens discover schemes, understand requirements and find official next steps.",
        "A clearer path from question <em>to next step.</em>",
        "JanSetu brings public information together and explains it in everyday language. It helps you prepare; official departments remain responsible for eligibility decisions and applications.",
        "THE JANSETU APPROACH", [
            {"title":"01 — Discover", "text":"Explore scheme and service information by topic and region. You can also use the scheme finder to compare your basic circumstances with published criteria."},
            {"title":"02 — Understand", "text":"Read plain-language summaries, possible eligibility conditions, document lists and application steps. Missing information is identified where the catalogue supports it."},
            {"title":"03 — Prepare and continue", "text":"Use preparation checklists, review source links and continue through the responsible official department or service portal. JanSetu does not submit applications on your behalf."},
            {"title":"A note about eligibility", "text":"A possible match is not an official eligibility decision or a guarantee of benefits. Departments may apply additional rules, document checks and current notifications."},
        ])

@app.get("/about", response_class=HTMLResponse)
async def about_page(request: Request):
    return _public_page(request, "info", "About JanSetu",
        "Learn about JanSetu's mission to make government schemes and public-service procedures easier to understand.",
        "A bridge between people <em>and public services.</em>",
        "JanSetu is an independent citizen information product built around a simple belief: people should be able to understand the public services available to them without having to decode complicated processes.",
        "ABOUT / OUR PURPOSE", [
            {"title":"Our purpose", "text":"Bring scheme discovery, document guidance and application information into one approachable experience."},
            {"title":"Designed for everyone", "text":"Use clear language, accessible interactions and a mobile-friendly experience so people with different levels of digital confidence can find their next step."},
            {"title":"Independent and transparent", "text":"JanSetu is not a government department and is not affiliated with any government authority. We link to official sources and encourage citizens to verify current rules before acting."},
        ])

@app.get("/guides", response_class=HTMLResponse)
async def guides_page(request: Request):
    return _public_page(request, "guides", "Citizen Guides",
        "Browse published JanSetu guides to government schemes and public services.",
        "Useful information, <em>one clear guide at a time.</em>",
        "Browse published scheme and service records. New guides appear as information is reviewed and approved.",
        "LEARN / CITIZEN GUIDES")

@app.get("/faq", response_class=HTMLResponse)
async def faq_page(request: Request):
    return _public_page(request, "faq", "Frequently Asked Questions",
        "Answers to common questions about JanSetu, scheme information and official applications.",
        "Questions, answered <em>with clarity.</em>",
        "A few things to know before you explore.",
        "HELP / FREQUENT QUESTIONS", [
            {"title":"Is JanSetu a government website?", "text":"No. JanSetu is an independent information product and is not affiliated with any government department or authority."},
            {"title":"Does a scheme match mean I am eligible?", "text":"No. A match is only a preliminary comparison against information in the catalogue. The responsible department makes the final eligibility and approval decision."},
            {"title":"Where should I apply?", "text":"Use the official source and application links shown on a published record. JanSetu does not collect or submit government applications."},
            {"title":"Why are some searches empty?", "text":"The public directories display only records that have passed the verification workflow. We prefer an honest empty result over showing incomplete or unverified information."},
            {"title":"Can procedures and fees change?", "text":"Yes. Requirements may change by state, department and date. Confirm the latest instructions with the issuing authority before applying."},
            {"title":"Can I report an error?", "text":"Yes. Use the Contact page and select 'Report incorrect information'. Include the page title and public source link, but do not send sensitive identity or banking details."},
        ])

@app.get("/contact", response_class=HTMLResponse)
async def contact_page(request: Request):
    return _public_page(request, "contact", "Contact JanSetu",
        "Contact JanSetu with questions, corrections, accessibility feedback or suggestions.",
        "Let's make things <em>clearer.</em>",
        "Send a question, report incorrect information or share feedback. Please do not include sensitive identity, banking or account information.",
        "CONTACT / WE'RE LISTENING")

@app.get("/privacy-policy", response_class=HTMLResponse)
async def privacy_page(request: Request):
    return _public_page(request, "info", "Privacy Policy",
        "Read how JanSetu handles information and protects visitor privacy.",
        "Your information deserves <em>care.</em>",
        "This page describes the intended privacy practices for the JanSetu public website. Update it to reflect the exact hosting, analytics and operational tools enabled before public launch.",
        "POLICIES / PRIVACY", [
            {"title":"Information you enter", "text":"The scheme finder processes the profile fields you submit to return a result. The current matching flow does not save that profile to a JanSetu account. Contact form messages are transmitted to the configured support mailbox."},
            {"title":"Sensitive information", "text":"Do not submit Aadhaar numbers, bank details, passwords, OTPs or other sensitive personal information through JanSetu."},
            {"title":"Cookies and local storage", "text":"The interface may store a theme preference and local preparation checklist state in your browser. Review and disclose any additional analytics or hosting cookies before launch."},
            {"title":"Contact and requests", "text":"Contact the JanSetu team through the Contact page to ask about a message or privacy concern. Configure a monitored support address before publishing this page."},
        ])

@app.get("/terms", response_class=HTMLResponse)
async def terms_page(request: Request):
    return _public_page(request, "info", "Terms of Use",
        "Read the terms for using JanSetu's independent citizen information platform.",
        "A clear understanding <em>before you use JanSetu.</em>",
        "By using JanSetu, you agree to use the information responsibly and verify important requirements with the responsible authority.",
        "POLICIES / TERMS", [
            {"title":"Information, not an official decision", "text":"JanSetu provides general information and guidance. It does not make government decisions, determine final eligibility, issue certificates or submit applications."},
            {"title":"Verify current requirements", "text":"Rules, fees, dates, documents and application routes may change. Check the latest official notification or contact the responsible department before acting."},
            {"title":"External services", "text":"Links to external government websites are provided for convenience. Those services are operated by their respective departments and have their own terms and privacy practices."},
        ])

@app.get("/disclaimer", response_class=HTMLResponse)
async def disclaimer_page(request: Request):
    return _public_page(request, "info", "Disclaimer",
        "Important information about JanSetu's independent status and guidance limitations.",
        "Independent guidance. <em>Official decisions stay official.</em>",
        "JanSetu is an independent information product. It is not a government website, department, agency or authorised representative.",
        "POLICIES / DISCLAIMER", [
            {"title":"No government affiliation", "text":"JanSetu is not affiliated with, endorsed by or operated by the Government of India or any state or union territory government."},
            {"title":"No guarantee of eligibility", "text":"Scheme matches and checklists are informational only. Final eligibility, approval, benefit amounts and application outcomes are decided by the responsible authority."},
            {"title":"Source and freshness", "text":"We aim to link to authoritative sources, but cannot guarantee that every external page is available or that every rule remains unchanged. Check official sources for the latest information."},
        ])

@app.get("/accessibility", response_class=HTMLResponse)
async def accessibility_page(request: Request):
    return _public_page(request, "info", "Accessibility",
        "Learn about JanSetu's accessibility approach and how to report an access barrier.",
        "Public information should be <em>accessible to everyone.</em>",
        "JanSetu aims to provide a clear, keyboard-accessible and responsive experience across devices and screen sizes.",
        "ACCESSIBILITY / INCLUSION", [
            {"title":"Our approach", "text":"We aim to use semantic page structure, visible keyboard focus, labelled form controls, readable contrast and reduced-motion support."},
            {"title":"Language and clarity", "text":"We aim to explain procedures in plain language and progressively expand language support."},
            {"title":"Report a barrier", "text":"Use the Contact page to tell us which page or interaction was difficult to use. Please avoid including sensitive personal information."},
        ])

@app.post("/api/contact")
async def submit_contact(request: Request):
    origin = request.headers.get("origin")
    if origin:
        origin_host = urlparse(origin).netloc.casefold()
        if not origin_host or origin_host != request.headers.get("host", "").casefold():
            raise HTTPException(status_code=403, detail="Contact requests must originate from this site.")
    try:
        payload = await request.json()
    except Exception as error:
        raise HTTPException(status_code=400, detail="Invalid request.") from error
    if not isinstance(payload, dict):
        raise HTTPException(status_code=400, detail="Invalid request.")
    if str(payload.get("website", "")).strip():
        return {"ok": True}
    name = str(payload.get("name", "")).strip()
    email = str(payload.get("email", "")).strip()
    subject = str(payload.get("subject", "")).strip()
    message = str(payload.get("message", "")).strip()
    if not name or len(name) > 100 or not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email) or len(email) > 254:
        raise HTTPException(status_code=422, detail="Enter a valid name and email address.")
    if subject not in {"Question about JanSetu", "Report incorrect information", "Accessibility feedback", "Other feedback"}:
        raise HTTPException(status_code=422, detail="Choose a valid message topic.")
    if len(message) < 10 or len(message) > 4000:
        raise HTTPException(status_code=422, detail="Your message must be between 10 and 4,000 characters.")
    now = time.time()
    ip = request.client.host if request.client else "unknown"
    attempts = [stamp for stamp in _CONTACT_ATTEMPTS.get(ip, []) if now - stamp < 3600]
    if len(attempts) >= 3:
        raise HTTPException(status_code=429, detail="Too many messages. Please try again later.")
    attempts.append(now)
    _CONTACT_ATTEMPTS[ip] = attempts
    smtp_host = os.getenv("HOSTINGER_SMTP_HOST", "smtp.hostinger.com")
    smtp_port = int(os.getenv("HOSTINGER_SMTP_PORT", "465"))
    smtp_user = os.getenv("HOSTINGER_SMTP_USER", "")
    smtp_password = os.getenv("HOSTINGER_SMTP_PASSWORD", "")
    recipient = os.getenv("JANSETU_CONTACT_TO", "")
    sender = os.getenv("JANSETU_CONTACT_FROM", smtp_user)
    if not all((smtp_host, smtp_user, smtp_password, recipient, sender)):
        raise HTTPException(status_code=503, detail="The contact service is not configured yet. Please try again later.")
    mail = EmailMessage()
    mail["Subject"] = f"JanSetu contact: {subject}"
    mail["From"] = sender
    mail["To"] = recipient
    mail["Reply-To"] = email
    mail.set_content(f"Name: {name}\nEmail: {email}\nTopic: {subject}\n\nMessage:\n{message}")
    try:
        if smtp_port == 465:
            with smtplib.SMTP_SSL(smtp_host, smtp_port, timeout=15) as server:
                server.login(smtp_user, smtp_password)
                server.send_message(mail)
        else:
            with smtplib.SMTP(smtp_host, smtp_port, timeout=15) as server:
                server.ehlo()
                server.starttls()
                server.ehlo()
                server.login(smtp_user, smtp_password)
                server.send_message(mail)
    except (OSError, smtplib.SMTPException) as error:
        raise HTTPException(status_code=502, detail="We could not send your message right now. Please try again later.") from error
    return {"ok": True, "message": "Message sent."}

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse(request=request, name="index.html", context={"canonical": str(request.base_url).rstrip("/") + request.url.path})

@app.get("/admin", response_class=HTMLResponse)
async def admin_page(request: Request, actor: str = Depends(require_admin)):
    return templates.TemplateResponse(request=request, name="admin.html", context={"admin_name": actor})

@app.get("/robots.txt", response_class=PlainTextResponse)
async def robots_txt(request: Request):
    base = str(request.base_url).rstrip("/")
    return PlainTextResponse(f"User-agent: *\nAllow: /\nDisallow: /admin\nSitemap: {base}/sitemap.xml\n")

@app.get("/sitemap.xml", response_class=PlainTextResponse)
async def sitemap_xml(request: Request):
    base = str(request.base_url).rstrip("/")
    paths = ["/", "/schemes", "/documents", "/how-it-works", "/about", "/guides",
             "/contact", "/faq", "/privacy-policy", "/terms", "/disclaimer", "/accessibility"]
    urls = [f"<url><loc>{base}{path}</loc></url>" for path in paths]
    for record in verified_national_records(limit=10000):
        prefix = "/scheme/" if record.get("record_type") == "scheme" else "/document/"
        record_id = str(record.get("id", ""))
        if record_id:
            from xml.sax.saxutils import escape
            urls.append(f"<url><loc>{escape(base + prefix + record_id)}</loc></url>")
    for scheme in list_schemes():
        if scheme.get("verification_status") == "verified" and scheme.get("last_verified"):
            from xml.sax.saxutils import escape
            urls.append(f"<url><loc>{escape(base + '/scheme/' + str(scheme['id']))}</loc></url>")
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n' + '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(urls) + "</urlset>"
    return PlainTextResponse(xml, media_type="application/xml")

@app.get("/health")
async def health():
    schemes = list_schemes()
    return {
        "status": "ok",
        "version": "3.0.0-alpha.1",
        "scheme_records": len(schemes),
        "verified_records": sum(s.get("verification_status") == "verified" for s in schemes),
        "manual_review_records": sum(s.get("verification_status") != "verified" for s in schemes),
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

@app.get("/api/v3/coverage")
async def national_coverage():
    return national_catalog_coverage()

@app.get("/api/v3/catalog")
async def national_catalog(
    type: str | None = None,
    region: str | None = None,
    category: str | None = None,
    q: str | None = None,
    limit: int = 30,
    offset: int = 0,
):
    try:
        return _public_catalogue_search(
            record_type=type, region=region, category=category,
            query=q, limit=limit, offset=offset,
        )
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error

@app.get("/api/v3/official-routes")
async def official_service_routes(region: str | None = None, q: str | None = None):
    valid_regions = {item["id"] for item in list_regions()}
    if region and region not in valid_regions:
        raise HTTPException(status_code=422, detail="Unknown region")
    records = list_official_routes(region_id=region, query=q)
    return {"total": len(records), "records": records}


@app.get("/api/v3/catalog/{record_id}")
async def national_catalog_record(record_id: str):
    record = get_national_record(record_id)
    if not record:
        legacy = get_scheme(record_id)
        if legacy and legacy.get("verification_status") == "verified" and legacy.get("last_verified"):
            record = _legacy_scheme_public_record(legacy)
    if not record:
        record = get_official_route(record_id)
    if not record:
        raise HTTPException(status_code=404, detail="Verified catalogue record not found")
    return record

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

    # Preserve the existing eligibility-matching API during the migration.
    # Central + Karnataka scoping is applied to the new public v3 catalogue;
    # the legacy matcher continues to honour already-verified regional records.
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
