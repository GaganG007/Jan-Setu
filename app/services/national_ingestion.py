"""Safe, review-first ingestion for the JanSethu national catalogue.

Imports never publish directly. Imported records are normalized, validated,
deduplicated and saved in needs_review. Public APIs only expose verified rows.
"""
from __future__ import annotations

import csv
import io
import json
import os
import re
import urllib.error
import urllib.request
from datetime import datetime, timezone
from typing import Any
from urllib.parse import urlparse

from app.database import connect
from app.services.national_catalog import (
    REGION_BY_ID,
    list_admin_national_records,
    save_national_record,
    validate_national_record,
    validate_lgd_location,
    save_lgd_location,
    list_admin_lgd_locations,
)

MAX_IMPORT_BYTES = 5 * 1024 * 1024
MAX_IMPORT_RECORDS = 5000
ALLOWED_REMOTE_SUFFIXES = (".gov.in", ".nic.in", ".gov")


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def initialize_ingestion() -> None:
    with connect() as db:
        db.execute(
            """CREATE TABLE IF NOT EXISTS national_ingestion_runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_id TEXT NOT NULL,
                source_name TEXT NOT NULL,
                import_format TEXT NOT NULL,
                status TEXT NOT NULL,
                total_count INTEGER NOT NULL DEFAULT 0,
                valid_count INTEGER NOT NULL DEFAULT 0,
                duplicate_count INTEGER NOT NULL DEFAULT 0,
                error_count INTEGER NOT NULL DEFAULT 0,
                committed_count INTEGER NOT NULL DEFAULT 0,
                report_json TEXT NOT NULL,
                actor TEXT NOT NULL,
                created_at TEXT NOT NULL
            )"""
        )
        db.execute(
            "CREATE INDEX IF NOT EXISTS idx_national_ingestion_created ON national_ingestion_runs(created_at)"
        )


def _record_import_run(
    source_id: str, source_name: str, import_format: str, status: str,
    total: int, valid: int, duplicate: int, errors: int, committed: int,
    report: dict[str, Any], actor: str,
) -> int:
    initialize_ingestion()
    with connect() as db:
        cursor = db.execute(
            """INSERT INTO national_ingestion_runs
               (source_id, source_name, import_format, status, total_count, valid_count,
                duplicate_count, error_count, committed_count, report_json, actor, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                source_id, source_name, import_format, status, total, valid, duplicate,
                errors, committed, json.dumps(report, ensure_ascii=False), actor, _now(),
            ),
        )
        return int(cursor.lastrowid)


def list_import_runs(limit: int = 50) -> list[dict[str, Any]]:
    initialize_ingestion()
    with connect() as db:
        rows = db.execute(
            """SELECT * FROM national_ingestion_runs ORDER BY id DESC LIMIT ?""",
            (max(1, min(int(limit), 200)),),
        ).fetchall()
    result = []
    for row in rows:
        result.append({
            "id": row["id"], "source_id": row["source_id"], "source_name": row["source_name"],
            "format": row["import_format"], "status": row["status"],
            "total": row["total_count"], "valid": row["valid_count"],
            "duplicates": row["duplicate_count"], "errors": row["error_count"],
            "committed": row["committed_count"], "actor": row["actor"],
            "created_at": row["created_at"], "report": json.loads(row["report_json"]),
        })
    return result


def parse_import_content(content: str, import_format: str) -> list[dict[str, Any]]:
    if not isinstance(content, str) or not content.strip():
        raise ValueError("Import content is empty")
    if len(content.encode("utf-8")) > MAX_IMPORT_BYTES:
        raise ValueError("Import content exceeds the 5 MB limit")
    if import_format == "json":
        try:
            parsed = json.loads(content)
        except json.JSONDecodeError as error:
            raise ValueError(f"Invalid JSON at line {error.lineno}, column {error.colno}") from error
        if isinstance(parsed, list):
            records = parsed
        elif isinstance(parsed, dict):
            records = parsed.get("records")
            if records is None:
                for key in ("items", "data", "schemes", "services", "results"):
                    if isinstance(parsed.get(key), list):
                        records = parsed[key]
                        break
        else:
            records = None
        if not isinstance(records, list):
            raise ValueError("JSON must be an array or an object containing records/items/data/schemes/services/results")
    elif import_format == "csv":
        try:
            reader = csv.DictReader(io.StringIO(content))
            if not reader.fieldnames:
                raise ValueError("CSV needs a header row")
            records = list(reader)
        except csv.Error as error:
            raise ValueError(f"Invalid CSV: {error}") from error
    else:
        raise ValueError("Import format must be json or csv")
    if len(records) > MAX_IMPORT_RECORDS:
        raise ValueError(f"Import contains more than {MAX_IMPORT_RECORDS} records")
    if any(not isinstance(record, dict) for record in records):
        raise ValueError("Every imported record must be a JSON object or CSV row")
    return records


def _get_path(item: dict[str, Any], path: str | list[str] | None) -> Any:
    if path is None:
        return None
    if isinstance(path, list):
        for candidate in path:
            value = _get_path(item, candidate)
            if value not in (None, ""):
                return value
        return None
    current: Any = item
    for segment in str(path).split("."):
        if isinstance(current, dict):
            current = current.get(segment)
        elif isinstance(current, list) and segment.isdigit() and int(segment) < len(current):
            current = current[int(segment)]
        else:
            return None
    return current


def _as_list(value: Any) -> list[Any]:
    if value is None or value == "":
        return []
    if isinstance(value, list):
        return value
    if isinstance(value, dict):
        return [value]
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return []
        if text.startswith("[") or text.startswith("{"):
            try:
                parsed = json.loads(text)
                return parsed if isinstance(parsed, list) else [parsed]
            except json.JSONDecodeError:
                pass
        return [item.strip() for item in re.split(r"[\n|;]", text) if item.strip()]
    return [value]


def _slug(value: Any) -> str:
    text = str(value or "").strip().casefold()
    text = re.sub(r"[^a-z0-9]+", "-", text).strip("-")
    return text[:80].strip("-") or "record"


def normalize_import_record(
    raw: dict[str, Any],
    mapping: dict[str, Any],
    defaults: dict[str, Any],
    source: dict[str, str],
    source_id: str,
) -> dict[str, Any]:
    if not isinstance(mapping, dict) or not isinstance(defaults, dict):
        raise ValueError("Field mapping and defaults must be JSON objects")
    # Canonical records can be imported as-is; their provenance is replaced with
    # the explicitly supplied source record so that every imported claim is traceable.
    canonical_keys = {"record_type", "scope", "region_id", "title", "summary", "department", "category"}
    if canonical_keys.issubset(raw):
        record = dict(raw)
    else:
        external_id = _get_path(raw, mapping.get("external_id") or mapping.get("id"))
        title = _get_path(raw, mapping.get("title"))
        region_id = _normalise_region(
            _get_path(raw, mapping.get("region_id")) or defaults.get("region_id", "india")
        )
        record_type_raw = str(
            _get_path(raw, mapping.get("record_type")) or defaults.get("record_type", "scheme")
        ).strip().casefold().replace(" ", "_")
        record_type = {"government_scheme": "scheme", "government_service": "service", "citizen_service": "service"}.get(record_type_raw, record_type_raw)
        record = {
            "id": _slug(f"{source_id}-{external_id or title}"),
            "record_type": record_type,
            "scope": _normalise_scope(
                _get_path(raw, mapping.get("scope")) or defaults.get("scope"), region_id
            ),
            "region_id": region_id,
            "district_id": _get_path(raw, mapping.get("district_id")) or defaults.get("district_id"),
            "district_name": _get_path(raw, mapping.get("district_name")) or defaults.get("district_name"),
            "title": title,
            "summary": _get_path(raw, mapping.get("summary")),
            "department": _get_path(raw, mapping.get("department")) or defaults.get("department") or source.get("publisher"),
            "category": _get_path(raw, mapping.get("category")) or defaults.get("category", "general"),
            "eligibility": _as_list(_get_path(raw, mapping.get("eligibility"))),
            "documents": _as_list(_get_path(raw, mapping.get("documents"))),
            "steps": _as_list(_get_path(raw, mapping.get("steps"))),
            "benefits": _get_path(raw, mapping.get("benefits")) or "",
            "fees": _get_path(raw, mapping.get("fees")),
            "processing_time": _get_path(raw, mapping.get("processing_time")),
            "validity": _get_path(raw, mapping.get("validity")),
            "official_url": _get_path(raw, mapping.get("official_url")),
            "application_url": _get_path(raw, mapping.get("application_url")),
            "tags": _as_list(_get_path(raw, mapping.get("tags"))),
            "source_record_id": str(external_id) if external_id is not None else None,
        }
    record.setdefault("id", _slug(f"{source_id}-{record.get('title')}"))
    # Canonical JSON imports also pass through the same geographic/type
    # normalisation; never trust a publisher's display label as an internal ID.
    record["region_id"] = _normalise_region(record.get("region_id") or defaults.get("region_id", "india"))
    record["scope"] = _normalise_scope(record.get("scope") or defaults.get("scope"), record["region_id"])
    record_type_raw = str(record.get("record_type") or defaults.get("record_type") or "scheme").strip().casefold().replace(" ", "_")
    record["record_type"] = {
        "government_scheme": "scheme",
        "government_service": "service",
        "citizen_service": "service",
    }.get(record_type_raw, record_type_raw)
    import_source = {
        "title": source.get("title") or source.get("name") or source_id,
        "publisher": source.get("publisher") or "Government source",
        "url": source.get("url") or "",
        "checked_on": source.get("checked_on") or datetime.now(timezone.utc).date().isoformat(),
        "source_date": source.get("source_date", ""),
    }
    existing_sources = record.get("sources", []) if isinstance(record.get("sources"), list) else []
    merged_sources = list(existing_sources)
    if not any(
        isinstance(item, dict) and item.get("url") == import_source["url"]
        for item in merged_sources
    ):
        merged_sources.append(import_source)
    record["sources"] = merged_sources
    if record.get("scope") in {"district", "local_body"}:
        if not record.get("district_id") and record.get("scope") == "district":
            record["district_id"] = defaults.get("district_id")
        if not record.get("district_name") and defaults.get("district_name"):
            record["district_name"] = defaults["district_name"]
    record["import_source_id"] = source_id
    return validate_national_record(record)


def _existing_snapshot() -> tuple[set[str], set[tuple[str, str, str]]]:
    """Read all catalogue IDs and dedupe keys; do not silently stop at a page limit."""
    with connect() as db:
        rows = db.execute(
            "SELECT record_id, data_json FROM national_catalog_records"
        ).fetchall()
    ids: set[str] = set()
    keys: set[tuple[str, str, str]] = set()
    for row in rows:
        record = json.loads(row["data_json"])
        ids.add(str(row["record_id"]))
        keys.add((
            str(record.get("record_type", "")),
            str(record.get("region_id", "")),
            _slug(record.get("title", "")),
        ))
    return ids, keys


def _normalise_region(value: Any) -> str:
    raw = str(value or "").strip()
    if not raw:
        return "india"
    folded = raw.casefold().replace("_", " ").replace("-", " ")
    if folded in {"india", "all india", "central", "central government", "national"}:
        return "india"
    aliases = {
        "delhi": "delhi",
        "nct of delhi": "delhi",
        "delhi nct": "delhi",
        "jammu & kashmir": "jammu-kashmir",
        "jammu and kashmir": "jammu-kashmir",
        "andaman & nicobar islands": "andaman-nicobar",
        "andaman and nicobar islands": "andaman-nicobar",
        "dadra & nagar haveli and daman & diu": "dadra-nagar-haveli-daman-diu",
        "dadra and nagar haveli and daman and diu": "dadra-nagar-haveli-daman-diu",
    }
    if folded in aliases:
        return aliases[folded]
    direct = raw.casefold().replace("_", "-").replace(" ", "-")
    if direct in REGION_BY_ID:
        return direct
    for identifier, region in REGION_BY_ID.items():
        if region["name"].casefold() == raw.casefold():
            return identifier
    raise ValueError(f"Unrecognised State/UT region '{raw}'. Use the official name or region_id slug.")


def _normalise_scope(value: Any, region_id: str) -> str:
    raw = str(value or "").strip().casefold().replace("-", "_").replace(" ", "_")
    aliases = {
        "central_government": "central",
        "government_of_india": "central",
        "state_government": "state",
        "ut": "union_territory",
        "union_territory_government": "union_territory",
        "district_level": "district",
        "local": "local_body",
        "local_government": "local_body",
        "municipal": "local_body",
        "panchayat": "local_body",
    }
    raw = aliases.get(raw, raw)
    if raw:
        return raw
    if region_id == "india":
        return "central"
    return "state" if REGION_BY_ID[region_id]["kind"] == "state" else "union_territory"


def ingest_records(
    raw_records: list[dict[str, Any]],
    source: dict[str, str],
    mapping: dict[str, Any] | None = None,
    defaults: dict[str, Any] | None = None,
    source_id: str = "manual-import",
    import_format: str = "json",
    dry_run: bool = True,
    actor: str = "admin",
) -> dict[str, Any]:
    if not isinstance(source, dict) or not source.get("url") or not source.get("publisher"):
        raise ValueError("Source publisher and official HTTPS URL are required")
    parsed = urlparse(source["url"])
    if parsed.scheme != "https" or not parsed.hostname:
        raise ValueError("Source URL must be valid HTTPS")
    if len(raw_records) > MAX_IMPORT_RECORDS:
        raise ValueError(f"Import contains more than {MAX_IMPORT_RECORDS} records")
    mapping = mapping or {}
    defaults = defaults or {}
    existing_ids, existing_keys = _existing_snapshot()
    preview: list[dict[str, Any]] = []
    errors: list[dict[str, Any]] = []
    duplicates: list[dict[str, Any]] = []
    for index, raw in enumerate(raw_records, 1):
        try:
            record = normalize_import_record(raw, mapping, defaults, source, source_id)
            key = (record["record_type"], str(record["region_id"]), _slug(record["title"]))
            if record["id"] in existing_ids or key in existing_keys:
                duplicates.append({"row": index, "id": record["id"], "title": record["title"], "reason": "Existing ID or matching title in the same region/type"})
                continue
            preview.append(record)
            existing_ids.add(record["id"])
            existing_keys.add(key)
        except (ValueError, TypeError) as error:
            errors.append({"row": index, "error": str(error)})

    committed = 0
    if not dry_run:
        for record in preview:
            try:
                save_national_record(record, actor, f"Imported from {source_id}; pending human verification.")
                committed += 1
            except ValueError as error:
                errors.append({"row": None, "id": record.get("id"), "error": str(error)})

    status = "preview" if dry_run else ("committed" if committed and not errors else "committed_with_errors" if committed else "failed")
    report = {
        "source_id": source_id,
        "dry_run": dry_run,
        "total": len(raw_records),
        "valid": len(preview),
        "duplicates": duplicates,
        "errors": errors,
        "preview": preview[:100],
        "committed": committed,
        "notice": "Imported records are saved in needs_review and are not visible to citizens until independently verified.",
    }
    run_id = _record_import_run(
        source_id, source.get("title") or source.get("name") or source_id,
        import_format, status, len(raw_records), len(preview), len(duplicates),
        len(errors), committed, report, actor,
    )
    return {"run_id": run_id, **report, "status": status}


class _AllowedRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, response, code, message, headers, new_url):
        parsed = urlparse(new_url)
        host = (parsed.hostname or "").casefold()
        if parsed.scheme != "https" or not any(host.endswith(suffix) for suffix in ALLOWED_REMOTE_SUFFIXES):
            raise urllib.error.URLError("Remote API redirected outside the approved government-domain allowlist")
        return super().redirect_request(request, response, code, message, headers, new_url)


def _validate_remote_url(url: str) -> None:
    parsed = urlparse(url)
    host = (parsed.hostname or "").casefold()
    if parsed.scheme != "https" or not host or not any(host.endswith(suffix) for suffix in ALLOWED_REMOTE_SUFFIXES):
        raise ValueError("Configured myScheme API endpoint must use HTTPS on an approved .gov.in, .nic.in or .gov host")


def sync_myscheme(dry_run: bool = True, actor: str = "admin") -> dict[str, Any]:
    url = os.getenv("MYSCHEME_API_URL", "").strip()
    if not url:
        raise ValueError("MYSCHEME_API_URL is not configured. Complete API Setu subscription and add the publisher-approved endpoint to .env.")
    _validate_remote_url(url)
    headers = {"Accept": "application/json", "User-Agent": "JanSethu/3.0"}
    api_key = os.getenv("MYSCHEME_API_KEY", "").strip()
    client_id = os.getenv("MYSCHEME_CLIENT_ID", "").strip()
    bearer = os.getenv("MYSCHEME_BEARER_TOKEN", "").strip()
    if api_key:
        headers["X-API-KEY"] = api_key
    if client_id:
        headers["X-CLIENT-ID"] = client_id
    if bearer:
        headers["Authorization"] = "Bearer " + bearer
    request = urllib.request.Request(url, headers=headers, method="GET")
    opener = urllib.request.build_opener(_AllowedRedirectHandler())
    try:
        with opener.open(request, timeout=20) as response:
            payload = response.read(MAX_IMPORT_BYTES + 1)
    except urllib.error.HTTPError as error:
        raise ValueError(f"myScheme API request failed with HTTP {error.code}; verify subscription and credentials.") from error
    except urllib.error.URLError as error:
        raise ValueError(f"Could not reach the configured myScheme API endpoint: {error.reason}") from error
    if len(payload) > MAX_IMPORT_BYTES:
        raise ValueError("myScheme API response exceeds the 5 MB import limit")
    try:
        parsed = json.loads(payload.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ValueError("myScheme API response was not valid UTF-8 JSON") from error
    data_path = os.getenv("MYSCHEME_DATA_PATH", "").strip()
    records: Any = _get_path(parsed, data_path) if data_path else parsed
    if isinstance(records, dict):
        for key in ("records", "items", "data", "schemes", "results"):
            if isinstance(records.get(key), list):
                records = records[key]
                break
    if not isinstance(records, list):
        raise ValueError("myScheme response is not a list; set MYSCHEME_DATA_PATH to the documented list path in .env")
    mapping_text = os.getenv("MYSCHEME_FIELD_MAPPING_JSON", "").strip()
    if not mapping_text:
        raise ValueError("Set MYSCHEME_FIELD_MAPPING_JSON after checking the subscribed API response schema; do not guess field names.")
    try:
        mapping = json.loads(mapping_text)
    except json.JSONDecodeError as error:
        raise ValueError("MYSCHEME_FIELD_MAPPING_JSON must contain valid JSON") from error
    if not isinstance(mapping, dict):
        raise ValueError("MYSCHEME_FIELD_MAPPING_JSON must be a JSON object")
    source_url = os.getenv("MYSCHEME_SOURCE_URL", "https://www.myscheme.gov.in/").strip()
    source = {
        "title": "myScheme official scheme catalogue",
        "publisher": "National e-Governance Division, MeitY",
        "url": source_url,
        "checked_on": datetime.now(timezone.utc).date().isoformat(),
    }
    defaults = {
        "record_type": "scheme",
        "scope": "central",
        "region_id": "india",
        "category": "general",
        "department": "Government of India",
    }
    return ingest_records(
        raw_records=records, source=source, mapping=mapping, defaults=defaults,
        source_id="myscheme-api-setu", import_format="json",
        dry_run=dry_run, actor=actor,
    )


def normalize_lgd_location(
    raw: dict[str, Any],
    mapping: dict[str, Any],
    defaults: dict[str, Any],
    source: dict[str, str],
) -> dict[str, Any]:
    if not isinstance(raw, dict) or not isinstance(mapping, dict) or not isinstance(defaults, dict):
        raise ValueError("LGD row, mapping and defaults must be JSON objects")

    unit_type = _get_path(raw, mapping.get("unit_type")) or defaults.get("unit_type", "district")
    region_value = _get_path(raw, mapping.get("region_id")) or defaults.get("region_id")
    region_id = _normalise_region(region_value)
    district_name = _get_path(raw, mapping.get("district_name")) or defaults.get("district_name")
    district_code = _get_path(raw, mapping.get("district_code")) or defaults.get("district_code")
    name = _get_path(raw, mapping.get("name_english")) or _get_path(raw, mapping.get("district_name"))
    if not name:
        name = _get_path(raw, mapping.get("subdistrict_name")) or _get_path(raw, mapping.get("village_name"))
    if not name:
        name = _get_path(raw, mapping.get("local_body_name"))
    code = _get_path(raw, mapping.get("lgd_code"))
    if not code:
        type_fields = {
            "state": "state_code",
            "district": "district_code",
            "subdistrict": "subdistrict_code",
            "block": "block_code",
            "village": "village_code",
            "panchayat": "panchayat_code",
            "rural_local_body": "local_body_code",
            "urban_local_body": "local_body_code",
            "ward": "ward_code",
        }
        field = type_fields.get(str(unit_type).casefold(), "lgd_code")
        code = _get_path(raw, mapping.get(field)) or _get_path(raw, mapping.get("external_id"))
    parent_code = _get_path(raw, mapping.get("parent_lgd_code")) or defaults.get("parent_lgd_code")
    if not parent_code and str(unit_type).casefold() == "district":
        parent_code = _get_path(raw, mapping.get("state_code"))
    if not parent_code and str(unit_type).casefold() in {"subdistrict", "block"}:
        parent_code = district_code
    if not parent_code and str(unit_type).casefold() in {"village", "panchayat", "rural_local_body", "urban_local_body"}:
        parent_code = _get_path(raw, mapping.get("subdistrict_code")) or _get_path(raw, mapping.get("block_code"))
    source_title = source.get("title") or source.get("name") or "Local Government Directory"
    record = {
        "lgd_code": code,
        "unit_type": unit_type,
        "region_id": region_id,
        "name_english": name,
        "name_local": _get_path(raw, mapping.get("name_local")),
        "district_id": defaults.get("district_id") or (
            _slug(district_name) if district_name else _slug(name) if str(unit_type).casefold() == "district" else None
        ),
        "district_name": district_name or (name if str(unit_type).casefold() == "district" else None),
        "parent_lgd_code": parent_code,
        "source_dataset_title": source_title,
        "source_url": source.get("url") or "",
        "source_updated_on": source.get("source_updated_on") or "",
    }
    return validate_lgd_location(record)


def ingest_lgd_locations(
    raw_records: list[dict[str, Any]],
    source: dict[str, str],
    mapping: dict[str, Any] | None = None,
    defaults: dict[str, Any] | None = None,
    source_id: str = "lgd-official-import",
    import_format: str = "csv",
    dry_run: bool = True,
    actor: str = "admin",
) -> dict[str, Any]:
    if not isinstance(source, dict) or not source.get("url") or not source.get("publisher"):
        raise ValueError("Official LGD dataset publisher and HTTPS URL are required")
    parsed = urlparse(source["url"])
    if parsed.scheme != "https" or not parsed.hostname:
        raise ValueError("LGD source URL must be valid HTTPS")
    if not parsed.hostname.casefold().endswith((".gov.in", ".nic.in", ".gov")):
        raise ValueError("LGD location datasets must be sourced from an official government host")
    if len(raw_records) > MAX_IMPORT_RECORDS:
        raise ValueError(f"Import contains more than {MAX_IMPORT_RECORDS} records")
    mapping = mapping or {}
    defaults = defaults or {}
    with connect() as db:
        known = {
            str(row["lgd_code"])
            for row in db.execute("SELECT lgd_code FROM national_location_units").fetchall()
        }
    preview: list[dict[str, Any]] = []
    duplicates: list[dict[str, Any]] = []
    errors: list[dict[str, Any]] = []
    for index, raw in enumerate(raw_records, 1):
        try:
            record = normalize_lgd_location(raw, mapping, defaults, source)
            if record["lgd_code"] in known:
                duplicates.append({
                    "row": index, "lgd_code": record["lgd_code"],
                    "name": record["name_english"], "reason": "LGD code already exists",
                })
                continue
            preview.append(record)
            known.add(record["lgd_code"])
        except (ValueError, TypeError) as error:
            errors.append({"row": index, "error": str(error)})
    committed = 0
    if not dry_run:
        for record in preview:
            try:
                save_lgd_location(
                    record, actor,
                    f"Imported from official LGD dataset {source.get('title') or source_id}; pending human verification.",
                )
                committed += 1
            except ValueError as error:
                errors.append({"row": None, "lgd_code": record.get("lgd_code"), "error": str(error)})
    report = {
        "source_id": source_id,
        "dry_run": dry_run,
        "total": len(raw_records),
        "valid": len(preview),
        "duplicates": duplicates,
        "errors": errors,
        "preview": preview[:100],
        "committed": committed,
        "notice": "LGD units are stored as needs_review. Verify the current official dataset and hierarchy before public lookup.",
    }
    status = "preview" if dry_run else ("committed" if committed and not errors else "committed_with_errors" if committed else "failed")
    run_id = _record_import_run(
        source_id, source.get("title") or "Local Government Directory",
        "lgd-" + import_format, status, len(raw_records), len(preview),
        len(duplicates), len(errors), committed, report, actor,
    )
    return {"run_id": run_id, **report, "status": status}
