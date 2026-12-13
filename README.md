# JanSethu 2.0

**JanSethu** is an independent public-benefits discovery and application-preparation prototype. It helps citizens explore scheme records relevant to their occupation and state, understand the configured eligibility checks, and continue to official government sources.

> JanSethu is not a government portal and does not make official eligibility or approval decisions. A "potential match" is a preliminary result against the rules recorded here. Verify the latest official notification and exclusions before applying.

## Included in this build

- Six citizen categories: student, farmer, self-employed, unemployed/job-seeker, employed/worker and senior citizen.
- 18 scheme records, including central programmes and selected Karnataka, Maharashtra and other-state entries.
- State and occupation filtering before eligibility evaluation.
- Explainable Eligibility Passport outcomes: potential match, needs information, manual verification and not matched.
- Rule operators for equality, inequality, allowed values, numeric bounds and ranges.
- English, Kannada and Hindi website strings and translated scheme summaries where supplied.
- Optional browser voice input and spoken answers, with a typed-chat fallback.
- Scheme-specific document checklist and application guidance.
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

Never commit `.env`, share admin credentials, or deploy the admin desk over plain HTTP. Use HTTPS on a hosted environment. The admin desk records verification status changes in the SQLite audit log. A record can only be marked verified when it has documented criteria, an HTTPS evidence URL and a review note of at least 20 characters.

## Optional AI assistant

The app's assistant works without an API key using a small catalogue-grounded fallback. To enable optional generated explanations, set these in the local `.env` file:

```dotenv
OPENAI_API_KEY=your_key_here
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-4o-mini
```

Use an API key only if you have permission and an appropriate budget. Do not commit it. The assistant sends the user's question and selected scheme-record context to the configured model provider; it does not send the whole citizen profile.

## Database

SQLite is created automatically at `app/data/jansethu.sqlite3` on first launch. It stores the scheme catalogue, verification status and audit events. The public eligibility flow does not save citizen profiles. Back up the database before performing manual changes.

## API endpoints

- `GET /` — public website
- `GET /health` — application and catalogue health
- `GET /api/schemes` — published scheme records
- `POST /api/match` — occupation/state filtering and eligibility evaluation
- `GET /api/schemes/{scheme_id}` — scheme record
- `POST /api/readiness` — documents, application steps and source links
- `POST /api/assistant` — scheme-grounded assistant
- `GET /admin` — protected verification desk
- `GET /api/admin/schemes` and `GET /api/admin/audit` — protected review APIs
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
