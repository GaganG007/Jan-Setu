"""Official portal entry points for JanSetu's Central + Karnataka launch.

These are navigation references, not substitutes for a reviewed service guide.
Exact eligibility, documents, fees and appointment rules must be confirmed on
the linked authority's current service page.
"""
from __future__ import annotations

import re
from typing import Any

SOURCE_CHECKED_ON = "2026-12-14"

OFFICIAL_ROUTES: list[dict[str, Any]] = [
    {
        "id": "driving-licence",
        "record_type": "service",
        "scope": "central",
        "region_id": "india",
        "category": "transport",
        "title": "Driving Licence",
        "summary": "Use the Ministry of Road Transport and Highways' Sarathi portal for learner-licence, new driving-licence, renewal and related services. Select Karnataka in the portal; available transactions and requirements depend on the selected State/RTO and service.",
        "department": "Ministry of Road Transport and Highways",
        "eligibility": [
            "Eligibility depends on the vehicle class, applicant circumstances and whether the request is for a learner licence, a new driving licence or another service. Confirm the current rules after selecting Karnataka on Sarathi."
        ],
        "documents": [
            "Use the live checklist shown by Sarathi for the selected Karnataka service. Do not rely on a generic document list: proof requirements can vary by application type and applicant."
        ],
        "steps": [
            "Open the official Sarathi portal.",
            "Choose Karnataka from the State/UT selection.",
            "Select the relevant transaction, such as Learner Licence, New Driving Licence, Renewal or Duplicate.",
            "Follow the current portal instructions for the form, fee, test and any appointment or RTO visit.",
            "Keep the application number and use the portal's Application Status option to follow the request."
        ],
        "portal_note": "Official portal route only. This is not yet a reviewed Karnataka-specific guide to eligibility, documents or fees.",
        "official_url": "https://parivahan.gov.in/parivahan/",
        "application_url": "https://sarathi.parivahan.gov.in/",
        "sources": [
            {"title": "Sarathi — Driving Licence Services", "publisher": "Ministry of Road Transport and Highways, Government of India", "url": "https://sarathi.parivahan.gov.in/"},
            {"title": "Obtain Driving Licence Online", "publisher": "National Portal of India", "url": "https://www.india.gov.in/category/driving-transport/subcategory/roads-road-transport/details/obtain-driving-licence-online"}
        ],
        "aliases": ["driving licence", "driving license", "driver licence", "driver license", "learner licence", "learner license", "learning licence", "learning license", "sarathi", "dl renewal", "driving licence renewal", "driving license renewal"],
        "source_checked_on": SOURCE_CHECKED_ON,
        "guide_status": "official_portal_route_only"
    },
    {
        "id": "aadhaar-services",
        "record_type": "service",
        "scope": "central",
        "region_id": "india",
        "category": "identity",
        "title": "Aadhaar Enrolment and Updates",
        "summary": "UIDAI is the official authority for Aadhaar enrolment and updates. The correct route depends on whether you are enrolling for the first time or updating existing details.",
        "department": "Unique Identification Authority of India (UIDAI)",
        "eligibility": [
            "The enrolment or update route depends on the applicant and the requested change. Check the current UIDAI instructions for residents, children and non-residents."
        ],
        "documents": [
            "UIDAI maintains the current list of acceptable supporting documents. The required proof depends on whether identity, address, date of birth or relationship needs to be established."
        ],
        "steps": [
            "Read UIDAI's current Enrolment and Updates instructions.",
            "For a new enrolment, locate an authorised Aadhaar enrolment facility and follow its process.",
            "For supported online updates, use the official myAadhaar portal; other updates may require an enrolment centre.",
            "Use only the document list published by UIDAI for the specific update."
        ],
        "portal_note": "Official portal route only. The acceptable-document list and charges can change; check UIDAI before visiting or submitting a request.",
        "official_url": "https://uidai.gov.in/en/aadhaar-online-services",
        "application_url": "https://myaadhaar.uidai.gov.in/",
        "sources": [
            {"title": "UIDAI — Enrolment and Updates", "publisher": "Unique Identification Authority of India, Government of India", "url": "https://uidai.gov.in/en/aadhaar-online-servicesenrolment-and-updates?isFilter=false&source=documents&sourceTitle=Documents"},
            {"title": "UIDAI — Aadhaar Online Services", "publisher": "Unique Identification Authority of India, Government of India", "url": "https://www.uidai.gov.in/en/aadhaar-online-services"}
        ],
        "aliases": ["aadhaar", "aadhar", "aadhaar card", "aadhar card", "aadhaar update", "aadhar update", "uidai", "myaadhaar"],
        "source_checked_on": SOURCE_CHECKED_ON,
        "guide_status": "official_portal_route_only"
    },
    {
        "id": "pan-services",
        "record_type": "service",
        "scope": "central",
        "region_id": "india",
        "category": "identity-and-tax",
        "title": "PAN Application and Corrections",
        "summary": "The Income Tax Department identifies UTIITSL and Protean eGov as the authorised online channels for PAN application services. Select the correct fresh-PAN or correction service and check the current form and document requirements.",
        "department": "Income Tax Department, Ministry of Finance",
        "eligibility": [
            "The application route and form depend on the applicant type and whether this is a first PAN allotment or a correction/reprint request. Confirm the current category on the Income Tax Department's PAN page."
        ],
        "documents": [
            "The Income Tax Department specifies supporting proof for the relevant applicant type. Check the current Proof of Identity, Proof of Address and date-of-birth requirements on the official PAN guidance before applying."
        ],
        "steps": [
            "Read the Income Tax Department's current PAN application guidance.",
            "Choose an authorised provider, UTIITSL or Protean eGov.",
            "Select the correct fresh-PAN, correction or reprint service and current application form.",
            "Submit the requested details and supporting proofs through the authorised provider."
        ],
        "portal_note": "Official portal route only. Application forms and provider instructions have changed; confirm the current forms before submitting.",
        "official_url": "https://www.incometaxindia.gov.in/en/tax-services/apply-for-pan",
        "application_url": "https://tinpan.proteantech.in/services/pan/pan-index",
        "sources": [
            {"title": "Income Tax Department — PAN", "publisher": "Income Tax Department, Government of India", "url": "https://www.incometaxindia.gov.in/en/tax-services/apply-for-pan"},
            {"title": "Protean — PAN Application Services", "publisher": "Protean eGov Technologies Limited, authorised PAN service provider", "url": "https://tinpan.proteantech.in/services/pan/pan-index"},
            {"title": "UTIITSL — PAN Services", "publisher": "UTI Infrastructure Technology and Services Limited, authorised PAN service provider", "url": "https://www.pan.utiitsl.com/"}
        ],
        "aliases": ["pan", "pan card", "permanent account number", "apply for pan", "pan correction", "pan reprint", "pan update"],
        "source_checked_on": SOURCE_CHECKED_ON,
        "guide_status": "official_portal_route_only"
    },
    {
        "id": "voter-registration",
        "record_type": "service",
        "scope": "central",
        "region_id": "india",
        "category": "civic",
        "title": "Voter Registration and EPIC Services",
        "summary": "The Election Commission of India Voters' Services Portal supports new voter registration, electoral-roll services, application tracking and digital EPIC services.",
        "department": "Election Commission of India",
        "eligibility": [
            "For new voter registration, check the Election Commission's current citizenship, age and qualifying-date rules before using Form 6."
        ],
        "documents": [
            "Use the current ECI Form 6 guidance for the accepted age and residence proofs. Aadhaar is optional in the portal's published guidance."
        ],
        "steps": [
            "Open the Election Commission of India's Voters' Services Portal.",
            "Choose New Voter Registration and review the Form 6 guidance.",
            "Complete the form using the current instructions and submit the requested proofs.",
            "Use the portal's application-status service to track the request."
        ],
        "portal_note": "Official portal route only. Confirm current qualifying dates and proof requirements with ECI.",
        "official_url": "https://www.eci.gov.in/voters-services-portal/",
        "application_url": "https://voters.eci.gov.in/",
        "sources": [
            {"title": "ECI — Voters' Services Portal", "publisher": "Election Commission of India", "url": "https://www.eci.gov.in/voters-services-portal/"},
            {"title": "ECI — How to Register to Vote", "publisher": "Election Commission of India", "url": "https://www.eci.gov.in/faq/en/how-to-register"}
        ],
        "aliases": ["voter id", "voter card", "voter registration", "epic", "e-epic", "form 6", "election card", "electoral roll"],
        "source_checked_on": SOURCE_CHECKED_ON,
        "guide_status": "official_portal_route_only"
    },
    {
        "id": "passport-services",
        "record_type": "service",
        "scope": "central",
        "region_id": "india",
        "category": "identity-and-travel",
        "title": "Passport Services",
        "summary": "The Ministry of External Affairs' Passport Seva portal is the official starting point for fresh passport and re-issue services, appointments and application tracking.",
        "department": "Ministry of External Affairs, Government of India",
        "eligibility": [
            "The applicable route depends on whether the application is for a fresh passport, re-issue, a minor or a special category. Check Passport Seva's current instructions."
        ],
        "documents": [
            "The accepted proof list depends on the applicant and service category. Use Passport Seva's current Document Advisor and checklist."
        ],
        "steps": [
            "Open the official Passport Seva portal.",
            "Register or sign in and select the correct fresh-passport or re-issue service.",
            "Follow the portal's current form, fee and appointment instructions.",
            "Attend the required appointment with original documents and track the application through the portal."
        ],
        "portal_note": "Official portal route only. Avoid third-party websites that imitate Passport Seva or charge additional fees.",
        "official_url": "https://www.passportindia.gov.in/",
        "application_url": "https://www.passportindia.gov.in/",
        "sources": [
            {"title": "Passport Seva", "publisher": "Ministry of External Affairs, Government of India", "url": "https://www.passportindia.gov.in/"}
        ],
        "aliases": ["passport", "passport application", "passport renewal", "passport reissue", "passport seva", "fresh passport"],
        "source_checked_on": SOURCE_CHECKED_ON,
        "guide_status": "official_portal_route_only"
    },
    {
        "id": "karnataka-citizen-services",
        "record_type": "service",
        "scope": "state",
        "region_id": "karnataka",
        "category": "certificates-and-citizen-services",
        "title": "Karnataka Citizen Services (Seva One)",
        "summary": "Namma Seve (Seva One) is an official Government of Karnataka citizen-services portal. Search for the relevant department or certificate service, then follow the portal's current eligibility and application instructions.",
        "department": "Directorate of Electronic Delivery of Citizen Services, Government of Karnataka",
        "eligibility": [
            "Eligibility is specific to each service. Check the selected department service on the Karnataka portal."
        ],
        "documents": [
            "The required proofs vary by certificate and department. Use the document checklist displayed for the selected service; JanSetu does not publish a generic Karnataka certificate document list."
        ],
        "steps": [
            "Open the Government of Karnataka Seva One portal.",
            "Search for the exact service or certificate name and read its eligibility and instructions.",
            "Register or sign in only through the official portal and complete the selected service workflow.",
            "Save the application reference and use the portal's application-status feature."
        ],
        "portal_note": "Official Karnataka portal route only. Detailed certificate-by-certificate guidance will be published after each department's current instructions are reviewed.",
        "official_url": "https://sevaone.karnataka.gov.in/",
        "application_url": "https://sevaone.karnataka.gov.in/",
        "sources": [
            {"title": "Namma Seve (Seva One)", "publisher": "Government of Karnataka", "url": "https://sevaone.karnataka.gov.in/"},
            {"title": "Seva Sindhu — Karnataka Citizen Services", "publisher": "Bengaluru Urban District Administration, Government of Karnataka", "url": "https://bengaluruurban.nic.in/en/service/seva-sindhu/"}
        ],
        "aliases": ["seva one", "sevaone", "namma seve", "seva sindhu", "caste certificate", "income certificate", "residence certificate", "domicile certificate", "karnataka certificate", "nadakacheri"],
        "source_checked_on": SOURCE_CHECKED_ON,
        "guide_status": "official_portal_route_only"
    }
]


def _normalise(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", str(value or "").casefold()).strip()


def _matches_alias(query: str, alias: str) -> bool:
    if alias == "dl":
        return bool(re.search(r"\bdl\b", query))
    normal_alias = _normalise(alias)
    return bool(normal_alias and re.search(r"(?<![a-z0-9])" + re.escape(normal_alias) + r"(?![a-z0-9])", query))


def find_official_routes(query: str, region_id: str | None = None, limit: int = 3) -> list[dict[str, Any]]:
    normal_query = _normalise(query)
    matches: list[tuple[int, dict[str, Any]]] = []
    for route in OFFICIAL_ROUTES:
        if route["scope"] == "state" and region_id and route["region_id"] != region_id:
            continue
        matched_aliases = [alias for alias in route["aliases"] if _matches_alias(normal_query, alias)]
        if not matched_aliases:
            continue
        score = max(len(_normalise(alias).split()) for alias in matched_aliases)
        matches.append((score, route))
    matches.sort(key=lambda item: (-item[0], item[1]["title"]))
    return [dict(route) for _, route in matches[:max(1, min(limit, 10))]]


def list_official_routes(region_id: str | None = None, query: str | None = None) -> list[dict[str, Any]]:
    normal_query = _normalise(query or "")
    result: list[dict[str, Any]] = []
    for route in OFFICIAL_ROUTES:
        if region_id == "india" and route["scope"] != "central":
            continue
        if region_id and region_id != "india" and route["scope"] == "state" and route["region_id"] != region_id:
            continue
        if normal_query:
            searchable = _normalise(" ".join([
                route["title"], route["summary"], route["category"], *route["aliases"]
            ]))
            if not all(token in searchable for token in normal_query.split()):
                continue
        public = {key: value for key, value in route.items() if key != "aliases"}
        result.append(public)
    return result


def get_official_route(record_id: str) -> dict[str, Any] | None:
    """Return a public route record without internal matching aliases."""
    for route in OFFICIAL_ROUTES:
        if route["id"] == record_id:
            public = {key: value for key, value in route.items() if key != "aliases"}
            public["last_verified"] = route.get("source_checked_on")
            public["status"] = route.get("guide_status", "official_portal_route_only")
            return public
    return None
