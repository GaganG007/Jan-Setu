# JanSethu 3.0 — development branch

**JanSethu** is an independent public-benefits discovery and application-preparation prototype. It helps citizens explore scheme records relevant to their occupation and state, understand the configured eligibility checks, and continue to official government sources.

> JanSethu is not a government portal and does not make official eligibility or approval decisions. A "potential match" is a preliminary result against the rules recorded here. Verify the latest official notification and exclusions before applying.

## Included in this build

- Six citizen categories: student, farmer, self-employed, unemployed/job-seeker, employed/worker and senior citizen.
- 18 scheme records, including central programmes and selected Karnataka, Maharashtra and other-state entries.
- State and occupation filtering before eligibility evaluation.
- Explainable Eligibility Passport outcomes: potential match, needs information, manual verification and not matched, with explicit matched/missing/failed condition summaries.
- Expandable visibility into relevant schemes that were checked but did not match.
- Rule operators for equality, inequality, allowed values, numeric bounds and ranges.
- English, Kannada and Hindi website strings, scheme summaries, and document/application-step checklists for all 18 scheme records.
- Optional browser voice input and spoken answers, with a typed-chat fallback.
- Scheme-specific document and step checklists with browser-local progress tracking.
- Searchable admin review queue, complete JSON record creation/editing, source-change audit snapshots and 90-day verification freshness checks.
- SQLite scheme store, verification status and admin audit history.
- Protected scheme-verification desk at `/admin`.
- Optional OpenAI-compatible grounded assistant; the catalogue-based fallback works without an API key.

## Important data-quality note

The catalogue contains **18 individually documented scheme records**, exactly three for each of the six citizen categories (within the project's 12–18 target). Some records are marked `manual_review` because their source is older, season-specific, state-notification-dependent or insufficient for an automatic eligibility conclusion. These records must not be shown as confirmed eligible. An administrator must check the current official evidence before changing a record to `verified`.

The initial list covers:
- Students: PM-USP CSSS, Top Class Education for SC Students, Maharashtra Rajarshi Chhatrapati Shahu Maharaj fee scholarship.
- Farmers: PM-KISAN, PMFBY, Telangana Rythu Bharosa.
- Self-employed: PMEGP (manual review), PM MUDRA Yojana, PM-SVANidhi.
- Job-seekers: DDU-GKY 2.0, PMKVY 4.0, Maharashtra Mukhyamantri Yuva Karya Prashikshan.
- Employed workers: EPF, ESIC and PM-SYM (manual review for current contribution/operational terms).
- Senior citizens: Ayushman Vay Vandana, Rashtriya Vayoshri Yojana and Karnataka Sandhya Suraksha.

Each record includes an official-source URL, source publisher, checked date, documents, steps, geographic scope and a verification state. Check source pages for current benefit amounts, exclusions, deadlines, state notifications and application windows.

## Requirements

- Python 3.11+
- Git
- A modern browser
- Node.js 20+ only if you want to run the frontend JavaScript syntax checks locally.

## Run on Windows

1. Clone the repository and open the folder in VS Code.
2. In PowerShell, run:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

3. Open http://127.0.0.1:8000.

You can also double-click `RUN_WINDOWS.bat`. The first run creates `.venv` and installs dependencies.

## Configure the admin desk

The admin desk is disabled until credentials are configured.

1. Copy `.env.example` to a new file named `.env` in the repository root.
2. Replace `JANSETHU_ADMIN_USERNAME` and `JANSETHU_ADMIN_PASSWORD` with a unique local admin username and a strong password.
3. Restart the server.
4. Open http://127.0.0.1:8000/admin. The browser will show an HTTP Basic login prompt.

Never commit `.env`, share admin credentials, or deploy the admin desk over plain HTTP. Use HTTPS on a hosted environment. The admin desk records verification status changes and scheme edits in the SQLite audit log, including source snapshots. Create/edit records using the JSON editor; all edited or newly created records are forced into `manual_review` until reviewed. Verified records more than 90 days old automatically return to manual review in public results. A record can only be marked verified when it has documented criteria, an HTTPS evidence URL and a review note of at least 20 characters. Archived records remain in the audit catalogue but are hidden from public discovery.

## Optional AI assistant

The app's assistant works without an API key using a small catalogue-grounded fallback. To enable optional generated explanations, set these in the local `.env` file:

```dotenv
OPENAI_API_KEY=your_key_here
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-4o-mini
```

Use an API key only if you have permission and an appropriate budget. Do not commit it. The assistant sends the user's question and selected scheme-record context to the configured model provider; it does not send the whole citizen profile.

## Database

SQLite is created automatically at `app/data/jansethu.sqlite3` on first launch. It stores the scheme catalogue, verification status and audit events. The public eligibility flow does not save citizen profiles. Application checklist completion is stored only in the visitor's browser local storage under the scheme-specific checklist key; it does not include profile answers or documents. Clearing browser storage removes that checklist progress. Back up the database before performing manual changes.

## API endpoints

- `GET /` — public website
- `GET /health` — application and catalogue health
- `GET /api/schemes` — published scheme records
- `POST /api/match` — occupation/state filtering, eligibility explanations and separate non-matching results
- `GET /api/schemes/{scheme_id}` — scheme record
- `POST /api/readiness` — documents, application steps, eligibility checks and stable checklist item IDs
- `POST /api/assistant` — scheme-grounded assistant
- `GET /admin` — protected verification desk
- `GET /api/admin/schemes` and `GET /api/admin/audit` — protected review APIs
- `POST /api/admin/schemes` — create a scheme record in manual review
- `PUT /api/admin/schemes/{scheme_id}` — edit a record and require fresh verification
- `POST /api/admin/schemes/{scheme_id}/verification` — protected status update

## Run tests

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

CI additionally checks JavaScript syntax for the public app, voice module and admin module.

## Architecture

- FastAPI + Pydantic: APIs and input validation.
- Jinja2 + vanilla JavaScript + CSS: public website and admin desk.
- Python eligibility engine: deterministic rule evaluation.
- SQLite: published records and append-only review audit events.
- Optional OpenAI-compatible API: grounded explanations only; it never decides eligibility.
- Browser SpeechRecognition / SpeechSynthesis: optional voice interactions. Browser support and recognition quality vary; typed input always remains available.

## Data and privacy safeguards

- Unknown answers stay unknown; they are never assumed to be a match.
- State-specific records are hidden outside their state.
- Records that require manual review are not treated as confirmed eligible.
- Scheme exclusions are checked as explicit conditions where recorded.
- No Aadhaar number, bank credentials or document uploads are requested in this prototype.
- The public profile is processed for the request and is not persisted by the application.
- Always follow the official scheme authority's final decision and application instructions.

## JanSethu 2.1 implementation notes

- The eligibility response keeps the original `results` collection and adds `excluded_results`; each eligibility object includes `explanation.matched`, `explanation.missing` and `explanation.failed` arrays plus counts. This helps users inspect why a relevant scheme did not match.
- Readiness responses retain the original `documents` and `steps` arrays and add `document_items` and `step_items` with stable IDs for local checklist state.
- Checklist progress is device/browser-local only. It is not an application submission tracker and does not communicate with government portals.
- The admin review queue flags verified records after 90 days. This is a JanSethu review policy, not a government scheme expiry rule.
- Scheme record create/edit requires a complete JSON record with at least one criterion, documents, steps and HTTPS source URLs. Every edit clears the previous verification date/evidence and resets the record to `manual_review`. Translation-only catalogue refreshes are migrated without invalidating a verified eligibility record; changes to scheme rules or sources still require re-verification.
- The public UI adds a skip link, keyboard focus states, reduced-motion support and improved mobile navigation. The assistant feature has not been expanded in this release.


## JanSethu 3.0 — pan-India schemes and citizen services

JanSethu 3.0 adds a national catalogue for **government schemes** and **citizen-facing government services**. These are distinct record types because a benefit scheme (for example, a scholarship) and a document service (for example, an income certificate) require different eligibility, application and status information.

### What's now implemented in the 3.0 development build

- National region registry: India, all 28 States and all 8 Union Territories.
- Geographic scopes: Central, State, UT, district and local body. District/local-body records carry their parent region and explicit local identifiers.
- Separate scheme/service catalogue with searchable verified public records.
- Public national directory with record-type, State/UT and text filters.
- Government assistant endpoint grounded exclusively in verified catalogue records. It structures answers around eligibility, documents, application steps, benefits, fees, processing time and validity; missing data is explicitly marked as unavailable.
- State/UT and district clarification so one locality's procedure is not incorrectly presented as nationwide or statewide.
- English, Kannada and Hindi response labels, source-language content and convenience translations where reviewed.
- JSON/CSV ingestion with field mapping, validation, deduplication, dry-run preview, import history and commit-to-review workflow.
- Configurable myScheme API connector for a publisher-approved HTTPS endpoint and credentials.
- National admin review queue, evidence links, audit history and 90-day source-review freshness policy.
- Coverage dashboard with per-State/UT counts for schemes, services and verified LGD location units.
- LGD-coded administrative hierarchy directory with separate import, review and public browsing workflows for States, districts, sub-districts, blocks, villages, Panchayats, municipalities and wards.
- Existing 2.1 catalogue migration: fresh 2.1 records marked verified retain their current verification state within the 90-day window; records already marked manual review remain in the review queue.
- Initial district-specific income-certificate service records for Tumakuru and Bidar, Karnataka. Their fee, time and document guidance are deliberately kept district-scoped and sourced to each district administration.

**Current coverage is a starter dataset, not every government programme in India.** The catalogue infrastructure is pan-India; the records need ongoing ingestion, source validation and geographic expansion. Coverage counters are the source of truth for what's currently indexed.

### Public 3.0 API

- `GET /api/v3/regions` — All India, States and UTs.
- `GET /api/v3/districts?region=karnataka` — Districts for which verified LGD or service records exist.
- `GET /api/v3/locations?region=karnataka&type=district&q=tumakuru` — Search verified LGD-coded localities.
- `GET /api/v3/sources` — Official scheme/service discovery sources and their integration status.
- `GET /api/v3/coverage` — Region-by-region scheme/service and verification counts.
- `GET /api/v3/catalog?type=service&region=karnataka&district=tumakuru&q=income` — Search verified records.
- `GET /api/v3/catalog/{record_id}` — Retrieve a verified record.
- `POST /api/v3/assistant` — Grounded government-services assistant. JSON body: `{"query":"How do I apply for an income certificate?","language":"en","region_id":"karnataka","district_id":"tumakuru"}`.
- `GET /health` — App and national-catalogue coverage summary.

### Protected admin and ingestion API

Configure the admin username and password in the local `.env` file, then visit `/admin`.

- `GET /api/admin/v3/catalog?status=needs_review` — National review queue.
- `POST /api/admin/v3/catalog` and `PUT /api/admin/v3/catalog/{record_id}` — Create/edit; every edit returns to review.
- `POST /api/admin/v3/catalog/{record_id}/verification` — Verify, send back to review, mark outdated or archive.
- `POST /api/admin/v3/ingest` — JSON/CSV import. Defaults to `dry_run: true`; explicitly set `false` only after inspecting the preview.
- `POST /api/admin/v3/ingest/myscheme` — Preview a configured, publisher-authorised myScheme API source.
- `GET /api/admin/v3/ingest/runs` — Import history.
- `GET /api/admin/v3/audit` — Scheme/service review audit log.
- `GET /api/admin/v3/locations?status=needs_review` — LGD location review queue.
- `POST /api/admin/v3/locations/ingest` — Preview/commit official LGD JSON/CSV location datasets. Defaults to preview.
- `POST /api/admin/v3/locations/{lgd_code}/verification` — Verify, return to review, mark outdated or archive a locality.
- `GET /api/admin/v3/locations/audit` — LGD locality review audit log.

JSON records may be supplied in canonical JanSethu format or mapped from a source response using field paths. CSV array/object fields (eligibility, documents, steps, sources, tags, languages and translations) must contain valid JSON. Limits: 10 MB per import file and 5,000 records per import.

### Official-source integration and completeness

**myScheme:** the official myScheme API documentation describes separate scheme-search and scheme-detail APIs. Third-party integration requires the API Setu access/subscription process and publisher approval. JanSethu does not guess endpoint URLs, scrape the website, or bypass access restrictions. Apply for the required API access, then set the exact endpoint, issued credential and field mapping in local `.env`.

Optional environment variables (never commit real values):

```dotenv
MYSCHEME_API_URL=
MYSCHEME_API_TOKEN=
MYSCHEME_API_AUTH_HEADER=Authorization
MYSCHEME_API_AUTH_PREFIX=Bearer
MYSCHEME_RESPONSE_PATH=
MYSCHEME_FIELD_MAP={"id":"id","title":"title","summary":"description","department":"department","category":"category","scope":"scope","region_id":"region_id","eligibility":"eligibility","documents":"documents","steps":"steps","sources":"sources"}

MYSCHEME_PAGE_PARAM=
MYSCHEME_PAGE_SIZE_PARAM=
MYSCHEME_PAGE_START=1
MYSCHEME_PAGE_SIZE=100
MYSCHEME_MAX_PAGES=50
MYSCHEME_HAS_MORE_PATH=
MYSCHEME_NEXT_PAGE_PATH=
```

Only set pagination parameters that match the endpoint contract issued for your approved subscription. The connector rejects repeated pages and fails instead of silently treating a max-page truncation as complete.

**UMANG and National Portal of India:** included as official discovery references. JanSethu does not assume a full unauthenticated public API exists for their catalogues. Integrations must follow each programme's published access terms.

**Open data:** use data.gov.in datasets only when the dataset owner, metadata, licence/terms, publication date and update frequency are suitable. It is a supplementary source, not a complete scheme register.

**Local Government Directory (LGD):** JanSethu references the Ministry of Panchayati Raj LGD as the source for official State, District, Sub-district, village and rural/urban local-body codes. The public location directory accepts verified LGD records. Download the relevant official LGD/OGD CSV or JSON dataset, record the dataset title, URL and update date, map the exact source columns, preview it in the `/admin` LGD panel and commit it to review. A locality code is not itself proof of a scheme or service procedure; those records must still cite their own issuing department. Start here: https://lgdirectory.gov.in/ and https://data.gov.in/catalog/local-government-directory-lgd.

**API Setu access:** the myScheme connector is not usable until the authorised consumer and publisher subscription flow is completed. For a student hackathon, coordinate the request through your faculty mentor or authorised institution representative. See [`docs/APISETU_ACCESS_REQUEST.md`](docs/APISETU_ACCESS_REQUEST.md).

### Data quality and citizen safety

- Only `verified` records are visible in the public catalogue and used by the national assistant.
- Imported records enter `needs_review`; they never become public merely because an import succeeded.
- Verification requires an HTTPS evidence URL and a reviewer note.
- Verified records older than 90 days automatically become `outdated` until reviewed. This is JanSethu's own review policy, not a government expiry rule.
- Unknown documents, fees, processing times, validity, eligibility and deadlines remain unknown. The assistant must not invent them.
- State and district procedures remain tied to the source's geographic scope.
- JanSethu provides information and application preparation; it does not submit an application or make an official eligibility decision.
- Public profile answers and documents are not persisted by the service. Do not put Aadhaar numbers, bank details, passwords or personal document images into assistant prompts.

### Hackathon material

See [`docs/HACKATHON_PITCH.md`](docs/HACKATHON_PITCH.md) for the problem statement, architecture, differentiation, demo script, impact framing and limitations.
See [`docs/NATIONAL_DATA_INGESTION.md`](docs/NATIONAL_DATA_INGESTION.md) for source access, scheme/service ingestion and LGD locality import.
See [`docs/APISETU_ACCESS_REQUEST.md`](docs/APISETU_ACCESS_REQUEST.md) for the institution-led myScheme API access checklist.
See [`app/data/national_catalog_record.schema.json`](app/data/national_catalog_record.schema.json) for the canonical record schema.
