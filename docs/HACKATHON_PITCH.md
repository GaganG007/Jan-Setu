# JanSethu 3.0 — Hackathon pitch and demo plan

## One-line pitch

**JanSethu turns fragmented government-scheme and citizen-service information into a location-aware, source-grounded guide that explains what a citizen may qualify for, what to prepare, and where to take the next step.**

## The problem

Citizens often have to discover a programme or service, interpret its eligibility conditions, identify the right documents, understand the application route and find the correct official portal across multiple department and State websites. A certificate process can vary between districts; a Central benefit may have a different scope from a State programme. A search result alone does not explain what the citizen should do next.

## The solution

JanSethu combines five capabilities:

1. **Discover:** a national directory for government schemes and citizen-facing services, searchable by type, State/UT, district and keyword.
2. **Understand:** an eligibility passport with explicit matched, missing and failed checks for the current 18-record scheme finder.
3. **Prepare:** service and scheme guidance structured into eligibility, documents, application steps, fees, processing time and validity.
4. **Trust:** official-source links, geographic scope, a human verification gate, a review audit trail and a 90-day freshness rule.
5. **Access:** English, Kannada and Hindi interface strings, typed chat, optional browser voice input/output and a template fallback when no LLM key is configured.

The LLM does not decide eligibility. It receives a small set of verified records and is instructed to explain only what those records support. If no relevant verified record exists, JanSethu reports a catalogue gap instead of fabricating an answer.

## 90-second pitch script

> A citizen who needs a certificate or government benefit usually has to search several websites, interpret different rules and work out which documents to carry. The process can change between States and even between districts.
>
> JanSethu is a single discovery and guidance layer over official government information. A citizen can ask a natural-language question, select their State and district, and get a clear explanation of the verified eligibility information, documents, application steps and official source.
>
> Our key design choice is trust. New and edited records are never published automatically. They go through validation, duplicate detection and human review. Only verified records can appear in public search or be used by the national assistant. Unknown fees and timelines remain unknown, and district-specific instructions are not presented as nationwide rules.
>
> JanSethu is built as an extensible national catalogue. The infrastructure covers all 28 States and 8 Union Territories, while the visible coverage dashboard makes clear which records have actually been indexed and verified. We are building a reliable public-service guide, not pretending an incomplete database is exhaustive.

## Three-minute live demo

### 0:00–0:20 — Frame the challenge

Show the public homepage. Explain that scheme discovery and certificate application guidance are connected but distinct tasks.

### 0:20–1:20 — Ask JanSethu about an income certificate

1. Scroll to **Ask JanSethu**.
2. Enter: `How do I apply for an income certificate?`
3. Show the State/UT clarification. Choose **Karnataka**.
4. Ask the same question again.
5. Show the district clarification. Choose **Tumakuru**.
6. Ask again and show the verified district guidance: eligibility wording, documents, numbered process, fee, validity and official application/source links.
7. Repeat with **Bidar** to demonstrate that missing fee and processing-time information is explicitly left unknown, rather than borrowed from another district.

The initial service examples are derived from:
- [Tumakuru District Administration — Income Certificate](https://tumkur.nic.in/en/service/apply-for-income-certificate/)
- [Bidar District Administration — Income Certificate](https://bidar.nic.in/en/service/income-certificate/)

For Tumakuru, the district page states an online fee of ₹15, a validity of up to 12 months and 21 days for the offline route. It does not state an online service-level timeline. The Bidar page lists AJSK submission and documents but does not specify the fee amount or processing time. The demo must preserve those distinctions.

### 1:20–1:50 — Show national directory coverage

1. Open **India-wide directory**.
2. Show the State/UT count and indexed-record count.
3. Open the regional coverage table.
4. Search for `income certificate` or `PM-KISAN`.
5. Open a record and point out its status, geographic scope and official source links.

Do not describe empty regions as fully covered. The dashboard is an intentional transparency feature.

### 1:50–2:35 — Show scheme discovery

1. Open **Find schemes**.
2. Select a State/UT and one of the six supported citizen categories.
3. Run discovery.
4. Expand one result to show matched, missing and failed conditions.
5. Open the application-readiness checklist and show that checklist progress stays in the browser.

Explain that the scheme matcher currently uses the 18 documented legacy scheme records. It is not yet a complete eligibility engine for every imported national record.

### 2:35–3:00 — Show the trust and ingestion process

1. Open `/admin` and authenticate.
2. Show the **National catalogue import centre**.
3. Explain the JSON/CSV preview, mapping, duplicate check and errors.
4. Show that committing sends records to `needs_review`, not directly to public search.
5. Show the national review queue, evidence URL, reviewer note and before/after audit history.

Avoid performing a live data import during a short judged demo unless the sample file has already been tested.

## What judges should evaluate

| Dimension | What to show |
|---|---|
| Problem relevance | Citizen question and location-specific next steps |
| Innovation | One assistant over schemes and citizen services with location-aware retrieval |
| Technical depth | FastAPI, structured catalogue, deterministic matcher, retrieval-grounded assistant, importer and audit trail |
| Trustworthiness | Verified-only public results, source links, freshness window, explicit unknown fields |
| Inclusion | English/Kannada/Hindi UI, optional voice and typed fallback |
| Feasibility | Working local prototype, SQLite persistence and configurable approved connector |
| Scalability | Region/source model, JSON/CSV mapping and per-region coverage dashboard |
| Privacy | No citizen profile persistence, no document uploads, no Aadhaar/OTP/bank credential collection |

## Likely judge questions

**Does it include every scheme in India?**  
Not yet. The region and catalogue infrastructure is pan-India, but the current public dataset is a starter set: the existing 18 scheme records and three district-scoped Karnataka service examples. The coverage dashboard exposes this honestly. Exhaustive coverage requires continuous source ingestion and verification.

**Where does the data come from?**  
From official government department and district-administration pages, the existing documented scheme catalogue, and configured official discovery sources. Every published record carries a source URL and review metadata.

**Why not scrape all portals?**  
A portal being public does not automatically grant permission for automated bulk extraction. myScheme documents search and scheme-detail APIs, and API Setu requires consumer registration, subscription and publisher approval. UMANG and the National Portal are discovery references until an approved integration method is available.

**Can the AI invent a document or fee?**  
The assistant is instructed to answer from verified records only. The non-LLM template fallback explicitly marks missing fields as unknown. The verified source is always linked.

**Does JanSethu decide whether a person is officially eligible?**  
No. It gives preliminary guidance based on documented criteria. The issuing department makes the official decision.

**Does JanSethu submit applications?**  
No. It guides the citizen to the official portal or service centre. It does not submit a form, make a payment or collect identity documents.

## Do not claim during the demo

- Do not say every Indian scheme or service is already indexed.
- Do not say API Setu or myScheme has granted JanSethu API access.
- Do not say the assistant submits applications or verifies identity.
- Do not present the 18-scheme eligibility matcher as a complete national scheme eligibility engine.
- Do not describe a district-specific process as valid in another district.
- Do not present unknown fees, dates or timelines as facts.

## Suggested next milestones

1. Complete authorised myScheme access and map the subscribed response schema.
2. Add approved source-specific connectors and repeatable bulk import jobs.
3. Expand the services catalogue State/UT by State/UT and district by district.
4. Add source revision monitoring, reviewer assignment and correction reports.
5. Add multilingual record translations with a human review step.
6. Extend structured eligibility rules to additional schemes only when the official rules can be represented and tested safely.

## References

- [myScheme](https://www.myscheme.gov.in/)
- [myScheme Search API documentation](https://docs.myscheme.in/category/search-versioned-api)
- [myScheme Scheme Details API documentation](https://docs.myscheme.in/category/schemes-versioned-api)
- [API Setu consumer overview](https://docs.apisetu.gov.in/document-central/explore-apisetu/Overview.html)
- [UMANG](https://web.umang.gov.in/)
- [National Portal of India — Services](https://www.india.gov.in/services/)


## LGD locality hierarchy demo (optional extension)

The Local Government Directory is a separate administrative-data layer, not a scheme catalogue. The OGD catalogue includes LGD datasets for States, districts, sub-districts, villages and local bodies, with monthly updates. Import the official [LGD Districts CSV](https://data.gov.in/resource/local-government-directory-lgd-districts) in the admin panel, preview State/district names and LGD codes, commit to the review queue, then verify a small batch against the current official dataset. After verification, use the public locality browser to search for a district by name or LGD code.

Do not claim nationwide LGD coverage until the official exports have actually been imported and verified. For a short demo, use a small sample from the official district dataset rather than attempting a large village dataset live.
