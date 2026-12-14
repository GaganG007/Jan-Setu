# JanSetu Application Manager

## What it does

The Application Manager lets a visitor create more than one independent preparation journey. A journey can be created from a scheme/service detail page or manually from the manager.

Each journey stores:
- the linked JanSetu record ID (when created from a guide), title, type and region;
- the official portal URL and source links available on that record;
- the record's document and application-step checklist;
- independent checked-item arrays for documents and steps;
- a user-maintained stage, start date, optional target date and notes.

Stages are self-reported: Saved, Preparing, Ready to apply, Submitted, Under process and Completed. JanSetu cannot see another website's form submission and does not verify an external application status.

## Storage and privacy

Journeys use the browser's localStorage under `jansetu:application-journeys:v1`. No user account or server-side journey endpoint is added in this release. Journeys are available only in the same browser profile on the same device. Clearing the browser's site data removes them. The page provides JSON export/import for backup and transfer.

Do not save Aadhaar or PAN numbers, OTPs, passwords, bank credentials or copies of sensitive documents in journey notes. This is a personal preparation tool, not a secure document vault.

## Languages

The Application Manager interface is available in English, Kannada and Hindi. The language preference is stored in the browser and shared with the site's language selector. Official facts and source text are not silently machine-translated: where a reviewed translation is unavailable, the original source wording is retained. The assistant's optional configured language model can produce a language-specific explanation from verified context; its deterministic fallback localises headings and warns when factual source wording remains untranslated.

## Service-guide quality

The new service pages distinguish individual transactions and certificates (learner licence, new permanent licence, renewal/duplicate, Karnataka income/caste/residence certificates, birth/death registration and ration-card services).

They are labelled `official_portal_route_only` until the current department has been reviewed for the exact eligibility, accepted proofs, fee, timeline and application flow. A route page is not presented as a fully verified detailed guide. In particular:
- Sarathi directs the user to select the applicable State/UT and transaction.
- Karnataka certificate procedures are routed to the official Seva One directory; generic document lists are not invented.
- Birth and death registration are directed to the appropriate Karnataka local Registrar route; the Central CRS portal is not assumed to cover Karnataka.
- Karnataka ration-card instructions are linked to the Food Department. Its public page showed a notice on 14 December 2026 restricting fresh-card processing to applications already received before March 2023; users must re-check the current notice before acting.

## Current limitations

- No account-based sync between devices.
- No automatic confirmation from Sarathi, UIDAI, Seva One, Ahara or other government portals.
- No file/document uploads, OCR or secure document vault.
- Most new service entries remain official portal routes, not complete verified service manuals.
- The bundled scheme seed remains 18 records. The catalogue is not exhaustive across all Central/Karnataka citizen categories.
- English/Kannada/Hindi selection does not imply every official source has a reviewed translation.
