# JanSetu website deployment notes

## What changed

The redesigned public website is served by the existing FastAPI application. The browser frontend uses HTML, CSS and vanilla JavaScript; no Node.js, npm, frontend build or JavaScript framework is required.

The existing scheme finder, assistant, voice controls, application-readiness checklist and admin verification desk are retained. New public routes include:

- `/` — homepage and scheme finder
- `/schemes` — published scheme directory
- `/documents` — published government-service directory
- `/scheme/{record_id}` — server-rendered scheme detail
- `/document/{record_id}` — server-rendered service detail
- `/how-it-works`, `/about`, `/guides`, `/contact`
- `/privacy-policy`, `/terms`, `/disclaimer`, `/accessibility`

Directory and detail pages use verified national-catalogue records plus existing legacy scheme records whose 90-day verification is still fresh. Manual-review, outdated and archived entries stay hidden. Empty service catalogues show a clear empty state rather than sample or unverified government claims.

## Run locally

From the repository root, with the project's virtual environment activated:

```powershell
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000`.

## Hostinger hosting requirement

This repository is an existing Python/FastAPI application with a SQLite database and API routes. Uploading only the HTML/CSS/JavaScript files to ordinary static/PHP-only shared hosting will not run the scheme finder, catalogue APIs, assistant or admin desk.

Deploy the FastAPI application on a Hostinger plan that explicitly supports persistent Python ASGI applications (or a compatible VPS), and configure the application startup command and HTTPS/domain routing there. The frontend itself requires no Node.js or build process. If using a static-only hosting plan, the API must first be hosted separately and the frontend API base URL/CORS policy configured for that API domain.

Keep the SQLite database on persistent storage and configure backups. Do not expose the database file or the `.env` file through the public web root.

## Hostinger Email SMTP settings

Create a mailbox in Hostinger Email and set these environment variables in the Python app's environment (not in JavaScript, HTML, Git or a public file):

```env
HOSTINGER_SMTP_HOST=smtp.hostinger.com
HOSTINGER_SMTP_PORT=465
HOSTINGER_SMTP_USER=hello@your-domain.in
HOSTINGER_SMTP_PASSWORD=YOUR_MAILBOX_PASSWORD
JANSETU_CONTACT_FROM=hello@your-domain.in
JANSETU_CONTACT_TO=your-support-inbox@your-domain.in
```

Use port 465 for implicit SSL. The endpoint also supports port 587 with STARTTLS. Replace the example mailbox values with the real mailbox addresses created for your domain. Never commit the password.

The contact endpoint validates fields, checks a same-origin request when an Origin header is present, includes a honeypot field and applies a basic per-IP in-memory rate limit. The rate limit is process-local; for a high-traffic or multi-worker deployment, replace it with a shared limiter (for example Redis) and add monitoring. Configure SPF, DKIM and DMARC for the sending domain in Hostinger DNS to improve deliverability.

The contact form is not operational until the SMTP environment variables are configured. Without them, the API deliberately returns a service-not-configured response.

## Existing admin credentials

The existing admin desk still uses the environment variables already expected by the application:

```env
JANSETHU_ADMIN_USERNAME=choose-a-unique-admin-name
JANSETHU_ADMIN_PASSWORD=use-a-long-random-password
```

Use HTTPS for the admin route. Store secrets only in the host's environment settings.

## Before public launch

- Populate the national catalogue from authorised sources and complete human verification. The myScheme API integration requires the documented registration/authorised access process; do not scrape or assume unauthorised access.
- Replace the generic contact mailbox in the Privacy Policy with the monitored support address and publish a policy that reflects the actual hosting, logging and analytics configuration.
- Set the real canonical domain and social preview image after the production domain is known.
- Test all pages on mobile, keyboard-only navigation and a screen reader.
- Configure HTTPS, database backups, error logging and uptime monitoring.
- Run the test suite in the same Python environment used for deployment.
