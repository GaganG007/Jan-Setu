# National scheme discovery catalogue

## Scope of this batch

This batch adds **170 central-government scheme and programme discovery listings** from official government department directories and scheme portals. It does not represent the complete Indian scheme universe, and it is **not an import from myScheme**.

The existing 18 legacy scheme records remain the structured inputs for the original eligibility matcher. The new records are separate entries in the national catalogue.

## Data-quality status

Every record in `app/data/national_schemes_seed.json` is inserted as `needs_review`:

- Public directory cards show **Preliminary listing · review pending**.
- The card links to the official department listing used to identify the programme.
- The card does not show an inferred eligibility list, document checklist, benefit amount, fee, processing time or application action.
- The verified assistant retrieval path remains unchanged and continues to search verified records only.
- A record must pass the existing human review process with evidence and a review note before it can be promoted to `verified`.

The source's `checked_on` date is the date the official directory/listing page was consulted. It is **not** a claim that every scheme's detailed operational rules were audited on that date.

## Sources represented

| Government department / directory | Official source |
|---|---|
| Department of Agriculture & Farmers Welfare | https://www.pib.gov.in/PressReleasePage.aspx?PRID=2298040&lang=1&reg=3 |
| Ministry of MSME — MyMSME scheme list | https://my.msme.gov.in/mymsme/Scheme.aspx |
| Department of Rural Development — IGOD | https://igod.gov.in/organization/4570/SPMA/list |
| National Scholarship Portal, Academic Year 2026–27 | https://scholarships.gov.in/All-Scholarships |
| Ministry of Tribal Affairs, 2026–27 scheme-wise sanctions | https://tribal.nic.in/PFMS_SentionDtSchemewise2627.aspx |
| Department of Social Justice and Empowerment | https://socialjustice.gov.in/index.php/schemes |
| Ministry of Women and Child Development — Mission Shakti | https://www.wcd.gov.in/offerings/mission-shakti-guidelines-for-implementation-mission-shakti |
| Department of Animal Husbandry and Dairying | https://www.dahd.gov.in/offerings |
| Department of Fisheries | https://www.dof.gov.in/offerings |
| Ministry of Housing and Urban Affairs | https://www.mohua.gov.in/offerings |
| Ministry of New and Renewable Energy | https://mnre.gov.in/ |
| National Health Mission | https://www.nhm.gov.in/ |
| National Health Authority — AB PM-JAY | https://pmjay.gov.in/ |
| Department of Financial Services — PMJDY | https://pmjdy.gov.in/scheme-detail.aspx |

Some directories list umbrella programmes, sub-schemes or programme components alongside standalone schemes. JanSetu retains the source's naming and marks every such entry for manual review rather than assuming that each component has an independent application route.

## How the seed is loaded

At application startup, `bootstrap_curated_records(SEED_NATIONAL_SCHEMES)` imports the JSON seed into the SQLite national catalogue. The bootstrap is idempotent: an existing record ID is skipped rather than duplicated.

The import process validates IDs, catalogue type, scope, region, category, source URLs and required fields. The function forces new records into `needs_review` unless they meet the project's existing explicit verification conditions.

## myScheme integration remains separate

The official myScheme API integration is not included in this batch. It still requires authorised access through API Setu and publisher approval. Do not describe these manually indexed records as myScheme-sourced or as the complete myScheme catalogue.
