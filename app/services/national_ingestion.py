"""Controlled ingestion for JanSethu's national catalogue.

No website scraping is performed. Imports must be supplied as canonical JSON/CSV
or retrieved from an explicitly configured, authorised API endpoint.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from typing import Any

from app.database import connect
from app.services.national_catalog import (
    REGION_BY_ID, REGIONS, validate_national_record, save_national_record,
)

MAX_IMPORT_RECORDS = 5000
MAX_IMPORT_BYTES = 10 * 1024 * 1024
JSON_COLUMNS = {"eligibility", "documents", "steps", "sources", "tags", "languages", "translations"}

def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

def _get_path(data: Any, path: str) -> Any:
    current = data
    for part in str(path).split("."):
        if isinstance(current, dict):
            current = current.get(part)
        elif isinstance(current, list) and part.isdigit() and int(part) < len(current):
            current = current[int(part)]
        else:
            return None
    return current

def _slug(value: str) -> str:
    text = re.sub(r"[^a-z0-9]+", "-", value.casefold()).strip("-")
    return text[:90].strip("-") or "record"

def _normalise_record(raw: dict[str, Any], source_id: str, mapping: dict[str, str] | None = None,
                      default_type: str = "scheme") -> dict[str, Any]:
    if all(key in raw for key in ("id", "record_type", "scope", "region_id", "title", "summary", "department", "category", "eligibility", "documents", "steps", "sources")):
        record = dict(raw)
    else:
        if not mapping:
            raise ValueError("The source record is not in JanSethu's canonical format. Provide a field mapping before importing.")
        record = {target: _get_path(raw, source_path) for target, source_path in mapping.items()}
        record["record_type"] = record.get("record_type") or default_type
        external_id = str(record.get("external_id") or record.get("id") or "").strip()
        mapped_id = str(record.get("id") or "").strip()
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+){1,10}", mapped_id):
            source_slug = _slug(source_id)[:40]
            external_slug = _slug(external_id or str(record.get("title") or "record"))[:48]
            record["external_id"] = external_id or None
            record["id"] = f"{source_slug}-{external_slug}"
        else:
            record["id"] = mapped_id
        state_value = record.get("region_id") or record.get("state")
        if not record.get("region_id") and state_value:
            state_folded = str(state_value).strip().casefold()
            match = next((item for item in REGIONS if item["name"].casefold() == state_folded or item["id"].replace("-", " ") == state_folded), None)
            if match:
                record["region_id"] = match["id"]
                record["scope"] = "state" if match["kind"] == "state" else "union_territory"
        if not record.get("scope") and not record.get("region_id"):
            record["scope"] = "central"
            record["region_id"] = "india"
        if not record.get("sources"):
            source_url = record.pop("source_url", None) or record.get("official_url")
            if source_url:
                record["sources"] = [{
                    "title": str(record.pop("source_title", None) or f"{source_id} official record"),
                    "publisher": str(record.pop("source_publisher", None) or source_id),
                    "url": source_url,
                }]
        record.setdefault("eligibility", [])
        record.setdefault("documents", [])
        record.setdefault("steps", [])
        record.setdefault("sources", [])
        record.setdefault("department", "Not specified by source")
        record.setdefault("category", "general")
        record.setdefault("summary", "")
    record["ingestion_source"] = source_id
    record.setdefault("source_external_id", record.get("external_id"))
    return record

def _parse_csv(text: str) -> list[dict[str, Any]]:
    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames:
        raise ValueError("CSV must include a header row")
    rows: list[dict[str, Any]] = []
    for line_number, original in enumerate(reader, start=2):
        row: dict[str, Any] = {}
        for key, value in original.items():
            if key is None:
                continue
            field = key.strip()
            raw_value = (value or "").strip()
            if field in JSON_COLUMNS and raw_value:
                try:
                    row[field] = json.loads(raw_value)
                except json.JSONDecodeError as error:
                    raise ValueError(f"CSV row {line_number}: {field} must contain valid JSON") from error
            elif raw_value:
                row[field] = raw_value
        if row:
            rows.append(row)
    return rows

def parse_import_content(content: str, file_name: str, source_id: str = "manual") -> list[dict[str, Any]]:
    if len(content.encode("utf-8")) > MAX_IMPORT_BYTES:
        raise ValueError("Import file is larger than the 10 MB limit")
    suffix = file_name.casefold().rsplit(".", 1)[-1] if "." in file_name else ""
    if suffix == "csv":
        return _parse_csv(content)
    if suffix in {"json", ""}:
        try:
            payload = json.loads(content)
        except json.JSONDecodeError as error:
            raise ValueError("JSON file is not valid") from error
        return extract_records(payload)
    raise ValueError("Only JSON and CSV imports are supported")

def extract_records(payload: Any) -> list[dict[str, Any]]:
    if isinstance(payload, list):
        records = payload
    elif isinstance(payload, dict):
        records = payload.get("records")
        if records is None:
            records = payload.get("schemes", payload.get("services", payload.get("data")))
        if isinstance(records, dict):
            for key in ("records", "items", "results", "schemes", "services"):
                if isinstance(records.get(key), list):
                    records = records[key]
                    break
        if records is None:
            records = [payload]
    else:
        raise ValueError("Import must be a JSON object or list of records")
    if not isinstance(records, list) or not records:
        raise ValueError("No records were found in the import")
    if len(records) > MAX_IMPORT_RECORDS:
        raise ValueError(f"Import exceeds the {MAX_IMPORT_RECORDS} record limit")
    if any(not isinstance(item, dict) for item in records):
        raise ValueError("Every imported record must be a JSON object")
    return records

def _fingerprint(record: dict[str, Any]) -> str:
    values = [
        str(record.get("record_type", "")).casefold(),
        str(record.get("scope", "")).casefold(),
        str(record.get("region_id", "")).casefold(),
        re.sub(r"\s+", " ", str(record.get("title", ""))).strip().casefold(),
    ]
    return hashlib.sha256("|".join(values).encode("utf-8")).hexdigest()

def _existing_duplicates(records: list[dict[str, Any]]) -> set[str]:
    wanted_ids = {str(record.get("id", "")) for record in records}
    wanted_fingerprints = {_fingerprint(record) for record in records}
    seen: set[str] = set()
    with connect() as db:
        rows = db.execute("SELECT record_id, data_json FROM national_catalog_records").fetchall()
    for row in rows:
        record = json.loads(row["data_json"])
        if row["record_id"] in wanted_ids or _fingerprint(record) in wanted_fingerprints:
            seen.add(row["record_id"])
            seen.add(_fingerprint(record))
    return seen

def record_import_run(source_id: str, actor: str, status: str, dry_run: bool,
                      discovered: int, inserted: int, duplicates: int, invalid: int,
                      details: dict[str, Any]) -> int:
    with connect() as db:
        cursor = db.execute(
            """INSERT INTO national_ingestion_runs
               (source_id, actor, status, dry_run, discovered, inserted, duplicates, invalid, details_json, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (source_id, actor, status, int(dry_run), discovered, inserted, duplicates, invalid,
             json.dumps(details, ensure_ascii=False), _now()),
        )
        return int(cursor.lastrowid)

def list_import_runs(limit: int = 50) -> list[dict[str, Any]]:
    with connect() as db:
        rows = db.execute(
            """SELECT id, source_id, actor, status, dry_run, discovered, inserted,
                      duplicates, invalid, details_json, created_at
               FROM national_ingestion_runs ORDER BY id DESC LIMIT ?""",
            (max(1, min(int(limit), 200)),),
        ).fetchall()
    return [{
        "id": row["id"], "source_id": row["source_id"], "actor": row["actor"],
        "status": row["status"], "dry_run": bool(row["dry_run"]),
        "discovered": row["discovered"], "inserted": row["inserted"],
        "duplicates": row["duplicates"], "invalid": row["invalid"],
        "details": json.loads(row["details_json"]), "created_at": row["created_at"],
    } for row in rows]

def ingest_records(raw_records: list[dict[str, Any]], source_id: str, actor: str,
                   dry_run: bool = True, mapping: dict[str, str] | None = None,
                   default_type: str = "scheme") -> dict[str, Any]:
    if len(raw_records) > MAX_IMPORT_RECORDS:
        raise ValueError(f"Import exceeds the {MAX_IMPORT_RECORDS} record limit")
    if default_type not in {"scheme", "service"}:
        raise ValueError("default_type must be scheme or service")
    prepared: list[dict[str, Any]] = []
    errors: list[dict[str, Any]] = []
    batch_ids: set[str] = set()
    batch_fingerprints: set[str] = set()
    for index, raw in enumerate(raw_records):
        try:
            candidate = _normalise_record(raw, source_id, mapping, default_type)
            record = validate_national_record(candidate)
            fingerprint = _fingerprint(record)
            if record["id"] in batch_ids or fingerprint in batch_fingerprints:
                errors.append({"index": index, "id": record["id"], "error": "Duplicate within import batch"})
                continue
            batch_ids.add(record["id"])
            batch_fingerprints.add(fingerprint)
            prepared.append(record)
        except (ValueError, TypeError, KeyError) as error:
            errors.append({"index": index, "error": str(error), "id": raw.get("id")})
    existing = _existing_duplicates(prepared)
    accepted: list[dict[str, Any]] = []
    duplicates: list[dict[str, Any]] = []
    existing_fingerprints = set(existing)
    for record in prepared:
        fingerprint = _fingerprint(record)
        if record["id"] in existing_fingerprints or fingerprint in existing_fingerprints:
            duplicates.append({"id": record["id"], "title": record.get("title")})
        else:
            accepted.append(record)
    inserted = 0
    if not dry_run:
        for record in accepted:
            save_national_record(record, actor, f"Imported from {source_id}. Requires human verification.")
            inserted += 1
    run_status = "previewed" if dry_run else ("completed" if not errors else "completed_with_errors")
    run_id = record_import_run(
        source_id, actor, run_status, dry_run, len(raw_records), inserted,
        len(duplicates), len(errors),
        {"errors": errors[:100], "duplicates": duplicates[:100],
         "accepted_preview": [{"id": r["id"], "title": r["title"], "region_id": r["region_id"]} for r in accepted[:100]],
         "note": "Imported records remain in needs_review and are not returned by public catalogue search."},
    )
    return {
        "run_id": run_id, "source_id": source_id, "status": run_status, "dry_run": dry_run,
        "discovered": len(raw_records), "accepted": len(accepted), "inserted": inserted,
        "duplicates": len(duplicates), "invalid": len(errors),
        "errors": errors[:100], "duplicate_records": duplicates[:100],
        "message": "Preview only; nothing was written." if dry_run else "Records saved to review queue. No imported record is public until verified.",
    }

def _read_dotenv_json(name: str) -> dict[str, str]:
    raw = os.getenv(name, "").strip()
    if not raw:
        return {}
    try:
        value = json.loads(raw)
    except json.JSONDecodeError as error:
        raise ValueError(f"{name} must contain a JSON object") from error
    if not isinstance(value, dict) or any(not isinstance(k, str) or not isinstance(v, str) for k, v in value.items()):
        raise ValueError(f"{name} must map JanSethu field names to API response paths")
    return value

def _extract_api_records(payload: Any, response_path: str = "") -> list[dict[str, Any]]:
    if response_path:
        payload = _get_path(payload, response_path)
    if isinstance(payload, dict):
        for key in ("records", "schemes", "items", "results", "data"):
            value = payload.get(key)
            if isinstance(value, list):
                payload = value
                break
            if isinstance(value, dict):
                for nested_key in ("records", "schemes", "items", "results"):
                    if isinstance(value.get(nested_key), list):
                        payload = value[nested_key]
                        break
                if isinstance(payload, list):
                    break
    if not isinstance(payload, list) or any(not isinstance(item, dict) for item in payload):
        raise ValueError("Configured myScheme endpoint did not return a JSON array. Set MYSCHEME_RESPONSE_PATH to the documented list field.")
    return payload

def _configured_api_request(endpoint: str, headers: dict[str, str], timeout: int = 20) -> bytes:
    """Fetch JSON over HTTPS; reject redirects to another host or non-HTTPS target."""
    origin = urllib.parse.urlparse(endpoint)

    class SameHostHTTPSRedirectHandler(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, response_headers, newurl):
            target = urllib.parse.urlparse(newurl)
            if target.scheme != "https" or target.hostname != origin.hostname:
                raise urllib.error.HTTPError(
                    newurl, code, "Refusing cross-host or non-HTTPS API redirect", response_headers, fp
                )
            return super().redirect_request(req, fp, code, msg, response_headers, newurl)

    request = urllib.request.Request(endpoint, headers=headers, method="GET")
    opener = urllib.request.build_opener(SameHostHTTPSRedirectHandler())
    with opener.open(request, timeout=timeout) as response:
        return response.read(MAX_IMPORT_BYTES + 1)


def _with_query_parameter(endpoint: str, key: str, value: str) -> str:
    parsed = urllib.parse.urlparse(endpoint)
    query = urllib.parse.parse_qsl(parsed.query, keep_blank_values=True)
    query = [(name, current) for name, current in query if name != key]
    query.append((key, value))
    return urllib.parse.urlunparse(parsed._replace(query=urllib.parse.urlencode(query)))


def sync_myscheme(actor: str, dry_run: bool = True) -> dict[str, Any]:
    """Fetch from a publisher-authorised, operator-configured API endpoint only."""
    endpoint = os.getenv("MYSCHEME_API_URL", "").strip()
    token = os.getenv("MYSCHEME_API_TOKEN", "").strip()
    if not endpoint or not token:
        raise RuntimeError("Configure MYSCHEME_API_URL and MYSCHEME_API_TOKEN after API Setu / publisher access has been approved.")
    parsed = urllib.parse.urlparse(endpoint)
    if parsed.scheme != "https" or not parsed.hostname:
        raise ValueError("MYSCHEME_API_URL must be a valid HTTPS URL")
    headers = {
        os.getenv("MYSCHEME_API_AUTH_HEADER", "Authorization"): (
            os.getenv("MYSCHEME_API_AUTH_PREFIX", "Bearer").strip() + " " + token
        ).strip()
    }
    headers["Accept"] = "application/json"

    response_path = os.getenv("MYSCHEME_RESPONSE_PATH", "").strip()
    page_param = os.getenv("MYSCHEME_PAGE_PARAM", "").strip()
    page_size_param = os.getenv("MYSCHEME_PAGE_SIZE_PARAM", "").strip()
    has_more_path = os.getenv("MYSCHEME_HAS_MORE_PATH", "").strip()
    next_page_path = os.getenv("MYSCHEME_NEXT_PAGE_PATH", "").strip()
    try:
        page = int(os.getenv("MYSCHEME_PAGE_START", "1"))
        page_size = int(os.getenv("MYSCHEME_PAGE_SIZE", "100"))
        max_pages = int(os.getenv("MYSCHEME_MAX_PAGES", "50"))
    except ValueError as error:
        raise ValueError("myScheme pagination settings must be integers") from error
    if page < 0 or not 1 <= page_size <= MAX_IMPORT_RECORDS or not 1 <= max_pages <= 100:
        raise ValueError("myScheme pagination settings are outside supported limits")

    all_records: list[dict[str, Any]] = []
    total_bytes = 0
    pages_read = 0
    page_signatures: set[str] = set()
    pagination_complete = not bool(page_param)
    for page_index in range(max_pages if page_param else 1):
        page_url = endpoint
        if page_param:
            page_url = _with_query_parameter(page_url, page_param, str(page))
        if page_size_param:
            page_url = _with_query_parameter(page_url, page_size_param, str(page_size))
        try:
            body = _configured_api_request(page_url, headers)
        except urllib.error.HTTPError as error:
            raise RuntimeError(
                f"myScheme endpoint returned HTTP {error.code}. Check API subscription, credentials and publisher approval."
            ) from error
        except urllib.error.URLError as error:
            raise RuntimeError("Could not reach configured myScheme API endpoint. Check the URL and network.") from error
        total_bytes += len(body)
        if len(body) > MAX_IMPORT_BYTES or total_bytes > MAX_IMPORT_BYTES:
            raise ValueError("myScheme API import exceeded the 10 MB cumulative response limit")
        try:
            payload = json.loads(body.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as error:
            raise ValueError("myScheme API response was not valid UTF-8 JSON") from error

        records = _extract_api_records(payload, response_path)
        pages_read += 1
        if not records:
            pagination_complete = True
            break
        page_signature = hashlib.sha256(
            json.dumps(records, sort_keys=True, ensure_ascii=False).encode("utf-8")
        ).hexdigest()
        if page_signature in page_signatures:
            raise ValueError("myScheme API returned the same page twice; check the configured pagination parameter.")
        page_signatures.add(page_signature)
        if len(all_records) + len(records) > MAX_IMPORT_RECORDS:
            raise ValueError(f"myScheme API import exceeds the {MAX_IMPORT_RECORDS} record limit")
        all_records.extend(records)

        if not page_param:
            pagination_complete = True
            break
        if has_more_path:
            has_more = bool(_get_path(payload, has_more_path))
            if not has_more:
                pagination_complete = True
                break
            page += 1
            continue
        if next_page_path:
            next_value = _get_path(payload, next_page_path)
            if next_value in (None, "", False):
                pagination_complete = True
                break
            try:
                page = int(next_value)
            except (TypeError, ValueError) as error:
                raise ValueError("MYSCHEME_NEXT_PAGE_PATH must point to a numeric next-page value") from error
            continue
        if page_size_param and len(records) < page_size:
            pagination_complete = True
            break
        page += 1

    if not pagination_complete:
        raise ValueError(
            "myScheme pagination reached MYSCHEME_MAX_PAGES before the provider confirmed the final page; "
            "increase the configured limit only after confirming the provider's pagination contract."
        )
    if not all_records:
        raise ValueError("The configured myScheme API returned no scheme records")
    mapping = _read_dotenv_json("MYSCHEME_FIELD_MAP")
    result = ingest_records(
        all_records, source_id="myscheme-api", actor=actor, dry_run=dry_run,
        mapping=mapping or None, default_type="scheme",
    )
    result["source_pages_read"] = pages_read
    result["source_bytes_read"] = total_bytes
    return result

MAX_LOCATION_IMPORT_RECORDS = 50000
MAX_LOCATION_IMPORT_BYTES = 50 * 1024 * 1024


def _normalise_location_record(
    raw: dict[str, Any],
    source_id: str,
    source_dataset_title: str,
    source_url: str,
    source_updated_on: str | None,
    mapping: dict[str, str] | None,
    default_unit_type: str,
) -> dict[str, Any]:
    from app.services.national_catalog import REGION_BY_ID, REGIONS, validate_location_unit

    canonical = all(key in raw for key in ("lgd_code", "unit_type", "name_english", "region_id"))
    if canonical:
        record = dict(raw)
    else:
        if not mapping:
            raise ValueError("Provide a field mapping from the downloaded LGD dataset columns to JanSethu fields.")
        record = {target: _get_path(raw, source_path) for target, source_path in mapping.items()}
    record["unit_type"] = record.get("unit_type") or default_unit_type
    state_name = str(record.get("state_name") or "").strip()
    if not record.get("region_id") and state_name:
        folded = state_name.casefold()
        region = next(
            (item for item in REGIONS if item["name"].casefold() == folded or item["id"].replace("-", " ") == folded),
            None,
        )
        if region:
            record["region_id"] = region["id"]
    name = str(record.get("name_english") or "").strip()
    if record["unit_type"] == "district" and not record.get("district_id"):
        record["district_id"] = _slug(name)
        record["district_name"] = name
    elif record.get("district_name") and not record.get("district_id"):
        record["district_id"] = _slug(str(record["district_name"]))
    record["source_id"] = source_id
    record["source_dataset_title"] = source_dataset_title
    record["source_url"] = source_url
    record["source_updated_on"] = source_updated_on or record.get("source_updated_on")
    return validate_location_unit(record)


def ingest_lgd_units(
    raw_units: list[dict[str, Any]],
    source_id: str,
    source_dataset_title: str,
    source_url: str,
    source_updated_on: str | None,
    actor: str,
    dry_run: bool = True,
    mapping: dict[str, str] | None = None,
    default_unit_type: str = "district",
) -> dict[str, Any]:
    from app.services.national_catalog import save_location_unit

    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,79}", source_id):
        raise ValueError("source_id must be a lowercase slug")
    if default_unit_type not in {
        "state", "district", "subdistrict", "block", "village",
        "rural_local_body", "urban_local_body", "panchayat", "ward", "traditional_local_body",
    }:
        raise ValueError("Unsupported default LGD unit type")
    if not source_dataset_title.strip():
        raise ValueError("source_dataset_title is required")
    if len(raw_units) > MAX_LOCATION_IMPORT_RECORDS:
        raise ValueError(f"LGD import exceeds the {MAX_LOCATION_IMPORT_RECORDS} record limit")

    prepared: list[dict[str, Any]] = []
    errors: list[dict[str, Any]] = []
    batch_codes: set[str] = set()
    for index, raw in enumerate(raw_units):
        try:
            unit = _normalise_location_record(
                raw, source_id, source_dataset_title, source_url,
                source_updated_on, mapping, default_unit_type,
            )
            code = unit["lgd_code"]
            if code in batch_codes:
                errors.append({"index": index, "lgd_code": code, "error": "Duplicate LGD code within import batch"})
                continue
            batch_codes.add(code)
            prepared.append(unit)
        except (ValueError, TypeError, KeyError) as error:
            errors.append({"index": index, "lgd_code": raw.get("lgd_code"), "error": str(error)})

    with connect() as db:
        existing_rows = db.execute(
            "SELECT lgd_code, data_json FROM national_location_units"
        ).fetchall()
    existing = {row["lgd_code"]: json.loads(row["data_json"]) for row in existing_rows}
    accepted: list[dict[str, Any]] = []
    duplicates: list[dict[str, Any]] = []
    updates: list[dict[str, Any]] = []
    for unit in prepared:
        old = existing.get(unit["lgd_code"])
        if old is None:
            accepted.append(unit)
            continue
        ignored = {"status", "last_verified", "review_note", "verification_evidence_url"}
        old_core = {key: value for key, value in old.items() if key not in ignored}
        new_core = {key: value for key, value in unit.items() if key not in ignored}
        if old_core == new_core:
            duplicates.append({"lgd_code": unit["lgd_code"], "name": unit["name_english"]})
        else:
            updates.append(unit)

    inserted_count = 0
    updated_count = 0
    if not dry_run:
        for unit in accepted:
            if save_location_unit(unit, actor, f"Imported from {source_id}; requires review."):
                inserted_count += 1
        for unit in updates:
            if save_location_unit(unit, actor, f"LGD dataset refresh from {source_id}; verify changed locality metadata."):
                updated_count += 1

    status = "previewed" if dry_run else ("completed" if not errors else "completed_with_errors")
    run_id = record_import_run(
        source_id, actor, status, dry_run, len(raw_units), inserted_count,
        len(duplicates), len(errors),
        {
            "updated": updated_count,
            "errors": errors[:100],
            "duplicates": duplicates[:100],
            "accepted_preview": [
                {"lgd_code": unit["lgd_code"], "name": unit["name_english"], "type": unit["unit_type"], "region_id": unit["region_id"]}
                for unit in accepted[:100]
            ],
            "updates_preview": [
                {"lgd_code": unit["lgd_code"], "name": unit["name_english"], "type": unit["unit_type"], "region_id": unit["region_id"]}
                for unit in updates[:100]
            ],
            "note": "Imported location units enter needs_review and are not exposed publicly until verified.",
        },
    )
    return {
        "run_id": run_id,
        "source_id": source_id,
        "status": status,
        "dry_run": dry_run,
        "discovered": len(raw_units),
        "accepted": len(accepted),
        "updated": len(updates),
        "inserted": inserted_count,
        "committed_updates": updated_count,
        "duplicates": len(duplicates),
        "invalid": len(errors),
        "errors": errors[:100],
        "duplicate_records": duplicates[:100],
        "message": "Preview only; no LGD location data was written." if dry_run else "Location units saved to the review queue; they are not public until verified.",
    }


def parse_lgd_import_content(content: str, file_name: str) -> list[dict[str, Any]]:
    if len(content.encode("utf-8")) > MAX_LOCATION_IMPORT_BYTES:
        raise ValueError("LGD import file is larger than the 50 MB limit")
    suffix = file_name.casefold().rsplit(".", 1)[-1] if "." in file_name else ""
    if suffix == "csv":
        rows = _parse_csv(content)
    elif suffix in {"json", ""}:
        try:
            rows = extract_records(json.loads(content))
        except json.JSONDecodeError as error:
            raise ValueError("LGD JSON file is not valid JSON") from error
    else:
        raise ValueError("LGD locality import supports JSON or CSV files")
    if len(rows) > MAX_LOCATION_IMPORT_RECORDS:
        raise ValueError(f"LGD import exceeds the {MAX_LOCATION_IMPORT_RECORDS} record limit")
    return rows
