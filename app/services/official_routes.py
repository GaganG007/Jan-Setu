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
        "aliases": ["driving licence", "driving license", "driver licence", "driver license", "sarathi", "dl"],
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
    },
    {
        "id": "learner-driving-licence",
        "record_type": "service",
        "scope": "central",
        "region_id": "india",
        "category": "transport",
        "title": "Learner Driving Licence",
        "summary": "A separate guide for the learner-licence stage. Start with Sarathi, select the State/UT where you ordinarily reside and confirm the current vehicle-class eligibility, documents, fee and test workflow shown for that State.",
        "department": "Ministry of Road Transport and Highways",
        "eligibility": [
            "Age and vehicle-class requirements depend on the vehicle category and applicable rules. Confirm the current eligibility shown by Sarathi after selecting the State/UT."
        ],
        "documents": [
            "Use the live Sarathi checklist for the selected learner-licence application and State/RTO. This guide does not substitute a current applicant-specific document list."
        ],
        "steps": [
            "Open the official Sarathi portal.",
            "Select the State/UT where you are applying.",
            "Choose Learner Licence and the relevant vehicle class.",
            "Read the portal's current eligibility, document, fee and test instructions before submitting.",
            "Keep the application number and follow the portal's status instructions."
        ],
        "portal_note": "Portal route only. State/RTO selection changes the workflow. JanSetu does not currently publish an applicant-specific document list for every State or vehicle class.",
        "official_url": "https://parivahan.gov.in/parivahan/",
        "application_url": "https://sarathi.parivahan.gov.in/",
        "sources": [
            {
                "title": "Sarathi — Driving Licence Services",
                "publisher": "Ministry of Road Transport and Highways, Government of India",
                "url": "https://sarathi.parivahan.gov.in/"
            },
            {
                "title": "Parivahan — Driving Licence information",
                "publisher": "Ministry of Road Transport and Highways, Government of India",
                "url": "https://parivahan.gov.in/parivahan/"
            }
        ],
        "aliases": [
            "learner licence",
            "learner license",
            "learning licence",
            "learning license",
            "learner driving licence",
            "learner driving license",
            "llr"
        ],
        "source_checked_on": "2026-12-14",
        "guide_status": "official_portal_route_only"
    },
    {
        "id": "new-driving-licence",
        "record_type": "service",
        "scope": "central",
        "region_id": "india",
        "category": "transport",
        "title": "New Permanent Driving Licence",
        "summary": "A separate guide for moving from a learner licence to a permanent driving licence. The correct application window, test slot and requirements depend on the State/RTO and the applicant's learner-licence details.",
        "department": "Ministry of Road Transport and Highways",
        "eligibility": [
            "The learner-licence validity, waiting period, vehicle class and test requirements must be checked in the current Sarathi workflow for the selected State/RTO."
        ],
        "documents": [
            "Use Sarathi's live checklist for the permanent driving-licence transaction. Requirements may depend on the learner-licence record, vehicle class and State/RTO."
        ],
        "steps": [
            "Open Sarathi and select the State/UT.",
            "Choose Driving Licence and the New Driving Licence transaction.",
            "Enter the learner-licence details requested by the portal.",
            "Follow the portal's current appointment, driving-test, fee and document instructions.",
            "Save the application number and use Application Status to follow the request."
        ],
        "portal_note": "Portal route only. Check the selected State/RTO portal instructions; do not rely on a generic list for every vehicle class.",
        "official_url": "https://parivahan.gov.in/parivahan/",
        "application_url": "https://sarathi.parivahan.gov.in/",
        "sources": [
            {
                "title": "Sarathi — Driving Licence Services",
                "publisher": "Ministry of Road Transport and Highways, Government of India",
                "url": "https://sarathi.parivahan.gov.in/"
            }
        ],
        "aliases": [
            "new driving licence",
            "new driving license",
            "permanent driving licence",
            "permanent driving license",
            "permanent licence",
            "permanent license"
        ],
        "source_checked_on": "2026-12-14",
        "guide_status": "official_portal_route_only"
    },
    {
        "id": "driving-licence-renewal-duplicate",
        "record_type": "service",
        "scope": "central",
        "region_id": "india",
        "category": "transport",
        "title": "Driving Licence Renewal and Duplicate",
        "summary": "A separate guide for renewing or replacing an existing driving licence. Renewal, duplicate, address and other transactions are distinct options; availability and requirements are controlled by the selected State/RTO.",
        "department": "Ministry of Road Transport and Highways",
        "eligibility": [
            "Renewal and duplicate requests have different conditions. Check the current State/RTO workflow and the licence's status and validity before selecting the transaction."
        ],
        "documents": [
            "Use the live Sarathi checklist for the exact transaction selected. The portal may request details or supporting proof specific to renewal, duplicate or another service."
        ],
        "steps": [
            "Open Sarathi and select the State/UT that issued or administers the licence.",
            "Choose Services on Driving Licence and select Renewal, Duplicate or the exact required transaction.",
            "Complete the portal form and follow its current fee, document and appointment instructions.",
            "Attend the RTO or upload supporting documents if the portal directs you to do so.",
            "Keep the acknowledgement and track the request through the official portal."
        ],
        "portal_note": "Portal route only. The current Parivahan FAQ notes that state customisation affects available transactions and that expired licences may require additional steps.",
        "official_url": "https://parivahan.gov.in/parivahan/",
        "application_url": "https://sarathi.parivahan.gov.in/",
        "sources": [
            {
                "title": "Sarathi — Driving Licence Services",
                "publisher": "Ministry of Road Transport and Highways, Government of India",
                "url": "https://sarathi.parivahan.gov.in/"
            },
            {
                "title": "Parivahan — Driving Licence FAQ",
                "publisher": "Ministry of Road Transport and Highways, Government of India",
                "url": "https://parivahan.gov.in/parivahan/"
            }
        ],
        "aliases": [
            "driving licence renewal",
            "driving license renewal",
            "dl renewal",
            "duplicate driving licence",
            "duplicate driving license",
            "renewal of driving licence",
            "renewal of driving license"
        ],
        "source_checked_on": "2026-12-14",
        "guide_status": "official_portal_route_only"
    },
    {
        "id": "karnataka-income-certificate",
        "record_type": "service",
        "scope": "state",
        "region_id": "karnataka",
        "category": "certificates",
        "title": "Karnataka Income Certificate",
        "summary": "A dedicated Karnataka income-certificate guide. Use the Government of Karnataka's Seva One citizen-services directory to locate the current income-certificate workflow and the responsible department or service centre.",
        "department": "Government of Karnataka — responsible service department",
        "eligibility": [
            "Eligibility and accepted applicant categories must be checked in the live Karnataka service entry. This route does not assume a general income threshold."
        ],
        "documents": [
            "Use the live service-specific document checklist displayed by the Karnataka portal. JanSetu does not substitute a generic proof list for the current department requirements."
        ],
        "steps": [
            "Open Seva One, Government of Karnataka.",
            "Search for Income Certificate and confirm that the service applies to your district and applicant category.",
            "Read the current eligibility, proof, fee and service-time information shown for that service.",
            "Apply only through the official service route or the authorised service centre named by the portal.",
            "Keep the acknowledgement and use the official application-status facility."
        ],
        "portal_note": "Dedicated service page; official portal route only. Exact document requirements, fee and processing time must be confirmed in the live Karnataka service entry.",
        "official_url": "https://sevaone.karnataka.gov.in/",
        "application_url": "https://sevaone.karnataka.gov.in/",
        "sources": [
            {
                "title": "Namma Seve (Seva One)",
                "publisher": "Government of Karnataka",
                "url": "https://sevaone.karnataka.gov.in/"
            }
        ],
        "aliases": [
            "karnataka income certificate",
            "income certificate",
            "income and caste certificate income",
            "income proof certificate"
        ],
        "source_checked_on": "2026-12-14",
        "guide_status": "official_portal_route_only"
    },
    {
        "id": "karnataka-caste-certificate",
        "record_type": "service",
        "scope": "state",
        "region_id": "karnataka",
        "category": "certificates",
        "title": "Karnataka Caste Certificate",
        "summary": "A dedicated Karnataka caste-certificate guide. Locate the exact certificate and applicant category in the Government of Karnataka service directory before preparing proofs or applying.",
        "department": "Government of Karnataka — Revenue / responsible service department",
        "eligibility": [
            "The category, issuing authority and eligibility conditions depend on the certificate type and the current Karnataka service entry. Confirm the exact category before applying."
        ],
        "documents": [
            "Use the live Karnataka service-specific document list. Do not treat a generic caste-certificate checklist as valid for every category or applicant."
        ],
        "steps": [
            "Open Seva One, Government of Karnataka.",
            "Search for the exact caste or category certificate service.",
            "Check the service details for the responsible authority, eligibility, documents, fee and processing instructions.",
            "Apply through the official route or the authorised service centre listed by the portal.",
            "Save the application acknowledgement and track it through the official service."
        ],
        "portal_note": "Dedicated service page; official portal route only. Category-specific rules and documentary proof must be checked in the live Karnataka service entry.",
        "official_url": "https://sevaone.karnataka.gov.in/",
        "application_url": "https://sevaone.karnataka.gov.in/",
        "sources": [
            {
                "title": "Namma Seve (Seva One)",
                "publisher": "Government of Karnataka",
                "url": "https://sevaone.karnataka.gov.in/"
            }
        ],
        "aliases": [
            "karnataka caste certificate",
            "caste certificate",
            "community certificate karnataka",
            "caste and income certificate"
        ],
        "source_checked_on": "2026-12-14",
        "guide_status": "official_portal_route_only"
    },
    {
        "id": "karnataka-residence-certificate",
        "record_type": "service",
        "scope": "state",
        "region_id": "karnataka",
        "category": "certificates",
        "title": "Karnataka Residence Certificate",
        "summary": "A dedicated Karnataka residence-certificate guide. The correct proof and issuing authority depend on the exact certificate and the local service workflow.",
        "department": "Government of Karnataka — responsible service department",
        "eligibility": [
            "Confirm the purpose-specific and location-specific conditions on the live Karnataka service listing. Residence, domicile and nativity certificates may not be interchangeable."
        ],
        "documents": [
            "Use the document list for the exact service selected on the official Karnataka portal. JanSetu does not merge residence, domicile and nativity requirements."
        ],
        "steps": [
            "Open Seva One, Government of Karnataka.",
            "Search for Residence Certificate and check whether the required service is described as residence, domicile or nativity.",
            "Read the applicable district, eligibility and document instructions.",
            "Submit through the official portal or an authorised service centre if the service listing directs you there.",
            "Retain the acknowledgement and use the portal's official status-check function."
        ],
        "portal_note": "Dedicated service page; official portal route only. Residence, domicile and nativity are kept distinct until the responsible department confirms the exact service.",
        "official_url": "https://sevaone.karnataka.gov.in/",
        "application_url": "https://sevaone.karnataka.gov.in/",
        "sources": [
            {
                "title": "Namma Seve (Seva One)",
                "publisher": "Government of Karnataka",
                "url": "https://sevaone.karnataka.gov.in/"
            }
        ],
        "aliases": [
            "karnataka residence certificate",
            "residence certificate",
            "residential certificate",
            "karnataka domicile certificate",
            "domicile certificate",
            "nativity certificate karnataka"
        ],
        "source_checked_on": "2026-12-14",
        "guide_status": "official_portal_route_only"
    },
    {
        "id": "karnataka-birth-certificate",
        "record_type": "service",
        "scope": "state",
        "region_id": "karnataka",
        "category": "vital-records",
        "title": "Karnataka Birth Registration and Certificate",
        "summary": "A dedicated Karnataka birth-registration and certificate guide. Births are registered through the appropriate local Registrar under the State's civil-registration arrangements; use the Karnataka citizen-services directory to identify the current local route.",
        "department": "Government of Karnataka — local Birth Registrar / Civil Registration Authority",
        "eligibility": [
            "The competent Registrar depends on the place where the birth occurred. For delayed registration, corrections or older records, follow the applicable Registrar and statutory procedure."
        ],
        "documents": [
            "The documents depend on whether this is a first registration, a certificate copy, correction or delayed-registration request. Confirm the current checklist with the local Registrar or Karnataka service entry."
        ],
        "steps": [
            "Identify the local Registrar for the place where the birth occurred.",
            "Open Seva One or the relevant local-body service page and locate Birth Registration / Birth Certificate.",
            "Select the correct task: new registration, certificate copy, correction or delayed registration.",
            "Follow the local authority's current proof, fee and timing instructions.",
            "Keep the acknowledgement and obtain the certificate only through the issuing authority."
        ],
        "portal_note": "Dedicated Karnataka guide; portal route only. Do not use the Central CRS self-service portal unless the official portal explicitly lists the State and event jurisdiction. Registration authority is local/state-administered.",
        "official_url": "https://sevaone.karnataka.gov.in/",
        "application_url": "https://sevaone.karnataka.gov.in/",
        "sources": [
            {
                "title": "Namma Seve (Seva One)",
                "publisher": "Government of Karnataka",
                "url": "https://sevaone.karnataka.gov.in/"
            },
            {
                "title": "Civil Registration System — FAQ",
                "publisher": "Office of the Registrar General, India, Ministry of Home Affairs",
                "url": "https://uat.crsorgi.gov.in/assets/download/FAQ_of_CRS_Latest.pdf"
            }
        ],
        "aliases": [
            "karnataka birth certificate",
            "birth certificate",
            "birth registration karnataka",
            "register a birth karnataka"
        ],
        "source_checked_on": "2026-12-14",
        "guide_status": "official_portal_route_only"
    },
    {
        "id": "karnataka-death-certificate",
        "record_type": "service",
        "scope": "state",
        "region_id": "karnataka",
        "category": "vital-records",
        "title": "Karnataka Death Registration and Certificate",
        "summary": "A dedicated Karnataka death-registration and certificate guide. Deaths are registered through the appropriate local Registrar under the State's civil-registration arrangements; use the official Karnataka service directory to identify the current local workflow.",
        "department": "Government of Karnataka — local Death Registrar / Civil Registration Authority",
        "eligibility": [
            "The competent Registrar depends on the place where the death occurred. Certificate copies, corrections and delayed registration follow different procedures."
        ],
        "documents": [
            "The required record or supporting proofs depend on whether this is an initial registration, a certificate copy, a correction or delayed registration. Confirm the current local checklist."
        ],
        "steps": [
            "Identify the local Registrar for the place where the death occurred.",
            "Open Seva One or the relevant local-body service page and locate Death Registration / Death Certificate.",
            "Choose the correct task: registration, certificate copy, correction or delayed registration.",
            "Follow the Registrar's current supporting-document, fee and timing instructions.",
            "Keep the acknowledgement and obtain the certificate through the issuing authority."
        ],
        "portal_note": "Dedicated Karnataka guide; portal route only. Local Registrar instructions take precedence. Do not assume the Central CRS public portal handles Karnataka events.",
        "official_url": "https://sevaone.karnataka.gov.in/",
        "application_url": "https://sevaone.karnataka.gov.in/",
        "sources": [
            {
                "title": "Namma Seve (Seva One)",
                "publisher": "Government of Karnataka",
                "url": "https://sevaone.karnataka.gov.in/"
            },
            {
                "title": "Civil Registration System — FAQ",
                "publisher": "Office of the Registrar General, India, Ministry of Home Affairs",
                "url": "https://uat.crsorgi.gov.in/assets/download/FAQ_of_CRS_Latest.pdf"
            }
        ],
        "aliases": [
            "karnataka death certificate",
            "death certificate",
            "death registration karnataka",
            "register a death karnataka"
        ],
        "source_checked_on": "2026-12-14",
        "guide_status": "official_portal_route_only"
    },
    {
        "id": "karnataka-ration-card-services",
        "record_type": "service",
        "scope": "state",
        "region_id": "karnataka",
        "category": "food-security",
        "title": "Karnataka Ration Card Services",
        "summary": "A separate Karnataka Food Department guide for ration-card status, corrections and public services. The department's official website currently displays a notice that new-card processing is limited to applications already received before March 2023; check the latest notice before starting a new application.",
        "department": "Department of Food, Civil Supplies and Consumer Affairs, Government of Karnataka",
        "eligibility": [
            "Eligibility and card type are determined by the Karnataka Food Department under applicable Central and State rules. Check the current department notice and service-specific criteria."
        ],
        "documents": [
            "Use the live Food Department checklist for the exact task. New-card applications, corrections, status checks and grievances may have different required information."
        ],
        "steps": [
            "Open the official Karnataka Food Department website.",
            "Read the latest public notice before starting a new ration-card request.",
            "Choose the relevant public service: new-card request, correction, status check or grievance.",
            "Select the correct regional service link for Bengaluru, Mysuru or Kalaburagi where the portal asks for it.",
            "Keep the acknowledgement and use the official status service."
        ],
        "portal_note": "Dedicated Karnataka guide; live availability can change. The department page checked on 14 December 2026 displayed a notice that it was disposing of applications received before March 2023 and that new ration cards were not then being issued. Recheck the current official notice before acting.",
        "official_url": "https://www.ahara.karnataka.gov.in/Home/EServices",
        "application_url": "https://www.ahara.karnataka.gov.in/",
        "sources": [
            {
                "title": "Karnataka Food, Civil Supplies and Consumer Affairs Department",
                "publisher": "Government of Karnataka",
                "url": "https://www.ahara.karnataka.gov.in/"
            },
            {
                "title": "Food Department — E-Services",
                "publisher": "Government of Karnataka",
                "url": "https://www.ahara.karnataka.gov.in/Home/EServices"
            }
        ],
        "aliases": [
            "karnataka ration card",
            "ration card karnataka",
            "new ration card karnataka",
            "ration card correction karnataka",
            "ration card status karnataka",
            "ahara ration card"
        ],
        "source_checked_on": "2026-12-14",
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
        alias_score = max(len(_normalise(alias).split()) for alias in matched_aliases)
        query_tokens = set(normal_query.split())
        title_hits = sum(token in query_tokens for token in _normalise(route["title"]).split())
        # Prefer the dedicated service guide over a broad directory shortcut
        # when both share the same search alias.
        score = alias_score * 100 + title_hits * 10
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
