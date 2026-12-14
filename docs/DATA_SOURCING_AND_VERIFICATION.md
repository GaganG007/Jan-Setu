# JanSetu data sourcing and verification policy

## First public release

The first catalogue release is limited to:

- Central Government schemes and citizen services (available nationally).
- Karnataka state schemes and citizen services.

The database already models all 28 States and 8 Union Territories. Other State/UT records may be collected as drafts for later releases, but the public directory must not present them as supported until the coverage gate is changed deliberately.

## Citizen categories

Do not treat education as the default audience. Catalogue records should be discoverable across:
- Students and learners
- Farmers, agricultural labourers and allied rural livelihoods
- Employed workers and unorganised workers
- Job seekers and people seeking skills or self-employment
- Senior citizens and pensioners
- Women, children and families
- Persons with disabilities
- Low-income households and social-protection beneficiaries
- Entrepreneurs and small businesses
- Health, housing, food security and essential public services

A scheme may serve multiple audiences. Store its primary category and all supported audiences; do not duplicate the same scheme merely to make it appear under multiple categories.

## Source hierarchy

### Primary evidence

Prefer the department or statutory authority responsible for the scheme/service. For scheme discovery, myScheme is a useful official index. Its API documentation describes search and scheme-detail endpoints, and the myScheme integration guidance directs platform integrators to API Setu for authorised access. Do not automate access to myScheme pages outside the published API and its permitted access rules.

For Karnataka service discovery, use Namma Seve (Seva One) and the relevant department page. For Central citizen services, use the responsible authority's own portal (for example Parivahan/Sarathi, UIDAI, Income Tax Department, Election Commission of India and Passport Seva).

UMANG and the National Portal of India are discovery/reference directories; each record should link onward to the responsible authority.

### Supplementary discovery only

Buddy4Study may be used as a lead source for scholarship discovery, not as an authoritative source or a source of complete scheme facts. Its disclaimer says the information may be inaccurate or outdated, advises users to verify details with scholarship providers, and states that it is not affiliated with government. Do not scrape, bulk-copy or republish Buddy4Study content without explicit permission. For every scholarship lead, independently open the official provider's notification or application page and build the JanSetu record from that evidence.

## Publication requirements

A record remains needs_review until a human reviewer checks the evidence. A publishable record must have:
1. Correct scope and State/UT.
2. A clear description and responsible department.
3. Specific eligibility conditions, including exclusions where the source states them.
4. A document checklist tied to the exact service or scheme.
5. Ordered application steps and an official application or information URL.
6. Source title, publisher and URL.
7. Reviewer note and dated evidence URL.

Do not invent fees, deadlines, benefit amounts, document lists, processing times or eligibility. Use an explicit "not stated in source" note when the official source does not say. Material changes return the record to review. Keep a last-checked date and display the verification status to citizens.

## Import and review workflow

1. Discover a candidate from an official portal or an approved lead source.
2. Save a draft or needs_review record; do not publish it directly.
3. Compare each field with the current official notification or service page.
4. Confirm that the application link is operated by the responsible department or an authorised provider.
5. Have a reviewer record the evidence URL and a meaningful review note.
6. Publish only after verification; re-check the record on a defined review cycle and when the department announces a change.

## Progress tracking and privacy

JanSetu's checklist is a preparation aid. Official portal shortcuts also have JanSetu detail pages with the available eligibility notes, document checklist and application-step checklist before the user opens the responsible portal. The initial checklist stores ticks in the user's current browser only. It does not detect submissions on another portal and does not prove an application was filed. Never ask users for government-portal passwords or OTPs. Avoid collecting Aadhaar numbers, PAN numbers or copies of identity documents unless a future, separately reviewed feature has a compelling need, clear consent, security controls and retention limits.

## Current data limitation

The current bundled legacy seed contains 18 records. It is not a national catalogue and must not be described as hundreds of schemes per State. The newly added official portal routes are navigation shortcuts, not fully reviewed service guides. The catalogue should grow through authorised feeds and source-by-source human verification, not by copying unverified listings.
