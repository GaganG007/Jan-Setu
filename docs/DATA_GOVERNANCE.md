# JanSethu 3.0 — data governance and ingestion

## Publication principle

**A record being found online or imported is not the same as a record being verified.** Every new or edited record enters `needs_review`. Only a reviewer can publish it after checking the issuing authority's current instructions.

## Source order

Prefer, in order:

1. The department or agency that owns the scheme/service.
2. The relevant State/UT department or district administration.
3. An official national directory such as myScheme, UMANG or the National Portal of India as a discovery/indexing source.
4. Open Government Data datasets for administrative reference and compatible data, with dataset metadata and licensing recorded.

A directory listing can point to the owner but does not always contain the latest application rules. Where the application authority differs from the directory publisher, record both sources and make the issuing department's instructions the primary evidence.

## Ingestion paths

### Manual JSON/CSV

The protected admin page accepts JSON or CSV. For a custom API/CSV export, configure mapping paths for:

- stable external identifier,
- title and summary,
- record type,
- geographic scope and region,
- district identifier/name (when applicable),
- department and category,
- eligibility, documents and application steps,
- benefits, fees, processing time and validity,
- official information URL and application URL,
- tags/aliases.

For a canonical JanSethu JSON record, include `id`, `record_type`, `scope`, `region_id`, `title`, `summary`, `department`, `category`, `eligibility`, `documents`, `steps` and `sources`.

The importer:
1. parses JSON/CSV with a size and row-count limit;
2. normalises State/UT names and common scope labels;
3. validates the canonical record fields and HTTPS links;
4. compares record IDs and normalized title/type/region keys against the complete catalogue;
5. writes a preview and import-run audit record;
6. requires a second explicit commit;
7. saves committed records as `needs_review`.

If inputs change after the preview, the UI invalidates that preview and requires another validation run.

### LGD administrative geography imports

The Ministry of Panchayati Raj Local Government Directory assigns unique LGD codes to State, district, sub-district, village, block, Panchayat, municipality, local-body and ward units. The OGD Platform exposes separate LGD resources, including districts, sub-districts, States, villages and local bodies; the catalogue describes the datasets as monthly-updated.

Start with the official [LGD Districts dataset](https://data.gov.in/resource/local-government-directory-lgd-districts). The admin panel's default mapping matches its English field names such as stateCode, stateNameEnglish, districtCode and districtNameEnglish. For another LGD export (sub-district, village, Panchayat, urban local body or ward), select its dataset, adjust the mapping to its exact column names and set the correct unit_type and parent-code mapping.

The location importer:
1. accepts official JSON/CSV exports in manageable batches (maximum 5 MB / 5,000 rows per import);
2. validates numeric LGD codes, State/UT identity, unit type, English name and parent hierarchy;
3. checks the full location table for existing LGD codes;
4. provides a dry-run preview with duplicates and validation errors;
5. commits valid rows to the location review queue, not the public site;
6. requires human verification against the official LGD dataset before public lookup.

A district record's internal district slug is derived from its official English name, so it can join district-scoped service records when names are consistent. Keep the numeric LGD code as the authoritative location identifier.

LGD codes establish administrative identity and parentage. They do not prove the rules, benefits, eligibility or application process of a scheme or service. Those must be sourced independently from the issuing department.

Official references:
- [LGD official directory](https://lgdirectory.gov.in/)
- [OGD LGD catalogue](https://data.gov.in/catalog/local-government-directory-lgd)
- [OGD LGD Districts](https://data.gov.in/resource/local-government-directory-lgd-districts)

### myScheme connector

myScheme documents separate Search API and Scheme Details API families. The connector requires the specific API endpoint and schema associated with an authorised subscription.

Configure only after API Setu / publisher approval:

- `MYSCHEME_API_URL`
- the exact credential values and header style issued for the subscription;
- `MYSCHEME_DATA_PATH` if the API response wraps its records;
- `MYSCHEME_FIELD_MAPPING_JSON` with the documented response field paths;
- `MYSCHEME_SOURCE_URL` for the primary official source page.

The connector restricts remote endpoints and redirects to HTTPS government domains. It does not guess the response schema or scrape the public website as a workaround. Start with preview. A successful API response still produces records in `needs_review`, not public records.

### UMANG, India.gov and data.gov.in

These sources are registered in the source directory. The current application does not assume that a complete, unauthenticated machine-readable export is available. Use their official discovery pages to identify the owning department; integrate only through a documented, permitted API or dataset.

## Verification checklist

For each record, the reviewer should check:

- correct scheme/service name and current issuing authority;
- correct Centre/State/UT/district/local-body scope;
- current eligibility and explicit exclusions;
- every required document (including whether it is optional/conditional);
- application route and whether online/offline channels exist;
- fee, processing time, validity and deadline only if the authority states them;
- source host, application portal and source last-updated/checked dates;
- translations against the source wording;
- any district-specific wording that must not be generalized.

Mark a record verified only with an HTTPS evidence URL and a meaningful reviewer note describing what was checked. If the source is ambiguous, outdated or incomplete, keep the record in review and describe the unknown fields.

## Geographic scope

- `central`: record applies at the national level; use `region_id=india`.
- `state`: State-specific record.
- `union_territory`: UT-specific record.
- `district`: procedures or eligibility specific to one district; requires `district_id` and `district_name`.
- `local_body`: municipal, panchayat, ward or other local-body record.

For a regional query, Central and State/UT records can be considered together. A district-scoped procedure must remain tied to the selected district.

## Freshness and corrections

The national catalogue uses a **90-day internal review window**. When `last_verified` is older than that window or invalid, the record is moved to `outdated` and removed from public search and assistant retrieval. This is an internal data-quality policy, not a government-defined validity or expiry rule.

When a source changes, edit the record. Any edit resets the status to `needs_review`, clears prior verification and requires a fresh review. Archived records are retained for audit and are not publicly searchable.

## Privacy

Do not import citizen profiles, application submissions, identity numbers, bank details, OTPs or document images into the catalogue. Catalogue records describe public programmes and official processes, not individual beneficiaries. The public form's profile data is not persisted by the backend.

## Official reference links

- [myScheme](https://www.myscheme.gov.in/)
- [myScheme Search API documentation](https://docs.myscheme.in/category/search-versioned-api)
- [myScheme Schemes API documentation](https://docs.myscheme.in/category/schemes-versioned-api)
- [API Setu consumer overview](https://docs.apisetu.gov.in/document-central/explore-apisetu/Overview.html)
- [API Setu consumer SOP](https://cdn.apisetu.gov.in/portal/assets/SOP-APISETU.pdf)
- [UMANG](https://web.umang.gov.in/)
- [National Portal of India — Services](https://www.india.gov.in/services/)
- [Open Government Data Platform](https://data.gov.in/)
- [Local Government Directory](https://lgdirectory.gov.in/)
