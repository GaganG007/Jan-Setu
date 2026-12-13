# JanSethu

An AI-ready government scheme discovery prototype. JanSethu helps people compare a basic profile with a small, transparent catalogue of public-benefit schemes, understand configured eligibility checks, and continue to official sources.

> JanSethu is an independent information prototype, not a government portal or an official eligibility decision. Scheme details, criteria, deadlines and application links must be verified on the relevant official portal.

## Features

- Responsive landing page and profile-based scheme discovery.
- FastAPI backend with a JSON scheme catalogue.
- Explainable eligibility checks: matched, not matched, unknown, and manual review.
- State-aware examples for Karnataka, Maharashtra and Himachal Pradesh, plus a central portal catalogue entry.
- Scheme source links, document reminders and application guidance.
- Light/dark appearance toggle.
- No account or persistent citizen profile storage.

## Run on Windows

1. Install Python 3.11 or newer.
2. Clone this repository and open it in VS Code.
3. Run `RUN_WINDOWS.bat`, or in PowerShell:

```powershell
py -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000.

## Run tests

```powershell
pytest -q
```

## API

- `GET /` — website
- `GET /health` — health check
- `GET /api/schemes` — scheme catalogue
- `POST /api/match` — evaluate a profile
- `GET /api/schemes/{scheme_id}` — scheme detail

## Data integrity and privacy

- A missing profile value is unknown, never assumed to be a match.
- Catalogue entries without sufficiently configured criteria are marked for manual review.
- State-specific entries must not be treated as relevant outside their stated state.
- A potential match is not a guarantee of eligibility or approval.
- This initial repository version does not persist profiles or collect identity document numbers.
- Check the current official notification before relying on any scheme details.

## Official starting points

- National Scholarship Portal: https://scholarships.gov.in/
- Karnataka State Scholarship Portal: https://ssp.postmatric.karnataka.gov.in/
- Maharashtra MahaDBT: https://mahadbt.maharashtra.gov.in/

The catalogue is deliberately small and should be expanded only after checking current official notifications and documenting source dates.
