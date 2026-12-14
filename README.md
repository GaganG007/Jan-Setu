# JanSethu 3.0 — development branch

**JanSethu** is an independent public-benefits discovery and application-preparation prototype. It helps citizens explore scheme records relevant to their occupation and state, understand the configured eligibility checks, and continue to official government sources.

> JanSethu is not a government portal and does not make official eligibility or approval decisions. A "potential match" is a preliminary result against the rules recorded here. Verify the latest official notification and exclusions before applying.

## Included in this build

- Six citizen categories: student, farmer, self-employed, unemployed/job-seeker, employed/worker and senior citizen.
- 18 structured legacy scheme records used by the original eligibility matcher, plus 170 central-government scheme/programme discovery listings in the national catalogue. The 170 additions are explicitly preliminary and are not yet eligibility-ready.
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

The legacy eligibility matcher contains **18 individually documented scheme records**, exactly three for each of its six citizen categories. Some are marked `manual_review` because their source is older, season-specific, state-notification-dependent or insufficient for an automatic eligibility conclusion. Separately, the national directory now includes **170 central-government scheme/programme discovery listings** sourced from official department directories. All 170 are imported as `needs_review`, visibly labelled preliminary and excluded from verified assistant retrieval. They must not be presented as confirmed eligibility guidance. An administrator must inspect scheme-specific evidence before changing a record to `verified`.

The initial list covers:
- Students: PM-USP CSSS, Top Class Education for SC Students, Maharashtra Rajarshi Chhatrapati Shahu Maharaj fee scholarship.
- Farmers: PM-KISAN, PMFBY, Telangana Rythu Bharosa.
- Self-employed: PMEGP (manual review), PM MUDRA Yojana, PM-SVANidhi.
- Job-seekers: DDU-GKY 2.0, PMKVY 4.0, Maharashtra Mukhyamantri Yuva Karya Prashikshan.
- Employed workers: EPF, ESIC and PM-SYM (manual review for current contribution/operational terms).
- Senior citizens: Ayushman Vay Vandana, Rashtriya Vayoshri Yojana and Karnataka Sandhya Suraksha.

The 18 legacy eligibility records include scheme-specific documents, steps, geographic scope and a verification state. Each of the 170 new discovery entries includes an official department listing URL, source publisher, retrieval/check date and a clear note that individual eligibility, benefits, documents, fees, active status and application routes have not yet been audited. These listings are not imported from myScheme; authorised API Setu access is still required for that integration. Check the source department for current benefit amounts, exclusions, deadlines, notifications and application windows.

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

JanSethu 3.0 introduces a unified directory for **government schemes** and **citizen-facing government services**. They remain separate record types because a benefit scheme (such as a scholarship) and a service (such as an income certificate) need different eligibility, document, fee and application fields.

### What works in this branch

- A national location registry containing India, all 28 States and all 8 Union Territories.
- A searchable public directory for verified schemes and services, with State/UT and district filters, pagination, source links and regional coverage counters.
- A separate LGD-coded administrative geography directory for States, districts, sub-districts, blocks, villages, Panchayats, municipalities and wards. Official LGD exports can be imported in manageable batches, reviewed and exposed through public lookup only after verification.
- A retrieval-grounded assistant at `POST /api/v3/assistant`. It searches only human-verified records, structures responses around eligibility, documents, steps, benefits, fees and processing times, and marks unknown fields instead of inventing them.
- State/UT and district clarification. A district-only procedure is not shown as a statewide procedure; citizens must select the relevant location.
- English, Kannada and Hindi answer headings, browser voice input/output, typed-chat fallback and example questions. A record is only translated where reviewed translations exist; otherwise the source-language text is shown with a notice.
- The existing 18-scheme catalogue is mirrored into the national catalogue without promoting records that are still in manual review.
- Three district-scoped service examples from official Karnataka district pages: income certificate for Tumakuru, caste certificate for Tumakuru and income certificate for Bidar. Each has a source URL and an explicit review record. Details such as fees and timelines are shown only where the district page states them.
- JSON/CSV bulk import with field mapping, normalization, validation, full-catalogue duplicate detection, dry-run preview, import history and an explicit commit action.
- An optional myScheme API connector for a publisher-authorised endpoint. It will not run until the endpoint, credential and exact field mapping are configured on the server.
- A protected national review queue with source/evidence checks, edit-to-review behaviour, verification status changes and an audit trail.
- A 90-day JanSethu freshness policy: national records older than the review window are moved to `outdated` and removed from public search until re-verified.

### Coverage is not yet exhaustive

**Pan-India is the architecture and geographic scope, not a claim that JanSethu currently contains every government scheme or service.** The live catalogue starts from the 18 existing scheme records and the three district-scoped Karnataka service examples. Coverage counters show what is indexed and verified by region; empty regions are visible as gaps.

The myScheme portal currently displays thousands of Central and State/UT scheme entries (its own live count can change). myScheme documents search and scheme-detail APIs, but API Setu consumers must register, subscribe and receive publisher approval before using protected APIs. JanSethu therefore provides a configurable connector but does not pretend that API access is already granted:
- [myScheme live catalogue](https://www.myscheme.gov.in/)
- [myScheme Search API documentation](https://docs.myscheme.in/category/search-versioned-api)
- [myScheme Schemes API documentation](https://docs.myscheme.in/category/schemes-versioned-api)
- [API Setu consumer overview](https://docs.apisetu.gov.in/document-central/explore-apisetu/Overview.html)
- [API Setu consumer SOP](https://cdn.apisetu.gov.in/portal/assets/SOP-APISETU.pdf)

UMANG and the National Portal of India are included as official service-discovery references, not assumed to be unrestricted bulk APIs:
- [UMANG](https://web.umang.gov.in/)
- [National Portal of India — Services](https://www.india.gov.in/services/)
- [Open Government Data Platform](https://data.gov.in/)
- [Local Government Directory](https://lgdirectory.gov.in/)
- [OGD Platform — LGD catalogue](https://data.gov.in/catalog/local-government-directory-lgd)
- [OGD Platform — LGD Districts dataset](https://data.gov.in/resource/local-government-directory-lgd-districts)

No unapproved scraping is used. A record retrieved or imported from a source is not automatically public. Every new or edited record enters `needs_review`; a reviewer must check the issuing department's page and attach evidence before publication.

### Run on Windows

Requirements: Python 3.11+, Git and a modern browser.

```powershell
git clone https://github.com/GaganG007/Jan-Setu.git
cd Jan-Setu
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` and set a unique admin username and strong password. Then run:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Open:
- Public site: http://127.0.0.1:8000
- Protected admin and import centre: http://127.0.0.1:8000/admin
- API documentation: http://127.0.0.1:8000/docs
- Health and coverage: http://127.0.0.1:8000/health

You can also double-click `RUN_WINDOWS.bat`. The first run creates the virtual environment and installs dependencies.

### Configure the optional grounded LLM

JanSethu's template-based answer works without an AI key. For generated explanations, set the following in the local `.env` file:

```dotenv
OPENAI_API_KEY=your_key_here
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-4o-mini
```

The national assistant sends the question and selected verified catalogue records to the configured model provider, not the citizen profile. The model is instructed not to invent eligibility, documents, fees, timings or steps. If the model is unavailable, the verified-record template fallback remains available. Never commit `.env` or expose API keys in frontend code.

### Configure the optional myScheme connector

Complete the relevant publisher/API Setu access process first. Then configure the exact approved endpoint and response mapping on the server in `.env`:

```dotenv
MYSCHEME_API_URL=
MYSCHEME_API_KEY=
MYSCHEME_CLIENT_ID=
MYSCHEME_BEARER_TOKEN=
MYSCHEME_DATA_PATH=
MYSCHEME_SOURCE_URL=https://www.myscheme.gov.in/
MYSCHEME_FIELD_MAPPING_JSON=
```

Only use credential/header names and response-field paths supplied for the API subscription you actually receive. Start with **Preview authorised myScheme API** in the admin import centre. Inspect record validity, duplicates and errors before committing; all imported rows enter review. Never paste secrets into the admin webpage or commit them to Git.

### Manual JSON/CSV import

1. Open `/admin` and authenticate.
2. In **National catalogue import centre**, enter a stable source ID, publisher and official HTTPS source URL.
3. Paste JSON/CSV content and set field mapping/defaults. Canonical JanSethu JSON records can be imported directly.
4. Choose **Preview import**. Inspect valid rows, duplicates and validation errors.
5. Commit only after reviewing the preview. If any input changes, the preview is invalidated and must be run again.
6. Open the National review queue. Check the original issuing department page, correct the record if necessary, then verify it with an evidence URL and a meaningful reviewer note.
7. Only after verification will it appear in the public directory and assistant retrieval.

### Key API endpoints

Public:
- `GET /health` — app version and national coverage counts.
- `GET /api/v3/regions` — India, 28 States and 8 UTs.
- `GET /api/v3/sources` — source directory and integration status.
- `GET /api/v3/coverage` — region-level schemes, services and verification counts.
- `GET /api/v3/districts?region=karnataka` — districts with verified district-level records.
- `GET /api/v3/locations?region=karnataka&type=district&q=tumakuru` — verified LGD-coded locality search.
- `GET /api/v3/catalog?type=service&region=karnataka&district=tumakuru&q=income` — verified record search.
- `GET /api/v3/catalog/{record_id}` — one verified record.
- `POST /api/v3/assistant` — grounded scheme/service question answering with `query`, `language`, optional `region_id` and optional `district_id`.
- Existing `POST /api/match`, `POST /api/readiness` and `POST /api/assistant` — the original 2.1 scheme-finder and checklist APIs.

Protected admin (HTTP Basic):
- `GET /api/admin/v3/catalog` and `GET /api/admin/v3/audit` — review queue and audit history.
- `POST /api/admin/v3/catalog`, `PUT /api/admin/v3/catalog/{record_id}` — create/edit; edits return to review.
- `POST /api/admin/v3/catalog/{record_id}/verification` — verify, return to review, mark outdated or archive.
- `POST /api/admin/v3/ingest` — preview/commit JSON or CSV.
- `POST /api/admin/v3/ingest/myscheme` — preview/commit from configured authorised myScheme API.
- `GET /api/admin/v3/ingest/runs` — import history.
- `POST /api/admin/v3/locations/ingest` — preview/commit official LGD JSON/CSV exports; new units enter review.
- `GET /api/admin/v3/locations` and `POST /api/admin/v3/locations/{lgd_code}/verification` — protected locality review and verification.

### Data, privacy and safety

- Public APIs and assistant retrieval only use records with `status=verified`.
- New and edited records are always saved as `needs_review`.
- Verification evidence must be HTTPS and match a cited source host or an official government domain; reviewer notes are required.
- Records more than 90 days past their JanSethu verification date are moved to `outdated`. This is an internal freshness policy, not a government expiry rule.
- State and district procedures retain their geographic scope. Unknown fees, time limits, validity and eligibility are shown as unknown, not guessed.
- The public eligibility form does not save profile answers. Checklist progress is stored in browser-local storage only. No Aadhaar number, bank credential, OTP or document upload is requested.
- Browser speech recognition support and data handling vary by browser. Typed chat is always available.
- JanSethu is an independent information prototype, not a government portal and not a substitute for the issuing authority's decision.

### Tests and CI

Run locally:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
node --check app/static/app.js
node --check app/static/voice.js
node --check app/static/admin.js
node --check app/static/national.js
node --check app/static/national-admin.js
```

GitHub Actions runs the Python test suite and JavaScript syntax checks on pushes and pull requests to `main`.

### Hackathon preparation

See:
- [Hackathon pitch and demo script](docs/HACKATHON_PITCH.md)
- [Architecture and data flow](docs/ARCHITECTURE.md)
- [Data governance and source ingestion](docs/DATA_GOVERNANCE.md)
