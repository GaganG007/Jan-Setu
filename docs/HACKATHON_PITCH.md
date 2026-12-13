# JanSethu 3.0 — Hackathon Pitch Pack

## One-line pitch
**JanSethu turns fragmented government scheme and citizen-service information into a verified, location-aware guide that explains what a citizen may qualify for and how to take the next official step.**

## The problem
Citizens must often search across national, State, district and department websites to discover schemes, determine eligibility, identify documents and understand where/how to apply. A generic chatbot can confidently give outdated or geographically incorrect instructions; a directory can show links without explaining the process.

## The solution
JanSethu keeps two connected but distinct catalogues:
- **Government schemes:** scholarships, pensions, insurance, livelihood and other programmes.
- **Citizen services:** income/caste/residence/EWS certificates, registrations, licences and public-service procedures.

A citizen can search the directory or ask a question in natural language. JanSethu aims to return eligibility, documents, application steps, official destination links and any published fees/timelines/validity. When a process depends on a State, UT or district, it asks for the correct location.

## Differentiators
1. **Location-aware guidance:** district and State rules are not silently generalised to all India.
2. **Evidence-first AI:** the 3.0 assistant retrieves only verified records and must not invent missing fields.
3. **Source provenance:** every record stores publisher, official URL, review date and audit history.
4. **Human verification gate:** imports are previewed, validated and queued; they are not automatically published.
5. **Coverage transparency:** indexed, verified, review-pending and outdated counts are shown separately.
6. **Accessible language modes:** English, Kannada and Hindi text; optional browser voice input/output.

## Architecture
```text
Public web app
  ├─ Scheme explorer / eligibility passport
  ├─ Citizen-service directory
  └─ Government assistant
          |
          v
FastAPI
  ├─ Region/district resolver
  ├─ Deterministic eligibility engine
  ├─ Verified-record retrieval
  └─ Grounded LLM formatter (optional)
          |
          v
SQLite
  ├─ Scheme and service records
  ├─ Source registry
  ├─ Import runs
  └─ Verification and audit history

Official source API / JSON-CSV import
  -> validate -> deduplicate -> preview -> review queue
  -> human verification -> public catalogue
```

## Suggested 2-minute demo
**0:00–0:20 — Problem:** “A citizen needs an income certificate but cannot tell which instructions apply to their district.”

**0:20–0:45 — Directory:** show the Central/State/UT directory, scheme/service filter and coverage counters. Explain that counters only describe records actually indexed.

**0:45–1:20 — Assistant:** ask “How do I apply for an income certificate?” Show State/UT and district clarification. Select Karnataka, then Tumakuru. Show that the guidance includes only the Tumakuru district page's documents, steps, listed fee, offline timeline and source. Show Bidar's different route and that unspecified details remain unknown.

**1:20–1:45 — Trust:** show the admin import preview, duplicate/error report and review queue. Explain that imported records are not public until verified.

**1:45–2:00 — Impact:** “JanSethu does not replace the government authority. It helps citizens understand the official route and shows the source behind the guidance.”

## What to measure
- Number of schemes/services indexed and verified.
- Number of States/UTs and districts with at least one verified record.
- Share of answers containing official source links.
- Share of common questions answered or safely routed to clarification.
- Completeness of eligibility/document/step/fee/time fields.
- Small, consent-based user task test: can users find the official portal and identify their next application step?

Do not invent user counts, time saved or accuracy percentages. Report measurement methods and actual results.

## Implemented in this development branch
- 28-State / 8-UT registry and geographic record model.
- Separate scheme and citizen-service record types.
- JSON/CSV ingestion, field mapping, validation, duplicate detection, dry-run preview and import history.
- Configurable myScheme connector for an authorised endpoint.
- Verified-only public search and grounded assistant.
- State/UT and district clarification.
- Review queue, evidence URL, audit trail and 90-day freshness policy.
- Migration of the existing 2.1 scheme catalogue and initial district-specific Tumakuru/Bidar income-certificate examples.

## Not yet complete
- Exhaustive national scheme/service coverage.
- Publisher-approved myScheme production subscription and exact provider field map.
- Automated catalogue imports from all UMANG and State/UT sources.
- Full district, municipal and Panchayat coverage.
- Fully reviewed translations for every record.
- Production hosting, independent evaluation, penetration/security review and load testing.
- Live government application submission or status tracking.

A precise, evidence-backed prototype is more credible than claiming full national coverage prematurely.

## Judging narrative
- **Impact:** addresses information fragmentation and helps citizens take the correct official next step.
- **Innovation:** combines scheme discovery, service procedures, geographic resolution and source-grounded AI.
- **Technical depth:** deterministic rules, retrieval, ingestion, deduplication, provenance, review gates and tests.
- **Feasibility:** incremental use of official sources; no dependency on scraping every portal.
- **Trust:** visibly separates verified, review-pending, outdated and unknown information.

## Closing
“JanSethu is not another chatbot that guesses government rules. It is a verified map of government schemes and citizen services, with an assistant that guides people to the right official process for their location.”
