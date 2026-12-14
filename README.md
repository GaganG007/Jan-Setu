# JanSethu 3.0 — development branch

**JanSethu** is an independent public-benefits discovery and application-preparation prototype. It helps citizens explore scheme records relevant to their occupation and state, understand the configured eligibility checks, and continue to official government sources.

> JanSethu is not a government portal and does not make official eligibility or approval decisions. A "potential match" is a preliminary result against the rules recorded here. Verify the latest official notification and exclusions before applying.

## Premium JanSetu public website

The citizen-facing website now includes a redesigned homepage, cross-catalogue search, schemes and public-service directories, server-rendered detail pages, FAQ, about/how-it-works/contact pages, policy pages, accessibility information, robots.txt and a dynamic sitemap. The frontend uses HTML, CSS and vanilla JavaScript. See [DEPLOYMENT_JANSETU_WEBSITE.md](DEPLOYMENT_JANSETU_WEBSITE.md) for Hostinger deployment and SMTP configuration.

The new directories show only current records that have passed human verification: verified national catalogue records and legacy scheme records whose existing verification is still fresh. Manual-review, outdated and archived legacy entries remain hidden.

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

- `GET /` — premium public website\n- `GET /schemes`, `/documents`, `/search` — published directories and cross-catalogue search\n- `GET /scheme/{record_id}`, `/document/{record_id}` — server-rendered verified record pages\n- `GET /about`, `/how-it-works`, `/faq`, `/contact` — public information pages\n- `GET /robots.txt`, `/sitemap.xml` — crawler discovery\n- `POST /api/contact` — validated SMTP contact form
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


## JanSethu 3.0 development: national catalogue foundation

This branch begins the pan-India expansion. The 3.0 foundation keeps **government schemes** and **citizen-facing government services** as separate record types while sharing one region directory, source registry, verification workflow and audit trail.

### Current foundation

- A national region registry for all 28 States and 8 Union Territories, plus an All India option.
- Separate scheme and service catalogue record types.
- Geographic scopes for Central, State, Union Territory, district and local-body records.
- A source directory referencing myScheme, UMANG, the National Portal of India services directory and data.gov.in.
- Public catalogue search that returns only human-verified records.
- Protected admin endpoints to create/edit records, move them into review, verify or retire them, and inspect the audit log.
- Per-region coverage counts for scheme/service records and their review states.

### 3.0 API endpoints

- `GET /api/v3/regions` — India, States and Union Territories.
- `GET /api/v3/sources` — configured official discovery/source directory.
- `GET /api/v3/coverage` — region-by-region catalogue and verification counts.
- `GET /api/v3/catalog?type=scheme|service&region=karnataka&q=income` — search verified records.
- `GET /api/v3/catalog/{record_id}` — fetch a verified record.
- `POST /api/v3/assistant` — retrieve verified scheme/service records and provide grounded guidance; asks for State/UT when needed.
- `GET /api/admin/v3/catalog` — protected review catalogue.
- `POST /api/admin/v3/catalog` and `PUT /api/admin/v3/catalog/{record_id}` — protected record creation/editing; both require re-review.
- `POST /api/admin/v3/catalog/{record_id}/verification` — protected verification state change.
- `GET /api/admin/v3/audit` — protected catalogue audit history.

### Data-ingestion and completeness status

**The national catalogue is not yet bulk-populated.** The current code adds the region/source registry, record model, APIs and review controls; it does not claim to contain every Indian scheme or citizen service.

myScheme publishes search and scheme-detail API documentation. Its official guidance says third-party platforms should register through API Setu to obtain authorised API access. JanSethu must complete that access process and follow its terms before scheduled ingestion. See:
- https://docs.myscheme.in/category/search-versioned-api
- https://docs.myscheme.in/category/schemes-versioned-api
- https://www.myscheme.gov.in/

UMANG and the National Portal of India are included as official service-discovery references. The current build does not assume that their complete catalogues are available through an unauthenticated public API, and it does not use unapproved scraping as a substitute.

No imported record becomes public merely because it was retrieved from a source. It must carry source provenance and pass JanSethu's human verification process. Coverage counters must be used to communicate gaps; "pan-India" describes the target coverage, not a claim that the catalogue is already exhaustive.

### Run this branch

Use the existing Windows instructions above. The local `/health` endpoint reports the development version as `3.0.0-alpha.1`.


## Build 3.1 development — Application Manager and service guides

The next build adds a browser-local Application Manager at `/applications`. Citizens can create multiple independent journeys, save a journey from a scheme/service guide, maintain separate document and step checklists, update self-reported progress, add notes/dates and export/import a JSON backup. It does not confirm submissions or sync between devices.

Nine additional service-route records separate learner licence, new permanent licence, licence renewal/duplicate and common Karnataka certificate, vital-record and ration-card journeys. They remain explicitly labelled `official_portal_route_only` where department-specific rules have not yet been reviewed; do not treat them as complete service guides.

The Application Manager interface supports English, Kannada and Hindi. Where reviewed translations of official facts are unavailable, JanSetu retains the source wording instead of silently translating legal or eligibility requirements.

See [Application Manager documentation](docs/APPLICATION_MANAGER.md). The bundled scheme dataset remains 18 records and is not exhaustive across all Central and Karnataka citizen categories.
