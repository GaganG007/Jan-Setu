import json
import os
import sqlite3
from contextlib import contextmanager
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlparse
from typing import Any

APP_ROOT = Path(__file__).resolve().parent
DEFAULT_DB = APP_ROOT / "data" / "jansethu.sqlite3"
DB_PATH = Path(os.getenv("JANSETHU_DB_PATH", str(DEFAULT_DB)))
SEED_VERSION = "5"

def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

@contextmanager
def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH, timeout=15)
    connection.row_factory = sqlite3.Row
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()

def initialize_database(seed_schemes: list[dict[str, Any]]) -> None:
    with connect() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS app_meta (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS schemes (
            scheme_id TEXT PRIMARY KEY,
            data_json TEXT NOT NULL,
            verification_status TEXT NOT NULL,
            last_verified TEXT,
            updated_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS audit_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            scheme_id TEXT NOT NULL,
            actor TEXT NOT NULL,
            action TEXT NOT NULL,
            old_value_json TEXT,
            new_value_json TEXT,
            created_at TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_schemes_status ON schemes(verification_status);
        CREATE INDEX IF NOT EXISTS idx_audit_scheme ON audit_log(scheme_id, created_at);
        """)
        row = db.execute("SELECT value FROM app_meta WHERE key='seed_version'").fetchone()
        current_version = row["value"] if row else None
        if current_version != SEED_VERSION:
            now = utc_now()
            seed_by_id = {scheme["id"]: scheme for scheme in seed_schemes}
            existing_rows = db.execute("SELECT scheme_id, data_json, verification_status, last_verified FROM schemes").fetchall()
            existing_ids = {row["scheme_id"] for row in existing_rows}

            # Keep historical records for audit, but archive entries removed from the current seed catalogue.
            for existing in existing_rows:
                scheme_id = existing["scheme_id"]
                if scheme_id not in seed_by_id and existing["verification_status"] != "archived":
                    old_data = json.loads(existing["data_json"])
                    db.execute(
                        "UPDATE schemes SET verification_status='archived', updated_at=? WHERE scheme_id=?",
                        (now, scheme_id),
                    )
                    log_audit(
                        db, scheme_id, "system", "scheme_archived_during_catalogue_refresh",
                        {"status": existing["verification_status"]}, {"status": "archived"},
                    )
                elif scheme_id in seed_by_id:
                    # Never silently keep a previous human-approved state if the underlying scheme record changed.
                    previous_data = json.loads(existing["data_json"])
                    seeded_data = seed_by_id[scheme_id]
                    ignored_for_comparison = {
                        "verification_evidence_url", "verification_note", "updated_at",
                        "translations", "verification_status", "last_verified",
                    }
                    previous_data_for_compare = {
                        key: value for key, value in previous_data.items()
                        if key not in ignored_for_comparison
                    }
                    seeded_data_for_compare = {
                        key: value for key, value in seeded_data.items()
                        if key not in ignored_for_comparison
                    }
                    if previous_data_for_compare != seeded_data_for_compare:
                        prior_status = existing["verification_status"]
                        reverification_data = dict(seeded_data)
                        reverification_data["last_verified"] = None
                        reverification_data.pop("verification_evidence_url", None)
                        db.execute(
                            """UPDATE schemes SET data_json=?, verification_status='manual_review',
                               last_verified=NULL, updated_at=? WHERE scheme_id=?""",
                            (json.dumps(reverification_data, ensure_ascii=False), now, scheme_id),
                        )
                        log_audit(
                            db, scheme_id, "system", "scheme_record_changed_reverification_required",
                            {"status": prior_status}, {"status": "manual_review"},
                        )
                    elif previous_data.get("translations") != seeded_data.get("translations"):
                        # Language-only updates do not alter eligibility rules or source verification.
                        # Merge translations into the current record so any admin-edited fields survive.
                        merged_data = dict(previous_data)
                        merged_data["translations"] = seeded_data.get("translations", {})
                        db.execute(
                            "UPDATE schemes SET data_json=?, updated_at=? WHERE scheme_id=?",
                            (json.dumps(merged_data, ensure_ascii=False), now, scheme_id),
                        )
                        log_audit(
                            db, scheme_id, "system", "scheme_translations_refreshed",
                            {"languages": sorted((previous_data.get("translations") or {}).keys())},
                            {"languages": sorted((seeded_data.get("translations") or {}).keys())},
                        )

            for scheme in seed_schemes:
                if scheme["id"] not in existing_ids:
                    db.execute(
                        """INSERT INTO schemes
                           (scheme_id, data_json, verification_status, last_verified, updated_at)
                           VALUES (?, ?, ?, ?, ?)""",
                        (
                            scheme["id"],
                            json.dumps(scheme, ensure_ascii=False),
                            scheme.get("verification_status", "manual_review"),
                            scheme.get("last_verified"),
                            now,
                        ),
                    )

            db.execute(
                "INSERT INTO app_meta(key,value) VALUES('seed_version',?) "
                "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                (SEED_VERSION,),
            )

def _decorate_scheme(row: sqlite3.Row) -> dict[str, Any]:
    scheme = json.loads(row["data_json"])
    stored_status = row["verification_status"]
    last_verified = row["last_verified"] or scheme.get("last_verified")
    review_due = stored_status not in {"verified", "archived"} or not last_verified
    due_reason = "Not yet verified" if stored_status not in {"verified", "archived"} else ""
    next_review_date = None
    if stored_status == "verified" and last_verified:
        try:
            verified_date = date.fromisoformat(str(last_verified)[:10])
            next_review_date = (verified_date + timedelta(days=90)).isoformat()
            age_days = (date.today() - verified_date).days
            review_due = age_days > 90
            if review_due:
                due_reason = "Verification is more than 90 days old"
        except ValueError:
            review_due = True
            due_reason = "Verification date could not be interpreted"
    if stored_status == "archived":
        review_due = False
    scheme["stored_verification_status"] = stored_status
    scheme["verification_status"] = "manual_review" if review_due and stored_status == "verified" else stored_status
    scheme["last_verified"] = last_verified
    scheme["updated_at"] = row["updated_at"]
    scheme["review_due"] = review_due
    scheme["review_due_reason"] = due_reason
    scheme["next_review_date"] = next_review_date
    return scheme

def list_schemes(include_archived: bool = False) -> list[dict[str, Any]]:
    with connect() as db:
        rows = db.execute("SELECT data_json, verification_status, last_verified, updated_at FROM schemes ORDER BY scheme_id").fetchall()
    result = []
    for row in rows:
        scheme = _decorate_scheme(row)
        if include_archived or scheme["verification_status"] != "archived":
            result.append(scheme)
    return result

def get_scheme(scheme_id: str) -> dict[str, Any] | None:
    with connect() as db:
        row = db.execute(
            "SELECT data_json, verification_status, last_verified, updated_at FROM schemes WHERE scheme_id=?",
            (scheme_id,),
        ).fetchone()
    return _decorate_scheme(row) if row else None

def save_scheme_record(scheme: dict[str, Any], actor: str, reviewer_note: str = "") -> dict[str, Any] | None:
    """Create or replace a catalogue record; every content edit forces fresh human verification."""
    scheme_id = scheme["id"]
    now = utc_now()
    record = dict(scheme)
    record["verification_status"] = "manual_review"
    record["last_verified"] = None
    record.pop("verification_evidence_url", None)
    record["verification_note"] = reviewer_note.strip() or "Record changed; a fresh source review is required."

    with connect() as db:
        row = db.execute(
            "SELECT data_json, verification_status, last_verified FROM schemes WHERE scheme_id=?",
            (scheme_id,),
        ).fetchone()
        if row:
            previous = json.loads(row["data_json"])
            changed_fields = sorted(
                key for key in set(previous) | set(record)
                if previous.get(key) != record.get(key)
            )
            old_summary = {
                "name": previous.get("name"),
                "status": row["verification_status"],
                "last_verified": row["last_verified"],
                "sources": previous.get("sources", []),
            }
            db.execute(
                """UPDATE schemes SET data_json=?, verification_status='manual_review',
                   last_verified=NULL, updated_at=? WHERE scheme_id=?""",
                (json.dumps(record, ensure_ascii=False), now, scheme_id),
            )
            new_summary = {
                "name": record.get("name"),
                "status": "manual_review",
                "changed_fields": changed_fields,
                "sources": record.get("sources", []),
            }
            action = "scheme_record_updated_reverification_required"
        else:
            db.execute(
                """INSERT INTO schemes
                   (scheme_id, data_json, verification_status, last_verified, updated_at)
                   VALUES (?, ?, 'manual_review', NULL, ?)""",
                (scheme_id, json.dumps(record, ensure_ascii=False), now),
            )
            old_summary = None
            new_summary = {"name": record.get("name"), "status": "manual_review", "created": True}
            action = "scheme_record_created"
        log_audit(db, scheme_id, actor, action, old_summary, new_summary)
    return get_scheme(scheme_id)

def log_audit(
    db: sqlite3.Connection,
    scheme_id: str,
    actor: str,
    action: str,
    old_value: Any,
    new_value: Any,
) -> None:
    db.execute(
        """INSERT INTO audit_log
           (scheme_id, actor, action, old_value_json, new_value_json, created_at)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (
            scheme_id, actor, action,
            json.dumps(old_value, ensure_ascii=False) if old_value is not None else None,
            json.dumps(new_value, ensure_ascii=False) if new_value is not None else None,
            utc_now(),
        ),
    )

def set_verification_status(
    scheme_id: str,
    status: str,
    actor: str,
    reviewer_note: str,
    evidence_url: str | None = None,
) -> dict[str, Any] | None:
    allowed = {"draft", "pending_verification", "verified", "outdated", "archived", "manual_review"}
    if status not in allowed:
        raise ValueError("Unsupported verification status")
    with connect() as db:
        row = db.execute("SELECT data_json, verification_status, last_verified FROM schemes WHERE scheme_id=?", (scheme_id,)).fetchone()
        if not row:
            return None
        scheme = json.loads(row["data_json"])
        old = {"status": row["verification_status"], "last_verified": row["last_verified"]}
        if status == "verified":
            if not scheme.get("sources") or not scheme.get("criteria"):
                raise ValueError("A scheme must have official sources and documented criteria before it can be verified")
            if not evidence_url or not evidence_url.startswith("https://"):
                raise ValueError("Provide an HTTPS official evidence URL before marking a scheme verified")
            evidence_host = (urlparse(evidence_url).hostname or "").casefold()
            source_hosts = {
                (urlparse(source.get("url", "")).hostname or "").casefold()
                for source in scheme.get("sources", [])
                if source.get("url")
            }
            official_host = (
                evidence_host in source_hosts
                or evidence_host.endswith(".gov.in")
                or evidence_host.endswith(".nic.in")
                or evidence_host.endswith(".gov")
            )
            if not official_host:
                raise ValueError("Evidence must use a listed scheme-source host or an official government domain")
            if len(reviewer_note.strip()) < 20:
                raise ValueError("Add a review note of at least 20 characters before verification")
            scheme["verification_evidence_url"] = evidence_url
            scheme["verification_note"] = reviewer_note.strip()
        elif reviewer_note.strip():
            scheme["verification_note"] = reviewer_note.strip()
        now = utc_now()
        last_verified = now[:10] if status == "verified" else row["last_verified"]
        db.execute(
            """UPDATE schemes SET data_json=?, verification_status=?, last_verified=?, updated_at=?
               WHERE scheme_id=?""",
            (json.dumps(scheme, ensure_ascii=False), status, last_verified, now, scheme_id),
        )
        new = {"status": status, "last_verified": last_verified, "reviewer_note": reviewer_note.strip()}
        log_audit(db, scheme_id, actor, "verification_status_changed", old, new)
    return get_scheme(scheme_id)

def list_audit(limit: int = 100) -> list[dict[str, Any]]:
    with connect() as db:
        rows = db.execute(
            """SELECT id, scheme_id, actor, action, old_value_json, new_value_json, created_at
               FROM audit_log ORDER BY id DESC LIMIT ?""",
            (max(1, min(limit, 250)),),
        ).fetchall()
    return [
        {
            "id": row["id"], "scheme_id": row["scheme_id"], "actor": row["actor"],
            "action": row["action"],
            "old_value": json.loads(row["old_value_json"]) if row["old_value_json"] else None,
            "new_value": json.loads(row["new_value_json"]) if row["new_value_json"] else None,
            "created_at": row["created_at"],
        }
        for row in rows
    ]
