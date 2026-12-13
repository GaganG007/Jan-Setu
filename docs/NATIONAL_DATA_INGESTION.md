# JanSethu 3.0 — National Data Ingestion and Verification

## Purpose
The catalogue contains two record families: government schemes and citizen-facing services. Import success is not verification. Every imported record enters `needs_review` and remains excluded from public search and assistant retrieval until a reviewer approves it.

## Source strategy

| Source | Intended use | Integration boundary |
|---|---|---|
| myScheme | Central and State/UT scheme search/detail | Official API documentation exists; third-party access must be arranged through API Setu and approved by the API publisher. |
| API Setu | Discover, subscribe to and consume government APIs | Use only issued credentials and publisher-approved endpoints. |
| UMANG | Discover citizen-facing services | Treat as a directory/reference until a specific approved integration route is confirmed. |
| National Portal of India | Discover department/service pages | Follow each linked department's source page for actual procedure. |
| data.gov.in | Supplementary datasets/APIs | Check dataset owner, metadata, licence/terms, publication date and cadence; not a complete scheme register. |
| State/UT/district portals | Local documents, forms, offices and procedures | Use as the source of record for local procedures; preserve geographic scope. |

Official starting points:
- myScheme: https://www.myscheme.gov.in/
- myScheme search API docs: https://docs.myscheme.in/category/search-versioned-api
- myScheme detail API docs: https://docs.myscheme.in/category/schemes-versioned-api
- API Setu: https://www.apisetu.gov.in/ and https://docs.apisetu.gov.in/
- UMANG: https://web.umang.gov.in/
- National Portal services: https://www.india.gov.in/services/
- Open Government Data: https://data.gov.in/

## Authorised myScheme connector
The connector does not hard-code an undocumented endpoint. After an API Setu subscription and publisher approval, configure the endpoint and credential format from the actual subscription details:

```dotenv
MYSCHEME_API_URL=
MYSCHEME_API_TOKEN=
MYSCHEME_API_AUTH_HEADER=Authorization
MYSCHEME_API_AUTH_PREFIX=Bearer
MYSCHEME_RESPONSE_PATH=
MYSCHEME_FIELD_MAP={"id":"id","title":"title","summary":"description","department":"department","category":"category","scope":"scope","region_id":"region_id","eligibility":"eligibility","documents":"documents","steps":"steps","sources":"sources"}
```

Never commit credentials. The endpoint must be HTTPS. The connector supports a configured JSON response path and field map. Optional pagination uses the exact parameter names and response paths documented by the approved API subscription:

- `MYSCHEME_PAGE_PARAM`: page-number parameter, for example `page`.
- `MYSCHEME_PAGE_SIZE_PARAM`: optional page-size parameter, for example `limit`.
- `MYSCHEME_PAGE_START`, `MYSCHEME_PAGE_SIZE` and `MYSCHEME_MAX_PAGES`: bounded pagination controls (maximum 100 pages; cumulative import remains limited to 10 MB and 5,000 records).
- `MYSCHEME_HAS_MORE_PATH`: optional boolean response path indicating another page.
- `MYSCHEME_NEXT_PAGE_PATH`: optional numeric next-page response path.

Configure only what the publisher's actual API contract specifies. If pagination is not configured, one response is read. The connector detects repeated pages, rejects cross-host/non-HTTPS redirects and records how many pages and bytes it read. Provider-specific rate-limit handling, retries and token renewal still need to be implemented against the approved API contract before production scheduling.

## Canonical record requirements
A record includes:
- Stable slug ID, record type (`scheme` or `service`), scope and region.
- District/local-body identifiers when the record is local.
- Title, summary, issuing department and category.
- Eligibility, documents and application steps.
- Benefits, fees, processing time and validity only where sourced.
- Official/application URLs.
- One or more sources with title, publisher, URL, source date and check date.
- Optional aliases and reviewed translations.

See `app/data/national_catalog_record.schema.json` for the JSON schema and `app/services/national_catalog.py` for runtime validation.

## JSON/CSV import workflow
1. Sign in to the protected `/admin` page.
2. Choose a source ID and default record type.
3. Upload JSON/CSV; provide a JSON field map for non-canonical source formats.
4. Click **Preview import** and inspect valid/duplicate/invalid counts and row-level errors.
5. Fix rejected data and preview again.
6. Commit only after reviewing the preview. Committed records enter `needs_review`, not the public catalogue.
7. Review the official source and every material field.
8. Verify only with an HTTPS evidence URL and a reviewer note of at least 20 characters.

Limits: 10 MB and 5,000 records per file/import. CSV fields that contain arrays/objects (eligibility, documents, steps, sources, tags, languages, translations) must contain valid JSON strings.

## Duplicate handling
- Existing IDs are skipped.
- A fingerprint of record type, scope, region and normalized title detects likely duplicates with different provider IDs.
- Duplicates within a batch are reported.
- Similar titles must not be merged automatically when jurisdiction, target beneficiary, programme version or application window differs.

## Review checklist
Reviewers should confirm:
- Issuing department and jurisdiction.
- Source is official and supports the record.
- Current status: active, seasonal, closed, paused or unknown.
- Eligibility, exclusions, documents and required steps.
- Fees, timeline, validity and deadline only when stated in the source.
- Direct application URL and whether the service is currently available.
- Publisher's last-updated date and JanSethu's check date.
- District/local-body scope.
- Translation accuracy.

Edited records return to review. Verified records older than 90 days automatically become `outdated`; this is JanSethu's internal freshness policy, not a government expiry rule.

## Data protection
- Do not ingest citizen profiles, Aadhaar numbers, bank details, passwords, application receipts or identity-document images.
- Do not persist user questions as personal profiles.
- Keep API tokens in local environment variables or a production secret store.
- Protect admin endpoints with HTTPS, strong credentials and a security review.
- Retain import and review audit logs.

## Coverage reporting
Report total indexed records, scheme/service split, verified/review/outdated split, State/UT coverage, district coverage and completeness of key fields. Do not claim "all schemes in India" or full national coverage until a source-by-source coverage audit supports that claim.


## Official geography layer: Local Government Directory (LGD)

JanSethu keeps administrative geography separate from scheme/service guidance. LGD codes identify official administrative units; they do not verify a scheme, certificate requirement or application procedure.

Official starting points:
- LGD portal: https://lgdirectory.gov.in/
- Ministry of Panchayati Raj LGD: https://panchayat.gov.in/en/lgd/
- OGD Local Government Directory dataset catalogue: https://data.gov.in/catalog/local-government-directory-lgd

### Supported hierarchy records

The current model supports State, District, Sub-district, Block, Village, Rural Local Body, Urban Local Body, Panchayat, Ward and Traditional Local Body. Each unit has an official LGD code and administrative level, English name and optional local-language name, parent LGD code, State/UT and optional district identifiers, dataset title/URL/update date, and a separate JanSethu verification status and review history.

### Import and verify

1. Download the relevant LGD CSV/JSON export from the official LGD or OGD source.
2. Record the exact dataset title, official URL and last-updated date shown by the publisher.
3. In /admin, open the LGD section, select the unit type, upload the dataset and map its actual columns to JanSethu field names.
4. Preview the import. Review invalid rows, duplicate LGD codes and changed records.
5. Commit the preview. New and changed records enter needs_review; they are not public.
6. Check the official dataset and hierarchy. Verify only with an official LGD/OGD evidence URL and a reviewer note.
7. A dataset refresh that changes a locality resets that unit to needs_review; do not silently carry the old approval forward.

Supported field mapping example (adapt the paths to the real downloaded file):

```json
{
  "lgd_code": "districtCode",
  "name_english": "districtNameEnglish",
  "name_local": "districtNameLocal",
  "state_name": "stateNameEnglish",
  "district_id": "districtSlug",
  "parent_lgd_code": "parentCode"
}
```

The importer accepts JSON/CSV files up to 50 MB and 50,000 rows. It validates that the source URL uses HTTPS on an approved LGD/OGD domain: data.gov.in, lgdirectory.gov.in or panchayat.gov.in. The exact dataset schema varies by LGD export; inspect headers and map them explicitly rather than assuming a universal column format.

### Locality directory APIs

- GET /api/v3/locations?region=karnataka&type=district&q=tumakuru — verified locality search.
- GET /api/v3/districts?region=karnataka — districts discovered from verified LGD records and verified district-scoped services.
- GET /api/admin/v3/locations?status=needs_review — protected review queue.
- POST /api/admin/v3/locations/ingest — preview/commit location import; defaults to dry run.
- POST /api/admin/v3/locations/{lgd_code}/verification — set verification status.
- GET /api/admin/v3/locations/audit — locality audit history.

Local-body coverage is not yet populated nationwide. The infrastructure can accept these official codes, but each downloaded dataset must be imported, mapped and reviewed.
