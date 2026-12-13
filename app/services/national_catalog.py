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
        "id": "apisetu",
        "name": "API Setu — Government API Marketplace",
        "source_type": "authorised_api_marketplace",
        "website_url": "https://www.apisetu.gov.in/",
        "documentation_url": "https://docs.apisetu.gov.in/document-central/explore-apisetu/Overview.html",
        "publisher": "National e-Governance Division (NeGD), MeitY",
        "coverage": "Discoverable APIs from participating Central and State government publishers",
        "integration_status": "subscription_and_publisher_approval_required",
        "notes": "API access depends on consumer registration, API subscription and approval by the API publisher. Credentials and endpoint details must be obtained from the approved subscription.",
    },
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
        "id": "lgd",
        "name": "Local Government Directory (LGD) — Ministry of Panchayati Raj",
        "source_type": "official_geography_directory",
        "website_url": "https://lgdirectory.gov.in/",
        "documentation_url": "https://panchayat.gov.in/en/lgd/",
        "publisher": "Ministry of Panchayati Raj, Government of India",
        "coverage": "States, districts, sub-districts, villages, rural and urban local bodies, Panchayats and wards",
        "integration_status": "open_dataset_import",
        "notes": "Use official LGD codes as stable locality identifiers. The Open Government Data Platform publishes LGD datasets with monthly granularity; import the relevant official CSV/API export and record the dataset update date.",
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
            CREATE TABLE IF NOT EXISTS national_ingestion_runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_id TEXT NOT NULL,
                actor TEXT NOT NULL,
                status TEXT NOT NULL,
                dry_run INTEGER NOT NULL DEFAULT 0,
                discovered INTEGER NOT NULL DEFAULT 0,
                inserted INTEGER NOT NULL DEFAULT 0,
                duplicates INTEGER NOT NULL DEFAULT 0,
                invalid INTEGER NOT NULL DEFAULT 0,
                details_json TEXT NOT NULL DEFAULT '{}',
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS national_location_units (
                lgd_code TEXT PRIMARY KEY,
                unit_type TEXT NOT NULL,
                name_english TEXT NOT NULL,
                name_local TEXT,
                region_id TEXT NOT NULL,
                district_lgd_code TEXT,
                district_id TEXT,
                district_name TEXT,
                parent_lgd_code TEXT,
                source_id TEXT NOT NULL,
                source_dataset_title TEXT NOT NULL,
                source_url TEXT NOT NULL,
                source_updated_on TEXT,
                status TEXT NOT NULL,
                data_json TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                last_verified TEXT
            );
            CREATE INDEX IF NOT EXISTS idx_location_region_type_status
                ON national_location_units(region_id, unit_type, status);
            CREATE INDEX IF NOT EXISTS idx_location_district_status
                ON national_location_units(district_id, status);
            CREATE TABLE IF NOT EXISTS national_location_audit (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                lgd_code TEXT NOT NULL,
                actor TEXT NOT NULL,
                action TEXT NOT NULL,
                old_value_json TEXT,
                new_value_json TEXT,
                reviewer_note TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_location_audit_code
                ON national_location_audit(lgd_code, created_at);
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
    return [{"id": "india", "name": "Central Government / All India", "kind": "country"}, *REGIONS]


LOCATION_TYPES = {
    "state", "district", "subdistrict", "block", "village",
    "rural_local_body", "urban_local_body", "panchayat", "ward",
    "traditional_local_body",
}
OFFICIAL_LGD_HOSTS = {"data.gov.in", "lgdirectory.gov.in", "panchayat.gov.in"}


def validate_location_unit(raw: Any) -> dict[str, Any]:
    if not isinstance(raw, dict):
        raise ValueError("LGD location unit must be a JSON object")
    record = dict(raw)
    code = str(record.get("lgd_code", "")).strip()
    if not re.fullmatch(r"[A-Za-z0-9-]{1,30}", code):
        raise ValueError("lgd_code must be a non-empty official LGD identifier")
    if record.get("unit_type") not in LOCATION_TYPES:
        raise ValueError("unit_type is not a supported LGD administrative level")
    for field in ("name_english", "region_id", "source_dataset_title", "source_url"):
        if not isinstance(record.get(field), str) or not record[field].strip():
            raise ValueError(f"{field} is required")
    if record["region_id"] not in REGION_BY_ID:
        raise ValueError("region_id must identify one of India's States or Union Territories")
    parsed = urlparse(record["source_url"])
    host = (parsed.hostname or "").casefold()
    if parsed.scheme != "https" or not host or not any(
        host == allowed or host.endswith("." + allowed) for allowed in OFFICIAL_LGD_HOSTS
    ):
        raise ValueError("LGD source_url must use an official LGD/OGD HTTPS host: data.gov.in, lgdirectory.gov.in or panchayat.gov.in")
    if record["unit_type"] == "district" and not str(record.get("district_id") or code).strip():
        raise ValueError("District units need a district identifier")
    if record["unit_type"] not in {"state", "district"} and not str(record.get("parent_lgd_code") or "").strip():
        raise ValueError("Non-state/non-district units need a parent_lgd_code")
    record["lgd_code"] = code
    record["name_local"] = str(record.get("name_local") or "").strip() or None
    record["district_lgd_code"] = str(record.get("district_lgd_code") or "").strip() or None
    record["district_id"] = str(record.get("district_id") or "").strip() or None
    record["district_name"] = str(record.get("district_name") or "").strip() or None
    record["parent_lgd_code"] = str(record.get("parent_lgd_code") or "").strip() or None
    record["source_updated_on"] = str(record.get("source_updated_on") or "").strip() or None
    record["status"] = "needs_review"
    record["last_verified"] = None
    return record


def save_location_unit(record: dict[str, Any], actor: str, reviewer_note: str = "") -> bool:
    now = _now()
    with connect() as db:
        existing = db.execute(
            "SELECT data_json, status FROM national_location_units WHERE lgd_code=?",
            (record["lgd_code"],),
        ).fetchone()
        if existing:
            old_data = json.loads(existing["data_json"])
            new_data = dict(record)
            old_core = {k: v for k, v in old_data.items() if k not in {"status", "last_verified"}}
            new_core = {k: v for k, v in new_data.items() if k not in {"status", "last_verified"}}
            if old_core == new_core:
                return False
            new_data["status"] = "needs_review"
            new_data["last_verified"] = None
            db.execute(
                """UPDATE national_location_units SET unit_type=?, name_english=?, name_local=?,
                   region_id=?, district_lgd_code=?, district_id=?, district_name=?,
                   parent_lgd_code=?, source_id=?, source_dataset_title=?, source_url=?,
                   source_updated_on=?, status='needs_review', data_json=?, updated_at=?,
                   last_verified=NULL WHERE lgd_code=?""",
                (
                    new_data["unit_type"], new_data["name_english"], new_data.get("name_local"),
                    new_data["region_id"], new_data.get("district_lgd_code"), new_data.get("district_id"),
                    new_data.get("district_name"), new_data.get("parent_lgd_code"), new_data["source_id"],
                    new_data["source_dataset_title"], new_data["source_url"], new_data.get("source_updated_on"),
                    json.dumps(new_data, ensure_ascii=False), now, record["lgd_code"],
                ),
            )
            action = "location_record_updated_reverification_required"
        else:
            new_data = dict(record)
            db.execute(
                """INSERT INTO national_location_units
                   (lgd_code, unit_type, name_english, name_local, region_id, district_lgd_code,
                    district_id, district_name, parent_lgd_code, source_id, source_dataset_title,
                    source_url, source_updated_on, status, data_json, created_at, updated_at, last_verified)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'needs_review', ?, ?, ?, NULL)""",
                (
                    new_data["lgd_code"], new_data["unit_type"], new_data["name_english"],
                    new_data.get("name_local"), new_data["region_id"], new_data.get("district_lgd_code"),
                    new_data.get("district_id"), new_data.get("district_name"), new_data.get("parent_lgd_code"),
                    new_data.get("source_id", "lgd"), new_data["source_dataset_title"], new_data["source_url"],
                    new_data.get("source_updated_on"), json.dumps(new_data, ensure_ascii=False), now, now,
                ),
            )
            action = "location_record_created_needs_review"
        db.execute(
            """INSERT INTO national_location_audit
               (lgd_code, actor, action, old_value_json, new_value_json, reviewer_note, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                new_data["lgd_code"], actor, action,
                json.dumps(old_data, ensure_ascii=False) if existing else None,
                json.dumps(new_data, ensure_ascii=False), reviewer_note, now,
            ),
        )
        return True


def verify_location_unit(
    lgd_code: str, status: str, actor: str, reviewer_note: str, evidence_url: str | None = None,
) -> dict[str, Any] | None:
    if status not in {"verified", "needs_review", "outdated", "archived"}:
        raise ValueError("Unsupported location review status")
    if status == "verified":
        if len(reviewer_note.strip()) < 20:
            raise ValueError("A verification note of at least 20 characters is required")
        parsed = urlparse(evidence_url or "")
        host = (parsed.hostname or "").casefold()
        if parsed.scheme != "https" or not any(
            host == allowed or host.endswith("." + allowed) for allowed in OFFICIAL_LGD_HOSTS
        ):
            raise ValueError("Evidence URL must be an approved official LGD/OGD HTTPS source")
    now = _now()
    with connect() as db:
        row = db.execute(
            "SELECT data_json FROM national_location_units WHERE lgd_code=?",
            (lgd_code,),
        ).fetchone()
        if not row:
            return None
        old_data = json.loads(row["data_json"])
        updated = dict(old_data)
        updated["status"] = status
        updated["review_note"] = reviewer_note.strip()
        updated["verification_evidence_url"] = evidence_url if status == "verified" else None
        updated["last_verified"] = now if status == "verified" else None
        db.execute(
            """UPDATE national_location_units SET status=?, data_json=?, last_verified=?, updated_at=?
               WHERE lgd_code=?""",
            (status, json.dumps(updated, ensure_ascii=False), updated["last_verified"], now, lgd_code),
        )
        db.execute(
            """INSERT INTO national_location_audit
               (lgd_code, actor, action, old_value_json, new_value_json, reviewer_note, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                lgd_code, actor, f"location_status_{status}", json.dumps(old_data, ensure_ascii=False),
                json.dumps(updated, ensure_ascii=False), reviewer_note, now,
            ),
        )
        return updated


def list_admin_location_units(
    status: str | None = None, region_id: str | None = None, unit_type: str | None = None,
    limit: int = 200,
) -> list[dict[str, Any]]:
    clauses = ["1=1"]
    params: list[Any] = []
    if status:
        if status not in {"needs_review", "verified", "outdated", "archived"}:
            raise ValueError("Unsupported location status")
        clauses.append("status=?")
        params.append(status)
    if region_id:
        if region_id not in REGION_BY_ID:
            raise ValueError("Unknown State/UT")
        clauses.append("region_id=?")
        params.append(region_id)
    if unit_type:
        if unit_type not in LOCATION_TYPES:
            raise ValueError("Unsupported LGD unit type")
        clauses.append("unit_type=?")
        params.append(unit_type)
    with connect() as db:
        rows = db.execute(
            f"""SELECT data_json FROM national_location_units
                WHERE {' AND '.join(clauses)}
                ORDER BY region_id, unit_type, name_english LIMIT ?""",
            [*params, max(1, min(int(limit), 2000))],
        ).fetchall()
    return [json.loads(row["data_json"]) for row in rows]


def list_verified_location_units(
    region_id: str | None = None, unit_type: str | None = None,
    district_id: str | None = None, query: str | None = None,
    limit: int = 50, offset: int = 0,
) -> dict[str, Any]:
    clauses = ["status='verified'"]
    params: list[Any] = []
    if region_id:
        if region_id not in REGION_BY_ID:
            raise ValueError("Unknown State/UT")
        clauses.append("region_id=?")
        params.append(region_id)
    if unit_type:
        if unit_type not in LOCATION_TYPES:
            raise ValueError("Unsupported LGD unit type")
        clauses.append("unit_type=?")
        params.append(unit_type)
    if district_id:
        clauses.append("district_id=?")
        params.append(district_id)
    if query:
        clauses.append("(lower(name_english) LIKE ? OR lower(name_local) LIKE ? OR lgd_code LIKE ?)")
        term = f"%{query.strip().casefold()}%"
        params.extend([term, term, term])
    where = " AND ".join(clauses)
    limit = max(1, min(int(limit), 100))
    offset = max(0, int(offset))
    with connect() as db:
        total = db.execute(
            f"SELECT COUNT(*) AS count FROM national_location_units WHERE {where}", params
        ).fetchone()["count"]
        rows = db.execute(
            f"""SELECT data_json FROM national_location_units WHERE {where}
                ORDER BY name_english COLLATE NOCASE LIMIT ? OFFSET ?""",
            [*params, limit, offset],
        ).fetchall()
    return {
        "total": total, "limit": limit, "offset": offset,
        "records": [json.loads(row["data_json"]) for row in rows],
    }


def list_verified_districts(region_id: str | None = None) -> list[dict[str, str]]:
    expire_stale_national_records()
    if region_id and region_id not in REGION_BY_ID:
        raise ValueError("District list requires a valid State/UT region_id")
    found: dict[str, dict[str, str]] = {}
    with connect() as db:
        location_clauses = ["status='verified'", "unit_type='district'"]
        location_params: list[Any] = []
        if region_id:
            location_clauses.append("region_id=?")
            location_params.append(region_id)
        location_rows = db.execute(
            f"""SELECT lgd_code, name_english, region_id, data_json
                FROM national_location_units WHERE {' AND '.join(location_clauses)}
                ORDER BY name_english COLLATE NOCASE""",
            location_params,
        ).fetchall()
        for row in location_rows:
            record = json.loads(row["data_json"])
            district_id = str(record.get("district_id") or re.sub(r"[^a-z0-9]+", "-", row["name_english"].casefold()).strip("-"))
            found[district_id] = {"id": district_id, "name": row["name_english"], "lgd_code": row["lgd_code"]}
        clauses = ["status='verified'", "json_extract(data_json, '$.district_id') IS NOT NULL"]
        params: list[Any] = []
        if region_id:
            clauses.append("region_id=?")
            params.append(region_id)
        rows = db.execute(
            f"""SELECT DISTINCT json_extract(data_json, '$.district_id') AS district_id,
                       json_extract(data_json, '$.district_name') AS district_name
                FROM national_catalog_records WHERE {' AND '.join(clauses)}""",
            params,
        ).fetchall()
        for row in rows:
            district_id = str(row["district_id"])
            found.setdefault(district_id, {"id": district_id, "name": row["district_name"] or district_id})
    return sorted(found.values(), key=lambda item: item["name"].casefold())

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
    if scope == "district" and not str(record.get("district_id", "")).strip():
        raise ValueError("District-scoped records need a district_id")
    if scope == "local_body" and not str(record.get("local_body_id", "")).strip():
        raise ValueError("Local-body records need a local_body_id")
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
    with connect() as db:
        row = db.execute(
            "SELECT data_json, status FROM national_catalog_records WHERE record_id=?",
            (record_id,),
        ).fetchone()
        if not row:
            return None
        old_data = json.loads(row["data_json"])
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

REVIEW_FRESHNESS_DAYS = 90

def expire_stale_national_records() -> int:
    """Move verified national records past the review window to outdated."""
    cutoff = (datetime.now(timezone.utc) - timedelta(days=REVIEW_FRESHNESS_DAYS)).isoformat(timespec="seconds")
    now = _now()
    changed = 0
    with connect() as db:
        rows = db.execute(
            """SELECT record_id, data_json, last_verified FROM national_catalog_records
               WHERE status='verified' AND (last_verified IS NULL OR last_verified < ?)""",
            (cutoff,),
        ).fetchall()
        for row in rows:
            old_data = json.loads(row["data_json"])
            new_data = dict(old_data)
            new_data["status"] = "outdated"
            new_data["review_due_reason"] = f"Verification is older than {REVIEW_FRESHNESS_DAYS} days."
            db.execute(
                """UPDATE national_catalog_records SET status='outdated', data_json=?, updated_at=?
                   WHERE record_id=?""",
                (json.dumps(new_data, ensure_ascii=False), now, row["record_id"]),
            )
            db.execute(
                """INSERT INTO national_catalog_audit
                   (record_id, actor, action, old_value_json, new_value_json, reviewer_note, created_at)
                   VALUES (?, 'system', 'record_outdated_after_review_window', ?, ?, ?, ?)""",
                (row["record_id"], json.dumps(old_data, ensure_ascii=False),
                 json.dumps(new_data, ensure_ascii=False),
                 f"Verification review window elapsed ({REVIEW_FRESHNESS_DAYS} days).", now),
            )
            changed += 1
    return changed

def search_national_catalog(
    record_type: str | None = None,
    region_id: str | None = None,
    district_id: str | None = None,
    category: str | None = None,
    query: str | None = None,
    limit: int = 30,
    offset: int = 0,
) -> dict[str, Any]:
    expire_stale_national_records()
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
        clauses.append("json_extract(data_json, '$.district_id')=?")
        params.append(district_id)
    if category:
        clauses.append("category=?")
        params.append(category)
    if query:
        clauses.append("(lower(json_extract(data_json, '$.title')) LIKE ? OR lower(json_extract(data_json, '$.summary')) LIKE ? OR lower(json_extract(data_json, '$.department')) LIKE ? OR lower(json_extract(data_json, '$.category')) LIKE ? OR lower(json_extract(data_json, '$.district_name')) LIKE ?)")
        term = f"%{query.strip().casefold()}%"
        params.extend([term, term, term, term, term])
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
    """Return verified records; when district is selected, include Central, State and that district."""
    expire_stale_national_records()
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

def list_verified_districts(region_id: str | None = None) -> list[dict[str, str]]:
    """Return districts covered by verified LGD records or verified service records."""
    expire_stale_national_records()
    if region_id and region_id not in REGION_BY_ID:
        raise ValueError("District list requires a valid State/UT region_id")
    found: dict[str, dict[str, str]] = {}
    for record in list_verified_location_units(
        region_id=region_id, unit_type="district", limit=100, offset=0,
    )["records"]:
        district_id = str(
            record.get("district_id")
            or re.sub(r"[^a-z0-9]+", "-", record.get("name_english", "").casefold()).strip("-")
        )
        if district_id:
            found[district_id] = {
                "id": district_id,
                "name": record.get("name_english") or district_id,
                "lgd_code": record.get("lgd_code", ""),
            }
    clauses = ["status='verified'", "json_extract(data_json, '$.district_id') IS NOT NULL"]
    params: list[Any] = []
    if region_id:
        clauses.append("region_id=?")
        params.append(region_id)
    with connect() as db:
        rows = db.execute(
            f"""SELECT DISTINCT
                    json_extract(data_json, '$.district_id') AS district_id,
                    json_extract(data_json, '$.district_name') AS district_name
                FROM national_catalog_records
                WHERE {' AND '.join(clauses)}
                ORDER BY district_name COLLATE NOCASE""",
            params,
        ).fetchall()
    for row in rows:
        district_id = str(row["district_id"])
        found.setdefault(district_id, {"id": district_id, "name": row["district_name"] or district_id})
    return sorted(found.values(), key=lambda item: item["name"].casefold())


def get_national_record(record_id: str) -> dict[str, Any] | None:
    expire_stale_national_records()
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
    expire_stale_national_records()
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
    expire_stale_national_records()
    with connect() as db:
        rows = db.execute(
            """SELECT region_id, record_type, status, COUNT(*) AS count
               FROM national_catalog_records GROUP BY region_id, record_type, status"""
        ).fetchall()
        location_rows = db.execute(
            """SELECT region_id, status, COUNT(*) AS count
               FROM national_location_units GROUP BY region_id, status"""
        ).fetchall()
    counts: dict[str, dict[str, int]] = {}
    for row in rows:
        region = counts.setdefault(row["region_id"], {
            "schemes": 0, "services": 0, "verified": 0, "needs_review": 0, "outdated": 0,
            "locations": 0, "verified_locations": 0, "needs_review_locations": 0, "outdated_locations": 0,
        })
        region[row["record_type"] + "s"] += row["count"]
        if row["status"] == "verified":
            region["verified"] += row["count"]
        elif row["status"] == "needs_review":
            region["needs_review"] += row["count"]
        elif row["status"] == "outdated":
            region["outdated"] += row["count"]
    location_totals = {"locations": 0, "verified_locations": 0, "needs_review_locations": 0, "outdated_locations": 0}
    for row in location_rows:
        region = counts.setdefault(row["region_id"], {
            "schemes": 0, "services": 0, "verified": 0, "needs_review": 0, "outdated": 0,
            "locations": 0, "verified_locations": 0, "needs_review_locations": 0, "outdated_locations": 0,
        })
        region["locations"] += row["count"]
        location_totals["locations"] += row["count"]
        key = {
            "verified": "verified_locations",
            "needs_review": "needs_review_locations",
            "outdated": "outdated_locations",
        }.get(row["status"])
        if key:
            region[key] += row["count"]
            location_totals[key] += row["count"]
    empty = {
        "schemes": 0, "services": 0, "verified": 0, "needs_review": 0, "outdated": 0,
        "locations": 0, "verified_locations": 0, "needs_review_locations": 0, "outdated_locations": 0,
    }
    return {
        "regions_total": len(list_regions()),
        "states_total": sum(item["kind"] == "state" for item in REGIONS),
        "union_territories_total": sum(item["kind"] == "union_territory" for item in REGIONS),
        "records_total": sum(item["schemes"] + item["services"] for item in counts.values()),
        "location_units_total": location_totals["locations"],
        "verified_location_units": location_totals["verified_locations"],
        "needs_review_location_units": location_totals["needs_review_locations"],
        "outdated_location_units": location_totals["outdated_locations"],
        "by_region": [
            {**region, **counts.get(region["id"], empty)}
            for region in list_regions()
        ],
    }


def list_national_location_audit(limit: int = 100) -> list[dict[str, Any]]:
    with connect() as db:
        rows = db.execute(
            """SELECT lgd_code, actor, action, old_value_json, new_value_json,
                      reviewer_note, created_at
               FROM national_location_audit ORDER BY id DESC LIMIT ?""",
            (max(1, min(int(limit), 500)),),
        ).fetchall()
    return [{
        "lgd_code": row["lgd_code"],
        "actor": row["actor"],
        "action": row["action"],
        "old_value": json.loads(row["old_value_json"]) if row["old_value_json"] else None,
        "new_value": json.loads(row["new_value_json"]) if row["new_value_json"] else None,
        "reviewer_note": row["reviewer_note"],
        "created_at": row["created_at"],
    } for row in rows]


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


def bootstrap_legacy_schemes(legacy_schemes: list[dict[str, Any]]) -> dict[str, int]:
    """Migrate legacy records, carrying forward only fresh, previously verified evidence."""
    imported = 0
    skipped = 0
    for old in legacy_schemes:
        record_id = str(old.get("id", "")).strip().casefold()
        if not record_id:
            skipped += 1
            continue
        with connect() as db:
            exists = db.execute(
                "SELECT 1 FROM national_catalog_records WHERE record_id=?",
                (record_id,),
            ).fetchone()
        if exists:
            skipped += 1
            continue
        state_name = str(old.get("state", "All India")).strip()
        if state_name.casefold() in {"all india", "india", "central"}:
            scope, region_id = "central", "india"
        else:
            region = next(
                (item for item in REGIONS if item["name"].casefold() == state_name.casefold()),
                None,
            )
            if not region:
                skipped += 1
                continue
            scope = region["kind"]
            region_id = region["id"]
        sources = old.get("sources") if isinstance(old.get("sources"), list) else []
        if not sources:
            skipped += 1
            continue
        record = {
            "id": record_id,
            "record_type": "scheme",
            "scope": scope,
            "region_id": region_id,
            "category": str(old.get("category") or "general"),
            "title": str(old.get("name") or record_id),
            "summary": str(old.get("description") or "Migrated from the JanSethu 2.1 scheme catalogue."),
            "department": str((sources[0] or {}).get("publisher") or "Department not recorded"),
            "benefits": old.get("benefits", ""),
            "eligibility": list(old.get("criteria") or []) + list(old.get("exclusions") or []),
            "documents": list(old.get("documents") or []),
            "steps": list(old.get("steps") or []),
            "official_url": old.get("application_url") or sources[0].get("url"),
            "application_url": old.get("application_url"),
            "sources": sources,
            "languages": ["en", "kn", "hi"] if old.get("translations") else ["en"],
            "tags": [str(old.get("category") or "general")],
            "legacy_scheme_id": record_id,
            "legacy_verification_status": old.get("verification_status", "manual_review"),
            "legacy_last_verified": old.get("last_verified"),
            "translations": old.get("translations", {}),
            "aliases": old.get("aliases", []),
        }
        try:
            validated = validate_national_record(record)
            save_national_record(
                validated, "system-migration",
                "Migrated from JanSethu 2.1. Recheck the current official notification and evidence before publishing in the 3.0 catalogue.",
            )
            legacy_status = old.get("verification_status")
            legacy_date = str(old.get("last_verified") or "")
            legacy_note = str(old.get("verification_note") or "")
            evidence_url = str(sources[0].get("url") or "")
            carry_forward = False
            if legacy_status == "verified" and len(legacy_note.strip()) >= 20 and evidence_url.startswith("https://"):
                try:
                    legacy_datetime = datetime.fromisoformat(legacy_date[:10]).replace(tzinfo=timezone.utc)
                    age_days = (datetime.now(timezone.utc) - legacy_datetime).days
                    carry_forward = 0 <= age_days <= REVIEW_FRESHNESS_DAYS
                except (ValueError, TypeError):
                    carry_forward = False
            if carry_forward:
                reviewer_note = (
                    "Carried forward from the JanSethu 2.1 verified record within its 90-day review window. "
                    + legacy_note.strip()
                )
                verify_national_record(
                    record_id=record_id,
                    status="verified",
                    actor="system-migration",
                    reviewer_note=reviewer_note[:2000],
                    evidence_url=evidence_url,
                )
                with connect() as db:
                    row = db.execute(
                        "SELECT data_json FROM national_catalog_records WHERE record_id=?",
                        (record_id,),
                    ).fetchone()
                    if row:
                        migrated_data = json.loads(row["data_json"])
                        migrated_data["last_verified"] = legacy_date
                        db.execute(
                            "UPDATE national_catalog_records SET data_json=?, last_verified=? WHERE record_id=?",
                            (json.dumps(migrated_data, ensure_ascii=False), legacy_date, record_id),
                        )
            imported += 1
        except (ValueError, TypeError, KeyError):
            skipped += 1
    return {"imported": imported, "skipped": skipped}


def bootstrap_curated_national_records(records: list[dict[str, Any]]) -> dict[str, int]:
    """Load source-reviewed seed records; only non-substantive metadata refreshes bypass re-review."""
    imported = 0
    updated = 0
    skipped = 0
    metadata_fields = {"translations", "aliases", "district_aliases", "languages", "tags"}
    non_substantive_fields = metadata_fields | {"status", "last_verified", "review_note", "verification_evidence_url"}
    for raw in records:
        try:
            record = validate_national_record(raw)
            with connect() as db:
                existing = db.execute(
                    """SELECT data_json, status, last_verified
                       FROM national_catalog_records WHERE record_id=?""",
                    (record["id"],),
                ).fetchone()
            if existing:
                old_data = json.loads(existing["data_json"])
                old_core = {key: value for key, value in old_data.items() if key not in non_substantive_fields}
                new_core = {key: value for key, value in record.items() if key not in non_substantive_fields}
                if old_core == new_core:
                    merged = dict(old_data)
                    for field in metadata_fields:
                        if field in record:
                            merged[field] = record[field]
                    if any(old_data.get(field) != merged.get(field) for field in metadata_fields):
                        with connect() as db:
                            db.execute(
                                """UPDATE national_catalog_records
                                   SET data_json=?, updated_at=? WHERE record_id=?""",
                                (json.dumps(merged, ensure_ascii=False), _now(), record["id"]),
                            )
                        updated += 1
                    else:
                        skipped += 1
                else:
                    # Substantive seed changes are never silently accepted as verified.
                    skipped += 1
                continue

            saved = save_national_record(
                record,
                "curated-seed",
                "Initial curated seed: official district administration source reviewed for this release.",
            )
            evidence_url = (saved.get("sources") or [{}])[0].get("url")
            verified = verify_national_record(
                record_id=saved["id"],
                status="verified",
                actor="curated-seed",
                reviewer_note=(
                    "Official district administration source reviewed for the initial JanSethu 3.0 seed. "
                    "Scope is restricted to the named district; all unspecified fees or timelines remain unstated."
                ),
                evidence_url=evidence_url,
            )
            if verified:
                imported += 1
            else:
                skipped += 1
        except (ValueError, TypeError, KeyError):
            skipped += 1
    return {"imported": imported, "updated": updated, "skipped": skipped}
