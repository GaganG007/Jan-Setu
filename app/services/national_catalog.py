"""National scheme and citizen-service catalogue for JanSethu 3.0.

This module deliberately keeps source discovery separate from publication:
records created by an importer or administrator remain in review until a
human reviewer verifies the official evidence.
"""
from __future__ import annotations

import json
import re
from datetime import datetime, timedelta, timezone
from typing import Any
from urllib.parse import urlparse

from app.database import connect

REGIONS: list[dict[str, str]] = [
    {"id": "andhra-pradesh", "name": "Andhra Pradesh", "kind": "state"},
    {"id": "arunachal-pradesh", "name": "Arunachal Pradesh", "kind": "state"},
    {"id": "assam", "name": "Assam", "kind": "state"},
    {"id": "bihar", "name": "Bihar", "kind": "state"},
    {"id": "chhattisgarh", "name": "Chhattisgarh", "kind": "state"},
    {"id": "goa", "name": "Goa", "kind": "state"},
    {"id": "gujarat", "name": "Gujarat", "kind": "state"},
    {"id": "haryana", "name": "Haryana", "kind": "state"},
    {"id": "himachal-pradesh", "name": "Himachal Pradesh", "kind": "state"},
    {"id": "jharkhand", "name": "Jharkhand", "kind": "state"},
    {"id": "karnataka", "name": "Karnataka", "kind": "state"},
    {"id": "kerala", "name": "Kerala", "kind": "state"},
    {"id": "madhya-pradesh", "name": "Madhya Pradesh", "kind": "state"},
    {"id": "maharashtra", "name": "Maharashtra", "kind": "state"},
    {"id": "manipur", "name": "Manipur", "kind": "state"},
    {"id": "meghalaya", "name": "Meghalaya", "kind": "state"},
    {"id": "mizoram", "name": "Mizoram", "kind": "state"},
    {"id": "nagaland", "name": "Nagaland", "kind": "state"},
    {"id": "odisha", "name": "Odisha", "kind": "state"},
    {"id": "punjab", "name": "Punjab", "kind": "state"},
    {"id": "rajasthan", "name": "Rajasthan", "kind": "state"},
    {"id": "sikkim", "name": "Sikkim", "kind": "state"},
    {"id": "tamil-nadu", "name": "Tamil Nadu", "kind": "state"},
    {"id": "telangana", "name": "Telangana", "kind": "state"},
    {"id": "tripura", "name": "Tripura", "kind": "state"},
    {"id": "uttar-pradesh", "name": "Uttar Pradesh", "kind": "state"},
    {"id": "uttarakhand", "name": "Uttarakhand", "kind": "state"},
    {"id": "west-bengal", "name": "West Bengal", "kind": "state"},
    {"id": "andaman-nicobar", "name": "Andaman and Nicobar Islands", "kind": "union_territory"},
    {"id": "chandigarh", "name": "Chandigarh", "kind": "union_territory"},
    {"id": "dadra-nagar-haveli-daman-diu", "name": "Dadra and Nagar Haveli and Daman and Diu", "kind": "union_territory"},
    {"id": "delhi", "name": "Delhi (NCT)", "kind": "union_territory"},
    {"id": "jammu-kashmir", "name": "Jammu and Kashmir", "kind": "union_territory"},
    {"id": "ladakh", "name": "Ladakh", "kind": "union_territory"},
    {"id": "lakshadweep", "name": "Lakshadweep", "kind": "union_territory"},
    {"id": "puducherry", "name": "Puducherry", "kind": "union_territory"},
]
REGION_BY_ID = {item["id"]: item for item in REGIONS}
RECORD_TYPES = {"scheme", "service"}
SCOPES = {"central", "state", "union_territory", "district", "local_body"}
STATUSES = {"draft", "needs_review", "verified", "outdated", "archived"}

SOURCE_DIRECTORY: list[dict[str, Any]] = [
    {
        "id": "myscheme",
        "name": "myScheme — Government of India",
        "source_type": "national_scheme_catalogue",
        "website_url": "https://www.myscheme.gov.in/",
        "documentation_url": "https://docs.myscheme.in/category/search-versioned-api",
        "publisher": "National e-Governance Division (NeGD), MeitY",
        "coverage": "Central and State/UT government schemes",
        "integration_status": "access_requires_registration",
        "notes": "Official search and scheme-detail API documentation is published. API Setu registration/authorised access must be completed before automated ingestion.",
    },
    {
        "id": "umang",
        "name": "UMANG — Government Services",
        "source_type": "government_service_directory",
        "website_url": "https://web.umang.gov.in/",
        "documentation_url": "https://www.umang.gov.in/",
        "publisher": "National e-Governance Division (NeGD), MeitY",
        "coverage": "Central and State/UT citizen-facing services",
        "integration_status": "catalogue_reference",
        "notes": "Use as an official discovery/reference source. No unauthorised scraping or assumed public API access.",
    },
    {
        "id": "india-gov-services",
        "name": "National Portal of India — Services",
        "source_type": "government_service_directory",
        "website_url": "https://www.india.gov.in/services/",
        "documentation_url": "https://www.india.gov.in/services/state",
        "publisher": "National Portal of India",
        "coverage": "Central and State/UT public services",
        "integration_status": "catalogue_reference",
        "notes": "Official directory for service discovery and routing citizens to department portals.",
    },
    {
        "id": "data-gov-in",
        "name": "Open Government Data Platform India",
        "source_type": "open_data",
        "website_url": "https://data.gov.in/",
        "documentation_url": "https://data.gov.in/",
        "publisher": "Government of India",
        "coverage": "Supplementary government datasets and published APIs",
        "integration_status": "dataset_by_dataset",
        "notes": "Use only datasets with relevant metadata, terms and provenance; it is not treated as a complete scheme directory.",
    },
]

def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

def initialize_national_catalog() -> None:
    """Create 3.0 catalogue tables without changing the 2.1 scheme tables."""
    with connect() as db:
        db.executescript(
            """
            CREATE TABLE IF NOT EXISTS national_catalog_records (
                record_id TEXT PRIMARY KEY,
                record_type TEXT NOT NULL,
                scope TEXT NOT NULL,
                region_id TEXT NOT NULL,
                category TEXT NOT NULL,
                status TEXT NOT NULL,
                data_json TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                last_verified TEXT
            );
            CREATE INDEX IF NOT EXISTS idx_national_type_status
                ON national_catalog_records(record_type, status);
            CREATE INDEX IF NOT EXISTS idx_national_region_status
                ON national_catalog_records(region_id, status);
            CREATE INDEX IF NOT EXISTS idx_national_category
                ON national_catalog_records(category);
            CREATE TABLE IF NOT EXISTS national_catalog_audit (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                record_id TEXT NOT NULL,
                actor TEXT NOT NULL,
                action TEXT NOT NULL,
                old_value_json TEXT,
                new_value_json TEXT,
                reviewer_note TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_national_audit_record
                ON national_catalog_audit(record_id, created_at);
            CREATE TABLE IF NOT EXISTS national_catalog_sources (
                source_id TEXT PRIMARY KEY,
                data_json TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );
            """
        )
        now = _now()
        for source in SOURCE_DIRECTORY:
            db.execute(
                """INSERT INTO national_catalog_sources(source_id, data_json, updated_at)
                   VALUES(?, ?, ?)
                   ON CONFLICT(source_id) DO UPDATE SET
                     data_json=excluded.data_json, updated_at=excluded.updated_at""",
                (source["id"], json.dumps(source, ensure_ascii=False), now),
            )

def list_regions() -> list[dict[str, str]]:
    return [{"id": "india", "name": "All India", "kind": "country"}, *REGIONS]

def list_sources() -> list[dict[str, Any]]:
    with connect() as db:
        rows = db.execute(
            "SELECT data_json FROM national_catalog_sources ORDER BY source_id"
        ).fetchall()
    return [json.loads(row["data_json"]) for row in rows]

def validate_national_record(raw: Any, expected_id: str | None = None) -> dict[str, Any]:
    if not isinstance(raw, dict):
        raise ValueError("Catalogue record must be a JSON object")
    record = dict(raw)
    record_id = str(record.get("id", "")).strip()
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+){1,10}", record_id) or len(record_id) > 100:
        raise ValueError("Record ID must be a lowercase, hyphen-separated slug")
    if expected_id and record_id != expected_id:
        raise ValueError("Record ID cannot be changed during an edit")
    if record.get("record_type") not in RECORD_TYPES:
        raise ValueError("record_type must be 'scheme' or 'service'")
    scope = record.get("scope")
    if scope not in SCOPES:
        raise ValueError("scope must be central, state, union_territory, district or local_body")
    region_id = record.get("region_id")
    if scope == "central" and region_id != "india":
        raise ValueError("Central records must use region_id='india'")
    if scope in {"state", "union_territory"}:
        region = REGION_BY_ID.get(region_id)
        expected_kind = "state" if scope == "state" else "union_territory"
        if not region or region["kind"] != expected_kind:
            raise ValueError(f"{scope} records need a matching region_id")
    if scope in {"district", "local_body"} and region_id not in REGION_BY_ID:
        raise ValueError("District/local-body records must identify their parent State or Union Territory")
    if scope == "district":
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", str(record.get("district_id") or "")):
            raise ValueError("District-scoped records need a lowercase district_id")
        if not str(record.get("district_name") or "").strip():
            raise ValueError("District-scoped records need a district_name")
    for field in ("title", "summary", "department", "category"):
        if not isinstance(record.get(field), str) or not record[field].strip():
            raise ValueError(f"{field} is required")
    for field in ("eligibility", "documents", "steps", "sources"):
        if not isinstance(record.get(field), list):
            raise ValueError(f"{field} must be a list")
    if not record["sources"]:
        raise ValueError("At least one official source is required")
    for index, source in enumerate(record["sources"]):
        if not isinstance(source, dict):
            raise ValueError(f"Source {index + 1} must be an object")
        url = source.get("url")
        if not isinstance(url, str):
            raise ValueError(f"Source {index + 1} needs a URL")
        try:
            parsed = urlparse(url)
        except ValueError as error:
            raise ValueError(f"Source {index + 1} needs a valid HTTPS URL") from error
        if parsed.scheme != "https" or not parsed.hostname:
            raise ValueError(f"Source {index + 1} needs a valid HTTPS URL")
        if not source.get("title") or not source.get("publisher"):
            raise ValueError(f"Source {index + 1} needs a title and publisher")
    for field in ("official_url", "application_url"):
        url = record.get(field)
        if url:
            if not isinstance(url, str):
                raise ValueError(f"{field} must be a URL string")
            try:
                parsed = urlparse(url)
            except ValueError as error:
                raise ValueError(f"{field} must be a valid HTTPS URL") from error
            if parsed.scheme != "https" or not parsed.hostname:
                raise ValueError(f"{field} must be a valid HTTPS URL")
    for field in ("eligibility", "documents", "steps"):
        if any(not isinstance(item, (str, dict)) or not item for item in record[field]):
            raise ValueError(f"{field} entries must be non-empty text or objects")
    record.setdefault("benefits", "")
    record.setdefault("languages", ["en"])
    record.setdefault("tags", [])
    record["status"] = "needs_review"
    record["last_verified"] = None
    record["review_note"] = ""
    return record

def _record_from_row(row: Any) -> dict[str, Any]:
    return json.loads(row["data_json"])

def save_national_record(
    record: dict[str, Any],
    actor: str,
    reviewer_note: str = "",
    expected_id: str | None = None,
) -> dict[str, Any]:
    now = _now()
    with connect() as db:
        existing = db.execute(
            "SELECT data_json, status FROM national_catalog_records WHERE record_id=?",
            (record["id"],),
        ).fetchone()
        if expected_id and not existing:
            raise KeyError(record["id"])
        if not expected_id and existing:
            raise ValueError("A record with this ID already exists")
        old_data = json.loads(existing["data_json"]) if existing else None
        saved = dict(record)
        saved["status"] = "needs_review"
        saved["last_verified"] = None
        db.execute(
            """INSERT INTO national_catalog_records
               (record_id, record_type, scope, region_id, category, status, data_json,
                created_at, updated_at, last_verified)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, NULL)
               ON CONFLICT(record_id) DO UPDATE SET
                 record_type=excluded.record_type, scope=excluded.scope,
                 region_id=excluded.region_id, category=excluded.category,
                 status='needs_review', data_json=excluded.data_json,
                 updated_at=excluded.updated_at, last_verified=NULL""",
            (
                saved["id"], saved["record_type"], saved["scope"], saved["region_id"],
                saved["category"], "needs_review", json.dumps(saved, ensure_ascii=False),
                now, now,
            ),
        )
        db.execute(
            """INSERT INTO national_catalog_audit
               (record_id, actor, action, old_value_json, new_value_json, reviewer_note, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                saved["id"], actor,
                "record_updated_reverification_required" if old_data else "record_created_needs_review",
                json.dumps(old_data, ensure_ascii=False) if old_data else None,
                json.dumps(saved, ensure_ascii=False), reviewer_note, now,
            ),
        )
    return saved

def verify_national_record(
    record_id: str,
    status: str,
    actor: str,
    reviewer_note: str,
    evidence_url: str | None = None,
) -> dict[str, Any] | None:
    if status not in {"verified", "needs_review", "outdated", "archived"}:
        raise ValueError("Unsupported review status")
    if status == "verified":
        if len(reviewer_note.strip()) < 20:
            raise ValueError("A verification note of at least 20 characters is required")
        if not evidence_url:
            raise ValueError("An official evidence URL is required to verify a record")
        try:
            parsed = urlparse(evidence_url)
        except ValueError as error:
            raise ValueError("Evidence URL must be a valid HTTPS URL") from error
        if parsed.scheme != "https" or not parsed.hostname:
            raise ValueError("Evidence URL must be a valid HTTPS URL")
        evidence_host = parsed.hostname.casefold()
    with connect() as db:
        row = db.execute(
            "SELECT data_json, status FROM national_catalog_records WHERE record_id=?",
            (record_id,),
        ).fetchone()
        if not row:
            return None
        old_data = json.loads(row["data_json"])
        if status == "verified":
            source_hosts = {
                (urlparse(item.get("url", "")).hostname or "").casefold()
                for item in old_data.get("sources", [])
                if isinstance(item, dict) and item.get("url")
            }
            trusted_domain = evidence_host.endswith((".gov.in", ".nic.in", ".gov"))
            if evidence_host not in source_hosts and not trusted_domain:
                raise ValueError("Verification evidence must use a listed source host or an official government domain")
        updated = dict(old_data)
        updated["status"] = status
        updated["review_note"] = reviewer_note.strip()
        updated["verification_evidence_url"] = evidence_url if status == "verified" else None
        updated["last_verified"] = _now() if status == "verified" else None
        db.execute(
            """UPDATE national_catalog_records
               SET status=?, data_json=?, last_verified=?, updated_at=?
               WHERE record_id=?""",
            (status, json.dumps(updated, ensure_ascii=False), updated["last_verified"], _now(), record_id),
        )
        db.execute(
            """INSERT INTO national_catalog_audit
               (record_id, actor, action, old_value_json, new_value_json, reviewer_note, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                record_id, actor, f"record_status_{status}",
                json.dumps(old_data, ensure_ascii=False), json.dumps(updated, ensure_ascii=False),
                reviewer_note, _now(),
            ),
        )
        return updated

def search_national_catalog(
    record_type: str | None = None,
    region_id: str | None = None,
    district_id: str | None = None,
    category: str | None = None,
    query: str | None = None,
    limit: int = 30,
    offset: int = 0,
) -> dict[str, Any]:
    if record_type and record_type not in RECORD_TYPES:
        raise ValueError("type must be scheme or service")
    if region_id and region_id not in {"india", *REGION_BY_ID.keys()}:
        raise ValueError("Unknown region_id")
    clauses = ["status='verified'"]
    params: list[Any] = []
    if record_type:
        clauses.append("record_type=?")
        params.append(record_type)
    if region_id:
        if region_id == "india":
            clauses.append("region_id='india'")
        else:
            clauses.append("region_id IN ('india', ?)")
            params.append(region_id)
    if district_id:
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", district_id):
            raise ValueError("district_id must be a lowercase slug")
        if not region_id or region_id == "india":
            raise ValueError("Select a State/UT when filtering by district")
        clauses.append("(scope IN ('central','state','union_territory') OR json_extract(data_json, '$.district_id')=?)")
        params.append(district_id)
    if category:
        clauses.append("category=?")
        params.append(category)
    if query:
        clauses.append("(lower(json_extract(data_json, '$.title')) LIKE ? OR lower(json_extract(data_json, '$.summary')) LIKE ? OR lower(json_extract(data_json, '$.department')) LIKE ? OR lower(json_extract(data_json, '$.category')) LIKE ?)")
        term = f"%{query.strip().casefold()}%"
        params.extend([term, term, term, term])
    where = " AND ".join(clauses)
    limit = max(1, min(int(limit), 100))
    offset = max(0, int(offset))
    with connect() as db:
        total = db.execute(
            f"SELECT COUNT(*) AS count FROM national_catalog_records WHERE {where}", params
        ).fetchone()["count"]
        rows = db.execute(
            f"""SELECT data_json FROM national_catalog_records WHERE {where}
                ORDER BY json_extract(data_json, '$.title') COLLATE NOCASE
                LIMIT ? OFFSET ?""",
            [*params, limit, offset],
        ).fetchall()
    return {"total": total, "limit": limit, "offset": offset, "records": [_record_from_row(row) for row in rows]}

def verified_national_records(
    region_id: str | None = None,
    district_id: str | None = None,
    limit: int = 10000,
) -> list[dict[str, Any]]:
    """Return verified records for retrieval; district views include Central, State and selected district."""
    clauses = ["status='verified'"]
    params: list[Any] = []
    if region_id:
        if region_id not in {"india", *REGION_BY_ID.keys()}:
            raise ValueError("Unknown region_id")
        if region_id == "india":
            clauses.append("region_id='india'")
        else:
            clauses.append("region_id IN ('india', ?)")
            params.append(region_id)
    if district_id:
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", district_id):
            raise ValueError("district_id must be a lowercase slug")
        if not region_id or region_id == "india":
            raise ValueError("Select a State/UT when filtering by district")
        clauses.append("(scope IN ('central','state','union_territory') OR json_extract(data_json, '$.district_id')=?)")
        params.append(district_id)
    with connect() as db:
        rows = db.execute(
            f"""SELECT data_json FROM national_catalog_records
                WHERE {' AND '.join(clauses)}
                ORDER BY updated_at DESC LIMIT ?""",
            [*params, max(1, min(int(limit), 10000))],
        ).fetchall()
    return [_record_from_row(row) for row in rows]

def get_national_record(record_id: str) -> dict[str, Any] | None:
    with connect() as db:
        row = db.execute(
            "SELECT data_json FROM national_catalog_records WHERE record_id=? AND status='verified'",
            (record_id,),
        ).fetchone()
    return _record_from_row(row) if row else None

def list_admin_national_records(
    record_type: str | None = None,
    status: str | None = None,
    limit: int = 100,
) -> list[dict[str, Any]]:
    clauses = ["1=1"]
    params: list[Any] = []
    if record_type:
        if record_type not in RECORD_TYPES:
            raise ValueError("type must be scheme or service")
        clauses.append("record_type=?")
        params.append(record_type)
    if status:
        if status not in STATUSES:
            raise ValueError("Unsupported status filter")
        clauses.append("status=?")
        params.append(status)
    with connect() as db:
        rows = db.execute(
            f"""SELECT data_json FROM national_catalog_records WHERE {' AND '.join(clauses)}
                ORDER BY updated_at DESC LIMIT ?""",
            [*params, max(1, min(int(limit), 500))],
        ).fetchall()
    return [_record_from_row(row) for row in rows]

def national_catalog_coverage() -> dict[str, Any]:
    with connect() as db:
        rows = db.execute(
            """SELECT region_id, record_type, status, COUNT(*) AS count
               FROM national_catalog_records GROUP BY region_id, record_type, status"""
        ).fetchall()
    counts: dict[str, dict[str, int]] = {}
    for row in rows:
        region = counts.setdefault(row["region_id"], {"schemes": 0, "services": 0, "verified": 0, "needs_review": 0, "outdated": 0})
        region[row["record_type"] + "s"] += row["count"]
        if row["status"] == "verified":
            region["verified"] += row["count"]
        elif row["status"] == "needs_review":
            region["needs_review"] += row["count"]
        elif row["status"] == "outdated":
            region["outdated"] += row["count"]
    return {
        "regions_total": len(REGIONS),
        "states_total": sum(item["kind"] == "state" for item in REGIONS),
        "union_territories_total": sum(item["kind"] == "union_territory" for item in REGIONS),
        "records_total": sum(item["schemes"] + item["services"] for item in counts.values()),
        "by_region": [
            {**region, **counts.get(region["id"], {"schemes": 0, "services": 0, "verified": 0, "needs_review": 0, "outdated": 0})}
            for region in list_regions()
        ],
    }

def list_national_audit(limit: int = 100) -> list[dict[str, Any]]:
    with connect() as db:
        rows = db.execute(
            """SELECT record_id, actor, action, old_value_json, new_value_json,
                      reviewer_note, created_at
               FROM national_catalog_audit ORDER BY id DESC LIMIT ?""",
            (max(1, min(int(limit), 500)),),
        ).fetchall()
    events = []
    for row in rows:
        events.append({
            "record_id": row["record_id"], "actor": row["actor"], "action": row["action"],
            "old_value": json.loads(row["old_value_json"]) if row["old_value_json"] else None,
            "new_value": json.loads(row["new_value_json"]) if row["new_value_json"] else None,
            "reviewer_note": row["reviewer_note"], "created_at": row["created_at"],
        })
    return events


def bootstrap_legacy_schemes(legacy_schemes: list[dict[str, Any]]) -> int:
    """Mirror the researched 2.1 scheme catalogue into the 3.0 unified directory."""
    aliases = {
        "delhi": "delhi",
        "andaman and nicobar islands": "andaman-nicobar",
        "dadra and nagar haveli and daman and diu": "dadra-nagar-haveli-daman-diu",
    }
    inserted = 0
    now = _now()
    with connect() as db:
        for scheme in legacy_schemes:
            scheme_id = str(scheme.get("id") or "").strip()
            if not scheme_id or db.execute(
                "SELECT 1 FROM national_catalog_records WHERE record_id=?",
                ("scheme-" + scheme_id,),
            ).fetchone():
                continue
            state = str(scheme.get("state") or "").strip()
            state_key = state.casefold()
            region_id = "india" if state_key in {"all india", "india", "central"} else aliases.get(state_key)
            if not region_id:
                region_id = next(
                    (key for key, region in REGION_BY_ID.items() if region["name"].casefold() == state_key),
                    None,
                )
            if not region_id:
                continue
            scope = "central" if region_id == "india" else (
                "state" if REGION_BY_ID[region_id]["kind"] == "state" else "union_territory"
            )
            sources = scheme.get("sources") or []
            if not sources:
                continue
            stored_status = scheme.get("stored_verification_status") or scheme.get("verification_status") or "manual_review"
            verified_date = scheme.get("last_verified")
            status = (
                "verified" if stored_status == "verified" and not scheme.get("review_due", False) and verified_date
                else "needs_review"
            )
            record = {
                "id": "scheme-" + scheme_id,
                "record_type": "scheme",
                "scope": scope,
                "region_id": region_id,
                "category": scheme.get("category") or "general",
                "title": scheme.get("name") or scheme_id,
                "summary": scheme.get("description") or "",
                "department": (sources[0].get("publisher") if sources else None) or "Government department",
                "eligibility": scheme.get("criteria") or [],
                "documents": scheme.get("documents") or [],
                "steps": scheme.get("steps") or [],
                "benefits": scheme.get("benefits") or "",
                "official_url": (sources[0].get("url") if sources else None),
                "application_url": scheme.get("application_url"),
                "sources": sources,
                "tags": scheme.get("audiences") or [],
                "languages": ["en", "kn", "hi"],
                "translations": scheme.get("translations") or {},
                "source_record_id": scheme_id,
                "verification_note": scheme.get("verification_note") or "",
                "verification_evidence_url": scheme.get("verification_evidence_url") or (sources[0].get("url") if status == "verified" else None),
                "last_verified": verified_date if status == "verified" else None,
                "status": status,
            }
            db.execute(
                """INSERT INTO national_catalog_records
                   (record_id, record_type, scope, region_id, category, status, data_json,
                    created_at, updated_at, last_verified)
                   VALUES (?, 'scheme', ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    record["id"], scope, region_id, record["category"], status,
                    json.dumps(record, ensure_ascii=False), now, now, record["last_verified"],
                ),
            )
            db.execute(
                """INSERT INTO national_catalog_audit
                   (record_id, actor, action, old_value_json, new_value_json, reviewer_note, created_at)
                   VALUES (?, 'system', 'legacy_scheme_catalogue_migrated', NULL, ?, ?, ?)""",
                (
                    record["id"], json.dumps(record, ensure_ascii=False),
                    "Imported from the previously reviewed JanSethu scheme catalogue; existing verification status preserved.",
                    now,
                ),
            )
            inserted += 1
    return inserted


def bootstrap_curated_records(records: list[dict[str, Any]]) -> int:
    """Insert validated, source-backed initial service records once."""
    inserted = 0
    now = _now()
    with connect() as db:
        for raw in records:
            record = validate_national_record(raw)
            record_id = record["id"]
            if db.execute(
                "SELECT 1 FROM national_catalog_records WHERE record_id=?", (record_id,)
            ).fetchone():
                continue
            requested_status = raw.get("status", "needs_review")
            status = "needs_review"
            if requested_status == "verified":
                evidence_url = raw.get("verification_evidence_url") or record["sources"][0]["url"]
                try:
                    evidence_host = (urlparse(evidence_url).hostname or "").casefold()
                except ValueError:
                    evidence_host = ""
                source_hosts = {
                    (urlparse(item["url"]).hostname or "").casefold()
                    for item in record["sources"]
                }
                if (
                    raw.get("last_verified")
                    and len(str(raw.get("verification_note") or "").strip()) >= 20
                    and evidence_host
                    and (
                        evidence_host in source_hosts
                        or evidence_host.endswith((".gov.in", ".nic.in", ".gov"))
                    )
                ):
                    status = "verified"
                    record["verification_evidence_url"] = evidence_url
                    record["last_verified"] = raw["last_verified"]
                    record["verification_note"] = str(raw["verification_note"]).strip()
            record["status"] = status
            db.execute(
                """INSERT INTO national_catalog_records
                   (record_id, record_type, scope, region_id, category, status, data_json,
                    created_at, updated_at, last_verified)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    record_id, record["record_type"], record["scope"], record["region_id"],
                    record["category"], status, json.dumps(record, ensure_ascii=False),
                    now, now, record.get("last_verified") if status == "verified" else None,
                ),
            )
            db.execute(
                """INSERT INTO national_catalog_audit
                   (record_id, actor, action, old_value_json, new_value_json, reviewer_note, created_at)
                   VALUES (?, 'system', 'curated_service_seed_added', NULL, ?, ?, ?)""",
                (
                    record_id, json.dumps(record, ensure_ascii=False),
                    record.get("verification_note", "Initial curated service seed."), now,
                ),
            )
            inserted += 1
    return inserted
def expire_stale_national_records(review_after_days: int = 90) -> int:
    """Remove records older than the freshness window from public use."""
    cutoff = datetime.now(timezone.utc) - timedelta(days=max(1, review_after_days))
    changed = 0
    with connect() as db:
        rows = db.execute(
            "SELECT record_id, data_json, last_verified FROM national_catalog_records WHERE status='verified'"
        ).fetchall()
        for row in rows:
            value = row["last_verified"]
            if not value:
                is_stale = True
            else:
                try:
                    parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
                    if parsed.tzinfo is None:
                        parsed = parsed.replace(tzinfo=timezone.utc)
                    is_stale = parsed < cutoff
                except ValueError:
                    is_stale = True
            if not is_stale:
                continue
            old_data = json.loads(row["data_json"])
            updated = dict(old_data)
            updated["status"] = "outdated"
            updated["review_note"] = (
                "Automatically moved out of public search because its last verification "
                f"date is older than the {review_after_days}-day JanSethu freshness window. "
                "Re-check the current issuing-department source before restoring it."
            )
            now = _now()
            db.execute(
                "UPDATE national_catalog_records SET status='outdated', data_json=?, updated_at=? WHERE record_id=?",
                (json.dumps(updated, ensure_ascii=False), now, row["record_id"]),
            )
            db.execute(
                """INSERT INTO national_catalog_audit
                   (record_id, actor, action, old_value_json, new_value_json, reviewer_note, created_at)
                   VALUES (?, 'system', 'verification_expired', ?, ?, ?, ?)""",
                (
                    row["record_id"], json.dumps(old_data, ensure_ascii=False),
                    json.dumps(updated, ensure_ascii=False), updated["review_note"], now,
                ),
            )
            changed += 1
    return changed
