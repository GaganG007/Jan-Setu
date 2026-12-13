# Requesting official API access for JanSethu

## Why this is needed

myScheme publishes versioned scheme-search APIs and scheme-detail APIs:
- https://docs.myscheme.in/category/search-versioned-api
- https://docs.myscheme.in/category/schemes-versioned-api

JanSethu must not guess a private endpoint, scrape the site, or reuse somebody else's credentials. The API Setu consumer manual describes a formal approval and publisher-subscription process. API catalogue access and a particular API subscription are separate approval steps.

## Use an authorised institutional route

For a student hackathon project, ask your college's faculty mentor, project coordinator or authorised institution representative to review and sponsor the access request. The institution should decide whether the college or another authorised entity is the correct consumer. Do not submit institutional documents or make declarations on behalf of the college without approval.

Official starting point:
- API Setu Partners portal: https://apisetu.gov.in/
- API Setu consumer manual: https://cdn.apisetu.gov.in/portal/assets/sop-apisetu-v1.pdf

## Consumer approval and API subscription

1. Open the official API Setu Partners portal using the authorised consumer's account.
2. Start **Consume APIs** and choose the API Setu service.
3. Submit the JanSethu use case. The current user manual specifies a minimum 250-character use-case description.
4. Track the consumer approval request in the portal.
5. After consumer approval, search the API Directory for the myScheme publisher / relevant scheme-search and scheme-detail APIs.
6. Select only the APIs needed for the JanSethu use case.
7. Obtain the publisher's API Permission / Authorisation Letter. The current manual says this letter must be obtained from the API publisher and uploaded in the subscription flow.
8. Submit the subscription request. The publisher must approve it before live API access is available.
9. After approval, generate the API credentials described by the subscription. Keep them private in a local `.env` or a managed secret store; never commit them to GitHub or send them in chat.
10. Download the actual API documentation/schema issued for the subscription. Confirm endpoint URL, method, authentication header, query/body parameters, pagination, response envelope, rate limits and licence/terms.

The exact requirements shown in API Setu can vary by consumer category and publisher. Follow the portal's current instructions, the actual publisher authorisation letter and the issued API documentation over examples in this repository.

## Draft use-case description

Adapt this with your faculty mentor and authorised institution. Do not claim that JanSethu is an official Government of India portal.

> JanSethu is an educational hackathon prototype developed to improve discovery and understanding of Indian public-benefit schemes and citizen-facing government services. The proposed integration will consume only the myScheme APIs approved for this use case, in accordance with the publisher's authorisation, API Setu terms and the issued API documentation. The data will be used to build a searchable, location-aware catalogue that helps citizens understand the published scheme description, eligibility conditions, benefits, required documents and official application links. JanSethu will retain source provenance and review dates, avoid storing personal citizen documents or identity numbers, and present official source links. API responses will not be used to make official eligibility decisions or to submit applications on behalf of citizens. Records will be validated and reviewed before appearing as verified public guidance. The project will respect API rate limits, permitted-use terms, security requirements and publisher restrictions, and will not redistribute data outside the approved purpose.

## Once access is approved

Get these details from the actual subscription:
- API base URL and endpoint path.
- API version and required HTTP method.
- Authentication mechanism, exact header name and credential format.
- Search/detail query or path parameters.
- Page number/page size or cursor pagination semantics.
- Response envelope and JSON schema.
- Rate limits, quotas and retry guidance.
- Data-use licence, caching, retention and attribution requirements.
- Publisher's authorisation letter and any restrictions on storing/displaying the response.

Then configure the JanSethu environment variables in `.env`:
- `MYSCHEME_API_URL`
- `MYSCHEME_API_TOKEN`
- `MYSCHEME_API_AUTH_HEADER`
- `MYSCHEME_API_AUTH_PREFIX`
- `MYSCHEME_RESPONSE_PATH`
- `MYSCHEME_FIELD_MAP`
- `MYSCHEME_PAGE_PARAM`, `MYSCHEME_PAGE_SIZE_PARAM`, `MYSCHEME_PAGE_START`, `MYSCHEME_PAGE_SIZE`, `MYSCHEME_MAX_PAGES`
- Optional `MYSCHEME_HAS_MORE_PATH` / `MYSCHEME_NEXT_PAGE_PATH`

Use the import preview first. Check the number of records, invalid rows, duplicates and pagination count. Commit only into the protected review queue; imported records are not public until individually checked and verified.

## Do not do these things

- Do not invent API endpoints or fields.
- Do not use another organisation's token or authorisation letter.
- Do not automate website scraping as a substitute for an unavailable API.
- Do not commit access tokens or institution documents to the repository.
- Do not claim nationwide completeness just because one API feed is available.
