"""Curated starter records for common Indian citizen services.

These guides intentionally route applications to the relevant official portal.
They do not collect identity numbers, OTPs, credentials or submit forms.
"""
from __future__ import annotations

from typing import Any

from app.services.national_catalog import list_admin_national_records
from app.services.national_catalog import (
    get_national_record, save_national_record, validate_national_record,
    verify_national_record,
)

COMMON_SERVICES: list[dict[str, Any]] = [
    {
        "id": "driving-licence-india",
        "record_type": "service", "scope": "central", "region_id": "india",
        "category": "transport",
        "title": "Driving Licence — Learner's and Permanent",
        "summary": "Apply for a Learner's Licence or a permanent Driving Licence through the Ministry of Road Transport and Highways' Sarathi system. The applicant selects their State/UT first; available services, document checks, fees and RTO steps can differ by state and vehicle class.",
        "department": "Ministry of Road Transport and Highways and State/UT Transport Departments",
        "benefits": "Official online application, test/appointment and application-status services for driving licences where enabled by the State/UT.",
        "eligibility": [
            "Minimum age depends on vehicle class. The Parivahan guidance describes 16 years for a motorcycle without gear up to 50cc with written consent of the person having care; 18 years for a non-transport motor vehicle; and 20 years for a transport vehicle, subject to current law and class-specific conditions.",
            "For most applicants, obtain a Learner's Licence before applying for the permanent Driving Licence.",
            "For a permanent Driving Licence, the Learner's Licence must generally have been held for at least 30 days; the Learner's Licence is valid for six months. Confirm the live Sarathi instructions for your state and class.",
            "The applicant must satisfy the physical-fitness, training and test requirements applicable to the selected vehicle class."
        ],
        "documents": [
            "Proof of age accepted by the selected State/UT licensing authority.",
            "Proof of address accepted by the selected State/UT licensing authority.",
            "Learner's Licence number and date of birth for a permanent Driving Licence application.",
            "Form 1 self-declaration and Form 1A medical certificate where required by the applicant's age or vehicle class.",
            "Application acknowledgement, fee receipt and original supporting documents for an RTO visit or test, when instructed."
        ],
        "steps": [
            "Open the official Sarathi portal and select the State/UT where the licence is required.",
            "Choose Learner's Licence > Application for New Learner's Licence for a first application. Follow the state-specific form, document upload, fee and test instructions.",
            "Complete the required Learner's Licence test and retain the issued LL number and validity details.",
            "When eligible, choose Driving Licence > Apply for New Driving Licence and enter the Learner's Licence number and date of birth.",
            "Complete the application, pay the fee shown by the official portal and book the driving-test/RTO slot where required.",
            "Attend the scheduled test or RTO visit with original documents and the fee/application receipt if instructed. Use Application Status on Sarathi to track the request."
        ],
        "fees": "Fees are state-, vehicle-class- and service-dependent. Use the amount displayed in the official Sarathi payment flow; JanSetu does not estimate or collect the fee.",
        "processing_time": "Depends on the State/UT, RTO appointment availability, test result and document verification.",
        "official_url": "https://parivahan.gov.in/",
        "application_url": "https://sarathi.parivahan.gov.in/",
        "tags": ["driving licence", "driving license", "drivers licence", "driver license", "learner licence", "learner license", "learning licence", "learning license", "dl", "ll", "sarathi", "rto", "transport"],
        "languages": ["en", "kn", "hi"],
        "sources": [
            {"title": "Sarathi — Driving Licence Services", "publisher": "Ministry of Road Transport and Highways", "url": "https://sarathi.parivahan.gov.in/"},
            {"title": "Obtain Driving Licence Online", "publisher": "National Portal of India", "url": "https://www.india.gov.in/category/driving-transport/subcategory/roads-road-transport/details/obtain-driving-licence-online"},
            {"title": "Parivahan Driving Licence FAQs", "publisher": "Ministry of Road Transport and Highways", "url": "https://staging.parivahan.nic.in/parivahan/en/content/faq"}
        ]
    },
    {
        "id": "aadhaar-enrolment-update-india",
        "record_type": "service", "scope": "central", "region_id": "india",
        "category": "identity",
        "title": "Aadhaar — New Enrolment and Updates",
        "summary": "Learn how to enrol for Aadhaar or update Aadhaar details using UIDAI's official enrolment centres and online services. New enrolment requires an enrolment-centre visit; eligible updates may be available online.",
        "department": "Unique Identification Authority of India (UIDAI)",
        "benefits": "Official Aadhaar enrolment, demographic/biometric update, document update, download and appointment information.",
        "eligibility": [
            "UIDAI provides enrolment routes for residents of India and NRIs, including children; the applicable form and evidence depend on age and applicant circumstances.",
            "The applicant must follow UIDAI's document-based or permitted Head-of-Family enrolment route and the current acceptable-document rules.",
            "Online updates are available only for the fields and cases enabled by UIDAI. Some changes require a visit to an Aadhaar Enrolment/Update Centre."
        ],
        "documents": [
            "For document-based enrolment, valid Proof of Identity (PoI) and Proof of Address (PoA) from UIDAI's current acceptable-document list.",
            "Date-of-Birth evidence where applicable under the current UIDAI rules.",
            "For a Head-of-Family route, an accepted Proof of Relationship (PoR) document and Head-of-Family participation as specified by UIDAI.",
            "For an update, the relevant supporting document for the particular field being changed.",
            "Original supporting documents for scanning/verification at an enrolment centre; originals are returned after scanning."
        ],
        "steps": [
            "Read UIDAI's current Enrolment and Updates guidance and check the acceptable-document list for your exact case.",
            "For new enrolment, locate an authorised Aadhaar Enrolment Centre or Aadhaar Seva Kendra. Book an appointment if that centre offers it.",
            "Complete the correct enrolment form and provide demographic and biometric information at the centre.",
            "Present the required original supporting documents for scanning and keep the acknowledgement slip containing the Enrolment ID (EID).",
            "For an eligible update, use the myAadhaar portal; for fields that require in-person verification, visit an authorised centre.",
            "Track the request using the official UIDAI tools. Never share an Aadhaar OTP or password with JanSetu."
        ],
        "fees": "UIDAI charges and free-service conditions depend on the service and current schedule. Confirm the applicable amount on UIDAI before visiting or submitting.",
        "processing_time": "UIDAI processing time depends on the type of enrolment/update and validation. Use the acknowledgement details to check status.",
        "official_url": "https://uidai.gov.in/en/enrolment-and-updates",
        "application_url": "https://myaadhaar.uidai.gov.in/",
        "tags": ["aadhaar", "aadhar", "uidai", "aadhaar card", "aadhaar enrolment", "aadhaar enrollment", "aadhaar update", "address update", "biometric update", "identity"],
        "languages": ["en", "kn", "hi"],
        "sources": [
            {"title": "Enrolment and Updates", "publisher": "Unique Identification Authority of India", "url": "https://uidai.gov.in/en/enrolment-and-updates"},
            {"title": "Aadhaar Online Services", "publisher": "Unique Identification Authority of India", "url": "https://www.uidai.gov.in/en/aadhaar-online-services"},
            {"title": "Aadhaar Seva Kendra", "publisher": "Unique Identification Authority of India", "url": "https://www.uidai.gov.in/en/aadhaar-seva-kendra"}
        ]
    },
    {
        "id": "pan-card-new-correction-india",
        "record_type": "service", "scope": "central", "region_id": "india",
        "category": "identity",
        "title": "PAN — New Application, Correction and Reprint",
        "summary": "Apply for a new Permanent Account Number, request a correction or reprint, and track the request through the authorised PAN service providers named by the Income Tax Department.",
        "department": "Income Tax Department, Ministry of Finance",
        "benefits": "Official application routes for PAN allotment and PAN data correction/reprint.",
        "eligibility": [
            "A person who has not already been allotted a PAN and requires one may apply for fresh allotment using the form applicable to their applicant type.",
            "An individual who is an Indian citizen uses the current Form 93 process; non-individual Indian entities use Form 94. Foreign applicants have separate forms.",
            "Do not submit a second fresh PAN application if a PAN has already been allotted. Use the correction/reprint route where appropriate.",
            "Aadhaar is stated as mandatory for most eligible individual applicants, subject to the exempt categories described by the Income Tax Department."
        ],
        "documents": [
            "Proof of Identity.",
            "Proof of Address.",
            "Proof of Date of Birth (for an individual applicant).",
            "Aadhaar and e-KYC/e-Sign information where applicable, or supporting evidence for the relevant exemption.",
            "For a correction/reprint request, existing PAN details and the supporting documents requested by the authorised portal."
        ],
        "steps": [
            "Read the current PAN guidance on the Income Tax Department website and identify whether you need a new PAN, a correction or a reprint.",
            "Use only the authorised UTIITSL or Protean eGov application portal linked by the Income Tax Department.",
            "Select the applicant type and the current form. For an Indian individual applying for a new PAN, the current portal guidance identifies Form 93.",
            "Enter details exactly as supported by your identity documents and complete the e-KYC/e-Sign or physical-document process offered by the provider.",
            "Pay the fee shown by the authorised provider, if applicable, and save the acknowledgement/reference number.",
            "Track the application on the same authorised provider portal. For an already allotted PAN, use the correction/reprint process instead of applying for another PAN."
        ],
        "fees": "Fees vary by application mode, physical card choice and communication address. Check the current fee shown by the Income Tax Department/authorised provider before payment.",
        "processing_time": "The authorised provider processes the request after required e-verification or supporting-document receipt. Track using the acknowledgement/reference number.",
        "official_url": "https://www.incometaxindia.gov.in/en/pan",
        "application_url": "https://tinpan.proteantech.in/services/pan/pan-index",
        "tags": ["pan", "pan card", "permanent account number", "new pan", "pan application", "pan correction", "pan reprint", "form 93", "income tax"],
        "languages": ["en", "kn", "hi"],
        "sources": [
            {"title": "PAN — Income Tax Department", "publisher": "Income Tax Department, Government of India", "url": "https://www.incometaxindia.gov.in/en/pan"},
            {"title": "Apply for PAN Online", "publisher": "Protean eGov Technologies", "url": "https://tinpan.proteantech.in/services/pan/pan-index"},
            {"title": "UTIITSL PAN Services", "publisher": "UTI Infrastructure Technology and Services Limited", "url": "https://www.pan.utiitsl.com/"}
        ]
    },
    {
        "id": "voter-registration-epic-india",
        "record_type": "service", "scope": "central", "region_id": "india",
        "category": "identity",
        "title": "Voter Registration — New Voter ID and Electoral Roll Updates",
        "summary": "Register as a new voter using Form 6, check electoral-roll details, or use the relevant Election Commission form for corrections, shifting or replacement of an existing EPIC.",
        "department": "Election Commission of India",
        "benefits": "Official voter registration, electoral-roll search, correction and application-status services.",
        "eligibility": [
            "For general voter registration, the applicant must be an Indian citizen.",
            "The applicant must have attained 18 years on a qualifying date (1 January, 1 April, 1 July or 1 October) of the electoral-roll revision year.",
            "The applicant must be ordinarily resident in the constituency area where enrolment is sought and must not be disqualified under applicable law.",
            "Overseas electors use the separate Form 6A route where eligible."
        ],
        "documents": [
            "Recent passport-size photograph as specified in Form 6.",
            "Proof of date of birth/age from the documents accepted in Form 6 instructions.",
            "Proof of ordinary residence from the documents accepted in Form 6 instructions.",
            "For a correction, shifting, replacement EPIC or disability marking, use the relevant Form 8 evidence requirements."
        ],
        "steps": [
            "Check whether your name already appears in the electoral roll using the official electoral search service.",
            "If you are a new eligible voter, open the Election Commission Citizen Service Portal and complete Form 6.",
            "Upload the photograph and required age/residence evidence specified in the current Form 6 instructions.",
            "Submit the form and retain the reference number to track the application.",
            "For an existing voter changing residence or correcting details, use Form 8 rather than submitting a new Form 6."
        ],
        "fees": "The Election Commission's voter enrolment application is an official public service. Check the portal for current instructions; JanSetu does not charge for the guide.",
        "processing_time": "Depends on electoral-roll revision and verification by the Electoral Registration Officer.",
        "official_url": "https://www.eci.gov.in/faq/en/how-to-register/",
        "application_url": "https://voters.eci.gov.in/",
        "tags": ["voter id", "voter card", "epic", "form 6", "form 6a", "form 8", "voter registration", "election commission", "electoral roll"],
        "languages": ["en", "kn", "hi"],
        "sources": [
            {"title": "How to Register to Vote", "publisher": "Election Commission of India", "url": "https://www.eci.gov.in/faq/en/how-to-register/"},
            {"title": "Citizen Service Portal", "publisher": "Election Commission of India", "url": "https://voters.eci.gov.in/"}
        ]
    },
    {
        "id": "passport-fresh-reissue-india",
        "record_type": "service", "scope": "central", "region_id": "india",
        "category": "identity",
        "title": "Passport — Fresh Application and Re-issue",
        "summary": "Apply for a fresh Indian passport or re-issue through the Ministry of External Affairs' Passport Seva portal. An online application is followed by appointment and in-person document verification at a Passport Seva Kendra or Post Office Passport Seva Kendra.",
        "department": "Ministry of External Affairs, Government of India",
        "benefits": "Official passport application, appointment booking, status tracking and related passport services.",
        "eligibility": [
            "Passport services are for eligible Indian citizens. Applicant type, age, fresh/re-issue category and special cases affect the form and document list.",
            "A fresh passport is for a first ordinary passport; re-issue is used when an existing passport needs replacement/renewal or another service covered by the re-issue route.",
            "Tatkaal and other special categories have additional eligibility rules and exclusions; check the official advisory before choosing them."
        ],
        "documents": [
            "Proof of date of birth as accepted for the applicant's category.",
            "Identity proof with photograph.",
            "Proof of present residence.",
            "Proof of nationality and any additional documents listed by the Passport Seva Document Advisor for the selected case.",
            "Original supporting documents and photocopies for the scheduled PSK/POPSK appointment."
        ],
        "steps": [
            "Read the official Passport Seva Getting Started guidance and Document Advisor.",
            "Register an account on the Passport Seva portal and select the appropriate Passport Office.",
            "Choose Fresh Passport or Re-issue and complete the online application with accurate details.",
            "Pay the applicable fee and schedule an appointment at a Passport Seva Kendra or Post Office Passport Seva Kendra.",
            "Attend the appointment in person with the application receipt and required original documents.",
            "Complete any police-verification or follow-up steps directed by the Passport Office and track the application online."
        ],
        "fees": "Fees vary by booklet, applicant category, normal/Tatkaal service and other conditions. Check the current official fee table before payment.",
        "processing_time": "Depends on application type, appointment availability, police verification and document checks.",
        "official_url": "https://www.passportindia.gov.in/psp/GettingStarted",
        "application_url": "https://www.passportindia.gov.in/",
        "tags": ["passport", "fresh passport", "passport reissue", "re-issue passport", "tatkaal", "passport seva", "pcc", "police clearance certificate"],
        "languages": ["en", "kn", "hi"],
        "sources": [
            {"title": "Passport Seva — Getting Started", "publisher": "Ministry of External Affairs, Government of India", "url": "https://www.passportindia.gov.in/psp/GettingStarted"},
            {"title": "Passport Seva — Official Portal", "publisher": "Ministry of External Affairs, Government of India", "url": "https://www.passportindia.gov.in/"},
            {"title": "Passport Application and Appointment Guide", "publisher": "Ministry of External Affairs, Government of India", "url": "https://services1.passportindia.gov.in/psp/Apply"}
        ]
    },
    {
        "id": "eshram-registration-india",
        "record_type": "service", "scope": "central", "region_id": "india",
        "category": "employment",
        "title": "e-Shram — Unorganised Worker Registration",
        "summary": "Register eligible unorganised workers on the Ministry of Labour and Employment's e-Shram portal and obtain an e-Shram profile/UAN. The registration is free; eligibility and exclusions must be checked before applying.",
        "department": "Ministry of Labour and Employment, Government of India",
        "benefits": "Creates an e-Shram worker profile for access to linked worker services and scheme discovery. Registration itself does not guarantee a cash benefit.",
        "eligibility": [
            "The official FAQ states that an unorganised worker aged 16 years or above may register, subject to other prescribed conditions.",
            "The worker must not be an income-tax payer and must not be a member of EPFO or ESIC, subject to the official rules.",
            "Agricultural labourers and landless farmers are among the groups identified as eligible in the official FAQ."
        ],
        "documents": [
            "Aadhaar number.",
            "Mobile number linked to Aadhaar for OTP-based self-registration.",
            "If the worker does not have an Aadhaar-linked mobile, the official FAQ directs the worker to a nearby Common Service Centre or State Seva Kendra for biometric registration.",
            "Keep bank details available if requested by the official portal for the applicable worker profile/service. Do not share bank details or OTPs with JanSetu."
        ],
        "steps": [
            "Read the eligibility and FAQ section on the official e-Shram portal.",
            "Choose the official self-registration option or visit a nearby CSC/State Seva Kendra if Aadhaar-linked mobile authentication is unavailable.",
            "Complete the identity verification and worker profile fields on the official portal.",
            "Review the details before final submission and retain the generated UAN/acknowledgement.",
            "Use the official login to update the profile or access linked services. Do not register again if already registered."
        ],
        "fees": "The official PIB and e-Shram guidance state that registration is free.",
        "processing_time": "Online registration is available throughout the day; status/profile access is through the official portal.",
        "official_url": "https://eshram.gov.in/faqs",
        "application_url": "https://register.eshram.gov.in/#/user/self",
        "tags": ["eshram", "e shram", "unorganised worker", "unorganized worker", "labour card", "labour registration", "worker registration", "agricultural labourer", "landless farmer", "employment"],
        "languages": ["en", "kn", "hi"],
        "sources": [
            {"title": "e-Shram FAQs", "publisher": "Ministry of Labour and Employment, Government of India", "url": "https://eshram.gov.in/faqs"},
            {"title": "e-Shram Registration: Eligibility and Process", "publisher": "Press Information Bureau, Government of India", "url": "https://www.pib.gov.in/PressNoteDetails.aspx?ModuleId=3&NoteId=159705&lang=1&reg=6"}
        ]
    },
    {
        "id": "karnataka-caste-income-residence-certificates",
        "record_type": "service", "scope": "state", "region_id": "karnataka",
        "category": "certificates",
        "title": "Karnataka — Caste, Income and Residence Certificates",
        "summary": "Find Karnataka Revenue Department certificate services through Nadakacheri (Atalji Janasnehi Kendra) and the state's integrated citizen-service channels. The exact certificate category, eligibility, required evidence and fee depend on the certificate requested and the applicant's circumstances.",
        "department": "Revenue Department, Government of Karnataka",
        "benefits": "Official access to state revenue certificates and citizen-service channels, including caste/income and land/agriculturist-related services.",
        "eligibility": [
            "Eligibility is certificate-specific. Caste/community certificates depend on the relevant legal/community category and Revenue Department rules.",
            "Income certificates depend on the purpose and the applicable income calculation/verification rules.",
            "Residence/domicile or related certificates depend on the precise certificate type and the notified residency evidence.",
            "Applicants should select the exact service and read its current checklist on Nadakacheri/Seva Sindhu before applying."
        ],
        "documents": [
            "Identity and address/residence evidence accepted for the selected certificate.",
            "For caste/community certificates, supporting family/community records and other evidence requested by the Revenue Department.",
            "For income certificates, income evidence and family/household details requested for the stated purpose.",
            "For residence certificates, the address/residence evidence required for the selected certificate.",
            "Any application form, declaration, photograph or supporting certificate shown in the official service checklist."
        ],
        "steps": [
            "Open the official Nadakacheri portal and choose the exact certificate/service. Seva Sindhu may also list the relevant integrated service.",
            "Read the current eligibility and document checklist for that certificate; do not reuse another certificate's checklist.",
            "Complete the official application and upload/submit the requested evidence through the available channel or authorised service centre.",
            "Save the acknowledgement/RD number and use the portal's status/check-certificate functions.",
            "Respond to any Revenue Department verification request and download the digitally issued certificate when approved."
        ],
        "fees": "Certificate fees and service charges depend on the exact service and current state schedule. Confirm the fee in the official portal before payment.",
        "processing_time": "Depends on the certificate type, local verification and Revenue Department workflow.",
        "official_url": "https://nadakacheri.karnataka.gov.in/ajsk",
        "application_url": "https://nadakacheri.karnataka.gov.in/ajsk",
        "tags": ["karnataka", "caste certificate", "income certificate", "residence certificate", "domicile certificate", "community certificate", "nadakacheri", "atalji janasnehi kendra", "ajsk", "seva sindhu", "revenue certificate"],
        "languages": ["en", "kn"],
        "sources": [
            {"title": "Atalji Janasnehi Kendra — Nada Kacheri", "publisher": "Government of Karnataka, Kalaburagi District", "url": "https://kalaburagi.nic.in/en/service/nada-kacheri/"},
            {"title": "Nadakacheri Services", "publisher": "Government of Karnataka, Chikkaballapur District", "url": "https://chikkaballapur.nic.in/en/service/nadakacheri-services/"},
            {"title": "Seva Sindhu", "publisher": "Government of Karnataka, Bengaluru Urban District", "url": "https://bengaluruurban.nic.in/en/service/seva-sindhu/"}
        ]
    },
    {
        "id": "karnataka-fruits-farmer-registration",
        "record_type": "service", "scope": "state", "region_id": "karnataka",
        "category": "agriculture",
        "title": "Karnataka — FRUITS Farmer Registration and Farmer ID",
        "summary": "Karnataka's FRUITS system maintains a farmer registry used by agriculture and allied departments for beneficiary identification and delivery of eligible scheme services. Registration is a reusable farmer profile, not automatic approval for every scheme.",
        "department": "Government of Karnataka — Agriculture and Allied Departments",
        "benefits": "Creates a Farmer ID/registry record used by participating departments for scheme applications and direct-benefit workflows.",
        "eligibility": [
            "For farmers and eligible agricultural/allied activity beneficiaries in Karnataka, subject to FRUITS and the relevant department's registration rules.",
            "A Farmer ID does not itself establish eligibility for an individual subsidy, insurance or welfare scheme; each scheme has separate conditions."
        ],
        "documents": [
            "Identity details required by the FRUITS portal, including Aadhaar-based identity verification where requested.",
            "Land ownership/RTC or other land-cultivation evidence where applicable to the farmer category.",
            "Bank account details and mobile contact if requested by the official registration workflow.",
            "Agriculture/allied activity, crop, land parcel and family details requested by the live portal.",
            "Additional evidence for tenant, landless, livestock, horticulture or other farmer categories as directed by the relevant department."
        ],
        "steps": [
            "Open the official FRUITS Farmer Registration portal from the Government of Karnataka's agriculture service information.",
            "Choose farmer registration/search and check whether a Farmer ID already exists before creating a new record.",
            "Complete the profile and land/agriculture details requested by the official system.",
            "Submit supporting evidence only through the official portal or an authorised government service centre.",
            "Retain the Farmer ID and use it when applying for individual agriculture and allied-department schemes.",
            "For scheme-specific assistance, check the relevant department's separate eligibility, season, notification and application instructions."
        ],
        "fees": "Confirm any current service charge in the official Karnataka portal; do not pay an intermediary unless it is an authorised service centre with a displayed official charge.",
        "processing_time": "Depends on record matching and verification by the relevant department.",
        "official_url": "https://raitamitra.karnataka.gov.in/",
        "application_url": "https://fruits.karnataka.gov.in/",
        "tags": ["karnataka", "farmer", "farmer id", "fruits", "fruits farmer registration", "farmer registration", "agriculture", "land records", "raitamitra"],
        "languages": ["en", "kn"],
        "sources": [
            {"title": "Department of Agriculture — FRUITS-PMKISAN", "publisher": "Government of Karnataka, Bengaluru Urban District", "url": "https://bengaluruurban.nic.in/en/departments/agriculture-department/e-governance/"},
            {"title": "FRUITS — Farmer Registration and Unified Beneficiary Information System", "publisher": "Government of Karnataka", "url": "https://fruits.karnataka.gov.in/"}
        ]
    },
    {
        "id": "karnataka-ration-card-services",
        "record_type": "service", "scope": "state", "region_id": "karnataka",
        "category": "welfare",
        "title": "Karnataka — Ration Card Services, Corrections and Status",
        "summary": "Use the Karnataka Food, Civil Supplies and Consumer Affairs Department's Ahara portal to access ration-card status, correction and public-service information. New-card application availability can change; check the department's current notice before preparing a new application.",
        "department": "Department of Food, Civil Supplies and Consumer Affairs, Government of Karnataka",
        "benefits": "Official ration-card service information, existing application status, correction and grievance routes.",
        "eligibility": [
            "Ration-card eligibility and household category are determined by the Karnataka Food Department under applicable state and National Food Security Act rules.",
            "A new ration-card application should only be attempted when the department's current notice confirms that new applications are being accepted."
        ],
        "documents": [
            "Identity and residence details for household members, as specified by the current Food Department service.",
            "Household/family-member details and any existing ration-card or application reference.",
            "Additional income, category or exclusion evidence only where required by the applicable ration-card category and current official checklist."
        ],
        "steps": [
            "Read the latest notices on the official Karnataka Ahara portal before starting a new-card request.",
            "Select the relevant public service such as application status, correction or grievance.",
            "Enter the details requested by the official portal and submit the required proof only on the government website.",
            "Save the reference number and use the official status/grievance facility for follow-up.",
            "If new applications are not open, do not pay an agent or third party promising a new ration card; follow the department's published notice."
        ],
        "fees": "Check the current Food Department service information. JanSetu does not quote or collect a ration-card fee.",
        "processing_time": "Depends on the department's current intake window, eligibility verification and service type.",
        "official_url": "https://ahara.karnataka.gov.in/",
        "application_url": "https://ahara.karnataka.gov.in/",
        "tags": ["karnataka", "ration card", "ahara", "food department", "bpl", "apl", "nfsa", "ration card correction", "ration card status"],
        "languages": ["en", "kn"],
        "sources": [
            {"title": "Department of Food, Civil Supplies and Consumer Affairs", "publisher": "Government of Karnataka", "url": "https://ahara.karnataka.gov.in/"},
            {"title": "Karnataka State — NFSA", "publisher": "Department of Food and Public Distribution, Government of India", "url": "https://nfsa.gov.in/State/KA"}
        ]
    }
]


def initialize_common_services() -> dict[str, int]:
    """Seed verified official-source starter service guides without overwriting reviewed records."""
    created = 0
    skipped = 0
    existing_ids = {item.get("id") for item in list_admin_national_records(limit=500)}
    for raw in COMMON_SERVICES:
        if raw["id"] in existing_ids:
            skipped += 1
            continue
        record = validate_national_record(raw)
        save_national_record(
            record,
            actor="jansetu-official-source-seed",
            reviewer_note="Initial public guide prepared from the linked official department sources; state-level variations must be checked before the citizen submits.",
        )
        primary = raw["sources"][0]["url"]
        verify_national_record(
            record_id=raw["id"],
            status="verified",
            actor="jansetu-official-source-seed",
            reviewer_note="Official department source pages were reviewed for this starter guide. Recheck live portal instructions, state-specific rules, fees and document checklists before every application.",
            evidence_url=primary,
        )
        created += 1
    return {"created": created, "skipped_existing": skipped}
