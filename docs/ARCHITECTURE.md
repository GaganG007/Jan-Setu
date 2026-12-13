# JanSethu 3.0 — architecture

## System overview

```mermaid
flowchart TD
    Citizen[Citizen on browser]
    UI[Public web UI<br/>Jinja2 + JavaScript + CSS]
    API[FastAPI application]
    Finder[Legacy eligibility matcher<br/>18 documented schemes]
    Directory[National catalogue search]
    Assistant[Verified-record assistant]
    Admin[Protected admin desk]
    Import[JSON / CSV importer<br/>optional authorised API connector]
    Review[Human review + evidence gate]
    DB[(SQLite)]
    Sources[Official government sources]

    Citizen --> UI
    UI --> API
    API --> Finder
    API --> Directory
    API --> Assistant
    Admin --> API
    Import --> API
    Sources --> Import
    Directory --> DB
    Finder --> DB
    Assistant --> DB
    Admin --> Review
    Review --> DB
    Import --> Review
```

## Request paths

### Scheme discovery

1. The browser collects the limited profile fields used by the existing scheme finder.
2. `POST /api/match` filters the 18 legacy scheme records by State/UT and citizen category.
3. The deterministic eligibility engine returns potential matches, missing information and failed checks.
4. The result UI shows the configured conditions and source links.
5. The application-readiness endpoint returns stable document/step checklist items. Progress is stored in browser-local storage only.

The matcher is not yet a universal rule engine for all records imported into the national directory. Imported national scheme records can be searched and explained, but automatic eligibility matching is only enabled where structured and tested rule data exists.

### National assistant

1. The browser submits the text, language and optional State/UT/district.
2. `POST /api/v3/assistant` queries the verified catalogue only.
3. Search weights exact titles and tags above incidental body-text matches.
4. If the location changes the procedure, the assistant returns a clarification rather than returning instructions from the wrong area.
5. The assistant returns an answer, matching record identifiers and official source links.
6. With no model key or if the model service fails, a deterministic record template answers the same question.

### Data ingestion and publication

```mermaid
flowchart TD
    Source[Official source export or approved API]
    Parse[Parse JSON / CSV]
    Map[Field mapping + region normalisation]
    Validate[Validate HTTPS sources, fields and scope]
    Deduplicate[Full-catalogue ID and title deduplication]
    Preview[Dry-run preview + error report]
    Commit[Explicit commit]
    Queue[needs_review queue]
    Human[Human checks issuing source]
    Verify[Verified + evidence + review note]
    Public[Public directory + assistant retrieval]
    Outdated[Outdated / archived]
    Source --> Parse --> Map --> Validate --> Deduplicate --> Preview
    Preview --> Commit --> Queue --> Human --> Verify --> Public
    Human --> Outdated
```

No import path publishes a record automatically. Creation and edit force `needs_review`; verification requires HTTPS evidence and a reviewer note. A 90-day freshness policy moves stale verified national records to `outdated`.

## Main modules

| Module | Responsibility |
|---|---|
| `app/main.py` | HTTP routes, protected admin endpoints and startup |
| `app/services/eligibility.py` | Deterministic scheme rule evaluation |
| `app/services/national_catalog.py` | Regions, sources, canonical record validation, search, verification, coverage and audit |
| `app/services/national_ingestion.py` | JSON/CSV parsing, mapping, deduplication, import-run history, optional authorised myScheme connector and LGD location imports |
| `national_location_units` | LGD-coded State/district/sub-district/village/local-body hierarchy with independent review status |
| `app/services/national_assistant.py` | Verified-record retrieval, location clarification and grounded answer formatting |
| `app/static/national.js` | Public directory, filters, paging and coverage display |
| `app/static/voice.js` | National assistant API client, voice input/output and explicit location selectors |
| `app/static/national-admin.js` | Admin preview/commit, review queue and national audit UI |

## Data model

The main catalogue table stores:

- `record_id`: stable internal identifier.
- `record_type`: `scheme` or `service`.
- `scope`: `central`, `state`, `union_territory`, `district` or `local_body`.
- `region_id`: `india` for Central records or a State/UT identifier.
- `category`: discoverable domain such as certificates, education or agriculture.
- `status`: `draft`, `needs_review`, `verified`, `outdated` or `archived`.
- `data_json`: title, summary, department, eligibility, documents, steps, fees, timing, source provenance and optional translations.
- `last_verified`, `created_at`, `updated_at`: review and lifecycle metadata.

Separate tables store source-directory metadata, verification audit events, import-run summaries and LGD-coded location units. LGD locations are not treated as scheme/service records and do not become published until independently reviewed.

## Security and privacy boundaries

- Admin routes use HTTP Basic authentication and reject cross-site requests.
- Use HTTPS in any hosted deployment; keep real credentials and model/API keys in server environment variables.
- Source URLs must use HTTPS. Verification evidence must match a listed source host or an official government domain.
- Public search and assistant retrieval only return `verified` catalogue rows.
- Citizen profile answers are not saved by the public eligibility endpoint. The national assistant request does not include a complete citizen profile.
- The prototype does not accept Aadhaar numbers, OTPs, bank credentials or document uploads.
- Checklist completion is browser-local; it is not government application tracking.

## Current technical boundary

The directory and data model are national in scope. The current demo dataset is intentionally small and does not represent all Indian schemes or services. LGD locality import supports the national administrative hierarchy, but no LGD dataset is preloaded. The legacy eligibility matcher still uses the original 18 scheme records. myScheme API access remains dependent on the publisher-authorised API Setu process; UMANG and India.gov are discovery references, not scraped catalogues.
